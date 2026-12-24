import json,urllib.request,time,sys,os,datetime as dt
from concurrent.futures import ThreadPoolExecutor
P={'zurich':(47.3769,8.5417),'chicago':(41.8781,-87.6298),'melbourne':(-37.8136,144.9631),'davos':(46.8043,9.8372),'engelberg':(46.82,8.401),'truckee':(39.328,-120.1833),'newquay':(50.4155,-5.0732),'biarritz':(43.4832,-1.5586),'bondi':(-33.8915,151.2767)}
V=['temperature_2m','precipitation','snowfall','sunshine_duration','wind_speed_10m','wind_gusts_10m','weather_code','cape']
L=['']+[f'_previous_day{k}' for k in range(1,8)]
J={}
def url(h,**q): return h+'?'+'&'.join(f'{k}={v}' for k,v in q.items())
for i,(s,e) in enumerate((('2025-12-24','2026-03-23'),('2026-03-24','2026-06-23'),('2026-06-24','2026-09-22'),('2026-09-23','2026-12-22'))):
    for n,(a,o) in P.items(): J[f'prev_{n}_{i}']=url('https://previous-runs-api.open-meteo.com/v1/forecast',latitude=a,longitude=o,timezone='auto',start_date=s,end_date=e,hourly=','.join(v+l for v in V for l in L))
for n in('newquay','biarritz','bondi'):
    a,o=P[n];J[f'mar_{n}']=url('https://marine-api.open-meteo.com/v1/marine',latitude=a,longitude=o,timezone='auto',start_date='2025-12-24',end_date='2026-12-22',hourly=','.join(v+l for v in('wave_height','wave_period') for l in L))
la=','.join(str(P[n][0]) for n in('davos','engelberg','truckee'));lo=','.join(str(P[n][1]) for n in('davos','engelberg','truckee'))
S='https://single-runs-api.open-meteo.com/v1/forecast'
d=dt.date(2025,12,1)
while d<=dt.date(2026,4,15): J[f'ifs_{d}']=url(S,latitude=la,longitude=lo,timezone='GMT',forecast_days=8,run=f'{d}T00:00',models='ecmwf_ifs',hourly='snow_depth,temperature_2m,wind_speed_10m,snowfall,sunshine_duration');d+=dt.timedelta(4)
a7='46.8043,46.0207,46.82';o7='9.8372,7.7491,8.401'
d=dt.date(2026,4,3)
while d<=dt.date(2026,12,15):
    if d.month in(4,10,11,12): J[f'u7_{d}']=url(S,latitude=a7,longitude=o7,timezone='GMT',forecast_days=8,run=f'{d}T00:00',models='best_match',hourly='wind_speed_700hPa')
    d+=dt.timedelta(2)
EV=['temperature_2m','precipitation','wind_speed_10m','sunshine_duration']
for n in('zurich','chicago','davos','newquay','bondi','melbourne'):
    a,o=P[n];J[f'ens_{n}']=url('https://ensemble-api.open-meteo.com/v1/ensemble',latitude=a,longitude=o,timezone='auto',start_date='2026-09-24',end_date='2026-12-22',models='ecmwf_ifs025_ensemble_mean',hourly=','.join(f'{v}{s}{l}' for v in EV for s in('','_spread') for l in('','_previous_day2','_previous_day4','_previous_day6')))
def f(k):
    p=f'data/{k}.json'
    if os.path.exists(p): return k,'have'
    for t in range(8):
        try:
            b=urllib.request.urlopen(J[k],timeout=40).read();json.loads(b);open(p,'wb').write(b);return k,len(b)
        except urllib.error.HTTPError as e:
            er=e.read().decode()[:160]
            if e.code==400: break
            time.sleep(5+4*t)
        except Exception as e: er=repr(e)[:100];time.sleep(2)
    return k,'FAIL '+er
if __name__=='__main__':
    print(len(J),'jobs',flush=True)
    with ThreadPoolExecutor(2) as p:
        list(p.map(lambda k:print(*f(k),flush=True),[k for k in J if k.startswith(tuple(sys.argv[1:]) or '')]))
