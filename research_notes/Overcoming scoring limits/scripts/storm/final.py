from ic import *
A=join('chicago miami zurich atlanta denver rome'.split(),'mm')+join('houston kansascity newyork seattle joburg saopaulo melbourne sydney'.split(),'ic')
I=[dict(r['ic'],d0=r) for r in A];y=np.array([r['y'] for r in A],bool);c=np.array([r['city'] for r in A]);N=list(dict.fromkeys(c));ix=boot(A,None)
def ln(k,F,b0=None):
    F=np.array(F,bool);s=st(F,y);b=np.array([st(F[i],y[i]) for i in ix]);q=np.percentile(b,[2.5,97.5],axis=0)
    print(f'{k:44s} right {100*s[0]:.0f} [{100*q[0,0]:.0f}-{100*q[1,0]:.0f}] catch {100*s[1]:.0f} [{100*q[0,1]:.0f}-{100*q[1,1]:.0f}] CSI {s[2]:.2f} [{q[0,2]:.2f}-{q[1,2]:.2f}] thunder-free flagged {100*s[3]:.1f}%'+('' if b0 is None else ' dCSI [%.2f,%.2f]'%tuple(np.percentile(b[:,2]-b0[:,2],[2.5,97.5]))));return b
b0=ln('current (default model)',[cur(r) for r in A])
print('ICON fields: code | CAPE>=t in a wet hour');T=(300,500,800,1000,1500,2000,9999)
FT={t:np.array([bool(r['code'] or r['cwet']>=t) for r in I]) for t in T}
for t in T: ln(f'  t={t}',FT[t],b0)
F=np.zeros(len(y),bool);ch=[]
for n in N:
    t=max(T,key=lambda t:st(FT[t][c!=n],y[c!=n])[2]);ch.append((n[:3],t));F[c==n]=FT[t][c==n]
ln('  threshold chosen without the test city',F,b0);print('   ',ch)
f=lambda r:[r['cape']**.5,min(r['rain'],10)**.5,r['code']];Z=np.array([f(r) for r in I],float);p=np.zeros(len(y))
for n in N: p[c==n]=pr(fit(Z[c!=n],y[c!=n]),Z[c==n])
print('logistic on ICON fields, leave-one-city-out: AUC %.3f Brier %.4f base-rate %.4f'%(auc(p,y),((p-y)**2).mean(),y.mean()*(1-y.mean())),'coef',np.round(fit(Z,y),3))
for t in(.15,.2,.25,.3): ln(f'  p>={t}',p>=t,b0)
for a,b in((0,.05),(.05,.1),(.1,.2),(.2,.35),(.35,.5),(.5,1.01)):
    m=(p>=a)&(p<b);print(f'   risk {a:.2f}-{min(b,1):.2f} days {m.sum()} predicted {p[m].mean():.2f} seen {y[m].mean():.2f}')
dry=np.array([r['rain']<1 for r in I]);base=None;print('caps, day otherwise 85')
W=lambda t:(lambda r:r['ic']['code'] or r['ic']['cwet']>=t)
CC={'binary 50, current default':lambda r:50 if cur(r) else 100,'binary 50, ICON code|1000 wet':lambda r:50 if W(1000)(r) else 100,'binary 50, ICON code|500 wet':lambda r:50 if W(500)(r) else 100,'two-step: ICON code->50, 500 wet->70':lambda r:50 if r['ic']['code'] else 70 if r['ic']['cwet']>=500 else 100,'two-step: ICON code->40, 500 wet->65':lambda r:40 if r['ic']['code'] else 65 if r['ic']['cwet']>=500 else 100,
'ramp ICON x(4..6,30), code->50':CAP['ramp ICON x(4..6,30), ICON code->50']}
for k,g in CC.items():
    L=np.array([max(0,85-g(r)) for r in A]);h=lambda i:np.array([L[i][y[i]].mean(),L[i][~y[i]].mean()]);B=np.array([h(i) for i in ix]);B=np.c_[B,B[:,0]/B[:,1]];base=B if base is None else base
    d=np.percentile(B-base,[2.5,97.5],axis=0);a=h(np.arange(len(y)));print(f'  {k:38s} thunder -{a[0]:.1f} [{d[0,0]:+.1f},{d[1,0]:+.1f}] thunder-free -{a[1]:.2f} [{d[0,1]:+.2f},{d[1,1]:+.2f}] ratio {a[0]/a[1]:.1f} [{d[0,2]:+.1f},{d[1,2]:+.1f}] | thunder-free cut 25+ {100*(L[~y]>=25).mean():.1f}% | dry thunder-free cut 10+ {100*(L[~y&dry]>=10).mean():.1f}%')
g=np.array([bool(r['code']) for r in I]);w=np.array([r['cwet']>=500 for r in I]);print('thunder seen when: ICON code %.2f (n %d); CAPE500 wet, no code %.2f (n %d); neither %.3f (n %d)'%(y[g].mean(),g.sum(),y[w&~g].mean(),(w&~g).sum(),y[~w&~g].mean(),(~w&~g).sum()))
print('no-Miami check');m=c!='miami'
for k,FF in(('current',np.array([bool(cur(r)) for r in A])),('ICON 1000',FT[1000]),('ICON 500',FT[500])): print('  ',k,'right %.2f catch %.2f CSI %.2f fpr %.3f'%tuple(st(FF[m],y[m])))
for n in N: print(f'  {n:10s} thunder {y[c==n].sum():3d}/{(c==n).sum()} | current right %.0f catch %.0f | ICON1000 right %.0f catch %.0f | ICON500 right %.0f catch %.0f'%tuple(100*v for FF in(np.array([bool(cur(r)) for r in A]),FT[1000],FT[500]) for v in st(FF[c==n],y[c==n])[:2]))
