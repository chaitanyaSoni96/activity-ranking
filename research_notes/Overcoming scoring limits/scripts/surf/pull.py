import json,urllib.request,time
from concurrent.futures import ThreadPoolExecutor
T=json.load(open('data/towns.json'));W=(34.2085,-77.7964);J={}
def m(k,c,s='2025-12-24',e='2026-12-22',x=''): J['sea_'+k]=f"https://marine-api.open-meteo.com/v1/marine?latitude={c[0]}&longitude={c[1]}&start_date={s}&end_date={e}&timezone=auto&hourly=wave_height,wave_period,wave_direction,swell_wave_height,swell_wave_direction{x}"
def w(k,c,s='2025-12-24',e='2026-12-22'): J['wx_'+k]=f"https://historical-forecast-api.open-meteo.com/v1/forecast?latitude={c[0]}&longitude={c[1]}&start_date={s}&end_date={e}&timezone=auto&hourly=wind_speed_10m,wind_direction_10m"
for k in ('newquay','biarritz','santacruz','bondi','ericeira','jbay','hossegor','barcelona','telaviv','muizenberg','huntington'): m(k,T[k])
for k in ('ericeira','jbay','hossegor','barcelona','telaviv','muizenberg','huntington'): w(k,T[k])
m('wrightsville',W,'2024-09-28','2025-10-06');w('wrightsville',W,'2024-09-28','2025-10-06')
def f(k):
    for t in range(3):
        try:
            b=urllib.request.urlopen(J[k],timeout=40).read();d=json.loads(b);open(f'data/{k}.json','wb').write(b);return k,len(b),d['latitude'],d['longitude']
        except Exception as e: err=repr(e)[:150];time.sleep(2)
    return k,'FAIL',err
with ThreadPoolExecutor(3) as p:
    for r in p.map(f,J): print(*r)
