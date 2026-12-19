"""Extract literal SDK and Framework attribute declarations from tagged Go sources, without compiling them."""
import json,hashlib,pathlib,zipfile,re,sys,concurrent.futures
from tree_sitter import Language,Parser,Query,QueryCursor
import tree_sitter_go
lang=Language(tree_sitter_go.language())
parser=Parser(lang)
q=Query(lang,'(composite_literal type: (map_type) @map body: (literal_value) @body)')
def pairs(node):
    for child in node.named_children:
        if child.type=='keyed_element':
            yield child.child_by_field_name('key').text.decode(),child.child_by_field_name('value').named_children[0]
def source(data):
    if b'terraform-plugin-' not in data or b'map[string]' not in data:return []
    tree=parser.parse(data)
    if tree.root_node.has_error:return []
    out=[]
    for _,match in QueryCursor(q).matches(tree.root_node):
        typ=match['map'][0].text.decode()
        if not re.fullmatch(r'map\[string\]\*?\w+\.(?:Schema|Attribute|Block)',typ):continue
        body=match['body'][0];fields={}
        for key,value in pairs(body):
            if not re.fullmatch(r'"[a-zA-Z_][a-zA-Z_0-9]*"',key):continue
            if value.type=='unary_expression':value=value.named_children[-1]
            if value.type=='composite_literal':
                kind=value.child_by_field_name('type').text.decode()
                value=value.child_by_field_name('body')
            elif value.type=='literal_value':kind=typ.split(']')[-1]
            else:continue
            props={k:v.text.decode() for k,v in pairs(value) if k in ('Type','Required','Computed','Optional','Sensitive','WriteOnly','MinItems','MaxItems') and len(v.text)<90}
            if 'Type' in props and re.fullmatch(r'\w+\.Type\w+',props['Type']):kind=props['Type']
            if not re.fullmatch(r'\w+\.(?:Type\w+|\w+Attribute|\w+Block)',kind):continue
            fields[key[1:-1]]={'kind':kind,**{k:v=='true' for k,v in props.items() if v in ('true','false')},
                              **{k:int(v) for k,v in props.items() if k in ('MinItems','MaxItems') and v.isdigit()}}
        if fields:
            fn=body.parent
            while fn and fn.type not in ('method_declaration','function_declaration'):fn=fn.parent
            out.append(dict(line=body.start_point.row+1,function=fn.child_by_field_name('name').text.decode() if fn else '',fields=fields))
    return out
def markdown(data):
    s=data.decode('utf8','replace')
    m=re.search(r'^#\s+`?([A-Za-z_][A-Za-z0-9_-]*)`?\s*(?:\((Resource|Data Source)\))?\s*$',s,re.M|re.I)
    title=m[1] if m else None
    section=re.search(r'^## Schema\s*$([\s\S]*?)(?=^##? |\Z)',s,re.M)
    if not section:
        section=re.search(r'^##[ \t]+Argument Reference[ \t]*$([\s\S]*?)(?=^#|\Z)',s,re.M|re.I)
        if not section:return None
        fields={}
        for line in section[1].splitlines():
            f=re.match(r'^ ?[-*]\s+`([A-Za-z_][A-Za-z0-9_]*)`\s*[-:]\s*\((Required|Optional)(?:,\s*([^)]{1,80}))?\)',line,re.I)
            if f:fields[f[1]]={'status':f[2].lower(),'documented_type':f[3] or 'unspecified'}
        if fields:return {'heading':title,'fields':fields,'section':'Argument Reference'}
        return None
    fields={};access=None
    for line in section[1].splitlines():
        if line.startswith('### '):access={'Required':'required','Optional':'optional','Read-Only':'computed'}.get(line[4:].strip())
        if line.startswith('#### '):access=None
        field=re.match(r'^-\s+`([A-Za-z_][A-Za-z0-9_]*)`\s+\(([^)]+)\)',line)
        if field and access:fields[field[1]]={'status':access,'documented_type':field[2][:100]}
    if fields:return {'heading':title,'fields':fields}
def scan(p):
    a=p.stem.replace('@','/');out=p.parent.parent/'parsed'/(p.stem+'.json')
    if out.exists():
        previous=json.loads(out.read_bytes())
        if previous['rows'] or previous.get('origin')==p.parent.name:return
    rows=[];total=0
    with zipfile.ZipFile(p) as z:
        for file in z.infolist():
            path=file.filename.split('@',1)[1].partition('/')[2] if p.parent.name=='modules' else file.filename.partition('/')[2]
            if 'vendor/' in path or file.file_size>1500000 or path.endswith('_test.go'):continue
            if not (path.endswith('.go') or path.startswith(('docs/','website/docs/')) and path.endswith(('.md','.markdown','.mdx'))):continue
            total+=file.file_size
            if total>50000000:break
            data=z.read(file)
            if path.endswith('.go'):
                for block in source(data):rows.append(dict(path=path,**block))
            else:
                doc=markdown(data)
                if doc:rows.append(dict(path=path,**doc))
        result=dict(address=a,commit=z.comment.decode(),origin=p.parent.name,zip_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),rows=rows)
    out.write_text(json.dumps(result,separators=(',',':')))
    print(a,len(rows),flush=True)
if __name__=='__main__':
    d=pathlib.Path(sys.argv[1]);(d/'parsed').mkdir(exist_ok=True)
    with concurrent.futures.ProcessPoolExecutor(3) as pool:
        for sub in ('src','modules','large'):list(pool.map(scan,sorted((d/sub).glob('*.zip'))))
