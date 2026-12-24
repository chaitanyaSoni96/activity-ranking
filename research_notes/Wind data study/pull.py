import json,sys,time,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
OUT='data/'
S,E='2025-12-24','2026-12-22'
W={'zurich':(47.3769,8.5417),'melbourne':(-37.8136,144.9631),'seattle':(47.6062,-122.3321),'chicago':(41.8781,-87.6298),'newyork':(40.7128,-74.0060),
'davos':(46.8043,9.8372),'zermatt':(46.0207,7.7491),'engelberg':(46.8200,8.4010),'truckee':(39.3280,-120.1833),
'newquay':(50.4155,-5.0732),'biarritz':(43.4832,-1.5586),'santacruz':(36.9741,-122.0308),'bondi':(-33.8915,151.2767)}
J={}
for n,(a,o) in W.items():
    J['wx_'+n]=f"https://historical-forecast-api.open-meteo.com/v1/forecast?latitude={a}&longitude={o}&start_date={S}&end_date={E}&timezone=auto&hourly=wind_speed_10m,wind_gusts_10m,wind_direction_10m,temperature_2m,precipitation,sunshine_duration,snow_depth,weather_code"
for n in ('newquay','biarritz','santacruz','bondi'):
    a,o=W[n]; J['sea_'+n]=f"https://marine-api.open-meteo.com/v1/marine?latitude={a}&longitude={o}&start_date={S}&end_date={E}&timezone=auto&hourly=wave_height,wave_period,wind_wave_height,swell_wave_height,swell_wave_period"
for n in ('seattle','chicago','newyork','truckee','santacruz'):
    a,o=W[n]; J['warn_'+n]=f"https://mesonet.agron.iastate.edu/json/vtec_events_bypoint.py?lat={a}&lon={o}&sdate={S}&edate=2026-12-23"
q=urllib.parse.quote
J['count_seattle']="https://data.seattle.gov/resource/65db-xm6k.json?"+"$select="+q("date_trunc_ymd(date) as d,sum(fremont_bridge) as n,count(*) as h")+"&$where="+q(f"date>='{S}' and date_extract_hh(date) between 8 and 18")+"&$group=d&$order=d&$limit=1000"
for i,(s,e) in enumerate([(S,'2026-03-20'),('2026-03-21','2026-06-15'),('2026-06-16','2026-09-10'),('2026-09-11',E)]):
    J[f'count_melbourne{i}']="https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/pedestrian-counting-system-monthly-counts-per-hour/records?select="+q("sum(pedestriancount) as n,count(*) as h,count(distinct location_id) as sensors")+"&where="+q(f"sensing_date>=date'{s}' and sensing_date<=date'{e}' and hourday>=8 and hourday<=18")+"&group_by=sensing_date&limit=100"
def f(k):
    for t in range(3):
        try:
            b=urllib.request.urlopen(urllib.request.Request(J[k],headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read(); json.loads(b); open(OUT+k+'.json','wb').write(b); return k,len(b)
        except Exception as e: err=repr(e)[:160]; time.sleep(1.5)
    return k,'FAIL '+err
with ThreadPoolExecutor(6) as p:
    for r in p.map(f,J): print(*r)
