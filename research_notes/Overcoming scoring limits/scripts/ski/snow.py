import csv,json,os,statistics as st
from areas import B
geo=json.load(open(B+'st/geo_mtn.json'));O={}
for f in geo['features']:
    p=f['properties']['parameters'];O[str(f['properties']['station'])]={t[:10]:max(0,a if a is not None else b) for t,a,b in zip(geo['timestamps'],p['sh']['data'],p['sh_manu']['data']) if a is not None or b is not None}
def slf(c):
    o={}
    for r in csv.DictReader(open(B+f'st/slf_{c}.csv')):
        d=r['measure_date']
        if d[:7]>='2025-12' and d[11:13]=='06' and r['HS']: o[d[:10]]=float(r['HS'])
    return o
S={'davos':('PAR2 Kreuzweg',2290,slf('PAR2')),'zermatt':('ZER4 Stafelalp',2408,slf('ZER4')),'engelberg':('TIT2 Titlisboden',2149,slf('TIT2')),'rudolf':('Rudolfshuette',2317,O['82']),'obertauern':('Obertauern',1772,O['68'])}
def mod(k):
    j=json.load(open(B+f'om/{k}.json'));return {t[:10]:v*100 for t,v in zip(j['hourly']['time'],j['hourly']['snow_depth']) if t.endswith('T07:00') and v is not None},j
tot={}
for n,(s,e,ob) in S.items():
    for c,k in(('town coords, town elev',n+'_town'),('town coords, station elev','s_'+n+'_town'),('station coords+elev','s_'+n+'_sta')):
        if not os.path.exists(B+f'om/{k}.json'): continue
        m,j=mod(k);P=[(ob[d],m[d]) for d in m if d in ob and '2025-12-15'<=d<='2026-03-31']
        if not P: print(n,'no pairs',len(ob));continue
        tot.setdefault(c,[]).extend(P)
        print(f"{n:11}{s:26}{e} {c:26} cell {j['latitude']:.3f},{j['longitude']:.3f} n={len(P)} measured med {st.median(a for a,_ in P):.0f} model med {st.median(b for _,b in P):.0f} bias {st.mean(b-a for a,b in P):+.0f} MAE {st.mean(abs(b-a) for a,b in P):.0f} | measured>=30: {sum(a>=30 for a,_ in P)} of which model<5: {sum(a>=30 and b<5 for a,b in P)}, model<15 {sum(a>=30 and b<15 for a,b in P)}")
for c,P in tot.items(): print('ALL',c,len(P),f"bias {st.mean(b-a for a,b in P):+.0f} MAE {st.mean(abs(b-a) for a,b in P):.0f}  measured>=30 {sum(a>=30 for a,_ in P)} model<5 {sum(a>=30 and b<5 for a,b in P)}; agree on >=30cm {100*sum((a>=30)==(b>=30) for a,b in P)/len(P):.0f}%")
