import json,subprocess,concurrent.futures,pathlib,hashlib,zipfile,io,ast,configparser,re
D=pathlib.Path('research/cli');D.mkdir(exist_ok=True)
packages=sorted({x for row in pathlib.Path('research/provider-sources.tsv').read_text().splitlines() for x in row.split('\t')[2].split(',') if x})
def get(url,limit=20_000_000):
 return subprocess.check_output(['curl','-fsSL','--max-time','35','--max-filesize',str(limit),url],stderr=subprocess.PIPE)
def one(name):
 f=D/(name+'.json')
 if f.exists():return
 data={'package':name,'scope':'PyPI candidate; not a claim of vendor ownership'}
 try:
  raw=get(f'https://pypi.org/pypi/{name}/json',5_000_000);j=json.loads(raw);i=j['info']
  data.update(version=i['version'],project_urls=i.get('project_urls') or {},summary=i.get('summary'),requires_python=i.get('requires_python'),metadata_url=f'https://pypi.org/pypi/{name}/json')
  wheel=next((u for u in sorted(j['urls'],key=lambda u:u['size']) if u['filename'].endswith('none-any.whl') and u['size']<12_000_000),None)
  if not wheel: data['status']='no bounded pure Python wheel'
  else:
   raw=get(wheel['url']);digest=hashlib.sha256(raw).hexdigest()
   if digest!=wheel['digests']['sha256']:raise ValueError('sha mismatch')
   data.update(archive=wheel['url'],sha256=digest,status='static wheel inspection')
   z=zipfile.ZipFile(io.BytesIO(raw));symbols=[];cli=[];commands=[];files=0;invalid=0
   for member in z.infolist():
    path=member.filename
    if member.file_size>2_000_000:continue
    if path.endswith('/entry_points.txt'):
     c=configparser.ConfigParser();c.read_string(z.read(member).decode())
     if c.has_section('console_scripts'):cli.extend([{'name':k,'target':v} for k,v in c.items('console_scripts')])
    if not path.endswith('.py') or any(p in path.split('/') for p in ('tests','test','examples','__pycache__')):continue
    files+=1
    try: tree=ast.parse(z.read(member),filename=path);compile(tree,path,'exec')
    except (SyntaxError,ValueError):invalid+=1;continue
    module=path[:-3].replace('/','.')
    for node in ast.walk(tree):
     if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr in ('add_parser','command','group','add_command'):
      if node.args and isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str):
       commands.append([path,node.lineno,node.func.attr,node.args[0].value])
     if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
      for dec in node.decorator_list:
       target=dec.func if isinstance(dec,ast.Call) else dec
       if isinstance(target,ast.Attribute) and target.attr in ('command','group'):
        val=dec.args[0].value if isinstance(dec,ast.Call) and dec.args and isinstance(dec.args[0],ast.Constant) and isinstance(dec.args[0].value,str) else node.name
        commands.append([path,node.lineno,'decorator:'+target.attr,val])
    def rec(nodes,prefix=''):
     for n in nodes:
      if isinstance(n,ast.ClassDef) and not n.name.startswith('_'):
       rec(n.body,prefix+n.name+'.')
      elif isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and not n.name.startswith('_'):
       args=[a.arg for a in n.args.posonlyargs+n.args.args+n.args.kwonlyargs]
       if n.args.vararg:args.append('*'+n.args.vararg.arg)
       if n.args.kwarg:args.append('**'+n.args.kwarg.arg)
       symbols.append([module,prefix+n.name,args])
    rec(tree.body)
   data.update(python_files=files,syntax_errors=invalid,public_symbols=len(symbols),console_scripts=cli,static_cli_candidates=len(commands))
   # Compact, source-line independent inventory; exact methods are static candidates.
   (D/(name+'.commands.json')).write_text(json.dumps(commands,separators=(',',':')))
 except Exception as e:data.update(status='unavailable',error=type(e).__name__+': '+str(e)[:180])
 f.write_text(json.dumps(data,indent=2));print(name,data['status'],data.get('public_symbols',0),flush=True)
with concurrent.futures.ThreadPoolExecutor(8) as ex:list(ex.map(one,packages))
