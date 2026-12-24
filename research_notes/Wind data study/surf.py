import sys,math;0
from lib import *
F={'newquay':300,'biarritz':290,'santacruz':190,'bondi':130} # approx seaward bearing of main beaches (my estimate)
A=[]
for n,sea in F.items():
    W=wx(n);H=json.load(open(D+f'sea_{n}.json'))['hourly'];S={}
    for i,t in enumerate(H['time']):
        if 8<=int(t[11:13])<=18 and H['wave_height'][i]: S.setdefault(t[:10],[]).append((H['wind_wave_height'][i] or 0,H['swell_wave_height'][i] or 0,H['wave_height'][i]))
    R=[]
    for d in W:
        if d in S:
            ch=sum(a*a/max(.01,a*a+b*b) for a,b,_ in S[d])/len(S[d]);w,ang=max(W[d]['dirs'])
            c=math.cos(math.radians(ang-sea));R.append((W[d]['w'],W[d]['g'],ch,'on' if c>.5 else 'off' if c<-.5 else 'cross',W[d]['w24'],W[d]['g24']))
    A+=R;ch=[r[2] for r in R]
    print(f"{n}: n={len(R)} spearman with chop share: wind {spear([r[0] for r in R],ch):.2f} gust {spear([r[1] for r in R],ch):.2f} | full-day wind {spear([r[4] for r in R],ch):.2f} gust {spear([r[5] for r in R],ch):.2f}")
print('pooled chop share of wave energy (median), by sustained wind and direction; n in brackets')
for lo,hi in((0,10),(10,15),(15,20),(20,25),(25,30),(30,40),(40,99)):
    print(f"  {lo}-{hi}:",*[f"{k} {median(x):.2f} ({len(x)})" if (x:=[r[2] for r in A if lo<=r[0]<hi and (k=='all' or r[3]==k)]) else f"{k} -" for k in('all','off','cross','on')])
print('pooled by gust')
for lo,hi in((0,20),(20,30),(30,40),(40,50),(50,60),(60,80),(80,200)):
    x=[r for r in A if lo<=r[1]<hi]
    if x: print(f"  {lo}-{hi}: n={len(x)} chop {median(r[2] for r in x):.2f} median wind {median(r[0] for r in x):.0f} | draft surf wind subscore {median(max(0,min(100,(40-r[0])/30*100)) for r in x):.0f}")
x=[r for r in A if r[1]>=60];print('gust>=60 days:',len(x),'of which sustained<30:',sum(r[0]<30 for r in x),' <40:',sum(r[0]<40 for r in x))
