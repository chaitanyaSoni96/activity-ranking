from ev import *
C=allcities();new=['dublin','seattle','brisbane'];old=[c for c in C if c not in new];rng=np.random.default_rng(1)
A=[];Y=[]
for o in old:
    z=C[o];F=rs(z.X,basis(z.R,'bands'));y=z.ry/z.ry.std();k=1/np.sqrt(len(y));A.append(F*k);Y.append(y*k)
A=np.vstack(A);b=np.linalg.solve(A.T@A+.002*np.eye(A.shape[1]),A.T@np.concatenate(Y))
print('Frozen candidates on the 3 cities whose weather was not downloaded when they were chosen')
for c in new:
    z=C[c];r,t,s,w=sub(z.R);z.S['weights .30/.35/.20/.15']=mix(r,t,s,w,z.R,(.30,.35,.20,.15));z.S['bands refit on 7']=basis(z.R,'bands')@b*100
    u=np.unique(z.wk);ix={q:np.where(z.wk==q)[0] for q in u};cur=rs(z.X,z.S['current']);print(' ',c,'current rho=%.3f pick=%.3f'%(z.rho(z.S['current']),z.pick(z.S['current'])))
    for k in('draft','HCI','weights .30/.35/.20/.15','multiplicative','relative T k=0.3','bands refit on 7'):
        a=rs(z.X,z.S[k]);D=[]
        for _ in range(300): i=np.concatenate([ix[q] for q in rng.choice(u,len(u))]);D.append(sp(a[i],z.ry[i])-sp(cur[i],z.ry[i]))
        l,h=np.percentile(D,[2.5,97.5]);print(f"     {k:26s} rho={sp(a,z.ry):.3f} diff={sp(a,z.ry)-sp(cur,z.ry):+.3f} [{l:+.3f},{h:+.3f}] pick={z.pick(z.S[k]):.3f}")
