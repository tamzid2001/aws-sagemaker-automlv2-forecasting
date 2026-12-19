import json, subprocess, pathlib, concurrent.futures, collections
D=pathlib.Path('research/tfv2');D.mkdir(exist_ok=True)
def get(page):
 u=f'https://registry.terraform.io/v2/providers?page%5Bnumber%5D={page}&page%5Bsize%5D=100'
 try:
  raw=subprocess.check_output(['curl','-fsSL','--max-time','30',u],stderr=subprocess.PIPE)
  d=json.loads(raw);meta=d['meta']['pagination']
  if meta['current-page'] != page:raise ValueError(f"received {meta['current-page']}, wanted {page}")
  (D/f'{page}.json').write_bytes(raw);return page,meta,None
 except Exception as e:return page,None,str(e)
p,meta,e=get(1);print(p,meta,e,flush=True)
if not meta:
 p,meta,e=get(3);print(p,meta,e,flush=True)
if meta:
 with concurrent.futures.ThreadPoolExecutor(8) as ex:
  for page,m,e in ex.map(get,range(1,meta['total-pages']+1)):
   print(page,m and m['current-page'],e,flush=True)
