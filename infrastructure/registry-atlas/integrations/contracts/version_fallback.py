"""Collect public Terraform version lists for addresses lacking a pin."""
import pathlib,json,hashlib,subprocess,time,re,sys
import releases

def run(dest):
    dest.mkdir(parents=True,exist_ok=True)
    import concurrent.futures,threading
    lock=threading.Lock()
    stop=threading.Event()
    def collect(r):
        a=r['address']
        if 'terraform' not in r['registries']:return
        info=releases.status(a)
        if info['pin']:return
        path=dest/(hashlib.sha256(a.encode()).hexdigest()+'.json')
        if path.exists():return
        url='https://registry.terraform.io/v1/providers/'+a+'/versions'
        item={'address':a,'source':url,'status':'unavailable'}
        with lock:
            if stop.is_set() or path.exists():return
            time.sleep(.2)
        try:
            raw=subprocess.check_output(['curl','-fsS','--max-time','15','--max-filesize','5000000',url],stderr=subprocess.PIPE)
            data=json.loads(raw)
            if data['id'].casefold()!=a:raise ValueError('address mismatch')
            versions=[x['version'] for x in data['versions'] if re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+',x['version'])]
            item.update(status='observed',sha256=hashlib.sha256(raw).hexdigest(),stable_count=len(versions),
                        version=max(versions,key=lambda v:tuple(map(int,v.split('.'))),default=None))
        except subprocess.CalledProcessError as exc:
            if b'429' in exc.stderr:stop.set();raise
        except (KeyError,ValueError,TypeError):pass
        path.write_text(json.dumps(item))
        print(a,item.get('version'),flush=True)
    with concurrent.futures.ThreadPoolExecutor(12) as pool:
        list(pool.map(collect,reversed(list(releases.engine.frontier.iter_addresses()))))
if __name__=='__main__':run(pathlib.Path(sys.argv[1]))
