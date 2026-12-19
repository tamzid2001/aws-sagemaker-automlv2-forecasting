"""Compile local OpenAPI snapshots. All references resolve inside supplied files."""
import hashlib,json,gzip,pathlib,posixpath,sys,zipfile,collections
from urllib.parse import unquote
import yaml
ROOT=pathlib.Path(__file__).resolve().parent
INFRA=ROOT.parents[2]
def digest(b):return hashlib.sha256(b).hexdigest()
def parse(b):
    try:return json.loads(b)
    except ValueError:return yaml.load(b,Loader=yaml.CSafeLoader)
def compile_one(folder,key):
    if key=='runpod':
        m=json.loads((folder.parent/'specs/runpod.json').read_text())
        raw=(folder.parent/'specs/runpod.spec.json').read_bytes()
    else:
        raw=(folder/(key+'.raw')).read_bytes()
        m=json.loads(next(INFRA.glob('*-tools/rest/'+key+'/metadata.json')).read_text())
    url=m.get('source') or 'https://raw.githubusercontent.com/'+m['repository']+'/'+m['revision']+'/'+m['spec_path']
    root=m.get('spec_path','root')
    files={root:parse(raw)}
    archive=None
    if key=='digitalocean':
        archive=zipfile.ZipFile(folder/'do.zip')
        prefix=archive.namelist()[0]
        if archive.read(prefix+root)!=raw:raise ValueError('DigitalOcean revision mismatch')
    defs={};errors=collections.Counter()
    def pointer(filepath,ref):
        name,_,fragment=ref.partition('#')
        if name:
            if not archive or ':' in name:raise ValueError('external reference')
            filepath=posixpath.normpath(posixpath.join(posixpath.dirname(filepath),name))
            if filepath not in files:files[filepath]=parse(archive.read(prefix+filepath))
        data=files[filepath]
        for part in unquote(fragment).split('/')[1:]:
            part=part.replace('~1','/').replace('~0','~')
            data=data[int(part) if isinstance(data,list) else part]
        return filepath,data,filepath+'#'+fragment
    def deref(f,x):
        for _ in range(20):
            if not isinstance(x,dict) or '$ref' not in x:return f,x
            f,x,_=pointer(f,x['$ref'])
        raise ValueError('reference depth')
    def shape(f,x):
        if isinstance(x,bool):return x
        if not isinstance(x,dict):return {}
        if '$ref' in x:
            try:target,node,label=pointer(f,x['$ref'])
            except (KeyError,ValueError,IndexError):
                errors['unresolved_schema_refs']+=1
                return {'x-unresolved':True}
            code=digest(label.encode())[:24]
            if code not in defs:
                defs[code]={};defs[code]=shape(target,node)
            return {'$ref':'#/definitions/'+code}
        fields='type format enum const minimum maximum minLength maxLength minItems maxItems minProperties maxProperties uniqueItems multipleOf nullable readOnly writeOnly exclusiveMinimum exclusiveMaximum'.split()
        out={k:x[k] for k in fields if k in x}
        if isinstance(x.get('required'),list):out['required']=x['required']
        if isinstance(x.get('properties'),dict):out['properties']={k:shape(f,v) for k,v in x['properties'].items()}
        for k in ('additionalProperties','items','not'):
            if k in x:out[k]=shape(f,x[k])
        for k in ('oneOf','anyOf','allOf'):
            if k in x:out[k]=[shape(f,v) for v in x[k]]
        return out
    def media(f,content):
        return {k:shape(f,v.get('schema',{})) for k,v in content.items() if isinstance(v,dict)}
    s=files[root];ops=[]
    for path,item in s['paths'].items():
        pf,item=deref(root,item)
        for method,op in item.items():
            if method not in ('get','put','post','delete','patch','head','options','trace'):continue
            f,op=deref(pf,op)
            rec=dict(method=method.upper(),path=path,id=op.get('operationId'),params=[],body={},responses={},required=False,deprecated=bool(op.get('deprecated')))
            params={}
            for src,par in [(pf,v) for v in item.get('parameters',[])]+[(f,v) for v in op.get('parameters',[])]:
                try:q,p=deref(src,par);loc=p['in']
                except (ValueError,KeyError):rec['blocked']=True;errors['unresolved_parameters']+=1;continue
                if loc=='body':
                    rec['body']={t:shape(q,p['schema']) for t in op.get('consumes',s.get('consumes',['application/json']))};rec['required']=bool(p.get('required'));continue
                params[loc,p['name']]={**{k:p[k] for k in ('in','name','required','style','explode','collectionFormat') if k in p},'schema':shape(q,p.get('schema',p))}
            rec['params']=list(params.values())
            if 'requestBody' in op:
                q,b=deref(f,op['requestBody']);rec['required']=bool(b.get('required'));rec['body']=media(q,b.get('content',{}))
            for code,resp in op.get('responses',{}).items():
                try:q,resp=deref(f,resp)
                except (KeyError,ValueError):errors['unresolved_responses']+=1;continue
                rec['responses'][str(code)]=media(q,resp.get('content',{})) if 'schema' not in resp else {'application/json':shape(q,resp['schema'])}
            ops.append(rec)
    data=dict(definitions=defs,operations=ops)
    out=ROOT/'data';out.mkdir(exist_ok=True)
    b=gzip.compress(json.dumps(data,separators=(',',':'),default=str).encode(),mtime=0)
    (out/(key+'.json.gz')).write_bytes(b)
    return dict(source=url,source_sha256=digest(raw),prior_sha256=m.get('sha256',m.get('spec_sha256')),sha256=digest(b),operations=len(ops),definitions=len(defs),body_operations=sum(bool(o['body']) for o in ops),bytes=len(b),errors=dict(errors),version=str(s.get('openapi',s.get('swagger'))))
if __name__=='__main__':
    folder=pathlib.Path(sys.argv[1]);manifest={}
    for k in ['runpod']+sorted(p.stem for p in folder.glob('*.raw')):
        try:
            manifest[k]=compile_one(folder,k);print(k,manifest[k]['operations'],manifest[k]['bytes'],manifest[k]['errors'],flush=True)
        except Exception:
            import traceback
            print(k,flush=True);traceback.print_exc()
    (ROOT/'api.json').write_text(json.dumps(manifest,indent=2)+'\n')
