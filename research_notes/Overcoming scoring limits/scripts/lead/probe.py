import json,urllib.request,sys
def g(u):
    try: return json.load(urllib.request.urlopen(u,timeout=40))
    except urllib.error.HTTPError as e: return {'err':e.read().decode()[:200]}
    except Exception as e: return {'err':repr(e)[:200]}
def show(name,u):
    d=g(u);print('##',name)
    for x in (d if isinstance(d,list) else [d]):
        if 'err' in x or 'error' in x: print('  ERR',x);continue
        h=x.get('hourly') or x.get('daily')
        print('  ',{k:f"{sum(v is not None for v in vs)}/{len(vs)}" for k,vs in h.items() if k!='time'} if len(h)<40 else {k:f"{sum(v is not None for v in vs)}/{len(vs)}" for k,vs in list(h.items())[1:4]}, len(h)-1,'keys')
V=['temperature_2m','precipitation','snowfall','sunshine_duration','snow_depth','wind_speed_10m','wind_gusts_10m','weather_code','cape','wind_speed_700hPa','shortwave_radiation','cloud_cover']
P='https://previous-runs-api.open-meteo.com/v1/forecast?latitude=46.8043&longitude=9.8372&timezone=auto&'
for N in (1,6,7): show(f'prev davos day{N}',P+'start_date=2026-02-01&end_date=2026-02-03&hourly='+','.join(f'{v}_previous_day{N}' for v in V))
show('prev chicago day6','https://previous-runs-api.open-meteo.com/v1/forecast?latitude=41.88&longitude=-87.63&timezone=auto&start_date=2026-02-01&end_date=2026-02-03&hourly='+','.join(f'{v}_previous_day6' for v in V))
for y in ('2024-02-01','2025-02-01','2023-02-01'): show('prev davos d6 '+y,P+f'start_date={y}&end_date={y}&hourly='+','.join(f'{v}_previous_day6' for v in V))
show('prev models d6',P+'start_date=2026-02-01&end_date=2026-02-02&models=ecmwf_ifs025,gfs_seamless,icon_seamless&hourly='+','.join(f'{v}_previous_day6' for v in V[:7]))
show('marine prev','https://marine-api.open-meteo.com/v1/marine?latitude=50.4155&longitude=-5.0732&start_date=2026-02-01&end_date=2026-02-02&hourly=wave_height,wave_height_previous_day3,wave_period_previous_day6')
S='https://single-runs-api.open-meteo.com/v1/forecast?latitude=46.8043,46.0207&longitude=9.8372,7.7491&timezone=auto&forecast_days=8&hourly=wind_speed_700hPa,temperature_2m,precipitation,snowfall,wind_speed_10m,wind_gusts_10m,sunshine_duration,snow_depth,cape,weather_code'
for r,m in (('2026-02-01T00:00','ecmwf_ifs'),('2026-02-01T00:00','ecmwf_ifs025'),('2025-01-10T00:00','ecmwf_ifs'),('2024-12-10T00:00','ecmwf_ifs'),('2026-05-01T00:00','icon_seamless'),('2026-05-01T00:00','gfs_seamless'),('2026-05-01T00:00','best_match')): show(f'single {m} {r}',S+f'&run={r}&models={m}')
show('single marine','https://single-runs-api.open-meteo.com/v1/marine?latitude=50.4155&longitude=-5.0732&run=2026-06-01T00:00&hourly=wave_height&forecast_days=7')
show('single ens','https://single-runs-api.open-meteo.com/v1/ensemble?latitude=50.4155&longitude=-5.0732&run=2026-06-01T00:00&hourly=temperature_2m&models=ecmwf_ifs025')
