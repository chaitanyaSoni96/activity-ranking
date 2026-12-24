import json,urllib.request
def g(u):
    try: return json.load(urllib.request.urlopen(u,timeout=30))
    except urllib.error.HTTPError as e: return {'err':e.read().decode()[:250]}
    except Exception as e: return {'err':repr(e)[:200]}
def s(n,u,vals=()):
    d=g(u)
    if 'err' in d: print(n,d);return
    print(n,{k:f"{sum(q is not None for q in v)}/{len(v)}" for k,v in d['hourly'].items() if k!='time'})
    for k in vals: print('   ',k,d['hourly'][k][10:60:12])
V=['temperature_2m','precipitation','snowfall','sunshine_duration','snow_depth','wind_speed_10m','wind_gusts_10m','weather_code','cape']
for pl in('latitude=46.8043&longitude=9.8372','latitude=41.88&longitude=-87.63','latitude=50.4155&longitude=-5.0732'):
  for N in(3,6,7): s(f'{pl} d{N}','https://previous-runs-api.open-meteo.com/v1/forecast?'+pl+'&timezone=auto&start_date=2026-02-01&end_date=2026-02-03&hourly='+','.join(f'{v}_previous_day{N}' for v in V))
s('dec25','https://previous-runs-api.open-meteo.com/v1/forecast?latitude=46.8&longitude=9.8372&start_date=2024-02-01&end_date=2024-02-03&hourly='+','.join(f'{v}_previous_day6' for v in V))
s('marine','https://marine-api.open-meteo.com/v1/marine?latitude=50.4155&longitude=-5.0732&start_date=2026-02-01&end_date=2026-02-03&hourly='+','.join(f'{v}{l}' for v in('wave_height','wave_period') for l in('','_previous_day1','_previous_day3','_previous_day6','_previous_day7')),('wave_height','wave_height_previous_day1','wave_height_previous_day3','wave_height_previous_day6'))
s('ensmean prev','https://ensemble-api.open-meteo.com/v1/ensemble?latitude=46.8043&longitude=9.8372&start_date=2026-11-01&end_date=2026-11-03&models=ecmwf_ifs025_ensemble_mean&hourly=temperature_2m,temperature_2m_spread,temperature_2m_previous_day5,temperature_2m_spread_previous_day5,wind_gusts_10m_spread_previous_day5',('temperature_2m_spread',))
