# builds the bundle extract: lift-served downhill areas, elevation range over lifts+runs
import json,math
B='ski/'
def cen(g):
    if g['type']=='Point': return g['coordinates'][:2]
    pts=[]
    def w(c):
        if isinstance(c[0],(int,float)): pts.append(c)
        else: [w(x) for x in c]
    w(g['coordinates']); return [(min(p[i] for p in pts)+max(p[i] for p in pts))/2 for i in(0,1)]
A=[]
for f in json.load(open(B+'osm/ski_areas.geojson'))['features']:
    p=f['properties']
    if 'downhill' not in p['activities'] or p['status']!='operating': continue
    s=p.get('statistics') or {}; l=s.get('lifts') or {}; r=s.get('runs') or {}
    n=sum(x['count'] for x in l.get('byType',{}).values())
    if not n: continue
    E=[(x.get('minElevation'),x.get('maxElevation')) for x in (l,r,s) if x.get('maxElevation') is not None]
    if not E: continue
    o,a=cen(f['geometry']); A.append(dict(n=p['name'] or '',la=a,lo=o,min=min(e[0] for e in E),max=max(e[1] for e in E),lifts=n))
def km(a,b,c,e):
    p=math.pi/180;x=math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((e-b)*p/2)**2;return 12742*math.asin(x**.5)
G=[x for x in A if x['max']-x['min']>=100]
def pick(la,lo,R=25):
    c=[(x['lifts']/(km(la,lo,x['la'],x['lo'])+5),km(la,lo,x['la'],x['lo']),x) for x in G if abs(x['la']-la)<.4 and km(la,lo,x['la'],x['lo'])<=R]
    return max(c,key=lambda t:t[0])[1:] if c else None
T={'chamonix':(45.92375,6.86933,1042),'mayrhofen':(47.16716,11.86293,633),'kitzbuehel':(47.44637,12.39215,764),'saalbach':(47.39153,12.63666,1003),'zermatt':(46.02126,7.74912,1616),'engelberg':(46.82107,8.40133,1003),'davos':(46.80429,9.83723,1558),'whistler':(50.11632,-122.95736,670),'truckee':(39.32796,-120.18325,1773),'aspen':(39.1911,-106.81754,2405),'niseko':(42.808,140.684,180),'are':(63.39909,13.082,380),'aviemore':(57.19533,-3.8257,215),'innsbruck':(47.26266,11.39454,574)}
if __name__=='__main__':
    print(len(A),len(G))
    for n,(a,o,e) in T.items():
        d,x=pick(a,o); print(n,e,'->',x['n'][:40],f"{d:.0f} km {x['la']:.3f},{x['lo']:.3f} {x['min']:.0f}-{x['max']:.0f} mid {(x['min']+x['max'])/2:.0f} lifts {x['lifts']}")
