"""One series, one fixed forecast origin. No downloads or AWS calls in this module."""
import io,json,os,hashlib,shutil
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.linear_model import Lasso

NAMES=['causal-cnn-qr','gaussian-rnn','piecewise-fourier','arima-110','seasonal-npts','ets-aan']
def adam(params):
    m=[np.zeros_like(x) for x in params]
    v=[x.copy() for x in m]
    def step(grads,t):
        for i,(p,g) in enumerate(zip(params,grads)):
            g=np.clip(g,-2,2)
            m[i]=.9*m[i]+.1*g
            v[i]=.999*v[i]+.001*g*g
            p-=.004*(m[i]/(1-.9**t))/(np.sqrt(v[i]/(1-.999**t))+1e-8)
    return step

def cnn(y,h,q,rng):
    # Shared causal seven-day kernels evaluated at four weekly positions.
    windows=np.lib.stride_tricks.sliding_window_view(y,28)
    # Predict deviations from the last observed week in local price units.
    scale=np.maximum(np.mean(abs(windows),axis=1),1e-8)
    x=(windows/scale[:,None]).reshape(-1,4,7)
    base=windows[:,-7:][:,np.arange(h)%7]
    target=np.lib.stride_tricks.sliding_window_view(y[28:],h)
    target=(target-base[:len(target)])/scale[:len(target),None]
    a=rng.normal(0,.25,(7,16)); b=np.zeros(16)
    w=rng.normal(0,.04,(64,h*len(q))); c=np.zeros(h*len(q))
    step=adam([a,b,w,c])
    for t in range(1,401):
        idx=rng.integers(len(target),size=64)
        u=x[idx]; z=np.tanh(u@a+b); f=z.reshape(len(idx),-1)
        pred=(f@w+c).reshape(len(idx),h,-1)
        d=(((pred>target[idx,:,None]).astype(float)-q)/pred.size).reshape(len(idx),-1)
        dz=(d@w.T).reshape(z.shape)*(1-z*z)
        step([u.reshape(-1,7).T@dz.reshape(-1,16),dz.sum((0,1)),f.T@d,d.sum(0)],t)
    return base[-1,:,None]+scale[-1]*np.sort((np.tanh(x[-1]@a+b).ravel()@w+c).reshape(h,-1),axis=1)

def recurrent(y,h,q,rng):
    # Gaussian autoregression trained by truncated backpropagation through time.
    y=y[-1500:]
    A=rng.normal(0,.22,(3,16)); B=rng.normal(0,.13,(16,16))
    C=rng.normal(0,.12,(16,2)); b=np.zeros(16); c=np.zeros(2)
    step=adam([A,B,C,b,c])
    def inputs(i,prev):
        return np.column_stack([prev,y[i-7],np.ones_like(prev)]) if np.ndim(i) else None
    for t in range(1,321):
        starts=rng.integers(7,len(y)-20,48)
        s=np.zeros((48,16)); trail=[]
        for j in range(20):
            i=starts+j; u=inputs(i,y[i-1]); old=s
            s=np.tanh(u@A+old@B+b)
            mu,ls=(s@C+c).T
            e=mu-y[i]; inv=np.exp(-2*ls.clip(-5,2))
            d=np.column_stack([e*inv,(1-e**2*inv)*((ls>-5)&(ls<2))])/960
            trail.append((old,u,s,d))
        ga,gb,gc,gd,ge=[np.zeros_like(p) for p in (A,B,C,b,c)]
        ds=0
        for old,u,s,d in reversed(trail):
            gc+=s.T@d; ge+=d.sum(0)
            r=(ds+d@C.T)*(1-s*s)
            ga+=u.T@r; gb+=old.T@r; gd+=r.sum(0); ds=r@B.T
        step([ga,gb,gc,gd,ge],t)
    s=np.zeros(16)
    for i in range(len(y)-56,len(y)):
        s=np.tanh(np.array([y[i-1],y[i-7],1.])@A+s@B+b)
    paths=np.zeros((1000,h+7)); paths[:,:7]=y[-7:]
    for j in range(h):
        u=np.column_stack([paths[:,j+6],paths[:,j],np.ones(len(paths))])
        s=np.tanh(u@A+s@B+b); mu,ls=(s@C+c).T
        paths[:,j+7]=mu+np.exp(ls.clip(-5,2))*rng.normal(size=len(paths))
    return np.quantile(paths[:,7:],q,axis=0).T

def classical(name,y,h,q,rng):
    n=len(y)
    if name=='seasonal-npts':
        # Sample the same weekday with an exponential recency kernel.
        paths=np.zeros((1200,h))
        for j in range(h):
            i=np.arange(n+j-7,-1,-7)
            p=np.exp((i-i[0])/56.)
            a=rng.choice(i,len(paths),p=p/p.sum())
            past=a<n
            paths[past,j]=y[a[past]]
            paths[~past,j]=paths[~past,a[~past]-n]
        return np.quantile(paths,q,axis=0).T
    if name=='piecewise-fourier':
        y=y[-1095:]; n=len(y)
        t=np.arange(n+h); u=t/n
        X=np.column_stack([u,*[np.maximum(u-k,0) for k in np.linspace(.02,.8,25)],
             *[f(t*2*np.pi*k/period) for period,m in [(7,3),(365.25,10)]
               for k in range(1,m+1) for f in (np.cos,np.sin)]])
        fit=Lasso(alpha=.0001,max_iter=15000).fit(X[:n],y).predict(X)
        # Calibrate against weekday-specific residuals.
        return np.array([fit[n+j]+np.quantile((y-fit[:n])[(n+j)%7::7],q) for j in range(h)])
    if name=='arima-110':
        dy=np.diff(y)
        phi=np.clip(dy[1:]@dy[:-1]/max(dy[:-1]@dy[:-1],1e-10),-.995,.995)
        err=dy[1:]-phi*dy[:-1]
        paths=np.empty((1000,h)); delta=dy[-1]
        for j in range(h):
            delta=phi*delta+rng.choice(err,1000)
            paths[:,j]=delta
        paths=y[-1]+paths.cumsum(1)
    elif name=='ets-aan':
        # Additive error, additive trend, no seasonality. Optimize smoothing rates.
        def smooth(ab,final=False):
            a,b=ab; level=y[0]; trend=0.; errors=[]
            for v in y[1:]:
                e=v-level-trend; errors.append(e)
                level+=trend+a*e; trend+=a*b*e
            return (level,trend,np.array(errors)) if final else np.mean(np.square(errors))
        sol=minimize(smooth,[.1,.02],bounds=[(.001,.999),(0,.999)],method='L-BFGS-B')
        a,b=sol.x; level,trend,err=smooth(sol.x,True)
        paths=np.empty((1000,h))
        for j in range(h):
            e=rng.choice(err,1000)
            paths[:,j]=level+trend+e
            level=level+trend+a*e; trend=trend+a*b*e
    else: raise ValueError(name)
    return np.quantile(paths,q,axis=0).T

def forecast(name,y,h,q):
    rng=np.random.default_rng(2026)
    scale=max(np.mean(abs(y[-365:])),1e-8)
    z=y/scale
    if name==NAMES[0]: out=cnn(z,h,q,rng)
    elif name==NAMES[1]: out=recurrent(z,h,q,rng)
    else: out=classical(name,z,h,q,rng)
    # Shrink unstable long-horizon forecasts toward a slowly moving price level.
    # All statistics come from the history ending strictly before this forecast.
    raw=out*scale
    steps=np.arange(1,h+1,dtype=float)
    logp=np.log(y)
    anchor=np.median(logp[-90:])
    reversion=1-np.exp2(-steps/64.)
    recent=np.diff(logp[-1096:])
    vol=np.sqrt(np.mean(np.clip(recent,*np.quantile(recent,[.01,.99]))**2))
    sigma=max(vol,1e-6)*np.sqrt(steps)
    mid=raw[:,list(q).index(.5)]
    # Smoothly bound component displacements relative to historical volatility.
    limit=2*sigma
    delta=limit*np.tanh((mid/y[-1]-1)/limit)
    center=logp[-1]+(1-reversion)*delta+reversion*(anchor-logp[-1])
    width=sigma[:,None]
    offsets=(raw-mid[:,None])/y[-1]
    from scipy.special import ndtri
    spread=.5*width*ndtri(q)+.5*(3*width)*np.tanh(offsets/(3*width))
    return np.exp(center[:,None]+spread)

def adjust(paths,history,q):
    # Historical downside stress. Use past returns only, including major declines.
    logp=np.log(history)
    h=paths.shape[1]
    t=np.arange(1,h+1)
    base=logp[-1]
    gap=np.median(logp[-90:])-base
    # Adjust for sharp departures from the recent typical price.
    shift=gap*min(1,abs(gap)/.25)*(np.exp2(-t/64)-np.exp2(-t/48))
    z=np.log(paths)
    # Long-run momentum is capped, then attenuated during drawdowns.
    trend=np.clip((base-logp[-365])/.6,0,1)
    drift=.6*trend**2*np.exp(-abs(gap)*6)
    z+=.5*drift*(t[None,:,None]/365.)
    # Decrease the impact of level corrections in the far tails.
    z+=shift[None,:,None]*np.interp(q,[.01,.1,.5,.9,.99],[0,1,1,0,0])
    past=logp[-3650:]
    lags=np.minimum(t,len(past)-60)
    changes=np.array([np.quantile(past[j:]-past[:-j],q) for j in lags])
    changes*=np.sqrt(t/lags)[:,None]
    # Smooth the lower tail using empirical multi-day moves.
    stress=base+changes+np.maximum(gap,0)*(1-np.exp2(-t[:,None]/48))
    blend=np.interp(q,[.01,.1,.5],[.8,.3,0.])
    z-=(1-.5*trend)*blend*np.maximum(z-stress,0)
    # Broaden upper quantiles using prior upside moves when near the trailing median.
    upper=np.interp(q,[.5,.9,.99],[0,.4,.45])*np.exp(-abs(gap)*6)
    z+=trend*upper*np.maximum(base+changes-z,0)
    return np.exp(np.sort(z,axis=2))

def loss(y,p,q):
    e=y[:,None]-p
    return 2*np.maximum(q*e,(q-1)*e).sum(0)/max(abs(y).sum(),1e-10)

def stack(y,x,q):
    # Regularize sparse weights on short validation windows.
    def obj(w): return loss(y,np.tensordot(w,x,1),q).mean()+.05*np.sum((w-1/len(x))**2)
    w=np.ones(len(x))/len(x)
    opt=minimize(obj,w,method='SLSQP',bounds=[(0,1)]*len(w),
                 constraints={'type':'eq','fun':lambda v:v.sum()-1},options={'maxiter':400,'ftol':1e-10})
    candidates=[w,*np.eye(len(x))]
    if opt.success: candidates.append(opt.x.clip(0)/opt.x.clip(0).sum())
    return min(candidates,key=obj)

def fit(frame,cfg,checkpoint):
    y=frame.Price.to_numpy(float); h=len(cfg['dates']); q=np.array(cfg['levels'])
    if not frame.Observed.isin([0,1]).all(): raise ValueError('Invalid observation flags')
    observed=frame.Observed.to_numpy(dtype=bool)
    if not np.allclose(frame.Price.where(observed).ffill(),y): raise ValueError('Invalid carried prices')
    if not observed[0] or not observed[-1] or np.any(y<=0): raise ValueError('Positive prices and observed boundaries required')
    dates=pd.DatetimeIndex(pd.to_datetime(frame.Date))
    if len(y)<2*h+365 or not np.isfinite(y).all() or np.any(y<=0) or not np.any(y[:-2*h]>0): raise ValueError('Invalid training history')
    if not dates.equals(pd.date_range(dates[0],periods=len(y))) or not pd.DatetimeIndex(cfg['dates']).equals(pd.date_range(dates[-1]+pd.Timedelta(days=1),periods=h)): raise ValueError('Daily timeline mismatch')
    if .5 not in q or np.any(np.diff(q)<=0): raise ValueError('Check quantile order and p50')
    folder=Path(checkpoint); folder.mkdir(exist_ok=True,parents=True)
    token=hashlib.sha256(b'positive-daily-v3'+json.dumps(cfg,sort_keys=True).encode()).hexdigest()
    def predict(end):
        values=[]
        for name in NAMES:
            path=folder/f'{token}-{end}-{name}.npy'
            try: v=np.load(path,allow_pickle=False)
            except (OSError,ValueError,EOFError):
                v=forecast(name,y[:end],h,q)
                temp=path.with_suffix('.tmp')
                with temp.open('wb') as f: np.save(f,v,allow_pickle=False)
                os.replace(temp,path)
            if v.shape!=(h,len(q)) or not np.isfinite(v).all() or np.any(np.diff(v,axis=1)<0): raise ValueError(name)
            print('Ready',name,end,flush=True)
            values.append(v)
        adjusted=adjust(np.stack(values),y[:end],q)
        if not np.all(np.isfinite(adjusted)) or np.any(adjusted<=0) or np.any(np.diff(adjusted,axis=2)<0):
            raise ValueError('Invalid adjusted forecast')
        return adjusted
    a=len(y)-2*h; b=a+h
    x1=predict(a); x2=predict(b)
    mask1=observed[a:b]; mask2=observed[b:]
    if not mask1.any() or not mask2.any(): raise ValueError('Missing observed holdout targets')
    w1=stack(y[a:b][mask1],x1[:,mask1],q)
    w=stack(y[a:][observed[a:]],np.concatenate([x1,x2],axis=1)[:,observed[a:]],q)
    actual=y[b:][mask2]; scores={}
    for name,p in zip(NAMES+['spot-ensemble'],list(x2)+[np.tensordot(w1,x2,1)]):
        p=p[mask2]
        err=abs(actual-p[:,list(q).index(.5)])
        good=actual!=0
        if not good.any(): raise ValueError('All-zero holdout')
        l=loss(actual,p,q)
        scores[name]=dict(AverageWeightedQuantileLoss=float(l.mean()),WAPE=float(err.sum()/abs(actual).sum()),
            MAPE=float(np.mean(err[good]/abs(actual[good]))),RMSE=float(np.sqrt(np.mean(err**2))),
            MASE=float(err.mean()/max(np.mean(abs(y[7:b]-y[:b-7])),1e-10)),
            **{'wQL_'+k:float(z) for k,z in zip(cfg['labels'],l)})
    cfg.update(holdout_below={label:int((actual<p[:,i]).sum()) for i,label in enumerate(cfg['labels'])},
               holdout_median_mae=float(err.mean()),date_policy='positive_daily_v3',observed_validation_rows=int(mask2.sum()),weights=dict(zip(NAMES,w.tolist())),validation_weights=dict(zip(NAMES,w1.tolist())),
               validation_dates=[str(dates[b].date()),str(dates[-1].date())],item=str(frame.Item_Id.iloc[0]))
    return (predict(len(y)),cfg),scores

def model_fn(model_dir):
    root=Path(model_dir)
    return np.load(root/'components.npy',allow_pickle=False),json.loads((root/'settings.json').read_text())

def input_fn(body,content_type):
    if content_type.split(';')[0]!='text/csv': raise ValueError('CSV required')
    if isinstance(body,str): body=body.encode()
    return bytes(body).rstrip(b'\r\n')

def predict_fn(body,model):
    components,cfg=model
    if hashlib.sha256(body).hexdigest()!=cfg['digest']: raise ValueError('Use the original history for this fixed forecast origin')
    weights=np.array([cfg['weights'][k] for k in NAMES])
    if not np.isclose(weights.sum(),1) or np.any(weights<0): raise ValueError('Invalid ensemble weights')
    out=pd.DataFrame(np.tensordot(weights,components,1),columns=cfg['labels'])
    out.insert(0,'Date',cfg['dates'])
    out.insert(0,'Item_Id',cfg['item'])
    return out

def output_fn(prediction,accept):
    return prediction.to_csv(index=False).encode('utf-8')

def save(model,scores,dest):
    components,cfg=model
    (dest/'code').mkdir(parents=True,exist_ok=True)
    shutil.copyfile(__file__,dest/'code/forecast.py')
    np.save(dest/'components.npy',components,allow_pickle=False)
    (dest/'settings.json').write_text(json.dumps(cfg,allow_nan=False))
    (dest/'scores.json').write_text(json.dumps({'scores':scores,'ensemble':cfg},allow_nan=False))

if __name__=='__main__':
    root=Path('/opt/ml/input/data')
    data=(root/'training/history.csv').read_bytes()
    cfg=json.loads((root/'source/settings.json').read_text())
    cfg['digest']=hashlib.sha256(data.rstrip(b'\r\n')).hexdigest()
    model,scores=fit(pd.read_csv(io.BytesIO(data)),cfg,'/opt/ml/checkpoints')
    save(model,scores,Path('/opt/ml/model'))
    print('Ensemble validation',scores['spot-ensemble'],flush=True)
