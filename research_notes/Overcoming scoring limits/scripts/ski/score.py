import json,os,statistics as st
from areas import T,pick,B
from wind import interp
def band(x,P):
    if x<=P[0][0]: return P[0][1]
    for (a,b),(c,d) in zip(P,P[1:]):
        if x<=c: return b+(d-b)*(x-a)/(c-a)
    return P[-1][1]
def days(k):
    H=json.load(open(B+f'om/{k}.json'))['hourly'];o={}
    for i,t in enumerate(H['time']):
        r=o.setdefault(t[:10],dict(d=[],T=[],s=0,sun=0,w=0,g=0,lv={}))
        for f,q in(('d','snow_depth'),('T','temperature_2m')):
            v=H[q][i]
            if v is not None: r[f].append(v)
        r['s']+=H['snowfall'][i] or 0; r['sun']+=(H['sunshine_duration'][i] or 0)/3600
        if 8<=int(t[11:13])<=18:
            r['w']=max(r['w'],H['wind_speed_10m'][i] or 0);r['g']=max(r['g'],H['wind_gusts_10m'][i] or 0,r['w'])
            for p in(925,850,800,700,600):
                v=H[f'wind_speed_{p}hPa'][i]
                if v is not None: r['lv'][p]=max(r['lv'].get(p,0),v)
    return {k:v for k,v in o.items() if v['d'] and v['T']}
def score(r,cap):
    d=max(r['d'])
    s=.35*band(d,[(.05,0),(.3,60),(.5,85),(.7,100)])+.2*band(max(r['T']),[(-30,0),(-20,30),(-10,100),(3,100),(10,30),(15,0)])+.15*band(r['s'],[(0,60),(10,100),(20,100),(40,60)])+.15*band(r['w'],[(15,100),(40,0)])+.15*band(r['sun'],[(0,30),(5,100)])
    return min(s,band(d,[(.05,0),(.15,100)]),cap)
def capt(r,e): return band(r['lv'][700],[(50,100),(70,10)]) if e>=900 and 700 in r['lv'] else band(r['g'],[(50,100),(80,10)])
def capl(r,h): return band(interp(r['lv'],h),[(50,100),(70,10)]) if r['lv'] else band(r['g'],[(50,100),(80,10)])
Z=lambda D,f:round(100*sum(f(r)<=.5 for r in D.values())/len(D))
M=lambda D,f:round(st.median(f(r) for r in D.values()))
def adj(D,dh):
    for r in D.values(): r['T']=[t+.0065*dh for t in r['T']]
    return D
if __name__=='__main__':
  tot=[[],[]]
  print('resort | %score0 | median depth cm | median score || configs: town ; town@mid ; area@mid ; town@top ; area@top (temp shifted back to mid) | wind-cap<50 %: today / 700 / level@top / gust@top')
  for n,(a,o,e) in T.items():
    d,x=pick(a,o);top=x['max'];mid=(x['min']+top)/2
    for y in('','24'):
        R=[];C=[]
        for s in('_town','_tmid','_area','_ttop','_atop'):
            k=n+s+y
            if not os.path.exists(B+f'om/{k}.json'): R.append('-');continue
            D=days(k)
            if s[-3:]=='top': adj(D,top-mid)
            f=(lambda r:score(r,capt(r,e))) if s=='_town' else (lambda r:score(r,capl(r,top)))
            R.append(f"{Z(D,f)}% {100*st.median(max(r['d']) for r in D.values()):.0f}cm {M(D,f)}")
            w=lambda c:round(100*sum(c(r)<50 for r in D.values())/len(D))
            if s=='_town': C=[w(lambda r:capt(r,e)),w(lambda r:band(r['lv'].get(700,0),[(50,100),(70,10)]))]
            if s=='_atop': C+=[w(lambda r:capl(r,top)),w(lambda r:band(r['g'],[(50,100),(80,10)]))]
        if C: print(f"{n+y:12}{e:5}->{mid:.0f}/{top:.0f} | "+' ; '.join(R)+f" | {C}")
