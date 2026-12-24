import json,urllib.request
def g(u):
    try: return json.load(urllib.request.urlopen(u,timeout=25))
    except urllib.error.HTTPError as e: return {'err':e.read().decode()[:250]}
    except Exception as e: return {'err':repr(e)[:200]}
def s(n,u):
    d=g(u)
    if 'err' in d: print(n,d);return
    o={}
    for k,v in d['hourly'].items():
        if k!='time': b=k.split('_member')[0];x=o.setdefault(b,[0,0,0]);x[0]+=1;x[1]+=sum(q is not None for q in v);x[2]+=len(v)
    print(n,{k:(v[0],round(v[1]/v[2],2)) for k,v in o.items()})
E='https://ensemble-api.open-meteo.com/v1/ensemble?latitude=46.8043&longitude=9.8372&'
s('prevday3',E+'forecast_days=2&models=ecmwf_ifs025&hourly=temperature_2m_previous_day3,wind_speed_700hPa_previous_day3')
s('hist oct',E+'start_date=2026-10-01&end_date=2026-10-03&models=ecmwf_ifs025&hourly=temperature_2m,temperature_2m_previous_day3,temperature_2m_previous_day6,wind_gusts_10m_previous_day6')
s('gfs prev',E+'start_date=2026-12-10&end_date=2026-12-12&models=gfs025&hourly=temperature_2m,temperature_2m_previous_day3,temperature_2m_previous_day6')
for m in('ecmwf_ifs025','ecmwf_ifs025_ensemble_mean'): s('mean api '+m,f'https://ensemble-api.open-meteo.com/v1/ensemble?latitude=46.8043&longitude=9.8372&forecast_days=7&models={m}&hourly=temperature_2m,temperature_2m_spread,wind_gusts_10m_spread,precipitation_spread')
s('mean hist','https://ensemble-api.open-meteo.com/v1/ensemble?latitude=46.8043&longitude=9.8372&start_date=2026-06-01&end_date=2026-06-02&models=ecmwf_ifs025_ensemble_mean&hourly=temperature_2m,temperature_2m_spread,temperature_2m_spread_previous_day3')
