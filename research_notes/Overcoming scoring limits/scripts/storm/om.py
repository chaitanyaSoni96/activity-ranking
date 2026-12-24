import json,sys,os,time,subprocess
C={'chicago':(41.8781,-87.6298),'newyork':(40.7128,-74.0060),'miami':(25.7617,-80.1918),'seattle':(47.6062,-122.3321),'zurich':(47.3769,8.5417),'barcelona':(41.3851,2.1734),'melbourne':(-37.8136,144.9631),'sydney':(-33.8688,151.2093),
'atlanta':(33.749,-84.388),'denver':(39.7392,-104.9903),'houston':(29.7604,-95.3698),'kansascity':(39.0997,-94.5786),'munich':(48.1374,11.5755),'rome':(41.9028,12.4964),'paris':(48.8566,2.3522),'vienna':(48.2085,16.3721),'saopaulo':(-23.5505,-46.6333),'singapore':(1.3521,103.8198),'tokyo':(35.6762,139.6503),'joburg':(-26.2041,28.0473),'london':(51.5074,-.1278)}
def pull(pre,names,v,m='',a='2025-12-24',b='2026-12-20',host='historical-forecast-api'):
    "several cities per request, one request at a time, long back-off on 429/timeouts"
    names=[n for n in names if not os.path.exists(f'data/{pre}_{n}.json')]
    if not names: return
    la=','.join(str(C[n][0]) for n in names);lo=','.join(str(C[n][1]) for n in names)
    u=f"https://{host}.open-meteo.com/v1/forecast?latitude={la}&longitude={lo}&start_date={a}&end_date={b}&timezone=auto&hourly={v}"+(f'&models={m}' if m else '')
    for t in range(60):
        T=time.time()
        try:
            b=subprocess.run(['curl','-s','--compressed','--connect-timeout','8','--max-time','280',u],capture_output=True).stdout
            if b[:60].find(b'error')>=0 or b[:40].find(b'reason')>=0 or not b: raise ValueError(b[:120])
            R=json.loads(b)
            if isinstance(R,dict): R=[R]
            for n,r in zip(names,R): json.dump(r,open(f'data/{pre}_{n}.json','w'))
            print(pre,names,'ok',round(time.time()-T),'s',flush=True);time.sleep(4);return
        except Exception as e:
            print(time.strftime('%T'),pre,names[0],repr(e)[:110],flush=True);time.sleep(12)
