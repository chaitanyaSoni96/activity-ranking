import numpy as np
from feat import *
FE={'CAPE+rain':lambda r:[(r['cape'])**.5,min(r['rain'],10)**.5],
'CAPE+rain+code':lambda r:[(r['cape'])**.5,min(r['rain'],10)**.5,r['code']],
'CAPE+showers':lambda r:[(r['cape'])**.5,min(r['sh'],10)**.5],
'CAPE+rain+showers':lambda r:[(r['cape'])**.5,min(r['rain'],10)**.5,min(r['sh'],10)**.5],
'LI+rain':lambda r:[-r['li'],min(r['rain'],10)**.5],
'LI+rain+showers':lambda r:[-r['li'],min(r['rain'],10)**.5,min(r['sh'],10)**.5],
'LI+CAPE+rain+showers+code':lambda r:[-r['li'],r['cape']**.5,min(r['rain'],10)**.5,min(r['sh'],10)**.5,r['code']],
'cape only':lambda r:[r['cape']**.5],'rain only':lambda r:[min(r['rain'],10)**.5],'showers only':lambda r:[min(r['sh'],10)**.5]}
def fit(X,y,l=1.):
    X=np.c_[np.ones(len(X)),X];b=np.zeros(X.shape[1]);R=np.eye(len(b))*l;R[0,0]=0
    for _ in range(40):
        p=1/(1+np.exp(-X@b));g=X.T@(y-p)-R@b;H=(X.T*(p*(1-p)))@X+R;b=b+np.linalg.solve(H,g)
    return b
def pr(b,X): return 1/(1+np.exp(-(np.c_[np.ones(len(X)),X]@b)))
def auc(p,y):
    o=np.argsort(np.argsort(p,kind='stable'),kind='stable');y=y.astype(bool)
    # average ties
    u,inv,c=np.unique(p,return_inverse=True,return_counts=True);cs=np.cumsum(c);rk=(cs-(c-1)/2)[inv]
    P=y.sum();return (rk[y].sum()-P*(P+1)/2)/(P*(~y).sum())
def bin_(p,y,t):
    f=p>=t;h=(f&y).sum();return f.sum(),h/max(1,f.sum()),h/max(1,y.sum()),h/max(1,(f|y).sum())
def bestcsi(p,y): return max((bin_(p,y,t)[3],t) for t in np.unique(np.round(p,2)))
if __name__=='__main__':
    R=rows(TUNE);y=np.array([r['y'] for r in R]);c=np.array([r['city'] for r in R])
    print('leave-one-city-out on the tuning cities, n',len(y),'thunder',y.sum())
    for k,f in FE.items():
        X=np.array([f(r) for r in R],float);p=np.zeros(len(y))
        for n in TUNE: p[c==n]=pr(fit(X[c!=n],y[c!=n]),X[c==n])
        s,t=bestcsi(p,y);a=bin_(p,y,t);print(f'{k:28s} AUC {auc(p,y):.3f} Brier {((p-y)**2).mean():.4f} best CSI {s:.2f} at {t:.2f} right {a[1]:.2f} catch {a[2]:.2f} | AUC by city',{n[:3]:round(float(auc(p[c==n],y[c==n])),2) for n in TUNE}, np.round(fit(X,y),2))
    print('climatology Brier (city base rates)',np.mean([(y[i]-y[c==c[i]].mean())**2 for i in range(len(y))]).round(4))
