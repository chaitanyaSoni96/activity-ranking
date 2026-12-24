from feat import *
from a1 import sc
import itertools
R=rows(TUNE);NM=[r for r in R if r['city']!='miami']
print('--- one-line rules, tuned on 7 cities; also shown without Miami')
def show(k,f):
    a,b=sc(R,f),sc(NM,f);print(f'{k:46s} flags {a[0]:4d} right {100*a[1]:3.0f}% catch {100*a[2]:3.0f}% CSI {a[3]:.2f} false/dry days {100*a[5]:4.1f}% | no Miami: right {100*b[1]:3.0f}% catch {100*b[2]:3.0f}% CSI {b[3]:.2f} false {100*b[5]:.1f}%')
C=[]
for a in(100,200,300,500,800):
    for w in(.1,.5,1,2,3):
        for b in(1500,2000,2500,3000,9999):
            for ww in (0,.1,.5): 
                f=lambda r,a=a,w=w,b=b,ww=ww:r['code'] or (r['cape']>=a and r['rain']>=w) or (r['cape']>=b and r['rain']>=ww)
                C.append(((sc(R,f)[3]+sc(NM,f)[3])/2,f'code | CAPE>={a}&rain>={w} | CAPE>={b}&rain>={ww}',f))
C.sort(key=lambda x:-x[0])
for s,k,f in C[:10]: show(k,f)
print('--- product rules: CAPE(J/kg) x daytime rain(mm)')
for t in(100,200,300,500,800,1000,1500,2000,3000): show(f'code | CAPE*rain>={t}',lambda r,t=t:r['code'] or r['cape']*r['rain']>=t)
for a in(100,300,500):
  for t in(300,500,1000): show(f'code | CAPE*rain>={t} & CAPE>={a}',lambda r,t=t,a=a:r['code'] or (r['cape']>=a and r['cape']*r['rain']>=t))
print('--- root-sum rules');
for t in(3,3.5,4,4.5,5): show(f'code | sqrt(CAPE)/14+sqrt(rain)>={t}',lambda r,t=t:r['code'] or r['cape']**.5/14+min(r['rain'],10)**.5>=t)
show('current',lambda r:r['code'] or r['cwet']>=500)
