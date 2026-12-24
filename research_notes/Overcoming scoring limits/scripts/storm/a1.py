from feat import *
import math,random
def sc(R,f):
    h=fa=m=0
    for r in R:
        p=f(r)
        if p and r['y']: h+=1
        elif p: fa+=1
        elif r['y']: m+=1
    n=len(R);c=n-h-fa-m
    pod=h/max(1,h+m);ppv=h/max(1,h+fa);csi=h/max(1,h+fa+m);e=((h+fa)*(h+m)+(c+m)*(c+fa))/n
    return h+fa,ppv,pod,csi,(h+c-e)/(n-e) if n>e else 0,fa/max(1,fa+c)
if __name__=="__main__":
  R=rows(TUNE);print('tune days',len(R),'thunder',sum(r['y'] for r in R),{n:(sum(r['city']==n for r in R),sum(r['y'] for r in R if r['city']==n)) for n in TUNE})
  cand={}
  cand['code']=lambda r:r['code']
  cand['current']=lambda r:r['code'] or r['cwet']>=500
  for c in(100,200,300,500,1000):
      for w in(.1,.5,1,2,4): cand[f'code|CAPE>={c}&rain>={w}']=lambda r,c=c,w=w:r['code'] or (r['cape']>=c and r['rain']>=w)
      for w in(.1,.5,1,2,4): cand[f'code|CAPE>={c}&showers>={w}']=lambda r,c=c,w=w:r['code'] or (r['cape']>=c and r['sh']>=w)
  for l in(0,-1,-2,-3,-4):
      for w in(.5,1,2,4): cand[f'code|LI<={l}&rain>={w}']=lambda r,l=l,w=w:r['code'] or (r['li']<=l and r['rain']>=w)
      for w in(.5,1,2,4): cand[f'code|LI<={l}&showers>={w}']=lambda r,l=l,w=w:r['code'] or (r['li']<=l and r['sh']>=w)
  S=sorted(((sc(R,f),k) for k,f in cand.items()),key=lambda x:-x[0][3])
  for s,k in S[:22]+[x for x in S if x[1] in('code','current')]: print(f'{k:34s} flags {s[0]:4d} right {100*s[1]:3.0f}% catch {100*s[2]:3.0f}% CSI {s[3]:.2f} HSS {s[4]:.2f} falseday {100*s[5]:.1f}%')
  