import csv,math,json
R=[r for r in csv.DictReader(open('ski/osm/ski_areas.csv'))]
f=lambda x: float(x) if x not in('',None) else None
A=[]
for r in R:
    if r['has_downhill']!='yes' or r['status']!='operating' or not r['max_elevation_m'] or not r['lat']: continue
    A.append(dict(n=r['name'],la=f(r['lat']),lo=f(r['lng']),lo_m=f(r['min_elevation_m']),hi=f(r['max_elevation_m']),L=int(f(r['lift_count']) or 0),km=f(r['downhill_distance_km']) or 0))
print(len(A),'operating downhill w elevation;',sum(a['L']>0 for a in A),'with lift')
def d(a,b,c,e):
    p=math.pi/180;x=math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((e-b)*p/2)**2;return 12742*math.asin(x**.5)
T=dict(l.split(':') for l in '''Chamonix:45.92375,6.86933,1042
Mayrhofen:47.16716,11.86293,633
Kitzbuehel:47.44637,12.39215,764
Saalbach:47.39153,12.63666,1003
Zermatt:46.02126,7.74912,1616
Engelberg:46.82107,8.40133,1003
Davos:46.80429,9.83723,1558
Whistler:50.11632,-122.95736,670
Truckee:39.32796,-120.18325,1773
Aspen:39.19110,-106.81754,2405
Niseko:42.80800,140.68400,180
Are:63.39909,13.08200,380
Aviemore:57.19533,-3.82570,215
Innsbruck:47.26266,11.39454,574
Granada:37.18817,-3.60667,738
Denver:39.73915,-104.98470,1609
Dubai:25.07725,55.30927,5
London:51.50853,-0.12574,11
Madrid:40.4165,-3.70256,657
Paris:48.85341,2.3488,35
Amsterdam:52.37403,4.88969,-2
Barcelona:41.38879,2.15899,12
Miami:25.77427,-80.19366,2
Sheffield:53.38297,-1.4659,75'''.splitlines())
for n,s in T.items():
    a,o,e=map(float,s.split(','))
    c=sorted(((d(a,o,x['la'],x['lo']),x) for x in A),key=lambda t:t[0])
    near=[(k,x) for k,x in c if k<=25]
    good=[(k,x) for k,x in near if x['L']>=1 and x['hi']-x['lo_m']>=100]
    print(f"\n{n} {e:.0f} m: within 25 km {len(near)}, with lift & >=100 m drop {len(good)}")
    for k,x in sorted(good or near or c[:2],key=lambda t:-t[1]['L']*1)[:4]: print(f"   {k:.0f} km {x['n'][:45]!r} {x['lo_m']:.0f}-{x['hi']:.0f} m lifts {x['L']} km {x['km']:.0f}")
G=[x for x in A if x['L']>=1 and x['hi']-x['lo_m']>=100]
for lab,S in (('lift>=1 & drop>=100',G),('all lift>=1',[x for x in A if x['L']>=1])):
    b=json.dumps([[round(x['la'],3),round(x['lo'],3),int(x['lo_m']),int(x['hi'])] for x in S],separators=(',',':')).encode()
    bn=json.dumps([[x['n'],round(x['la'],3),round(x['lo'],3),int(x['lo_m']),int(x['hi'])] for x in S],separators=(',',':'),ensure_ascii=False).encode()
    import gzip;print(lab,len(S),'json bytes',len(b),'with names',len(bn),'gz',len(gzip.compress(bn)),'binary 12B',12*len(S))
