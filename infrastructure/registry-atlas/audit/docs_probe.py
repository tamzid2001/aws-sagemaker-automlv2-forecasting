import subprocess,concurrent.futures,pathlib,json
rows=[line.split('\t') for line in pathlib.Path('research/provider-sources.tsv').read_text().splitlines()]
def one(row):
 key,api,packages,products=row;results={}
 for label,url in [('api',api),('products',products)]:
  try:
   p=subprocess.run(['curl','-LsS','--max-time','12','-o','/dev/null','-w','%{http_code} %{url_effective}',url],capture_output=True,text=True,timeout=15)
   results[label]={'url':url,'http_observation':p.stdout,'exit_code':p.returncode}
  except Exception as e:results[label]={'url':url,'error':type(e).__name__}
 return key,results
out={}
with concurrent.futures.ThreadPoolExecutor(12) as pool:
 for k,v in pool.map(one,rows):
  out[k]=v;pathlib.Path('research/docs-observations.json').write_text(json.dumps(out,indent=2));print(k,v,flush=True)
