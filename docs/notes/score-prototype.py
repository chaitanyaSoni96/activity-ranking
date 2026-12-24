import json,urllib.request,sys
lat,lon=sys.argv[1],sys.argv[2]
d=json.load(urllib.request.urlopen(f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&timezone=auto&forecast_days=7&daily=weather_code,temperature_2m_max,precipitation_sum,snowfall_sum,wind_speed_10m_max,sunshine_duration&hourly=snow_depth",timeout=20))
def band(x,pts):
    if x<=pts[0][0]: return pts[0][1]
    if x>=pts[-1][0]: return pts[-1][1]
    for (a,b),(c,e) in zip(pts,pts[1:]):
        if a<=x<=c: return b+(e-b)*(x-a)/(c-a)
D=d['daily'];H=d['hourly']
sd={}
for t,v in zip(H['time'],H['snow_depth']): sd[t[:10]]=max(sd.get(t[:10],0),v or 0)
ski=[];out=[];ind=[]
for i,day in enumerate(D['time']):
    dep=sd[day];sf=D['snowfall_sum'][i];tm=D['temperature_2m_max'][i];w=D['wind_speed_10m_max'][i];sun=D['sunshine_duration'][i]/3600;p=D['precipitation_sum'][i];wc=D['weather_code'][i]
    s=0 if dep<0.05 and sf<1 else .35*band(dep,[(0.05,0),(0.5,100)])+.2*band(sf,[(0,40),(5,100),(20,100),(40,60)])+.2*band(tm,[(-20,30),(-10,100),(0,100),(5,40),(10,0)])+.15*band(w,[(20,100),(50,0)])+.1*band(sun,[(0,50),(6,100)])
    o=.3*band(p,[(0,100),(1,85),(5,40),(10,0)])+.25*band(tm,[(0,0),(15,100),(25,100),(35,0)])+.2*band(w,[(20,100),(50,0)])+.25*band(sun,[(0,30),(8,100)])
    if 95<=wc<=99: o=min(o,20)
    ski.append(round(s));out.append(round(o));ind.append(round(40+.6*(100-o)))
top=lambda a:round(sum(sorted(a)[-3:])/3)
print('elev',d.get('elevation'),'ski',ski,top(ski),'out',out,top(out),'ind',ind,top(ind))
