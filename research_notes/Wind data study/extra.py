import json,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
W={'zurich':(47.3769,8.5417),'melbourne':(-37.8136,144.9631),'seattle':(47.6062,-122.3321),'davos':(46.8043,9.8372),'zermatt':(46.0207,7.7491),'engelberg':(46.8200,8.4010),'truckee':(39.3280,-120.1833)}
J={f'ex_{n}':f"https://historical-forecast-api.open-meteo.com/v1/forecast?latitude={a}&longitude={o}&start_date=2025-12-24&end_date=2026-12-22&timezone=auto&daily=daylight_duration,snowfall_sum,sunshine_duration,precipitation_sum,temperature_2m_max" for n,(a,o) in W.items()}
for n,a,o in(('chicago',41.8781,-87.6298),('barcelona',41.3851,2.1734),('telaviv',32.0853,34.7818)): J['sea_'+n]=f"https://marine-api.open-meteo.com/v1/marine?latitude={a}&longitude={o}&start_date=2025-12-24&end_date=2026-12-22&timezone=auto&hourly=wave_height,wave_period"
def f(k):
    for t in range(3):
        try: b=urllib.request.urlopen(J[k],timeout=15).read();json.loads(b);open(f'data/{k}.json','wb').write(b);return k,len(b)
        except Exception as e: err=repr(e)[:90];time.sleep(2)
    return k,err
with ThreadPoolExecutor(3) as p: print(*p.map(f,J))
