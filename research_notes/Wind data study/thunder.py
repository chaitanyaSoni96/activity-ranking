import json,csv,os,sys
from lib import auc
N='chicago newyork miami seattle zurich barcelona melbourne sydney'.split();ALL=[]
for n in N:
    try: H=json.load(open(f'data/cape_{n}.json'))['hourly'];M=list(csv.DictReader(open(f'data/metar_{n}.csv')))
    except Exception as e: print(n,'missing',type(e).__name__);continue
    ts=set();seen={}
    for r in M:
        d,h=r['valid'][:10],int(r['valid'][11:13])
        if 8<=h<=18:
            seen.setdefault(d,set()).add(h)
            if 'TS' in (r['wxcodes'] or ''): ts.add(d)
    F={}
    for i,t in enumerate(H['time']):
        if 8<=int(t[11:13])<=18:
            x=F.setdefault(t[:10],dict(cape=0,li=99,rain=0,code=0,both=0));c=H['cape'][i] or 0;p=H['precipitation'][i] or 0;l=H['lifted_index'][i]
            x['cape']=max(x['cape'],c);x['rain']+=p;x['code']|=95<=(H['weather_code'][i] or 0)<=99
            if l is not None: x['li']=min(x['li'],l)
            if p>=.1: x['both']=max(x['both'],c)   # CAPE in an hour with rain
    k=[d for d in F if len(seen.get(d,()))>=9];y=[d in ts for d in k]
    R=[(F[d]['code'],F[d]['cape'],F[d]['li'],F[d]['rain'],F[d]['both'],d in ts) for d in k];ALL+=[r+(n,) for r in R]
    print(f"{n}: days {len(k)} thunder observed {sum(y)} | code flagged {sum(r[0] for r in R)}, correct {sum(r[0] and r[5] for r in R)} | AUC cape {auc([r[1] for r in R],y):.2f} -LI {auc([-r[2] for r in R],y):.2f} rain {auc([r[3] for r in R],y):.2f} cape-in-wet-hour {auc([r[4] for r in R],y):.2f} | LI present {sum(r[2]<99 for r in R)}")
T=sum(r[5] for r in ALL);print('pooled days',len(ALL),'thunder',T)
def show(nm,f):
    s=[r for r in ALL if f(r)];h=sum(r[5] for r in s);p=h/max(1,len(s));c=h/max(1,T);print(f"  {nm}: flags {len(s)} precision {100*p:.0f}% catches {100*c:.0f}% F1 {2*p*c/max(1e-9,p+c):.2f} | catches by city:",' '.join(f"{n[:3]} {sum(f(r) and r[5] for r in ALL if r[6]==n)}/{sum(r[5] for r in ALL if r[6]==n)}" for n in N))
show('weather code',lambda r:r[0])
for c in(200,300,500,800,1000,1500): show(f'CAPE>={c} in a wet hour',lambda r,c=c:r[4]>=c)
for c in(500,1000,1500): show(f'CAPE>={c} any hour',lambda r,c=c:r[1]>=c)
show('code or CAPE>=500 wet',lambda r:r[0] or r[4]>=500)
