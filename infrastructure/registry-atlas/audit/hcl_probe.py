import pathlib,json,subprocess,concurrent.futures,zipfile,io,hashlib,ast,urllib.parse,tempfile,re,os
D=pathlib.Path('research/hcl');D.mkdir(exist_ok=True)
providers=json.load(open('repo/infrastructure/next-tools/providers.json'))
def one(p):
 name=p['key'];out=D/(name+'.json')
 index=json.load(open(f'repo/infrastructure/{name}/upstream-index.json'))
 expected=[x for x in index.get('examples',[]) if x.endswith('.tf')]; revision=p['source_index'].get('revision')
 result={'provider':name,'revision':revision,'indexed_example_paths':len(expected),'downloaded_example_files':0,'checks':{},'status':'not scanned'}
 try:
  if not expected:result['status']='no indexed examples'
  elif not p['repo'].startswith('https://github.com/') or not revision:result['status']='no GitHub source/revision'
  else:
   url='https://codeload.github.com/'+p['repo'].removeprefix('https://github.com/').removesuffix('.git')+'/zip/'+urllib.parse.quote(revision,safe='')
   result['archive_url']=url
   raw=subprocess.check_output(['curl','-fsSL','--max-time','45','--max-filesize','25000000',url],stderr=subprocess.PIPE)
   result['archive_sha256']=hashlib.sha256(raw).hexdigest()
   z=zipfile.ZipFile(io.BytesIO(raw));members={i.filename.split('/',1)[-1]:i for i in z.infolist() if '/' in i.filename and not i.is_dir()}
   rows=[]
   for path in expected:
    item=members.get(path);status='missing from archive'
    if item and item.file_size<=1_000_000:
     result['downloaded_example_files']+=1
     try:
      b=z.read(item)
      if path.endswith('.py'):compile(ast.parse(b),path,'exec');status='python compiled, not executed'
      elif path.endswith('.json'):json.loads(b);status='json parsed'
      elif path.endswith(('.sh','.bash')):
       # bash -n performs syntax checking only, without executing the script.
       check=subprocess.run(['bash','--noprofile','--norc','-n'],input=b,env={'PATH':'/usr/bin:/bin'},capture_output=True,timeout=5)
       status='shell syntax valid' if not check.returncode else 'shell syntax error'
      else:status='file retrieved, format not executed'
     except (SyntaxError,ValueError,UnicodeError,subprocess.TimeoutExpired):status='syntax or parse error'
    elif item: status='file exceeds scan size cap'
    result['checks'][status]=result['checks'].get(status,0)+1
   with tempfile.TemporaryDirectory() as tmp:
    names={}
    for i,path in enumerate(expected):
     item=members.get(path)
     if not item or item.file_size>1_000_000:continue
     target=pathlib.Path(tmp)/f'{i}.tf';target.write_bytes(z.read(item));names[target.name]=path
    if names:
     checked=subprocess.run([str(pathlib.Path('research/bin/terraform').resolve()),'fmt','-write=false','-list=false','-recursive','-no-color',tmp],capture_output=True,text=True,timeout=90,env={'PATH':'/usr/bin:/bin','HOME':tmp,'CHECKPOINT_DISABLE':'1','TF_IN_AUTOMATION':'1'})
     err_paths=set(re.findall(r'on .*?([0-9]+\.tf) line',checked.stderr))
     result.update(hcl_files=len(names),hcl_exit=checked.returncode,hcl_diagnostic_files=len(err_paths),hcl_paths_with_diagnostics=[names[x] for x in sorted(err_paths) if x in names])
   result['status']='archive scanned'
 except Exception as e:result.update(status='archive unavailable',error=type(e).__name__+': '+str(e)[:180])
 out.write_text(json.dumps(result,indent=2));print(name,result['status'],result['downloaded_example_files'],flush=True)
with concurrent.futures.ThreadPoolExecutor(10) as ex:list(ex.map(one,providers))
