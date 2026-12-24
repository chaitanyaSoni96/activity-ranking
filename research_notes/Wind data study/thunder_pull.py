import json,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
P={'chicago':('ORD',41.8781,-87.6298,'America/Chicago'),'newyork':('LGA',40.7128,-74.0060,'America/New_York'),'seattle':('SEA',47.6062,-122.3321,'America/Los_Angeles'),'miami':('MIA',25.7617,-80.1918,'America/New_York'),'zurich':('LSZH',47.3769,8.5417,'Europe/Zurich'),'barcelona':('LEBL',41.3851,2.1734,'Europe/Madrid'),'melbourne':('YMML',-37.8136,144.9631,'Australia/Melbourne'),'sydney':('YSSY',-33.8688,151.2093,'Australia/Sydney')}
def get(u,f,tries=2,to=25):
    for t in range(tries):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=to).read();open('data/'+f,'wb').write(b);return f,len(b)
        except Exception as e: err=repr(e)[:140];time.sleep(3)
    return f,'FAIL '+err
def wxp(n):
    s,a,o,z=P[n];return get(f"https://historical-forecast-api.open-meteo.com/v1/forecast?latitude={a}&longitude={o}&start_date=2025-12-24&end_date=2026-12-22&timezone=auto&hourly=cape,lifted_index,precipitation,showers,weather_code",f'cape_{n}.json')
def metar(n):
    s,a,o,z=P[n];return get(f"https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station={s}&data=wxcodes&year1=2025&month1=12&day1=24&year2=2026&month2=12&day2=23&tz={z}&format=onlycomma&latlon=no&missing=empty&trace=empty&report_type=3&report_type=4",f'metar_{n}.csv')
with ThreadPoolExecutor(3) as a, ThreadPoolExecutor(2) as b:
    for j in [a.submit(wxp,n) for n in P]+[b.submit(metar,n) for n in P]: print(*j.result())
