# snowmaking memory: hours with wet-bulb <= -2 C in the previous 30 days at mid elevation
import json,math,datetime as dt
from areas import B
def wb(T,R): return T*math.atan(.151977*(R+8.313659)**.5)+math.atan(T+R)-math.atan(R-1.676331)+.00391838*R**1.5*math.atan(.023101*R)-4.686035
for n in('mayrhofen','saalbach'):
    H=json.load(open(B+f'om/season_{n}.json'))['hourly'];D={}
    for t,T,R in zip(H['time'],H['temperature_2m'],H['relative_humidity_2m']):
        if T is not None and R is not None: x=D.setdefault(t[:10],[0,0]);x[0]+=wb(T,R)<=-2;x[1]+=T<=-3
    ds=sorted(D)
    for i,lab in((0,'wet-bulb<=-2'),(1,'air T<=-3')):
        c={d:sum(D[e][i] for e in ds[max(0,k-30):k]) for k,d in enumerate(ds)}
        for h in(48,72,120):
            on=[d for d in ds if c[d]>=h];core=[d for d in ds if '2025-12-15'<=d<='2026-03-31'];off=[d for d in ds if d>='2026-05-15']
            print(f"{n} {lab} >= {h} h in 30 d: first {on[0] if on else None} last {on[-1] if on else None}; 15 Dec-31 Mar covered {100*sum(c[d]>=h for d in core)/len(core):.0f}%; after 15 May {sum(c[d]>=h for d in off)} days")
