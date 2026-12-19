"""Bounded resumable public registry version retrieval; no artifact download or plugin execution."""
from __future__ import annotations
import argparse, json, pathlib, hashlib, gzip, re, urllib.request, urllib.error, time, concurrent.futures, threading, collections
ROOT=pathlib.Path('repo/infrastructure/registry-atlas/data')
def read(name):
 with gzip.open(ROOT/name,'rt') as f:return json.load(f)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--limit',type=int,default=240);ap.add_argument('--rate',type=float,default=3);ap.add_argument('--out',type=pathlib.Path,default=pathlib.Path('research/frontier/metadata'));a=ap.parse_args()
 if not 1<=a.limit<=10000 or not 0.1<=a.rate<=4:ap.error('limit 1..10000, rate 0.1..4')
 a.out.mkdir(parents=True,exist_ok=True);tofu={x['address'].casefold() for x in read('opentofu.json.gz')};tf=read('terraform.json.gz')
 todo=[r for r in tf if r['address'].casefold() not in tofu and re.fullmatch(r'[a-zA-Z0-9_-]+/[a-zA-Z0-9_-]+',r['address'])]
 todo.sort(key=lambda x:(-int(x.get('downloads') or 0),x['address']))
 last=0.;lock=threading.Lock();stop=threading.Event()
 def key(addr):return hashlib.sha256(addr.casefold().encode()).hexdigest()[:24]
 todo=[r for r in todo if not (a.out/(key(r['address'])+'.json')).exists()][:a.limit]
 def one(r):
  nonlocal last
  addr=r['address'];url='https://registry.terraform.io/v1/providers/'+addr.lower()+'/versions'
  out={'address':addr,'source':url,'status':'not requested'}
  if stop.is_set():return
  with lock:
   if stop.is_set():return
   wait=1/a.rate-(time.monotonic()-last)
   if wait>0:time.sleep(wait)
   last=time.monotonic()
  try:
   q=urllib.request.Request(url,headers={'User-Agent':'Quantura-Registry-Atlas/1.1; public metadata research','Accept':'application/json'})
   with urllib.request.urlopen(q,timeout=25) as resp:raw=resp.read(4_000_001)
   if len(raw)>4_000_000:raise ValueError('response exceeds cap')
   data=json.loads(raw)
   if str(data.get('id','')).lower()!=addr.lower():raise ValueError('response ID mismatch or absent')
   vs=data['versions'];rows=[]
   for v in vs:
    if not isinstance(v.get('version'),str):raise ValueError('invalid version entry')
    rows.append({'version':v['version'],'protocols':v.get('protocols',[]),'platforms':v.get('platforms',[])})
   out.update(status='observed',response_sha256=hashlib.sha256(raw).hexdigest(),versions=rows,warnings=data.get('warnings',[]))
  except urllib.error.HTTPError as e:
   out.update(status='http error',http_status=e.code)
   if e.code==429:stop.set()
  except Exception as e:out.update(status='failed',error=str(e)[:180])
  path=a.out/(key(addr)+'.json');path.write_text(json.dumps(out,separators=(',',':')))
  print(addr,out['status'],len(out.get('versions',[])),flush=True)
 with concurrent.futures.ThreadPoolExecutor(6) as ex:list(ex.map(one,todo))
if __name__=='__main__':main()
