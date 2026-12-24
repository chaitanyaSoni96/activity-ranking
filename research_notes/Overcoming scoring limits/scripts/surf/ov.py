import json,subprocess,time,os
T=json.load(open('data/towns.json'));T['wrightsville']=(34.2085,-77.7964)
log=[]
for rnd in range(3):
  for k,(la,lo) in T.items():
    f=f'data/ovb_{k}.json'
    if os.path.exists(f): continue
    q=f'[out:json][timeout:25];(way(around:8000,{la},{lo})[natural=coastline];way(around:8000,{la},{lo})[natural=beach];);out geom;'
    r=subprocess.run(['curl','-s','-m','30','-A','coast-orientation-test/1.0','-w','%{http_code} %{time_total} %{size_download}','--data-urlencode','data='+q,'https://overpass-api.de/api/interpreter','-o','data/tmp.json'],capture_output=True,text=True).stdout
    print(rnd,k,r,flush=True);log.append((k,r))
    try:
        json.load(open('data/tmp.json'));os.rename('data/tmp.json',f)
    except Exception: pass
    time.sleep(1)
json.dump(log,open('data/ovlog.json','w'))
