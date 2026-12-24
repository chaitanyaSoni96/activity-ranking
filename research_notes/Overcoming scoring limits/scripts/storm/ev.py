# held-out test: every rule and coefficient below was fixed on the 7 tuning cities first
import sys,datetime as dt
from lg import *
B0,B1,B2=-5.14,.07,.96
risk=lambda r:1/(1+np.exp(-(B0+B1*r['cape']**.5+B2*min(r['rain'],10)**.5)))
RULES={'weather code only':lambda r:r['code'],'current: code | CAPE500 in wet hour':lambda r:r['code'] or r['cwet']>=500,
'code | LI<=-2 & rain>=0.5':lambda r:r['code'] or (r['li']<=-2 and r['rain']>=.5),
'code | CAPE300 & rain0.5':lambda r:r['code'] or (r['cape']>=300 and r['rain']>=.5),
'code | CAPE100 & CAPE*rain>=300':lambda r:r['code'] or (r['cape']>=100 and r['cape']*r['rain']>=300),
'code | CAPE300&rain0.5 | CAPE3000':lambda r:r['code'] or (r['cape']>=300 and r['rain']>=.5) or r['cape']>=3000,
'risk>=0.2':lambda r:r['code'] or risk(r)>=.2,'risk>=0.3':lambda r:r['code'] or risk(r)>=.3}
def boot(R,fs,n=400,seed=1):
    rng=np.random.default_rng(seed);g={}
    for i,r in enumerate(R): g.setdefault((r['city'],dt.date.fromisoformat(r['d']).toordinal()//7),[]).append(i)
    G=[np.array(v) for v in g.values()];return [np.concatenate([G[j] for j in rng.integers(0,len(G),len(G))]) for _ in range(n)]
def st(F,y):
    h=(F&y).sum();f=F.sum();return np.array([h/max(1,f),h/max(1,y.sum()),h/max(1,(F|y).sum()),(f-h)/max(1,(~y).sum())])
def report(R,rules=RULES):
    y=np.array([r['y'] for r in R],bool);ix=boot(R,None);cur=None
    print(f'days {len(y)} thunder {y.sum()} |',{n:(sum(r["city"]==n for r in R),sum(r["y"] for r in R if r["city"]==n)) for n in dict.fromkeys(r['city'] for r in R)})
    for k,f in rules.items():
        F=np.array([bool(f(r)) for r in R]);s=st(F,y);b=np.array([st(F[i],y[i]) for i in ix]);q=np.percentile(b,[2.5,97.5],axis=0)
        if k.startswith('current:'): cur=b
        d='' if cur is None else ' dCSI vs current [%.2f,%.2f]'%tuple(np.percentile(b[:,2]-cur[:,2],[2.5,97.5]))
        print(f'  {k:36s} flags {F.sum():4d} right {100*s[0]:3.0f}% [{100*q[0,0]:.0f}-{100*q[1,0]:.0f}] catch {100*s[1]:3.0f}% [{100*q[0,1]:.0f}-{100*q[1,1]:.0f}] CSI {s[2]:.2f} [{q[0,2]:.2f}-{q[1,2]:.2f}] thunder-free days flagged {100*s[3]:4.1f}%'+d)
def graded(R):
    y=np.array([r['y'] for r in R],bool);p=np.array([risk(r) for r in R]);print(f'  risk AUC {auc(p,y):.3f} Brier {((p-y)**2).mean():.4f} vs base-rate {y.mean()*(1-y.mean()):.4f}')
    for a,b in((0,.05),(.05,.1),(.1,.2),(.2,.35),(.35,.5),(.5,1.01)):
        m=(p>=a)&(p<b);print(f'    risk {a:.2f}-{min(b,1):.2f}: days {m.sum():4d} mean risk {p[m].mean() if m.any() else 0:.2f} thunder seen {y[m].mean() if m.any() else 0:.2f}')
if __name__=='__main__':
    H=[n for n in 'atlanta denver houston kansascity munich vienna rome paris joburg saopaulo singapore tokyo sydney'.split()]
    R=rows(H);print('HELD-OUT CITIES');report(R);graded(R)
    US='atlanta denver houston kansascity'.split()
    for nm,S in(('US',US),('Europe','munich vienna rome paris'.split()),('elsewhere','joburg saopaulo singapore tokyo sydney'.split())):
        Q=[r for r in R if r['city'] in S]
        if Q: print(nm);report(Q);graded(Q)
