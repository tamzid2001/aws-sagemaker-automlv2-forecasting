"""Single-worker trainer for the SageMaker training container contract."""
import csv
import hashlib
import json
import os
from pathlib import Path
import numpy as np


def atomic(path, writer):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp')
    with tmp.open('wb') as stream:
        writer(stream)
        stream.flush()
        os.fsync(stream.fileno())
    tmp.replace(path)


def fingerprint(config, folder):
    h=hashlib.sha256(json.dumps(config,sort_keys=True).encode())
    for p in sorted(folder.rglob('*')):
        if p.is_file():
            h.update(json.dumps([str(p.relative_to(folder)),p.stat().st_size]).encode())
            with p.open('rb') as f:
                for block in iter(lambda:f.read(1024**2),b''):
                    h.update(block)
    return h.hexdigest()


def data(folder):
    with (folder/'train.csv').open(newline='',encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    if not rows or any(None in r or any(not x or not x.strip() for x in r.values()) for r in rows):
        raise ValueError('Expected nonempty CSV with complete rows')
    return rows


def dataset(cfg,folder):
    task=cfg['task']
    meta={'task':task}
    if task=='image':
        from PIL import Image
        x,y=[],[]
        for p in sorted(folder.glob('*/*')):
            if p.suffix.lower() in ('.png','.jpg','.jpeg'):
                with Image.open(p) as im:
                    x.append(np.asarray(im.convert('RGB').resize((32,32))).flatten()/255.)
                y.append(p.parent.name)
    else:
        rows=data(folder)
        if task=='forecast':
            from datetime import date
            groups={}
            for r in rows:
                day=date.fromisoformat(r['Date'])
                series=groups.setdefault(r['Item_Id'],{})
                if day in series:
                    raise ValueError('Duplicate series date')
                series[day]=float(r['Price'])
            w,h=cfg['window'],cfg['horizon']
            x,y=[],[]
            meta['series']={}
            for key,series in sorted(groups.items()):
                values=np.array([series[d] for d in sorted(series)])
                if len(values)<w+h:
                    raise ValueError('Insufficient observations for '+key)
                center=float(values.mean())
                scale=float(values.std()) or 1.
                z=(values-center)/scale
                for i in range(w,len(z)-h+1):
                    x.append(z[i-w:i])
                    y.append(z[i:i+h])
                meta['series'][key]=(center,scale,z[-w:].tolist())
        else:
            y=[r['target'] for r in rows]
            if task=='text':
                from sklearn.feature_extraction.text import HashingVectorizer
                x=HashingVectorizer(n_features=16384,alternate_sign=False).transform(r['text'] for r in rows)
            else:
                keys=[k for k in rows[0] if k!='target']
                if not keys:
                    raise ValueError('Expected numeric features')
                meta['features']=keys
                x=np.array([[float(r[k]) for k in keys] for r in rows])
    if task!='text':
        x=np.asarray(x,dtype=float)
        if not len(x) or not np.isfinite(x).all():
            raise ValueError('Missing or nonfinite features')
    if task in ('binary','multiclass','regression'):
        mean=x.mean(axis=0)
        scale=np.where(x.std(axis=0)>0,x.std(axis=0),1)
        meta.update(mean=mean.tolist(),scale=scale.tolist())
        x=(x-mean)/scale
    if task in ('forecast','regression'):
        y=np.asarray(y,dtype=float).reshape(len(x),-1)
        if not np.isfinite(y).all():
            raise ValueError('Invalid target')
    else:
        labels=sorted(set(y))
        if len(labels)<2 or (task=='binary' and len(labels)!=2) or (task=='multiclass' and len(labels)<3):
            raise ValueError('Invalid class count')
        meta['labels']=labels
        y=np.asarray([labels.index(k) for k in y])
    return x,y,meta


def fit(cfg,root=Path('/opt/ml'),stop=None):
    folder=root/'input/data/train'
    model=root/'model'
    model.mkdir(parents=True,exist_ok=True)
    sig=fingerprint(cfg,folder)
    if cfg['task']=='llm':
        return tune(cfg,root,sig)
    x,y,meta=dataset(cfg,folder)
    forecast=cfg['task']=='forecast'
    q=np.array(cfg['quantiles'])
    width=cfg['horizon']*len(q) if forecast else len(meta.get('labels',[0]))
    weight=np.zeros((x.shape[1],width))
    bias=np.zeros(width)
    state=root/'checkpoints/state.npz'
    start=offset=0
    interval=cfg.get('checkpoint_steps')
    if state.exists():
        with np.load(state,allow_pickle=False) as old:
            if str(old['sig'])!=sig:
                raise ValueError('Checkpoint input or configuration changed')
            start=int(old['epoch'])
            offset=int(old['offset']) if 'offset' in old else 0
            if not 0<=start<=cfg['epochs'] or offset%32 or not 0<=offset<len(y):
                raise ValueError('Invalid checkpoint position')
            weight,bias=old['weight'],old['bias']
    for epoch in range(start,cfg['epochs']):
        order=np.random.default_rng(epoch).permutation(len(y))
        for pos in range(offset if epoch==start else 0,len(y),32):
            ids=order[pos:pos+32]
            batch=x[ids]
            pred=batch@weight+bias
            if forecast:
                err=pred.reshape(len(ids),-1,len(q))-y[ids,:,None]
                grad=((err>0)-q).reshape(pred.shape)
            elif 'labels' in meta:
                grad=np.exp(pred-pred.max(axis=1,keepdims=True))
                grad/=grad.sum(axis=1,keepdims=True)
                grad[np.arange(len(ids)),y[ids]]-=1
            else:
                grad=pred-y[ids]
            lr=(.001 if cfg['task']=='image' else .05)/np.sqrt(epoch+1)
            weight-=lr*(batch.T@grad)/len(ids)
            bias-=lr*grad.mean(axis=0)
            if interval and (pos//32+1)%interval==0 and pos+32<len(y):
                if not np.isfinite(weight).all() or not np.isfinite(bias).all():
                    raise ValueError('Unstable fit')
                atomic(state,lambda f:np.savez(f,sig=sig,epoch=epoch,offset=pos+32,
                                               weight=weight,bias=bias))
        if not np.isfinite(weight).all() or not np.isfinite(bias).all():
            raise ValueError('Unstable fit')
        atomic(state,lambda f:np.savez(f,sig=sig,epoch=epoch+1,weight=weight,bias=bias))
        print(json.dumps(dict(epoch=epoch+1,resumed_from=start)),flush=True)
        if stop==epoch+1:
            return
    np.savez(model/'weights.npz',weight=weight,bias=bias)
    (model/'metadata.json').write_text(json.dumps(dict(config=cfg,**meta)))
    if forecast:
        with (model/'predictions.csv').open('w',newline='') as f:
            out=csv.writer(f)
            out.writerow(['Item_Id','step']+['p%g'%(100*v) for v in q])
            for item,(center,scale,history) in meta['series'].items():
                values=np.sort((history@weight+bias).reshape(-1,len(q)),axis=1)
                for step,row in enumerate(values*scale+center,1):
                    out.writerow([item,step,*row])


def tune(cfg,root,sig):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import LoraConfig, get_peft_model, get_peft_model_state_dict, set_peft_model_state_dict
    base=root/'input/data/base'
    sig=fingerprint({'training':sig},base)
    torch.manual_seed(7)
    device='cuda' if torch.cuda.is_available() else 'cpu'
    tokenizer=AutoTokenizer.from_pretrained(base,local_files_only=True,trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(base,local_files_only=True,trust_remote_code=False,
                                              use_safetensors=True)
    model=get_peft_model(model,LoraConfig(task_type='CAUSAL_LM',r=8,lora_alpha=16,
                                           target_modules='all-linear')).to(device)
    optimizer=torch.optim.AdamW([p for p in model.parameters() if p.requires_grad],lr=2e-4)
    rows=data(root/'input/data/train')
    path=root/'checkpoints/adapter.pt'
    start=0
    if path.exists():
        obj=torch.load(path,map_location='cpu',weights_only=True)
        if obj['sig']!=sig:
            raise ValueError('Changed base or training inputs')
        set_peft_model_state_dict(model,obj['adapter'])
        optimizer.load_state_dict(obj['optimizer'])
        torch.set_rng_state(obj['rng'])
        if device=='cuda' and obj['cuda'] is not None:
            torch.cuda.set_rng_state(obj['cuda'])
        start=obj['step']
    model.train()
    total=cfg['epochs']*len(rows)
    for step in range(start,total):
        r=rows[step%len(rows)]
        prompt=tokenizer.encode(r['input']+'\n',add_special_tokens=False)
        answer=tokenizer.encode(r['output'],add_special_tokens=False)
        if not prompt or not answer or len(prompt)+len(answer)>512:
            raise ValueError('Expected nonempty prompt and answer within 512 tokens')
        ids=torch.tensor([prompt+answer],device=device)
        labels=ids.clone()
        labels[:,:len(prompt)]=-100
        optimizer.zero_grad()
        loss=model(input_ids=ids,labels=labels,use_cache=False).loss
        if not torch.isfinite(loss):
            raise ValueError('Nonfinite loss')
        loss.backward()
        optimizer.step()
        if (step+1)%cfg.get('checkpoint_steps',25)==0 or step+1==total:
            atomic(path,lambda f:torch.save(dict(sig=sig,step=step+1,
                adapter=get_peft_model_state_dict(model),optimizer=optimizer.state_dict(),
                rng=torch.get_rng_state(),cuda=torch.cuda.get_rng_state() if device=='cuda' else None),f))
            print(json.dumps(dict(step=step+1,loss=loss.item())),flush=True)
    model.save_pretrained(root/'model',safe_serialization=True)
    tokenizer.save_pretrained(root/'model')


if __name__=='__main__':
    fit(json.loads(os.environ['SCOUT_CONFIG']))
