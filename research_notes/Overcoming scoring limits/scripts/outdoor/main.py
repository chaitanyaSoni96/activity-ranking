from ev import *
C=allcities();rng=np.random.default_rng(0)
W4,ww=loco(C,'w4');FB,fb=loco(C,'bands')
for c in C: C[c].S['refit weights (LOCO)']=W4[c];C[c].S['refit bands (LOCO)']=FB[c]
names=list(next(iter(C.values())).S)
def tab(f,title):
    M=pd.DataFrame({c:{k:f(C[c],C[c].S[k]) for k in names} for c in C});print('\n==',title);print(M.assign(mean=M.mean(axis=1)).round(3).to_string())
    print('difference vs current: mean [95% t-interval over cities] wins/cities')
    for k in names:
        if k!='current': m,l,h,w,n=summary(M.loc[k]-M.loc['current']);print(f'   {k:28s} {m:+.3f} [{l:+.3f},{h:+.3f}] {w}/{n}')
    return M
M=tab(lambda z,v:z.rho(v),'rank correlation, all days (turnout and score both calendar-adjusted, month-by-month)')
tab(lambda z,v:z.rho(v,np.where(z.R.wd.values>=5)[0]),'rank correlation, weekend days only')
tab(lambda z,v:z.pick(v),'pairs within 6 days of each other: share ordered correctly (0.5 = coin toss)')
print('\nweek-block bootstrap of difference vs current, per city (all days)')
for k in('draft','HCI','refit weights (LOCO)','refit bands (LOCO)','relative T k=0.5','half avg half worst','mm+hours avg','sun .25 rain .30','feels-like max'):
    o=[]
    for c,z in C.items():
        a,b=rs(z.X,z.S[k]),rs(z.X,z.S['current']);u=np.unique(z.wk);ix={q:np.where(z.wk==q)[0] for q in u};D=[]
        for _ in range(200):
            i=np.concatenate([ix[q] for q in rng.choice(u,len(u))]);D.append(sp(a[i],z.ry[i])-sp(b[i],z.ry[i]))
        l,h=np.percentile(D,[2.5,97.5]);o.append(f"{c} {M.loc[k,c]-M.loc['current',c]:+.02f}[{l:+.02f},{h:+.02f}]"+('*' if l>0 or h<0 else ''))
    print(f'  {k}:',' '.join(o))
print('\nLOCO refit weights normalised rain/temp/sun/wind:');[print('  ',c,(w/w.sum()).round(2)) for c,w in ww.items()]
b=np.mean(list(fb.values()),axis=0);print('refit bands mean coef (sd units): T knots',dict(zip(KT,(b[:8]-b[:8].max()).round(2))),'rain 1,3,6,10:',b[8:12].round(2),'sun 0->1:',b[12].round(2),'wind per 10 above 20:',b[13].round(2))
