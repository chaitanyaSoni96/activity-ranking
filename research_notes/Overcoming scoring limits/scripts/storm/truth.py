import csv,glob,datetime as dt
from zoneinfo import ZoneInfo as Z
G={'chicago':('USW00094846','America/Chicago'),'newyork':('USW00014732','America/New_York'),'miami':('USW00012839','America/New_York'),'seattle':('USW00024233','America/Los_Angeles'),'atlanta':('USW00013874','America/New_York'),'denver':('USW00003017','America/Denver'),'houston':('USW00012960','America/Chicago'),'kansascity':('USW00003947','America/Chicago'),'munich':('GMI0000EDDM','Europe/Berlin'),'rome':('ITMU0016239','Europe/Rome'),'paris':('FRI0000LFPG','Europe/Paris'),'vienna':('AUI0000LOWW','Europe/Vienna'),'saopaulo':('BRI0000SBGR','America/Sao_Paulo'),'singapore':('SNI0000WSSS','Asia/Singapore'),'tokyo':('JAI0000RJTT','Asia/Tokyo'),'joburg':('SFI0000FAOR','Africa/Johannesburg'),'london':('UKI0000EGLL','Europe/London'),'madrid':('SPMU0098221','Europe/Madrid')}
OLD='wind-year/data/'
def add(D,l,ts):
    if 8<=l.hour<=18 and not(l.hour==18 and l.minute>30):
        x=D.setdefault(l.date().isoformat(),[set(),0]);x[0].add(l.hour);x[1]|=ts
def ghcn(n):
    s,z=G[n];D={}
    for p in glob.glob(f'ghcn/{s}_*.txt'):
        for r in open(p):
            r=r.rstrip('\n').split('|')
            try: t=dt.datetime.fromisoformat(r[0]).replace(tzinfo=dt.timezone.utc).astimezone(Z(z))
            except ValueError: continue
            add(D,t,any('TS' in x and x not in('TS:29','TS:26') for x in r[2:]))
    return {d:bool(v[1]) for d,v in D.items() if len(v[0])>=9}
def iem(n):
    D={}
    for p in glob.glob(f'data/m_{n}_*.csv')+[OLD+f'metar_{n}.csv']:
        try: R=list(csv.DictReader(open(p)))
        except FileNotFoundError: continue
        for r in R: add(D,dt.datetime.fromisoformat(r['valid']),'TS' in (r['wxcodes'] or ''))
    return {d:bool(v[1]) for d,v in D.items() if len(v[0])>=9}
def truth(n): return {**iem(n),**(ghcn(n) if n in G else {})}
if __name__=='__main__':
    for n in sorted(set(G)|{'zurich','barcelona','melbourne','sydney','brisbane','milan'}):
        g=ghcn(n) if n in G else {};i=iem(n);k=set(g)&set(i)
        print(f'{n:10s} ghcn days {len(g)} thunder {sum(g.values())} | iem days {len(i)} thunder {sum(i.values())} | both {len(k)}: yy {sum(g[d] and i[d] for d in k)} ghcn-only {sum(g[d] and not i[d] for d in k)} iem-only {sum(i[d] and not g[d] for d in k)}',sorted(d for d in k if i[d] and not g[d])[:4])
