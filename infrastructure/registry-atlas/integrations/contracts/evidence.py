"""Read supplemental field evidence. Partial source declarations cannot authorize a deployment."""
import functools,gzip,hashlib,json,re
from urllib.parse import quote
from releases import ROOT,engine,status

@functools.lru_cache(maxsize=1)
def index():
    return json.loads((ROOT/'evidence.json').read_bytes())

@functools.lru_cache(maxsize=2)
def load(i):
    ref=index()['files'][i]
    raw=b''.join((ROOT/'evidence'/part).read_bytes() for part in ref['parts'])
    if hashlib.sha256(raw).hexdigest()!=ref['sha256']:raise ValueError('field evidence digest mismatch')
    return json.loads(gzip.decompress(raw))

def record(address):
    return load(index()['addresses'][address])[address]

def search(query='',scope='all',offset=0,limit=25):
    """Search the original gap cohort by all, archived, partial, or unresolved."""
    m=index()
    if scope not in ('all','archived','partial','unresolved'):raise ValueError('unknown scope')
    return engine.page((a for a in m['addresses'] if query.casefold() in a and
                        (scope=='all' or m['states'][a]==scope)),offset,limit)

def fields(address,query='',offset=0,limit=25):
    """Find literal field groups by function, path, heading or field name. Group numbers are snapshot-specific."""
    r=record(address)
    rows=({**{k:v for k,v in b.items() if k!='fields'},'group':i,'field_count':len(b['fields'])}
          for i,b in enumerate(r['rows']) if query.casefold() in ' '.join([b['path'],b.get('function',''),b.get('heading') or '',*b['fields']]).casefold())
    return {**{k:v for k,v in r.items() if k!='rows'},'release':status(address),**engine.page(rows,offset,limit)}

def property_shape(info):
    kind=info.get('kind','').split('.')[-1]
    label=info.get('documented_type','').split(',')[0].lower()
    types={'TypeString':'string','StringAttribute':'string','TypeBool':'boolean','BoolAttribute':'boolean',
           'TypeInt':'integer','Int64Attribute':'integer','Int32Attribute':'integer','TypeFloat':'number',
           'Float64Attribute':'number','Float32Attribute':'number','NumberAttribute':'number',
           'ListAttribute':'array','SetAttribute':'array','MapAttribute':'object','ObjectAttribute':'object',
           'ListNestedAttribute':'array','SetNestedAttribute':'array','MapNestedAttribute':'object','SingleNestedAttribute':'object'}
    t=types.get(kind) or {'string':'string','number':'number','boolean':'boolean','bool':'boolean'}.get(label)
    out={'x-declaration':info}
    if t:out['type']=t
    if info.get('status')=='computed' or (info.get('Computed') and not info.get('Optional')):out['readOnly']=True
    if info.get('Sensitive') or 'sensitive' in info.get('documented_type','').lower():out['x-sensitive']=True
    if info.get('WriteOnly'):out['writeOnly']=True
    return out

def inspect(address,group):
    """Return a partial JSON Schema for one source group. Unknown and dynamic fields remain unconstrained."""
    r=record(address)
    if type(group)!=int or not 0<=group<len(r['rows']):raise ValueError('unknown declaration group')
    b=r['rows'][group]
    if 'registry_url' in b:url=b['registry_url']
    elif 'raw_url' in b:url=b['raw_url']
    elif 'module_url' in r:url=r['module_url']
    else:
        ref=r['commit'] if len(r['commit'])==40 else r['tag']
        url=r['repository']+'/blob/'+ref+'/'+quote(b['path'])
        if 'line' in b:url+='#L'+str(b['line'])
    properties={k:property_shape(v) for k,v in b['fields'].items()}
    required=[k for k,v in b['fields'].items() if v.get('Required') or v.get('status')=='required']
    schema={'$schema':'https://json-schema.org/draft/2020-12/schema','type':'object','properties':properties,
            'additionalProperties':True,'required':required,'x-partial':True}
    return {'address':address,'source':url,'path':b['path'],'line':b.get('line'),'group':group,'version':b.get('registry_version',b.get('source_tag',r.get('tag'))),
            'schema':schema,'provider_export':False,'executed':False}

def check(address,group,values):
    """Check synthetic scalar/container types and required keys for a single declaration. Returns names only."""
    from jsonschema import Draft202012Validator
    s=inspect(address,group)['schema']
    if not isinstance(values,dict):raise ValueError('expected input object')
    json.dumps(values,allow_nan=False)
    for k in values:
        p=s['properties'].get(k)
        if not p:raise ValueError('unknown field in this group')
        if p.get('readOnly') or p.get('writeOnly') or p.get('x-sensitive') or engine.SECRET.search(k):
            raise ValueError('read-only or sensitive field')
    if not Draft202012Validator(s).is_valid(values):raise ValueError('missing required field or incompatible type')
    return {'checked':sorted(values),'partial':True,'executed':False}
