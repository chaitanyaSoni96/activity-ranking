import json,urllib.request
V='cape,lifted_index,convective_inhibition,showers,precipitation,precipitation_probability,lightning_potential,freezing_level_height,boundary_layer_height,weather_code,temperature_850hPa,temperature_500hPa,dew_point_850hPa,dew_point_700hPa,temperature_700hPa'.split(',')
C={'chicago':(41.88,-87.63),'miami':(25.76,-80.19),'zurich':(47.38,8.54),'barcelona':(41.39,2.17),'paris':(48.85,2.35),'london':(51.5,-.13),'oslo':(59.9,10.75),'amsterdam':(52.37,4.9),'melbourne':(-37.81,144.96),'singapore':(1.35,103.82),'nairobi':(-1.29,36.82),'tokyo':(35.68,139.69),'delhi':(28.61,77.21),'saopaulo':(-23.55,-46.63),'capetown':(-33.92,18.42)}
la=','.join(str(v[0]) for v in C.values());lo=','.join(str(v[1]) for v in C.values())
def get(m):
    u=f"https://api.open-meteo.com/v1/forecast?latitude={la}&longitude={lo}&hourly={','.join(V)}&forecast_days=7&timezone=auto"+(f"&models={m}" if m else '')
    try: return json.load(urllib.request.urlopen(u,timeout=60))
    except Exception as e: return repr(e)+(e.read().decode()[:200] if hasattr(e,'read') else '')
for m in ['','icon_seamless','gfs_seamless','ecmwf_ifs025','ecmwf_ifs']:
    R=get(m);print('==',m or 'best_match')
    if isinstance(R,str): print(R);continue
    print(' '*22+' '.join(f'{k[:6]:>6}' for k in C))
    for v in V: print(f'{v:22s}'+' '.join(f"{sum(x is not None for x in r['hourly'].get(v,[])):6d}" for r in R))
