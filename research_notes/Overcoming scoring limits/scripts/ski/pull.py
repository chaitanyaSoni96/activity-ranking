import json,os,time,urllib.request,sys
from concurrent.futures import ThreadPoolExecutor
from areas import T,pick,B
V='temperature_2m,snowfall,precipitation,snow_depth,sunshine_duration,wind_speed_10m,wind_gusts_10m,wind_speed_925hPa,wind_speed_850hPa,wind_speed_800hPa,wind_speed_700hPa,wind_speed_600hPa'
J={}
def add(k,a,o,e,s='2025-12-15',t='2026-03-31',v=V):
    J[k]=f"https://historical-forecast-api.open-meteo.com/v1/forecast?latitude={a:.4f}&longitude={o:.4f}&start_date={s}&end_date={t}&timezone=auto&hourly={v}"+(f"&elevation={e:.0f}" if e else '')
for n,(a,o,e) in T.items():
    d,x=pick(a,o);m=(x['min']+x['max'])/2
    add(n+'_town',a,o,None); add(n+'_tmid',a,o,m); add(n+'_area',x['la'],x['lo'],m)
for n in('mayrhofen','kitzbuehel','saalbach'):
    a,o,e=T[n];d,x=pick(a,o);m=(x['min']+x['max'])/2
    for k,p in(('_town',(a,o,None)),('_tmid',(a,o,m)),('_area',(x['la'],x['lo'],m))): add(n+k+'24',*p,'2024-12-15','2025-03-31')
W={'cha':(47.1318,7.0544,1599),'dol':(46.4248,6.0995,1670),'nap':(47.0047,7.9401,1404),'hoe':(47.3709,8.9416,1133),'cma':(46.8423,9.1800,2480),'wfj':(46.8333,9.8064,2691),'gor':(45.9836,7.7859,3129),'tit':(46.7706,8.4260,3040),
'brocken':(51.7986,10.6183,1135),'feldberg':(47.8748,8.0038,1486),'fichtel':(50.4283,12.9536,1213),'arber':(49.1129,13.1338,1436),'syl':(63.0438,12.2748,1030),'bla':(63.1854,12.1734,1087),'stek':(65.0929,14.5055,1037)}
VW='wind_speed_10m,wind_gusts_10m,wind_speed_925hPa,wind_speed_850hPa,wind_speed_800hPa,wind_speed_700hPa,wind_speed_600hPa'
for n,(a,o,e) in W.items(): add('w_'+n,a,o,e,'2025-12-01','2026-03-31',VW)
add('w_cg',57.1167,-3.6333,1245,'2024-12-01','2025-03-24',VW)
def f(k):
    p=B+f'om/{k}.json'
    if os.path.exists(p): return k,'have'
    for t in range(12):
        try:
            b=urllib.request.urlopen(J[k],timeout=60).read();json.loads(b);open(p,'wb').write(b);return k,len(b)
        except Exception as e: err=repr(e)[:120];time.sleep(4+t)
    return k,'FAIL '+err
if __name__=='__main__':
    print(len(J),'calls')
    with ThreadPoolExecutor(1) as p:
        for r in p.map(f,sorted(J,key=lambda k:(0 if k.split('_')[0] in('mayrhofen','kitzbuehel','saalbach') and not k.endswith('24') else 1 if k in('w_cha','w_nap','w_brocken','w_cg','w_bla','w_wfj') else 2 if k[:2]!='w_' and not k.endswith('24') else 3))):
            if r[1]!='have': print(*r,flush=True)
