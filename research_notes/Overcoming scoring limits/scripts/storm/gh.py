import sys,urllib.request,csv,os,time
from concurrent.futures import ThreadPoolExecutor
def f(j):
    i,y=j;p=f'ghcn/{i}_{y}.txt'
    if os.path.exists(p): return f'{i} {y} have'
    t=time.time()
    try:
        r=urllib.request.urlopen(f'https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/access/by-year/{y}/psv/GHCNh_{i}_{y}.psv',timeout=60)
        H=r.readline().decode().rstrip('\n').split('|');k=[a for a,x in enumerate(H) if x.startswith('pres_wx') and x.count('_')==2];d=H.index('DATE')
        rt=H.index('temperature_Report_Type');out=[]
        for l in r:
            c=l.decode('utf8','replace').rstrip('\n').split('|')
            out.append('|'.join([c[d],c[rt]]+[c[a] for a in k]))
        open(p,'w').write('\n'.join(out));ts=[x for x in out if 'TS' in x];return f'{i} {y} rows {len(out)} last {out[-1][:16]} TSrows {len(ts)} {time.time()-t:.0f}s e.g. {ts[:1]}'
    except Exception as e: return f'{i} {y} {e!r}'[:120]
if __name__=='__main__':
    J=[a.split(':') for a in sys.argv[1:]]
    with ThreadPoolExecutor(3) as p:
        for r in p.map(f,[(i,y) for i,ys in J for y in ys.split(',')]): print(r,flush=True)
