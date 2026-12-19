import json,subprocess,pathlib,concurrent.futures,urllib.parse,hashlib
root=pathlib.Path('research/frontier/go')
providers=json.load(open('repo/infrastructure/next-tools/providers.json'))
def fetch(p):
 key=p['key']; u=p['repo']; ref=p['source_index'].get('revision')
 out={'provider':key,'source':u,'revision':ref}
 if not (u.startswith('https://github.com/') and ref): return out
 for file in ['go.mod','go.sum']:
  url='https://raw.githubusercontent.com/'+u.removeprefix('https://github.com/').removesuffix('.git')+'/'+urllib.parse.quote(ref,safe='')+'/'+file
  try:
   raw=subprocess.check_output(['curl','-fsSL','--max-time','25','--max-filesize','5000000',url],stderr=subprocess.PIPE)
   (root/(key+'.'+file)).write_bytes(raw);out[file]={'source':url,'sha256':hashlib.sha256(raw).hexdigest(),'size':len(raw)}
  except subprocess.CalledProcessError as e:out[file]={'source':url,'status':'unavailable','error':e.stderr.decode(errors='replace')[:150]}
 (root/(key+'.json')).write_text(json.dumps(out));print(key,'go.mod' in out and 'size' in out['go.mod'],flush=True)
 return out
with concurrent.futures.ThreadPoolExecutor(8) as e: list(e.map(fetch,providers))
