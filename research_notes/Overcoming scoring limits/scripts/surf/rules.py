import json,math,sys,os
WY='wind-year/data/'
def band(x,p):
    if x<=p[0][0]: return p[0][1]
    if x>=p[-1][0]: return p[-1][1]
    for (a,b),(c,e) in zip(p,p[1:]):
        if a<=x<=c: return b+(e-b)*(x-a)/(c-a)
H=[(.3,0),(.6,60),(1,100),(2,100),(3,50),(4,20),(5,0)];P=[(5,0),(8,60),(11,100)]
def score(h,p,w,eff=None):
    """current spec; eff = direction-adjusted wind (None = blind)"""
    e=w if eff is None else eff
    s=.5*band(h,H)+.3*band(p,P)+.2*band(e,[(10,100),(40,0)])
    s=min(s,band(h,H),band(w if eff is None else max(w,eff),[(25,100),(45,10)]))
    return min(s,25) if p<5.5 else s
def cosd(a): return math.cos(math.radians(a))
def day(wx,sea,facing,k=1/3,h0=8,h1=18):
    W={};S={}
    for t,w,d in zip(wx['time'],wx['wind_speed_10m'],wx['wind_direction_10m']):
        if w is None or d is None or not h0<=int(t[11:13])<=h1: continue
        r=W.setdefault(t[:10],dict(w=0,eff=0,d=None,on=0,n=0,av=0));c=cosd(d-facing) if facing is not None else 0
        if w>=r['w']: r['w']=w;r['d']=d;r['c']=c
        r['eff']=max(r['eff'],w*(1+k*c));r['on']+=w*c;r['n']+=1;r['av']+=w
    for i,t in enumerate(sea['time']):
        if not h0<=int(t[11:13])<=h1 or sea['wave_height'][i] is None or sea['wave_period'][i] is None: continue
        r=S.setdefault(t[:10],[[],[],0,0]);h=sea['wave_height'][i];r[0].append(h);r[1].append(sea['wave_period'][i])
        d=(sea.get('wave_direction') or [None]*len(sea['time']))[i]
        if d is not None: r[2]+=h*h*math.sin(math.radians(d));r[3]+=h*h*cosd(d)
    o={}
    for d in W:
        if d in S and W[d]['n']>=(9 if h0==8 and h1==18 else 2):
            s=S[d];q=W[d];o[d]=dict(q,h=sum(s[0])/len(s[0]),p=sum(s[1])/len(s[1]),wd=math.degrees(math.atan2(s[2],s[3]))%360 if s[2] or s[3] else None,on=q['on']/q['n'],av=q['av']/q['n'])
    return o
