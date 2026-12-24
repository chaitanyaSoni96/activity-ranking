from ic import *
from contextlib import redirect_stdout
import io
with redirect_stdout(io.StringIO()):
    from lead2 import D,IC,Q as KEYS,y,ix
print('caps by lead, day otherwise 85, six cities Apr-Sep, n',len(KEYS))
x=lambda r,b:100-70*min(1,max(0,(X(r)-4)/2)) 
for k in(0,1,3,6):
    R=[D[k][q] for q in KEYS];J=[IC[k][q]['code'] if k in IC else r['code'] for q,r in zip(KEYS,R)];base=None
    for nm,g in {'binary 50 current':[50 if cur(r) else 100 for r in R],'binary 50 CAPE1000 wet or code (ICON code at 3,6)':[50 if r['cwet']>=1000 or j else 100 for r,j in zip(R,J)],'ramp x(4..6,30), code->50':[min(x(r,0),50 if j else 100) for r,j in zip(R,J)]}.items():
        L=np.array([max(0,85-v) for v in g]);h=lambda i:np.array([L[i][y[i]].mean(),L[i][~y[i]].mean()]);B=np.array([h(i) for i in ix]);B=np.c_[B,B[:,0]/B[:,1]];base=B if base is None else base;d=np.percentile(B-base,[2.5,97.5],axis=0);a=h(np.arange(len(y)))
        print(f'  lead {k} {nm:50s} thunder -{a[0]:.1f} thunder-free -{a[1]:.2f} ratio {a[0]/a[1]:.1f} [diff {d[0,2]:+.1f},{d[1,2]:+.1f}] thunder-free cut 25+ {100*(L[~y]>=25).mean():.1f}%')
print('current rule by city, thunder-free days flagged, lead 0/1/3/6')
c=np.array([q[0] for q in KEYS])
for n in dict.fromkeys(c): print('  ',n,[round(100*float(np.mean([bool(cur(D[k][q])) for q,yy,cc in zip(KEYS,y,c) if cc==n and not yy]))) for k in(0,1,3,6)])
