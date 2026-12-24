import json,urllib.request,time
from areas import T,pick
def get(u):
    for t in range(12):
        try: return json.load(urllib.request.urlopen(u,timeout=20))
        except Exception as e: time.sleep(3)
for n in('mayrhofen','saalbach','niseko','are','aspen','aviemore'):
    a,o,e=T[n];d,x=pick(a,o)
    for lab,q in(('town',f"latitude={a}&longitude={o}"),('area top',f"latitude={x['la']:.4f}&longitude={x['lo']:.4f}&elevation={x['max']:.0f}")):
        r=get(f"https://api.open-meteo.com/v1/forecast?{q}&hourly=snow_depth,snowfall,wind_gusts_10m&forecast_days=7&timezone=auto")
        if not r: print(n,lab,'fail');continue
        h=r['hourly'];D=[max([v for v in h['snow_depth'][24*i:24*i+24] if v is not None] or [-1]) for i in range(7)];S=[sum(v or 0 for v in h['snowfall'][24*i:24*i+24]) for i in range(7)]
        print(f"{n:10}{lab:9} max depth/day cm {[round(100*v) for v in D]} snowfall {[round(s) for s in S]}",flush=True)
