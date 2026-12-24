import json,urllib.request,concurrent.futures as cf,time,os,sys
os.chdir(sys.argv[1])
P={'chicago':(41.885,-87.62,'2014-01-01','2017-12-31'),'austin':(30.265,-97.743,'2014-01-01','2017-12-31'),'nyc':(40.708,-74.0,'2017-10-01','2019-12-31'),'dc':(38.89,-77.03,'2011-01-01','2012-12-31'),
'seoul':(37.56,126.98,'2017-12-01','2018-11-30'),'zurich':(47.3769,8.5417,'2022-01-01','2025-12-23'),'melbourne':(-37.8136,144.9631,'2024-12-24','2026-12-15'),
'seattle':(47.62,-122.36,'2016-01-01','2019-12-31'),'dublin':(53.345,-6.26,'2022-01-01','2025-12-31')}
P.update(json.loads(sys.argv[2]) if len(sys.argv)>2 else {})
def f(k):
    a,o,s,e=P[k];out=f'data/wx_{k}.json'
    if os.path.exists(out): return k,'cached'
    u=f"https://archive-api.open-meteo.com/v1/archive?latitude={a}&longitude={o}&start_date={s}&end_date={e}&timezone=auto&hourly=temperature_2m,apparent_temperature,precipitation,sunshine_duration,wind_speed_10m,wind_gusts_10m,weather_code,cloud_cover,relative_humidity_2m&daily=daylight_duration,temperature_2m_max"
    for t in range(2):
        try:
            b=urllib.request.urlopen(u,timeout=90).read();json.loads(b);open(out,'wb').write(b);return k,len(b)
        except Exception as x:
            err=repr(x)[:200]
            if hasattr(x,'read'): err+=str(x.read()[:200])
            time.sleep(20)
    return k,'FAIL '+err
with cf.ThreadPoolExecutor(1) as p:
    for r in p.map(f,P): print(*r,flush=True)
