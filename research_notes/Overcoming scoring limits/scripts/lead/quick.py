# same requests, but fail fast on a stalled handshake and retry
import sys,os,json,subprocess,time,datetime as dt
from concurrent.futures import ThreadPoolExecutor
from pull_lead import J as A,url,a7,o7,S
J={k:v for k,v in A.items() if k.startswith('prev_')}
hh='https://historical-forecast-api.open-meteo.com/v1/forecast?'
sw=('46.8043,46.0207,46.82','9.8372,7.7491,8.401');us=('47.6062,41.8781,40.7128,39.3280,36.9741','-122.3321,-87.6298,-74.0060,-120.1833,-122.0308')
G={}
for y in(2021,2022,2023,2024): G[f'sw_{y}']=hh+f'latitude={sw[0]}&longitude={sw[1]}&timezone=auto&start_date={y}-11-01&end_date={y+1}-04-30&hourly=wind_speed_700hPa,wind_speed_10m,wind_gusts_10m'
for y in(2024,2023,2022): G[f'us_{y}']=hh+f'latitude={us[0]}&longitude={us[1]}&timezone=auto&start_date={y}-12-24&end_date={y+1}-12-23&hourly=wind_speed_10m,wind_gusts_10m'
d=dt.date(2026,4,3)
while d<=dt.date(2026,12,15):
    if d.month in(4,10,11,12): G[f'u7_{d}']=url(S,latitude=a7,longitude=o7,timezone='GMT',forecast_days=8,run=f'{d}T00:00',models='best_match',hourly='wind_speed_700hPa')
    d+=dt.timedelta(4)
order=[k for i in(0,2,3,1) for k in J if k.endswith(f'_{i}')]
def f(k):
    p=f'data/{k}.json';u={**J,**G}[k]
    if os.path.exists(p): return
    for t in range(40):
        r=subprocess.run(['curl','-s','--compressed','--connect-timeout','6','-m','75','-o',p+'.tmp','-w','%{http_code}',u],capture_output=True,text=True).stdout
        if r=='200':
            try: json.load(open(p+'.tmp'));os.replace(p+'.tmp',p);print(k,'ok try',t+1,flush=True);return
            except Exception: pass
        time.sleep(3)
    print(k,'FAIL',r,flush=True)
ks={'prev':order,'g':sorted(G,key=lambda k:(k[:3]!='u7_',k[:2]!='us'))}[sys.argv[1]]
with ThreadPoolExecutor(int(sys.argv[2])) as p: list(p.map(f,ks))
