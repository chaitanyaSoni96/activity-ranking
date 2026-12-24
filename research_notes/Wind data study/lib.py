import json,csv,datetime as dt
from statistics import median
D='data/'
def wx(n):
    "per local date: full-day and 08-18 maxima of wind/gust, plus daytime weather"
    H=json.load(open(D+f'wx_{n}.json'))['hourly'];o={}
    for i,t in enumerate(H['time']):
        r=o.setdefault(t[:10],dict(w24=0,g24=0,w=0,g=0,T=-99,rain=0,sun=0,snow=0,storm=0,h=0,dirs=[]))
        w,g=H['wind_speed_10m'][i],H['wind_gusts_10m'][i]
        if w is None or g is None: continue
        r['w24']=max(r['w24'],w);r['g24']=max(r['g24'],g);r['snow']=max(r['snow'],H['snow_depth'][i] or 0)
        if 8<=int(t[11:13])<=18:
            r['h']+=1;r['w']=max(r['w'],w);r['g']=max(r['g'],g);r['T']=max(r['T'],H['temperature_2m'][i])
            r['rain']+=H['precipitation'][i] or 0;r['sun']+=(H['sunshine_duration'][i] or 0)/3600
            r['storm']|=95<=(H['weather_code'][i] or 0)<=99;r['dirs'].append((w,H['wind_direction_10m'][i]))
    return {k:v for k,v in o.items() if v['h']>=9}
def rank(x):
    s=sorted(range(len(x)),key=lambda i:x[i]);r=[0]*len(x);i=0
    while i<len(s):
        j=i
        while j+1<len(s) and x[s[j+1]]==x[s[i]]: j+=1
        for k in range(i,j+1): r[s[k]]=(i+j)/2
        i=j+1
    return r
def pear(a,b):
    ma,mb=sum(a)/len(a),sum(b)/len(b);c=sum((x-ma)*(y-mb) for x,y in zip(a,b))
    return c/((sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))**.5 or 1)
def spear(a,b): return pear(rank(a),rank(b))
def auc(x,y):
    r=rank(x);p=sum(y);n=len(y)-p
    return (sum(q for q,b in zip(r,y) if b)-p*(p-1)/2)/(p*n) if p and n else float('nan')
