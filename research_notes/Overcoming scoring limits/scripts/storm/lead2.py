# default-model rule and ICON code by lead time, Apr-Sep 2026, same days
from ev import *
N='miami atlanta houston munich rome denver'.split()
key=lambda R:{(r['city'],r['d']):r for r in R}
D={0:key(rows(N))};IC={}
for k in(1,3,6): D[k]=key(rows(N,'pd',f'_previous_day{k}'))
for k in(3,6): IC[k]=key(rows(N,'pr',f'_previous_day{k}'))
Q=sorted(set.intersection(*[set(d) for d in list(D.values())+list(IC.values())]));y=np.array([D[0][q]['y'] for q in Q],bool);ix=boot([D[0][q] for q in Q],None);print('days',len(Q),'thunder',y.sum())
cur=RULES['current: code | CAPE500 in wet hour']
def ln(nm,F):
    F=np.array(F,bool);s=st(F,y);b=np.percentile([st(F[i],y[i]) for i in ix],[2.5,97.5],axis=0);print(f'  {nm:44s} flags {F.sum():3d} right {100*s[0]:.0f} [{100*b[0,0]:.0f}-{100*b[1,0]:.0f}] catch {100*s[1]:.0f} [{100*b[0,1]:.0f}-{100*b[1,1]:.0f}] CSI {s[2]:.2f} [{b[0,2]:.2f}-{b[1,2]:.2f}] thunder-free flagged {100*s[3]:.1f}%')
for k in D: ln(f'current rule, lead {k}',[cur(D[k][q]) for q in Q])
for k in D: ln(f'default code only, lead {k}',[D[k][q]['code'] for q in Q])
for k in(3,6): ln(f'ICON code only, lead {k}',[IC[k][q]['code'] for q in Q]);ln(f'current OR ICON code, lead {k}',[cur(D[k][q]) or IC[k][q]['code'] for q in Q]);ln(f'default CAPE>=1000 wet OR ICON code, lead {k}',[D[k][q]['cwet']>=1000 or IC[k][q]['code'] for q in Q])
for k in D:
    p=np.array([risk(D[k][q]) for q in Q]);print(f'  lead {k} risk AUC {auc(p,y):.3f} best CSI {bestcsi(p,y)[0]:.2f}',[(f'{a}-{b}',int(((p>=a)&(p<b)).sum()),round(float(y[(p>=a)&(p<b)].mean()),2)) for a,b in((0,.05),(.05,.15),(.15,.3),(.3,.5),(.5,1.01)) if ((p>=a)&(p<b)).any()])
