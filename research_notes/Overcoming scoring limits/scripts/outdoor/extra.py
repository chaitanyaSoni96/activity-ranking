from ev import *
import load,json
C=allcities();walk=['zurich','dublin','nyc','melbourne','brisbane'];bike=[c for c in C if c not in walk]
W4,_=loco(C,'w4');FB,_=loco(C,'bands')
print('1. Walkers vs bikes: difference from current (rank corr)')
for k,S in {'draft':{c:C[c].S['draft'] for c in C},'refit weights LOCO':W4,'refit bands LOCO':FB}.items():
    for nm,g in(('walkers',walk),('bikes',bike)): print(f"   {k:20s} {nm}: %+.3f [%+.3f,%+.3f] wins %d/%d"%summary([C[c].rho(S[c])-C[c].rho(C[c].S['current']) for c in g]))
cw={c:C[c] for c in walk};FW,_=loco(cw,'bands');WW,ww=loco(cw,'w4');print('   trained on walkers only -> walkers: bands %+.3f [%+.3f,%+.3f] wins %d/%d'%summary([C[c].rho(FW[c])-C[c].rho(C[c].S['current']) for c in walk]),'| weights %+.3f [%+.3f,%+.3f] wins %d/%d'%summary([C[c].rho(WW[c])-C[c].rho(C[c].S['current']) for c in walk]),'mean weights',np.mean([v/v.sum() for v in ww.values()],axis=0).round(2))
print('2. Time split: bands/weights fitted on each city\'s first half, tested on its second half (local fit)')
o=[]
for c,z in C.items():
    n=len(z.ry)//2;a,b=np.arange(n),np.arange(n,len(z.ry));r=[]
    for kind in('w4','bands'):
        X=rs(z.X,basis(z.R,kind));A=X[a];B_=nnls(A,z.ry[a])[0] if kind=='w4' else np.linalg.solve(A.T@A+.5*np.eye(A.shape[1]),A.T@z.ry[a]);r.append(sp(X[b]@B_,z.ry[b])-sp(rs(z.X,z.S['current'])[b],z.ry[b]))
    o.append(r)
o=np.array(o);print('   weights %+.3f [%+.3f,%+.3f] %d/%d'%summary(o[:,0]),'| bands %+.3f [%+.3f,%+.3f] %d/%d'%summary(o[:,1]))
print('3. Small single changes to the current score (exploratory, chosen after seeing the data)')
V={'35C=40 as in HCI':lambda R:mix(bd(R.rain,R0),bd(R['T'],[(-10,0),(10,40),(15,60),(20,90),(24,100),(30,70),(35,40),(40,0)]),bd(R.frac,S1),bd(R.w,W1),R),
'35C=20, 40C=0':lambda R:mix(bd(R.rain,R0),bd(R['T'],[(-10,0),(10,40),(15,60),(20,90),(24,100),(30,70),(35,20),(40,0)]),bd(R.frac,S1),bd(R.w,W1),R),
'10mm=20, 20mm=0':lambda R:mix(bd(R.rain,[(0,100),(1,85),(5,40),(10,20),(20,0)]),bd(R['T'],T1),bd(R.frac,S1),bd(R.w,W1),R),
'1mm=70':lambda R:mix(bd(R.rain,[(0,100),(1,70),(5,35),(10,0)]),bd(R['T'],T1),bd(R.frac,S1),bd(R.w,W1),R),
'wind from 10':lambda R:mix(bd(R.rain,R0),bd(R['T'],T1),bd(R.frac,S1),bd(R.w,[(10,100),(50,0)]),R),
'weights .30/.35/.20/.15':lambda R:mix(*sub(R),R,(.3,.35,.2,.15)),'weights .35/.35/.20/.10':lambda R:mix(*sub(R),R,(.35,.35,.2,.1)),
'no gust limit':lambda R:.4*bd(R.rain,R0)+.35*bd(R['T'],T1)+.15*bd(R.frac,S1)+.1*bd(R.w,W1),
'24h rain':lambda R:mix(bd(R.rain24,R0),bd(R['T'],T1),bd(R.frac,S1),bd(R.w,W1),R)}
for k,f in V.items():
    S={c:np.asarray(f(C[c].R),float) for c in C};d=[C[c].rho(S[c])-C[c].rho(C[c].S['current']) for c in C];print(f'   {k:26s} %+.3f [%+.3f,%+.3f] wins %d/%d'%summary(d),'| pairs %+.4f [%+.4f,%+.4f]'%summary([C[c].pick(S[c])-C[c].pick(C[c].S['current']) for c in C])[:3] if 0 else '| pairs %+.4f'%np.mean([C[c].pick(S[c])-C[c].pick(C[c].S['current']) for c in C]))
print('4. Why the earlier one-year test disagreed: same method as before (month dummies, raw score), by outcome')
def early(R,v,y): 
    X=np.column_stack([np.ones(len(R)),pd.get_dummies(R.wd).values[:,1:].astype(float),pd.get_dummies(R.m).values[:,1:].astype(float)]);return sp(v,rs(X,y))
for c in('zurich','melbourne','seattle'):
    z=C[c];R=z.R;yr=R.d.str[:4].values;print('  ',c,' '.join(f"{y}: draft {early(R[yr==y],z.S['draft'][yr==y],z.y[yr==y]):.2f} current {early(R[yr==y],z.S['current'][yr==y],z.y[yr==y]):.2f}" for y in sorted(set(yr)) if (yr==y).sum()>250))
f=load.soc('fremont.json');f=f[(f.h.astype(int)>=11)&(f.n>5)];W=load.weather('seattle');k=W.join(np.log(f.set_index('d').n).rename('y'),how='inner');orig=load.counts;load.counts=lambda c:np.log(f.set_index('d').n);R=load.table('seattle');load.counts=orig;z=City(R)
for nm,m in(('all days',np.ones(len(R),bool)),('weekdays',R.wd.values<5),('weekends',R.wd.values>=5)): i=np.where(m)[0];print(f"   Fremont Bridge bikes (commuter route), {nm}: draft {z.rho(z.S['draft'],i):.3f} current {z.rho(z.S['current'],i):.3f}")
z=C['seattle'];print('   Elliott Bay waterfront trail, weekdays/weekends:',[ (round(z.rho(z.S['draft'],i),3),round(z.rho(z.S['current'],i),3)) for i in (np.where(z.R.wd.values<5)[0],np.where(z.R.wd.values>=5)[0])])
