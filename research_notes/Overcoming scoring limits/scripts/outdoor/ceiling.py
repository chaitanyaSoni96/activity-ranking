from ev import *
import pickle
from sklearn.ensemble import HistGradientBoostingRegressor as G_
from sklearn.model_selection import GroupKFold
C=allcities();H=pickle.load(open(B+'half.pkl','rb'));F=['T','Tmean','ATmax','ATmean','rain','rain24','rh','rh5','frac','sunh','cloud','w','g','RH','RHmin','norm','L','wd','m']
print('city | current rho | locally trained flexible model, held-out weeks (rho, R2) | share of ALL day-to-day variance (calendar in) | counter agreement (halves) -> max rho')
O={}
for c,z in C.items():
    X=z.R[F].values;P=np.zeros(len(X));y=z.ry
    for tr,te in GroupKFold(8).split(X,y,z.wk//2):
        P[te]=np.mean([G_(max_iter=150,learning_rate=.05,max_leaf_nodes=8,min_samples_leaf=15,l2_regularization=5,random_state=s).fit(X[tr],y[tr]).predict(X[te]) for s in range(2)],axis=0)
    # linear basis fitted locally, held-out weeks
    Q=np.zeros(len(X));bb=rs(z.X,basis(z.R,'bands'))
    for tr,te in GroupKFold(8).split(X,y,z.wk//2): A=bb[tr];Q[te]=bb[te]@np.linalg.solve(A.T@A+.5*np.eye(A.shape[1]),A.T@y[tr])
    cv=1-y.var()/z.y.var();rel=''
    if c in H:
        a,b,_=H[c];
        k=pd.DataFrame({'a':a,'b':b});k.index=[q if isinstance(q,str) else q.strftime('%Y-%m-%d') for q in k.index];k=k.reindex(z.R.d.values);ok=k.notna().all(axis=1).values
        if ok.sum()>200: r=pc(rs(z.X[ok],k.a.values[ok]),rs(z.X[ok],k.b.values[ok]));r=2*r/(1+r) if r>0 else 0;rel=f'reliability {r:.2f} -> max rho about {np.sqrt(r):.2f}'
    O[c]=(sp(rs(z.X,z.S['current']),y),sp(P,y),sp(Q,y),1-((y-P)**2).mean()/y.var(),1-((y-Q)**2).mean()/y.var(),cv)
    print(f"{c:10s} {O[c][0]:.3f} | boosted {O[c][1]:.3f} R2={O[c][3]:.2f} ; local bands {O[c][2]:.3f} R2={O[c][4]:.2f} | calendar explains {cv:.0%} of raw variance | {rel}")
M=np.array(list(O.values()));print('mean      ',M.mean(axis=0).round(3))
b=M[:,[1,2]].max(axis=1);print('current as share of best local model rho: mean',(M[:,0]/b).mean().round(3),'range',(M[:,0]/b).min().round(2),(M[:,0]/b).max().round(2))
# best-day-of-week choice
print('\nEvery Monday-Sunday week with 7 usable days: the day the score puts first')
W4,_=loco(C,'w4');FB,_=loco(C,'bands');R={}
for c,z in C.items():
    S=dict(z.S);S['refit bands (LOCO)']=FB[c];S['refit weights (LOCO)']=W4[c];S['random day']=np.random.default_rng(0).random(len(z.ry));S['perfect']=z.ry;o={}
    G=[g.index.values for _,g in pd.DataFrame({'w':z.wk}).groupby('w') if len(g)==7]
    for k in('random day','draft','current','HCI','multiplicative','refit weights (LOCO)','refit bands (LOCO)','perfect'):
        v=S[k];t3=[];gain=[]
        for g in G:
            q=np.asarray(v)[g];i=np.argmax(q);rk=(z.ry[g]>z.ry[g][i]).sum();t3.append(rk<3);gain.append(z.ry[g][i]-z.ry[g].mean())
        o[k]=(np.mean(t3),(np.exp(np.mean(gain))-1)*100)
    R[c]=o
for k in R['zurich']: print(f"  {k:24s} in the week's top 3: {100*np.mean([R[c][k][0] for c in R]):.0f}%   turnout vs that week's average: {np.mean([R[c][k][1] for c in R]):+.0f}% (mean of cities)")
print('  weeks:',{c:sum(len(g)==7 for _,g in pd.DataFrame({'w':z.wk}).groupby('w')) for c,z in C.items()})
