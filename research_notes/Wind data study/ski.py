import sys;0
from lib import *
def st(s):
    o={}
    for r in csv.DictReader(open(D+f'st_{s}.csv',encoding='latin-1'),delimiter=';'):
        t=dt.datetime.strptime(r['reference_timestamp'],'%d.%m.%Y %H:%M')+dt.timedelta(hours=1)
        if 8<=t.hour<=18 and r['fu3010h1'] and r['fu3010h0']:
            x=o.setdefault(t.date().isoformat(),[0,0,0]);x[0]=max(x[0],float(r['fu3010h0']));x[1]=max(x[1],float(r['fu3010h1']));x[2]+=1
    return {k:v for k,v in o.items() if v[2]>=9}
A=[]
def up(n):
    H=json.load(open(D+f'up_{n}.json'))['hourly'];o={}
    for t,v in zip(H['time'],H['wind_speed_700hPa']):
        if v is not None and 8<=int(t[11:13])<=18: o[t[:10]]=max(o.get(t[:10],0),v)
    return o
for town,ts,ps in (('davos','dav','wfj'),('zermatt','zer','gor'),('engelberg','eng','tit')):
    W=wx(town);P=st(ps);U=up(town);k=[d for d in W if d in P and d in U and d[5:7] in('11','12','01','02','03','04')]
    pk=[P[d][1] for d in k];u=[U[d] for d in k];bad=[p>=72 for p in pk]
    print(f"{town} n={len(k)} spearman with measured peak gust: town wind {spear([W[d]['w'] for d in k],pk):.2f}, town gust {spear([W[d]['g'] for d in k],pk):.2f}, 700hPa {spear(u,pk):.2f} | AUC>=72: {auc([W[d]['w'] for d in k],bad):.2f} {auc([W[d]['g'] for d in k],bad):.2f} {auc(u,bad):.2f}")
    A+=[(W[d]['w'],W[d]['g'],U[d],P[d][1],town) for d in k]
B=[a[3]>=72 for a in A];print('days',len(A),'dangerous (peak gust>=72):',sum(B))
print('700hPa bin: n, median peak gust, %>=60, %>=72, %>=89')
for lo,hi in((0,20),(20,30),(30,40),(40,50),(50,60),(60,70),(70,80),(80,200)):
    b=[x[3] for x in A if lo<=x[2]<hi]
    if b: print(f"  {lo}-{hi}: {len(b)} {median(b):.0f}",*[f"{100*sum(p>=t for p in b)/len(b):.0f}%" for t in(60,72,89)])
for nm,i,ts_ in(('town gust',1,(30,35,40,50)),('town sustained',0,(10,15,20,30)),('700hPa',2,(40,45,50,55,60,65,70,80))):
    for t in ts_:
        f=[x for x in A if x[i]>=t];h=sum(x[3]>=72 for x in f);print(f"  {nm}>={t}: flags {len(f)} precision {100*h/max(1,len(f)):.0f}% catches {100*h/sum(B):.0f}%")
for n in('zermatt','davos','engelberg'):
    f=[x for x in A if x[4]==n and x[2]>=60];print('  per town 700hPa>=60',n,len(f),sum(x[3]>=72 for x in f),'of',sum(x[3]>=72 for x in A if x[4]==n))
W=wx('truckee');U=up('truckee');F=set()
for e in json.load(open(D+'warn_truckee.json'))['events']:
    if e['phenomena'] in('HW','WI') and e['significance'] in('W','Y'):
        a,b=[dt.datetime.fromisoformat(e[q].rstrip('Z'))-dt.timedelta(hours=8) for q in('issue','expire')];d=a.date()
        while d<=b.date():
            if a<dt.datetime.combine(d,dt.time(18)) and b>dt.datetime.combine(d,dt.time(8)): F.add(d.isoformat())
            d+=dt.timedelta(1)
k=[d for d in W if d in U];y=[d in F for d in k];print('truckee warnings',sum(y),'AUC town wind %.2f gust %.2f 700hPa %.2f'%tuple(auc(v,y) for v in([W[d]['w'] for d in k],[W[d]['g'] for d in k],[U[d] for d in k])))
