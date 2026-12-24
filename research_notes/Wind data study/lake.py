import json
def band(x,p):
    if x<=p[0][0]: return p[0][1]
    if x>=p[-1][0]: return p[-1][1]
    for (a,b),(c,e) in zip(p,p[1:]):
        if a<=x<=c: return b+(e-b)*(x-a)/(c-a)
for n in 'chicago toronto cleveland newquay biarritz santacruz bondi barcelona telaviv'.split():
    d=json.load(open(f'data/lake_{n}.json')).get('daily',{});R=[(h,p) for h,p in zip(d['wave_height_max'],d['wave_period_max']) if h is not None and p is not None]
    if not R: print(n,'no data');continue
    P=sorted(p for _,p in R);N=len(R)
    s=[.5*band(h,[(.3,0),(.6,100),(2.5,100),(4,20)])+.3*band(p,[(5,0),(8,60),(12,100)])+20 for h,p in R] # calm wind assumed
    sh=[v for v,(h,p) in zip(s,R) if p<6]
    print(f"{n}: n={N} period p10/50/90 {P[N//10]:.1f}/{P[N//2]:.1f}/{P[9*N//10]:.1f} | days period<6s {100*sum(p<6 for p in P)/N:.0f}% <5s {100*sum(p<5 for p in P)/N:.0f}% <7s {100*sum(p<7 for p in P)/N:.0f}% | uncapped draft score on <6s days: max {max(sh or [0]):.0f}, >=50 on {sum(v>=50 for v in sh)} days")
