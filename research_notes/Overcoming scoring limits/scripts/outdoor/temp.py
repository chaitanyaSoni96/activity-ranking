from ev import *
C=allcities();rng=np.random.default_rng(2);walk=['zurich','dublin','nyc','melbourne','brisbane'];cool={}
def curve(z,ix=None):
    R=z.R;T=np.clip(R['T'].values,-10,40);r=np.log1p(R.rain.values);K=np.arange(-5,41,5);H=np.column_stack([np.maximum(0,1-abs(T-k)/5) for k in K]);use=H.sum(axis=0)>12;oth=np.column_stack([r,R.frac,np.maximum(0,R.w-20),(R.rain>=1)*1.])
    X=rs(z.X,np.hstack([H[:,use],oth]));y=z.ry;ix=np.arange(len(y)) if ix is None else ix;A=X[ix];n=use.sum();D=np.zeros((n-2,A.shape[1]));
    for i in range(n-2): D[i,i:i+3]=[1,-2,1]
    b=np.linalg.solve(A.T@A+15*D.T@D+.01*np.eye(A.shape[1]),A.T@y[ix])[:n];return K[use],b
print('Temperature at which turnout peaks, other factors and month held fixed [95% week bootstrap]')
P=[]
for c,z in C.items():
    K,b=curve(z);g=np.arange(K[0],K[-1]+.1,.5);opt=g[np.argmax(np.interp(g,K,b))];u=np.unique(z.wk);ix={q:np.where(z.wk==q)[0] for q in u};O=[]
    for _ in range(150):
        i=np.concatenate([ix[q] for q in rng.choice(u,len(u))]);k,bb=curve(z,i);O.append(g[np.argmax(np.interp(g,k,bb))])
    m=z.R['T'].mean();h=np.percentile(z.R['T'],95);l,hh=np.percentile(O,[2.5,97.5]);P.append((c,m,h,opt,np.var(O)));e=np.exp(b-b.max())-1
    print(f"  {c:10s} mean Tmax {m:4.1f} p95 {h:4.1f} | peak {opt:4.1f} [{l:.0f},{hh:.0f}]{' (at the hot end of its data)' if opt>=K[-1] else ''} | turnout vs peak:",' '.join(f"{k}C:{100*q:+.0f}%" for k,q in zip(K,e)))
m=np.array([p[1] for p in P]);o=np.array([p[3] for p in P]);
def sl(i): return np.polyfit(m[i],o[i],1)[0]
bs=[sl(i) for i in (rng.integers(0,len(m),len(m)) for _ in range(2000)) if len(set(i))>3];print('  slope of peak on city mean Tmax: %.2f C per C, city bootstrap [%.2f,%.2f]'%(sl(np.arange(len(m))),*np.percentile(bs,[2.5,97.5])))
print('\nRelative rule: judge T - k*(normal max for the date - 20). Rank correlation by k')
ks=[0,.1,.2,.3,.4,.5,.6,.8,1.];M=pd.DataFrame({c:{k:z.rho(mix(bd(z.R.rain,R0),bd(z.R['T']-k*(z.R.norm-20),T1),bd(z.R.frac,S1),bd(z.R.w,W1),z.R)) for k in ks} for c,z in C.items()});print(M.assign(mean=M.mean(axis=1),walk=M[walk].mean(axis=1)).round(3).to_string())
d=[M.loc[M.drop(columns=c).mean(axis=1).idxmax(),c]-M.loc[0,c] for c in M];print('  LOCO-chosen k: gain %+.3f [%+.3f,%+.3f] wins %d/%d; chosen'%summary(d),[M.drop(columns=c).mean(axis=1).idxmax() for c in M])
print('  best k per city:',M.idxmax().to_dict())
print('\nSame absolute temperature, different season: turnout change per +5C, within month (cool half vs warm half of the year)')
for lo,hi in((5,15),(12,20),(20,28),(28,38)):
    out=[]
    for c,z in C.items():
        R=z.R;mid=np.median(R.norm);r=[]
        for s in(R.norm.values<mid,R.norm.values>=mid):
            q=s&(R['T'].values>=lo)&(R['T'].values<hi)
            if q.sum()<60: r.append(None);continue
            X=np.column_stack([z.X[q],R['T'].values[q]/5,np.log1p(R.rain.values[q]),R.frac.values[q]]);X=X[:,X.std(axis=0)+(X.mean(axis=0)!=0)>0];X=np.column_stack([z.X[q],np.log1p(R.rain.values[q]),R.frac.values[q]]);a=rs(X,R['T'].values[q]/5);b=rs(X,z.y[q]);be=(a@b)/(a@a);se=np.sqrt(((b-be*a)**2).sum()/(q.sum()-20)/(a@a));r.append((be,se))
        if r[0] and r[1]: out.append(f"{c} cool {100*r[0][0]:+.0f}±{196*r[0][1]:.0f} warm {100*r[1][0]:+.0f}±{196*r[1][1]:.0f}")
    print(f'  {lo}-{hi}C:',' | '.join(out))
