"""Invoke a local contract tool with JSON keyword arguments read from stdin."""
import json,sys,argparse
import api,providers,rpc,releases,documents,evidence
def main():
    p=argparse.ArgumentParser(description=__doc__)
    methods={'evidence':(evidence,'search fields inspect check'),'documents':(documents,'search'),'tofu':(providers,'search provenance objects inspect template build documentation'),
             'registry':(releases,'search status initialize candidate'),'rest':(api,'routes operation definition draft check_response'),
             'rpc':(rpc,'routes inspect encode decode')}
    tools={group+'_'+n:getattr(mod,n) for group,(mod,names) in methods.items() for n in names.split()}
    p.add_argument('tool',choices=sorted(tools))
    a=p.parse_args()
    result=tools[a.tool](**json.load(sys.stdin))
    print(result if isinstance(result,str) else json.dumps(result,indent=2,allow_nan=False))
if __name__=='__main__':main()
