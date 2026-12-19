"""Fetch only public archived JSON data into a new or existing cache. No provider binaries."""
import pathlib,sys,time,subprocess,json,hashlib
from compile_schemas import BASE,select,sha

def run(folder):
    cache=folder/'cached';cache.mkdir(parents=True,exist_ok=True)
    def load(path):
        return subprocess.check_output(['curl','-fsS','--max-time','60','--max-filesize','16000000',BASE+path],stderr=subprocess.PIPE)
    index=load('archive.json')
    if sha(index)!='562a5c5a081e0ed09bfff15059a6e958d5ce40b18b6eb6a3cb8db61f821b1d7a':raise ValueError('index drift')
    (folder/'frozen.json').write_bytes(index)
    for key,label in select(json.loads(index)).items():
        dest=cache/(key.replace('/','@')+'.gz')
        if dest.exists():continue
        time.sleep(.3)
        try:raw=load('schema-archive/registry.opentofu.org/'+label+'/schema.json.gz')
        except subprocess.CalledProcessError as e:
            if b'429' in e.stderr:raise
            print(key,'unavailable');continue
        dest.write_bytes(raw)
if __name__=='__main__':run(pathlib.Path(sys.argv[1]))
