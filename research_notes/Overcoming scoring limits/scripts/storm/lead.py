# ICON forecast skill 3 and 6 days ahead, Apr-Sep 2026, against the short-range archive on the same days
import json
from ev import *
N='miami atlanta houston munich rome denver'.split();K='code | CAPE1000 wet'
f={'ICON code':lambda r:r['code'],'code | CAPE1000 wet':lambda r:r['code'] or r['cwet']>=1000,'code | CAPE500 wet':lambda r:r['code'] or r['cwet']>=500}
sh=[]
for n in N:
    if n in('miami','atlanta','rome','denver'): sh+=rows([n],'mm','_icon_seamless')
    elif n=='houston': sh+=rows([n],'ic')
    else: sh+=rows([n])   # Munich default model is ICON at short range
D={0:{(r['city'],r['d']):r for r in sh}}
for k in(3,6): D[k]={(r['city'],r['d']):r for r in rows(N,'pr',f'_previous_day{k}')}
Q=sorted(set(D[0])&set(D[3])&set(D[6]));y=np.array([D[0][q]['y'] for q in Q],bool);ix=boot([D[0][q] for q in Q],None);print('days',len(Q),'thunder',y.sum(),{n:sum(q[0]==n for q in Q) for n in N})
for nm,g in f.items():
    for k in D:
        F=np.array([bool(g(D[k][q])) for q in Q]);s=st(F,y);b=np.percentile([st(F[i],y[i]) for i in ix],[2.5,97.5],axis=0)
        print(f'  {nm:20s} lead {k}: flags {F.sum()} right {100*s[0]:.0f} [{100*b[0,0]:.0f}-{100*b[1,0]:.0f}] catch {100*s[1]:.0f} [{100*b[0,1]:.0f}-{100*b[1,1]:.0f}] CSI {s[2]:.2f} [{b[0,2]:.2f}-{b[1,2]:.2f}] thunder-free flagged {100*s[3]:.1f}%')
for k in D: print('  risk AUC lead',k,'%.3f'%auc(np.array([risk(D[k][q]) for q in Q]),y))
