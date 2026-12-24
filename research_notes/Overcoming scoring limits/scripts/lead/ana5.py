# same days: how well do free signals rank outdoor score error compared with the ensemble?
from ana import *
from lib import spear
P=['zurich','chicago','melbourne','davos','newquay','bondi'];C={n:scores(n) for n in P}
for k in(4,6):
    R=[]
    for n in P:
        h=json.load(open(D+f'ens_{n}.json'))['hourly'];l=f'_previous_day{k}';o={}
        X,S=C[n]
        for i,t in enumerate(h['time']):
            if 8<=int(t[11:13])<=18: o.setdefault(t[:10],[]).append(i)
        for d,ix in o.items():
            if d not in X[k] or d not in X[0] or d not in X[k+1]: continue
            m=lambda v:[h[v+l][i] for i in ix]
            if None in m('temperature_2m_spread')+m('precipitation_spread')+m('wind_speed_10m_spread'): continue
            r=X[k][d];dl=daylight(LAT[n],d);sT,sP,sW=np.mean(m('temperature_2m_spread')),sum(m('precipitation_spread')),np.mean(m('wind_speed_10m_spread'))
            alt=[outdoor(dict(r,T=r['T']+u*sT,rain=max(0,r['rain']+v*sP),w=max(0,r['w']+z*sW)),dl) for u in(-1,1) for v in(-1,1) for z in(-1,1)]
            fx=[outdoor(dict(r,T=r['T']+u*2,rain=max(0,r['rain']+v)),dl) for u in(-1,1) for v in(-2,2)]
            R.append((abs(S[k][d]['outdoor']-S[0][d]['outdoor']),max(alt)-min(alt),r['rain'],max(fx)-min(fx),abs(S[k][d]['outdoor']-S[k+1][d]['outdoor'])))
    e=[r[0] for r in R];print('lead',k,'n',len(R),{nm:round(spear([r[i] for r in R],e),2) for i,nm in((1,'ensemble spread in score'),(2,'forecast rain'),(3,'fixed +-2C,+-2mm nudge'),(4,'change since yesterday'))},'| wet (>=0.1mm) mean err %.1f (n=%d) dry %.1f (n=%d)'%(np.mean([r[0] for r in R if r[2]>=.1]),sum(r[2]>=.1 for r in R),np.mean([r[0] for r in R if r[2]<.1]),sum(r[2]<.1 for r in R)))
