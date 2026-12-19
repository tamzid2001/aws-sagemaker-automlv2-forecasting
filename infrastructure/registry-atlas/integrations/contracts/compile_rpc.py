"""Compile local .proto inputs to descriptors. No generated provider code is invoked."""
import grpc_tools,hashlib,sys,pathlib,zipfile,gzip,json,re
from grpc_tools import protoc
from google.protobuf import descriptor_pb2
D=pathlib.Path(sys.argv[1]).resolve()
ROOT=pathlib.Path(__file__).resolve().parent
meta={}
for k in ['temporal','nebius','yandex']:
    folder=D/'proto'/k
    archive=D/(k+'.zip')
    z=zipfile.ZipFile(archive)
    files=[]
    for info in z.infolist():
        if not info.filename.endswith('.proto'):continue
        rel=info.filename.split('/',1)[1]
        target=(folder/rel).resolve()
        if folder not in target.parents or info.file_size>3000000:raise ValueError('invalid proto file')
        target.parent.mkdir(parents=True,exist_ok=True)
        data=z.read(info);target.write_bytes(data)
        if rel.startswith(k+'/') and re.search(rb'^service\s+',data,re.M):files.append(str(target))
    includes=[folder,folder/'third_party/googleapis',D/'includes',pathlib.Path(grpc_tools.__file__).parent/'_proto',pathlib.Path(grpc_tools.__file__).parent.parent]
    out=D/(k+'.pb')
    status=protoc.main(['protoc']+['-I'+str(p) for p in includes if p.exists()]+['--include_imports','--descriptor_set_out='+str(out)]+sorted(files))
    if status or not files:print('FAILED',k);continue
    descriptor=descriptor_pb2.FileDescriptorSet.FromString(out.read_bytes())
    count=sum(len(s.method) for f in descriptor.file if f.name.startswith(k+'/') for s in f.service)
    raw=gzip.compress(out.read_bytes(),mtime=0);(ROOT/'data'/(k+'.pb.gz')).write_bytes(raw)
    meta[k]={'revision':z.comment.decode(),'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'descriptor_sha256':hashlib.sha256(raw).hexdigest(),'methods':count,'files':len(files)}
    print(k,len(raw),count)
if (D/'includes/buf/validate/validate.proto').exists() and 'nebius' in meta:meta['nebius']['validate_proto_sha256']=hashlib.sha256((D/'includes/buf/validate/validate.proto').read_bytes()).hexdigest()
(ROOT/'rpc.json').write_text(json.dumps(meta,indent=2)+'\n')
