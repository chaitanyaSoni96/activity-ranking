from ana import *
def dm(M,v,l):
    o={}
    for t,x in zip(M['time'],M[v+l]):
        if 8<=int(t[11:13])<=18 and x is not None: o.setdefault(t[:10],[]).append(x)
    return {d:sum(v)/len(v) for d,v in o.items() if len(v)>=9}
for n in('newquay','biarritz','bondi'):
    M=json.load(open(D+f'mar_{n}.json'))['hourly'];H0,P0=dm(M,'wave_height',''),dm(M,'wave_period','')
    for k in(1,3,5,6,7):
        H,Q=dm(M,'wave_height',L[k]),dm(M,'wave_period',L[k]);d=[x for x in H if x in H0 and x in Q and x in P0]
        a=np.array([H[x] for x in d]);b=np.array([H0[x] for x in d]);p=np.array([Q[x]-P0[x] for x in d])
        s=np.array([surf(H[x],Q[x],10,False)-surf(H0[x],P0[x],10,False) for x in d])
        print(f"{n} lead {k}: n={len(d)} height MAE {abs(a-b).mean():.2f} m ({100*abs(a-b).mean()/b.mean():.0f}%) scatter index {100*(a-b).std()/b.mean():.0f}% bias {(a-b).mean():+.2f} | period MAE {abs(p).mean():.2f}s | calm-wind surf score MAE {abs(s).mean():.1f}")
