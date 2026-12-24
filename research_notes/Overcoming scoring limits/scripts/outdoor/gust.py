from ev import *
C=allcities();o=[]
for c,z in C.items():
    R=z.R;b=.4*bd(R.rain,R0)+.35*bd(R['T'],T1)+.15*bd(R.frac,S1)+.1*bd(R.w,W1);lim=bd(R.g,G);bite=(lim<b-1);
    X=rs(z.X,basis(R,'bands'));A=X;B_=np.linalg.solve(A.T@A+.5*np.eye(A.shape[1]),A.T@z.ry);e=z.ry-X@B_;q=bite.values if hasattr(bite,'values') else bite
    s=z.rho(np.asarray(b));gap=z.rho(np.asarray(np.minimum(b,bd(R.g,[(60,100),(90,10)]))))
    o.append((s,z.rho(z.S['current']),gap));m=e[q].mean() if q.sum() else np.nan;se=e[q].std()/np.sqrt(max(q.sum(),1))
    print(f"{c:10s} limit decides the score on {100*q.mean():4.1f}% of days (n={q.sum()}); turnout on them vs same rain/temp/sun/wind: {100*(np.exp(m)-1):+.0f}% ±{196*se:.0f} | rho no limit {s:.3f}, with {o[-1][1]:.3f}, limit 60-90 {gap:.3f}")
print(np.mean(o,axis=0).round(3))
