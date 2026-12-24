import subprocess,json,os,time,datetime as dt
from pull_lead import url,S,la,lo
d=dt.date(2025,12,15)
while d<=dt.date(2026,3,15):
    p=f'data/ifs_{d}.json';u=url(S,latitude=la,longitude=lo,timezone='GMT',forecast_days=8,run=f'{d}T00:00',models='ecmwf_ifs',hourly='snow_depth')
    for t in range(12):
        if os.path.exists(p): break
        r=subprocess.run(['curl','-s','--connect-timeout','6','-m','30','-o',p+'.t','-w','%{http_code}',u],capture_output=True,text=True).stdout
        if r=='200': os.replace(p+'.t',p)
        else: time.sleep(2)
    d+=dt.timedelta(3)
print('snow done')
