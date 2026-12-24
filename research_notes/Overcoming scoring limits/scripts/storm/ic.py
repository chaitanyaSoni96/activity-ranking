# confirmation on cities not used when the ICON weather code was first tried
import glob,sys
from ev import *
from grade2 import X
def join(names,pre):
    a={(r['city'],r['d']):r for r in rows(names)};b={(r['city'],r['d']):r for r in rows(names,pre,'_icon_seamless' if pre=='mm' else '')}
    return [dict(a[k],ic=b[k]) for k in sorted(set(a)&set(b))]
cur=RULES['current: code | CAPE500 in wet hour'];I=lambda f:(lambda r:f(r['ic']))
ZZ=0;Q={'weather code only (default model)':lambda r:r['code'],'current: code | CAPE500 in wet hour':cur,'ICON code only':lambda r:r['ic']['code'],'current OR ICON code':lambda r:cur(r) or r['ic']['code'],
'all fields from ICON, current rule':I(cur),'ICON code | ICON CAPE1000 in wet hour':lambda r:r['ic']['code'] or r['ic']['cwet']>=1000}
ramp=lambda r,a,b,fl:100-(100-fl)*min(1,max(0,(X(r)-a)/(b-a)))
CAP={'binary 50, current':lambda r:50 if cur(r) else 100,'binary 50, ICON code':lambda r:50 if r['ic']['code'] else 100,'binary 50, current OR ICON code':lambda r:50 if cur(r) or r['ic']['code'] else 100,
'ramp default x(4..6,30), ICON code->50':lambda r:min(ramp(r,4,6,30),50 if r['ic']['code'] else 100),'ramp ICON x(4..6,30), ICON code->50':lambda r:min(ramp(r['ic'],4,6,30),50 if r['ic']['code'] else 100)}
def caps(R):
    y=np.array([r['y'] for r in R],bool);dry=np.array([r['rain']<1 for r in R]);ix=boot(R,None);base=None
    for k,f in CAP.items():
        L=np.array([max(0,85-f(r)) for r in R]);g=lambda i:np.array([L[i][y[i]].mean(),L[i][~y[i]].mean()]);B=np.array([g(i) for i in ix]);base=B if base is None else base
        d=np.percentile(B-base,[2.5,97.5],axis=0);a=g(np.arange(len(y)))
        print(f'    {k:40s} thunder -{a[0]:.1f} [{d[0,0]:+.1f},{d[1,0]:+.1f}] thunder-free -{a[1]:.2f} [{d[0,1]:+.2f},{d[1,1]:+.2f}] ratio {a[0]/a[1]:.1f} | thunder-free cut 25+ {100*(L[~y]>=25).mean():.1f}%, dry thunder-free cut 10+ {100*(L[~y&dry]>=10).mean():.1f}%')
def go(R,nm):
    if R: print('##',nm);report(R,Q);caps(R)
if __name__=='__main__':
    A=join('chicago miami zurich atlanta denver rome'.split(),'mm');go(A,'first look (6 cities)')
    B=join('houston kansascity newyork seattle joburg saopaulo melbourne sydney'.split(),'ic');go(B,'confirmation cities')
    US='chicago miami atlanta denver houston kansascity newyork seattle'.split()
    go([r for r in B if r['city'] in US],'confirmation, US');go([r for r in B if r['city'] not in US],'confirmation, southern hemisphere')
    for n in dict.fromkeys(r['city'] for r in A+B):
        S=[r for r in A+B if r['city']==n];y=np.array([r['y'] for r in S],bool);s=[st(np.array([bool(Q[k](r)) for r in S]),y) for k in Q]
        print(f'{n:10s} days {len(S)} thunder {y.sum():3d} | '+' | '.join(f'{k[:22]}: right {100*q[0]:.0f} catch {100*q[1]:.0f}' for k,q in zip(Q,s) if k!='ICON code | ICON CAPE1000 in wet hour'))
    print();go(A+B,'all cities with ICON data pooled')
