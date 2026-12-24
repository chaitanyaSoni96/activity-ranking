import json,sys,time,urllib.request,os
from pull_lead import P,V,L,EV,url
Q=(('2025-12-24','2026-03-23'),('2026-03-24','2026-06-23'),('2026-06-24','2026-09-22'),('2026-09-23','2026-12-22'))
def get(u,t=110):
    er=''
    for i in range(12):
        try: return json.loads(urllib.request.urlopen(u,timeout=t).read())
        except urllib.error.HTTPError as e:
            er=e.read().decode()[:160]
            if e.code==400: break
            time.sleep(6)
        except Exception as e: er=repr(e)[:90];time.sleep(3)
    print('FAIL',er,flush=True)
def many(names,mk,u):
    names=[n for n in names if not os.path.exists('data/'+mk(n)+'.json')]
    if not names: return
    t=time.time();d=get(u(','.join(str(P[n][0]) for n in names),','.join(str(P[n][1]) for n in names)))
    if d is None: return
    for n,x in zip(names,d if isinstance(d,list) else [d]): json.dump(x,open('data/'+mk(n)+'.json','w'))
    print(mk(names[0]),len(names),'ok',round(time.time()-t),'s',flush=True)
if __name__=='__main__':
    w=sys.argv[1]
    if w=='mar': many(['newquay','biarritz','bondi'],lambda n:'mar_'+n,lambda a,o:url('https://marine-api.open-meteo.com/v1/marine',latitude=a,longitude=o,timezone='auto',start_date='2025-12-24',end_date='2026-12-22',hourly=','.join(v+l for v in('wave_height','wave_period') for l in L)))
    if w=='ens': many(['zurich','chicago','davos','newquay','bondi','melbourne'],lambda n:'ens_'+n,lambda a,o:url('https://ensemble-api.open-meteo.com/v1/ensemble',latitude=a,longitude=o,timezone='auto',start_date='2026-09-24',end_date='2026-12-22',models='ecmwf_ifs025_ensemble_mean',hourly=','.join(f'{v}{s}{l}' for v in EV for s in('','_spread') for l in('','_previous_day2','_previous_day4','_previous_day6'))))
    if w=='prev':
        for i,(s,e) in enumerate(Q):
            for g in(['newquay','biarritz','bondi'],['zurich','davos','engelberg','truckee'],['chicago','melbourne']):
                many(g,lambda n:f'prev_{n}_{i}',lambda a,o:url('https://previous-runs-api.open-meteo.com/v1/forecast',latitude=a,longitude=o,timezone='auto',start_date=s,end_date=e,hourly=','.join(v+l for v in V for l in L)))
