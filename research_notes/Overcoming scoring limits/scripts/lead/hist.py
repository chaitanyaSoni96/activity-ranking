# multi-year pulls: 700 hPa + surface wind for Swiss towns; surface gust for US cities; + NWS warnings
import json,urllib.request,time,os,sys
from concurrent.futures import ThreadPoolExecutor
H='https://historical-forecast-api.open-meteo.com/v1/forecast?'
sw=('46.8043,46.0207,46.82','9.8372,7.7491,8.401');us=('47.6062,41.8781,40.7128,39.3280,36.9741','-122.3321,-87.6298,-74.0060,-120.1833,-122.0308')
J={}
for y in(2021,2022,2023,2024): J[f'sw_{y}']=H+f'latitude={sw[0]}&longitude={sw[1]}&timezone=auto&start_date={y}-11-01&end_date={y+1}-04-30&hourly=wind_speed_700hPa,wind_speed_10m,wind_gusts_10m'
for y in(2022,2023,2024): J[f'us_{y}']=H+f'latitude={us[0]}&longitude={us[1]}&timezone=auto&start_date={y}-12-24&end_date={y+1}-12-23&hourly=wind_speed_10m,wind_gusts_10m'
for n,a,o in zip(('seattle','chicago','newyork','truckee','santacruz'),us[0].split(','),us[1].split(',')): J[f'w_{n}']=f'https://mesonet.agron.iastate.edu/json/vtec_events_bypoint.py?lat={a}&lon={o}&sdate=2022-12-20&edate=2025-12-28'
def f(k):
    p=f'data/{k}.json';er=''
    if os.path.exists(p): return k,'have'
    for t in range(4):
        try:
            b=urllib.request.urlopen(J[k],timeout=80).read();json.loads(b);open(p,'wb').write(b);return k,len(b)
        except urllib.error.HTTPError as e: er=e.read().decode()[:160];time.sleep(6)
        except Exception as e: er=repr(e)[:100];time.sleep(2)
    return k,'FAIL '+er
import sys
with ThreadPoolExecutor(1) as p:
    for r in p.map(f,[k for k in J if k.startswith(tuple(sys.argv[1:]))]): print(*r,flush=True)
