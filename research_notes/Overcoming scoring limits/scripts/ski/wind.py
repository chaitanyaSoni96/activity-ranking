import csv,json,sys,io,zipfile,datetime as dt,os,glob
sys.path.insert(0,'wind-year')
from lib import spear,auc
B='ski/'; WY='wind-year/data/'
def daily(it,off):
    o={}
    for t,g in it:
        t+=dt.timedelta(hours=off)
        if 8<=t.hour<=18: x=o.setdefault(t.date().isoformat(),[0,0]);x[0]=max(x[0],g);x[1]+=1
    return o
def ch(files):
    for f in files:
        for r in csv.DictReader(open(f,encoding='latin-1'),delimiter=';'):
            d=r['reference_timestamp']
            if d[6:10] in('2025','2026') and r['fu3010h1']: yield dt.datetime.strptime(d,'%d.%m.%Y %H:%M'),float(r['fu3010h1'])
def se(f):
    for l in open(f,encoding='utf-8-sig'):
        p=l.split(';')
        if len(p)>3 and p[0][:4] in('2025','2026') and p[0][:2]=='20':
            try: yield dt.datetime.strptime(p[0]+p[1],'%Y-%m-%d%H:%M:%S'),float(p[2])*3.6
            except ValueError: pass
def de(i):
    z=zipfile.ZipFile(B+f'dwd/{i}.zip');n=[x for x in z.namelist() if x.startswith('produkt')][0]
    for r in csv.DictReader(io.TextIOWrapper(z.open(n),'latin-1'),delimiter=';',skipinitialspace=True):
        r={k.strip():v.strip() for k,v in r.items() if k}
        if float(r['FX_911'])>=0: yield dt.datetime.strptime(r['MESS_DATUM'],'%Y%m%d%H'),float(r['FX_911'])*3.6
def cg():
    # Cairngorm ISD: gust OC1 if reported, else sustained WND (m/s*10)
    for y in(2024,2025):
        for r in csv.DictReader(open(B+f'st/isd_cg_{y}.csv')):
            g=(r.get('OC1') or '').split(',')[0]; w=r['WND'].split(',')
            v=None
            if w[3]!='9999' and w[4] in '0145' : v=int(w[3])*.36
            if v is not None: yield dt.datetime.fromisoformat(r['DATE']),v
C=lambda s:sorted(glob.glob(B+f'st/ch_{s}_*.csv'))
S={'brocken':(1135,lambda:de('00722'),1),'hoe':(1133,lambda:ch(C('hoe')),1),'syl':(1030,lambda:se(B+'st/se_syl.csv'),1),'stek':(1037,lambda:se(B+'st/se_stek.csv'),1),'bla':(1087,lambda:se(B+'st/se_bla.csv'),1),'fichtel':(1213,lambda:de('01358'),1),'nap':(1404,lambda:ch(C('nap')),1),'arber':(1436,lambda:de('01832'),1),'feldberg':(1486,lambda:de('01346'),1),'cha':(1599,lambda:ch(C('cha')),1),'dol':(1670,lambda:ch(C('dol')),1),'cma':(2480,lambda:ch(C('cma')),1),'wfj':(2691,lambda:ch([WY+'st_wfj.csv']),1),'tit':(3040,lambda:ch([WY+'st_tit.csv']),1),'gor':(3129,lambda:ch([WY+'st_gor.csv']),1),'cg':(1245,cg,0)}
L={925:800,850:1500,800:1900,700:3000,600:4200}
def fc(n):
    H=json.load(open(B+f'om/w_{n}.json'))['hourly'];o={}
    for i,t in enumerate(H['time']):
        if 8<=int(t[11:13])<=18:
            r=o.setdefault(t[:10],{})
            for k in list(L)+['g','w']:
                v=H['wind_gusts_10m' if k=='g' else 'wind_speed_10m' if k=='w' else f'wind_speed_{k}hPa'][i]
                if v is not None: r[k]=max(r.get(k,0),v)
    return o
def interp(r,e):
    P=sorted((h,r[k]) for k,h in L.items() if k in r)
    if not P: return None
    if e<=P[0][0]: return P[0][1]
    for (a,b),(c,d) in zip(P,P[1:]):
        if e<=c: return b+(d-b)*(e-a)/(c-a)
    return P[-1][1]
def cap(v,a=50,b=70): return 100 if v<=a else 10 if v>=b else 100-90*(v-a)/(b-a)
ALL=[]
if __name__=='__main__':
    print('station elev n peak>=72 | spearman gust925 850 800 700 600 interp | town-gust-field')
    for n,(e,f,off) in S.items():
        if not os.path.exists(B+f'om/w_{n}.json'): continue
        ob=daily(f(),off);F=fc(n);k=[d for d in F if d in ob and ob[d][1]>=(9 if n!='cg' else 7) and d[5:7] in('12','01','02','03')]
        if len(k)<20: print(n,'only',len(k));continue
        y=[ob[d][0] for d in k];bad=[v>=(72 if n!='cg' else 60) for v in y]
        R=[]
        for q in(925,850,800,700,600):
            j=[i for i,d in enumerate(k) if q in F[d]]
            R.append(f"{spear([F[k[i]][q] for i in j],[y[i] for i in j]):.2f}" if len(j)>.8*len(k) else ' -- ')
        x=[interp(F[d],e) for d in k];g=[F[d]['g'] for d in k]
        print(f"{n:9}{e:5} {len(k):4} {sum(bad):3} | {' '.join(R)} {spear(x,y):.2f} | gust {spear(g,y):.2f}  AUC interp {auc(x,bad):.2f} 700 {auc([F[d].get(700,0) for d in k],bad):.2f} gust {auc(g,bad):.2f}")
        ALL+=[(e,n,interp(F[d],e),F[d].get(700),F[d]['g'],ob[d][0],F[d].get(850)) for d in k]
    for lab,sel in(('LOW <1700 m',lambda r:r[0]<1700 and r[1]!='cg'),('HIGH >=2400 m',lambda r:r[0]>=2400)):
        D=[r for r in ALL if sel(r)]
        if not D: continue
        b=sum(r[5]>=72 for r in D);print(f"\n{lab}: {len(D)} days, {b} with gust>=72")
        for nm,i in(('level wind',2),('700',3),('gust field',4)):
            for t in(40,50,60,70):
                q=[r for r in D if r[i] is not None and r[i]>=t];h=sum(r[5]>=72 for r in q);print(f"  {nm}>={t}: flagged {len(q)} right {100*h/max(1,len(q)):.0f}% caught {100*h/max(1,b):.0f}%",end=';')
            print()
        for lo,hi in((0,30),(30,40),(40,50),(50,60),(60,70),(70,300)):
            q=[r for r in D if lo<=r[2]<hi]
            if q: print(f"  level wind {lo}-{hi}: n={len(q)} dangerous {100*sum(r[5]>=72 for r in q)/len(q):.0f}%")
