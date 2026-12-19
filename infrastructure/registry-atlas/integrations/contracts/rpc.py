"""Descriptor-backed protobuf JSON and wire encoding without a network client."""
import base64,functools,gzip,hashlib,json,pathlib
from google.protobuf import descriptor_pb2,descriptor_pool,message_factory,json_format
ROOT=pathlib.Path(__file__).resolve().parent
INDEX=json.loads((ROOT/'rpc.json').read_text())

@functools.lru_cache(maxsize=3)
def service(key):
    meta=INDEX[key]
    b=(ROOT/'data'/(key+'.pb.gz')).read_bytes()
    if hashlib.sha256(b).hexdigest()!=meta['descriptor_sha256']:raise ValueError('descriptor integrity mismatch')
    files=descriptor_pb2.FileDescriptorSet.FromString(gzip.decompress(b))
    pool=descriptor_pool.DescriptorPool();methods={}
    for file in files.file:
        desc=pool.Add(file)
        if file.name.startswith(key+'/'):
            for svc in desc.services_by_name.values():
                for m in svc.methods:methods['/'+svc.full_name+'/'+m.name]=m
    if len(methods)!=meta['methods']:raise ValueError('unexpected method count')
    return pool,methods

def routes(key,query='',offset=0,limit=25):
    if offset<0 or not 1<=limit<=100:raise ValueError('invalid page')
    names=sorted(x for x in service(key)[1] if query.casefold() in x.casefold())
    return {'total':len(names),'items':names[offset:offset+limit]}

def fields(desc):
    return [{'name':f.name,'json_name':f.json_name,'number':f.number,'repeated':f.is_repeated,
             'type':f.message_type.full_name if f.message_type else f.enum_type.full_name if f.enum_type else descriptor_pb2.FieldDescriptorProto.Type.Name(f.type),
             'oneof':f.containing_oneof.name if f.containing_oneof else None} for f in desc.fields]

def inspect(key,method):
    m=service(key)[1][method]
    return {'method':method,'request':m.input_type.full_name,'response':m.output_type.full_name,
            'client_streaming':m.client_streaming,'server_streaming':m.server_streaming,
            'inputs':fields(m.input_type),'outputs':fields(m.output_type)}
def encode(key,method,values):
    pool,methods=service(key);m=methods[method]
    msg=message_factory.GetMessageClass(m.input_type)()
    json_format.ParseDict(values,msg,descriptor_pool=pool,ignore_unknown_fields=False)
    wire=msg.SerializeToString(deterministic=True)
    return {'method':method,'protobuf_base64':base64.b64encode(wire).decode(),'byte_count':len(wire),'executed':False}
def decode(key,method,wire_base64):
    pool,methods=service(key);m=methods[method]
    if len(wire_base64)>4000000:raise ValueError('response too large')
    msg=message_factory.GetMessageClass(m.output_type).FromString(base64.b64decode(wire_base64,validate=True))
    return json_format.MessageToDict(msg,descriptor_pool=pool,preserving_proto_field_name=True)
