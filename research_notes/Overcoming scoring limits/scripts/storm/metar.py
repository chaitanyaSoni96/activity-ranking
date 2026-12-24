# 2-month chunks, one request at a time, pauses. Storm seasons first.
import time,urllib.request,os
T0=time.time();B=float(os.environ.get('BUDGET','1500'))
S={'atlanta':('ATL','America/New_York'),'denver':('DEN','America/Denver'),'houston':('HOU','America/Chicago'),'milan':('LIML','Europe/Rome'),'munich':('EDDM','Europe/Berlin'),'brisbane':('YBBN','Australia/Brisbane'),'miami':('MIA','America/New_York'),'zurich':('LSZH','Europe/Zurich'),'london':('EGLL','Europe/London'),'singapore':('WSSS','Asia/Singapore'),'rome':('LIRF','Europe/Rome'),'tokyo':('RJTT','Asia/Tokyo'),'barcelona':('LEBL','Europe/Madrid'),'melbourne':('YMML','Australia/Melbourne'),'sydney':('YSSY','Australia/Sydney')}
A='20260501-20260701';C='20260701-20260901';D='20260901-20261101';E='20261101-20261223';F='20260101-20260301';G='20260301-20260501'
J=[('zurich',A),('zurich',C),('zurich',D),('sydney',E),('sydney',F),('melbourne',E),('melbourne',F),('barcelona',A),('barcelona',C),('barcelona',D),('milan',A),('milan',D),('sydney',D),('brisbane',D),('melbourne',D),('zurich',G),('sydney',G),('barcelona',G)]
for n,q in J:
    p=f'data/m_{n}_{q}.csv'
    if os.path.exists(p): continue
    if time.time()-T0>B: print('budget');break
    s,z=S[n];a,b=q.split('-')
    u=f"https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station={s}&data=wxcodes&year1={a[:4]}&month1={int(a[4:6])}&day1={int(a[6:])}&year2={b[:4]}&month2={int(b[4:6])}&day2={int(b[6:])}&tz={z}&format=onlycomma&latlon=no&missing=empty&trace=empty&report_type=3&report_type=4"
    for t in range(2):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python-urllib'}),timeout=60).read()
            if not r.startswith(b'station'): raise ValueError(r[:80])
            open(p,'wb').write(r);print(n,q,len(r),r.count(b'TS'),round(time.time()-T0),flush=True);time.sleep(6);break
        except Exception as e: print(n,q,repr(e)[:120],round(time.time()-T0),flush=True);time.sleep(20)
print('done')
