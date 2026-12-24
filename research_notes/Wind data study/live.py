import json,urllib.request,time
from concurrent.futures import ThreadPoolExecutor
def get(u):
    for t in range(3):
        try: return json.load(urllib.request.urlopen(u,timeout=14))
        except urllib.error.HTTPError as e: return {'error':f'{e.code} '+e.read().decode()[:200]}
        except Exception as e: err=repr(e)[:100]; time.sleep(1)
    return {'error':err}
P={'Chamonix':(45.9237,6.8694),'St Anton':(47.1297,10.2682),'Whistler':(50.1163,-122.9574),'Aspen':(39.1911,-106.8175),'Niseko':(42.8048,140.6874),'Are':(63.3990,13.0815)}
def live(n):
    a,o=P[n];d=get(f"https://api.open-meteo.com/v1/forecast?latitude={a}&longitude={o}&timezone=auto&forecast_days=7&hourly=wind_speed_700hPa,geopotential_height_700hPa,wind_gusts_10m")
    if 'error' in d: return n,d['error']
    h=d['hourly'];m={}
    for t,v in zip(h['time'],h['wind_speed_700hPa']):
        if 8<=int(t[11:13])<=18: m.setdefault(t[:10],[]).append(v)
    z=[x for x in h['geopotential_height_700hPa'] if x]
    return n,'nulls',sum(v is None for v in h['wind_speed_700hPa']),'height',round(min(z)),round(max(z)),'daily',[round(max([x for x in v if x is not None] or [-1])) for v in m.values()]
def lead(_):
    v=','.join('wind_speed_700hPa'+s for s in('','_previous_day3','_previous_day5'))
    return 'LEAD',str(get(f"https://previous-runs-api.open-meteo.com/v1/forecast?latitude=46.82&longitude=8.401&start_date=2026-01-01&end_date=2026-01-10&hourly={v}"))[:400]
def lead10(_):
    d=get("https://previous-runs-api.open-meteo.com/v1/forecast?latitude=46.82&longitude=8.401&start_date=2026-01-01&end_date=2026-04-30&timezone=auto&hourly="+','.join('wind_speed_700hPa'+s for s in('','_previous_day1','_previous_day3','_previous_day5')))
    if 'error' in d: return 'LEAD-LONG',d['error']
    return 'LEAD-LONG',{k:sum(x is not None for x in v) for k,v in d['hourly'].items() if k!='time'}
with ThreadPoolExecutor(4) as p:
    J=[p.submit(live,n) for n in P]+[p.submit(lead,0),p.submit(lead10,0)]
    for j in J: print(*j.result())
