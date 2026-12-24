import json,urllib.request,time,glob,os
from areas import B
def get(u):
    for t in range(10):
        try: return json.load(urllib.request.urlopen(u,timeout=15))
        except Exception as e: time.sleep(2)
for k in ('mayrhofen_town','mayrhofen_tmid','mayrhofen_atop','kitzbuehel_town','kitzbuehel_tmid','kitzbuehel_ttop','kitzbuehel_atop','saalbach_town','saalbach_area','saalbach_atop','s_davos_town','s_zermatt_sta','s_obertauern_sta','s_rudolf_sta'):
    if not os.path.exists(B+f'om/{k}.json'): continue
    j=json.load(open(B+f'om/{k}.json'));la,lo=j['latitude'],j['longitude']
    r=get(f"https://api.open-meteo.com/v1/forecast?latitude={la}&longitude={lo}&elevation=nan&hourly=snow_depth&forecast_days=1&models=icon_d2")
    print(k,'asked',round(j['elevation']),'cell',round(la,3),round(lo,3),'cell height',r and r.get('elevation'),r and (round(r['latitude'],3),round(r['longitude'],3)),flush=True)
