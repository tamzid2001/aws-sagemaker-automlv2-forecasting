import hashlib,json,subprocess,pathlib,concurrent.futures,urllib.parse,re
from html.parser import HTMLParser
D=pathlib.Path('research/frontier/repo'); providers=json.load(open('repo/infrastructure/registry-atlas/data/providers.json'))
class Page(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.a=None;self.h=None;self.links=[];self.headings=[]
 def handle_starttag(self,tag,attrs):
  if tag=='a': self.a=[dict(attrs).get('href',''),[]]
  if tag in ('h1','h2','h3'): self.h=[tag,[]]
 def handle_data(self,text):
  if self.a:self.a[1].append(text)
  if self.h:self.h[1].append(text)
 def handle_endtag(self,tag):
  if tag=='a' and self.a:
   url,parts=self.a;self.links.append((url,' '.join(' '.join(parts).split())));self.a=None
  if self.h and tag==self.h[0]:
   self.headings.append((tag,' '.join(' '.join(self.h[1]).split())));self.h=None
def one(kv):
 k,v=kv;url=v['product_documentation'];out={'provider':k,'url':url,'scope':'Observed public HTML titles/navigation labels; not verified product/SKU enumeration'}
 try:
  raw=subprocess.check_output(['curl','-fsSL','--max-time','25','--max-filesize','6000000',url],stderr=subprocess.PIPE)
  p=Page();p.feed(raw.decode('utf-8',errors='replace'));host=urllib.parse.urlsplit(url).hostname
  headings=[];links=[];seen=set()
  for tag,label in p.headings:
   if 2<=len(label)<=150 and label not in headings:headings.append(label)
  for href,label in p.links:
   if not 2<=len(label)<=100:continue
   full=urllib.parse.urljoin(url,href);u=urllib.parse.urlsplit(full)
   if u.scheme!='https' or u.hostname!=host or u.query or u.fragment:continue
   if not re.search(r'/((products?|services?|solutions?|platform|compute|storage|network|database|ai|gpu|security|api)(/|[-_]|$))',u.path,re.I):continue
   if (label,full) not in seen:seen.add((label,full));links.append({'label':label,'url':full})
  out.update(status='retrieved',sha256=hashlib.sha256(raw).hexdigest(),headings=headings[:100],links=links[:150],all_heading_count=len(headings),all_matching_link_count=len(links))
 except Exception as e:out.update(status='unavailable',error=type(e).__name__)
 (D/(k+'.products.json')).write_text(json.dumps(out,ensure_ascii=False));print(k,out['status'],len(out.get('links',[])),flush=True)
with concurrent.futures.ThreadPoolExecutor(8) as ex:list(ex.map(one,providers.items()))
