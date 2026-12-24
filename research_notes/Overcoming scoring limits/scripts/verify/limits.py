import json,math,urllib.request,time
from concurrent.futures import ThreadPoolExecutor
def get(u):
    for t in range(4):
        try: return json.load(urllib.request.urlopen(u,timeout=12))
        except Exception as e: err=repr(e)[:120];time.sleep(2)
    return {'error':err}
F="https://api.open-meteo.com/v1/forecast?timezone=auto&forecast_days=7"
def snow(j):
    n,a,o,el=j;d=get(F+f"&latitude={a}&longitude={o}&daily=snowfall_sum&hourly=snow_depth"+(f"&elevation={el}" if el else ''))
    if 'error' in d: return n,d['error']
    m={}
    for t,v in zip(d['hourly']['time'],d['hourly']['snow_depth']): m.setdefault(t[:10],[]).append(v if v is not None else -1)
    return n,'grid elev',d['elevation'],'depth cm',[round(100*max(v)) for v in m.values()],'new snow cm',d['daily']['snowfall_sum']
def coast(j):
    n,a,o,ref=j;P=[(r,b) for r in(1,2,4,6,8) for b in range(0,360,18)];la=[];lo=[]
    for r,b in P:
        la.append(round(a+r/111.2*math.cos(math.radians(b)),4));lo.append(round(o+r/(111.2*math.cos(math.radians(a)))*math.sin(math.radians(b)),4))
    d=get("https://api.open-meteo.com/v1/elevation?latitude="+','.join(map(str,la))+"&longitude="+','.join(map(str,lo)))
    if 'error' in d: return n,d['error']
    s=[b for (r,b),e in zip(P,d['elevation']) if e is not None and e<=0]
    if not s: return n,'no sea found','known',ref
    x=sum(math.cos(math.radians(b)) for b in s);y=sum(math.sin(math.radians(b)) for b in s)
    return n,'sea points',len(s),'faces',round(math.degrees(math.atan2(y,x))%360),'agreement',round(math.hypot(x,y)/len(s),2),'approx known',ref
with ThreadPoolExecutor(2) as p:
    for r in p.map(snow,[('Mayrhofen town',47.1667,11.8667,None),('Mayrhofen at 2000 m',47.1667,11.8667,2000),('Kitzbuehel town',47.4464,12.3922,None)]): print(*r)
    for r in p.map(coast,[('Newquay',50.4155,-5.0732,300),('Biarritz',43.4832,-1.5586,290),('Bondi',-33.8915,151.2767,130),('Barcelona',41.3851,2.1734,130),('Tel Aviv',32.0853,34.7818,290),('Madrid',40.4168,-3.7038,'inland')]): print(*r)
