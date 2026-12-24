import json,os
from truth import truth,OLD
def days(n,pre='bm',S=''):
    "daily 08-18 features per local date"
    p=f'data/{pre}_{n}.json'
    if pre=='bm' and not os.path.exists(p): p=OLD+f'cape_{n}.json'
    H=json.load(open(p))['hourly'];g=lambda k:H.get(k+S) or [None]*len(H['time'])
    F={};C,L,P,W,S_,I=map(g,('cape','lifted_index','precipitation','weather_code','showers','convective_inhibition'))
    for i,t in enumerate(H['time']):
        if 8<=int(t[11:13])<=18:
            x=F.setdefault(t[:10],dict(n=0,cape=0,li=9,rain=0,mx=0,sh=0,code=0,cwet=0,lwet=9,shmx=0,wet=0,csh=0,shcode=0,cwet3=0))
            c=C[i] or 0;p_=P[i];s=S_[i] or 0;l=L[i];w=W[i] or 0
            if p_ is None and C[i] is None: continue
            p_=p_ or 0;x['n']+=1
            x['cape']=max(x['cape'],c);x['rain']+=p_;x['mx']=max(x['mx'],p_);x['sh']+=s;x['shmx']=max(x['shmx'],s);x['wet']+=p_>=.1
            x['code']|=95<=w<=99;x['shcode']|=80<=w<=82
            if l is not None: x['li']=min(x['li'],l)
            if p_>=.1:
                x['cwet']=max(x['cwet'],c)
                if l is not None: x['lwet']=min(x['lwet'],l)
            if s>=.1: x['csh']=max(x['csh'],c)
    return {d:x for d,x in F.items() if x['n']>=9}
def rows(names,pre='bm',S=''):
    R=[]
    for n in names:
        try: F=days(n,pre,S)
        except FileNotFoundError: continue
        T=truth(n);R+=[dict(F[d],y=T[d],city=n,d=d) for d in F if d in T]
    return R
TUNE='chicago newyork miami seattle zurich barcelona melbourne'.split()
