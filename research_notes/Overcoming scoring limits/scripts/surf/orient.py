import json,math,os,sys
from elev import R,B,pt
T=json.load(open('data/towns.json'));T['wrightsville']=(34.2085,-77.7964);E=json.load(open('data/elev.json'))
def norm(a): return a%360
def diff(a,b): return abs((a-b+180)%360-180)
def vm(L): # list of (bearing,weight)
    x=sum(w*math.sin(math.radians(b)) for b,w in L);y=sum(w*math.cos(math.radians(b)) for b,w in L);n=sum(w for _,w in L)
    return (norm(math.degrees(math.atan2(x,y))),math.hypot(x,y)/n) if n else (None,0)
def sea_dir(e): return vm([(B[j],1) for i in range(5) for j in range(20) if e[i*20+j] is not None and e[i*20+j]<=0])
# Natural Earth land
NE=None
def ne_load():
    global NE;NE=[]
    for f in json.load(open('dl_ne/ne10land.geojson'))['features']:
        g=f['geometry'];P=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
        for p in P:
            xs=[c[0] for c in p[0]];ys=[c[1] for c in p[0]];NE.append((min(xs),max(xs),min(ys),max(ys),p))
def land(la,lo):
    for a,b,c,d,p in NE:
        if a<=lo<=b and c<=la<=d:
            ins=False
            for r in p:
                j=len(r)-1
                for i in range(len(r)):
                    (x1,y1),(x2,y2)=r[i][:2],r[j][:2]
                    if (y1>la)!=(y2>la) and lo<(x2-x1)*(la-y1)/(y2-y1)+x1: ins=not ins
                    j=i
            if ins: return True
    return False
def xy(la0,lo0,la,lo): return (lo-lo0)*111.32*math.cos(math.radians(la0)),(la-la0)*111.2
def osm(k):
    f=f'data/ovb_{k}.json'
    if not os.path.exists(f): f=f'data/ov_{k}.json'
    if k=='newquay' and not os.path.exists(f): f='data/ov_overpass-api.de.json'
    try: return json.load(open(f))['elements']
    except Exception: return None
def segs(k):
    la0,lo0=T[k];S=[]
    for w in osm(k) or []:
        if w.get('tags',{}).get('natural')!='coastline': continue
        g=w['geometry']
        for a,b in zip(g,g[1:]):
            x1,y1=xy(la0,lo0,a['lat'],a['lon']);x2,y2=xy(la0,lo0,b['lat'],b['lon']);L=math.hypot(x2-x1,y2-y1)
            if L: S.append(((x1+x2)/2,(y1+y2)/2,norm(math.degrees(math.atan2(x2-x1,y2-y1))+90),L)) # sea on the right
    return S
def beaches(k):
    la0,lo0=T[k];S=segs(k);o=[]
    for w in osm(k) or []:
        t=w.get('tags',{})
        if t.get('natural')!='beach' or 'geometry' not in w: continue
        P=[xy(la0,lo0,a['lat'],a['lon']) for a in w['geometry']]
        N=[(b,L) for x,y,b,L in S if min((x-p)**2+(y-q)**2 for p,q in P)<.15**2]
        ln=sum(L for _,L in N)
        if ln>.15: d,c=vm(N);o.append((round(ln,2),t.get('name','?'),round(d),round(c,2),round(min(math.hypot(*p) for p in P),1)))
    return sorted(o,reverse=True)
TR={'newquay':[315],'biarritz':[270],'santacruz':[180,225,135],'bondi':[157],'ericeira':[315],'jbay':[112],'hossegor':[270],'barcelona':[112],'huntington':[225]}
if __name__=='__main__':
    ne_load()
    print(len(NE),'NE polygons')
    out={}
    for k,(la,lo) in T.items():
        r={}
        if E.get(k): r['elev']=sea_dir(E[k])
        e=[-0.0 if not land(*pt(la,lo,b,d)) else 9 for d in R for b in B];r['ne']=sea_dir(e)
        S=segs(k)
        if S:
            near=min(math.hypot(x,y) for x,y,_,_ in S);r['near']=near
            r['osm2']=vm([(b,L) for x,y,b,L in S if math.hypot(x,y)<near+2]);r['osm8']=vm([(b,L) for x,y,b,L in S if math.hypot(x,y)<8])
        try:
            H=json.load(open(f'data/sea_{k}.json'));h=H['hourly'];r['wave']=vm([(d,x*x) for d,x in zip(h['wave_direction'],h['wave_height']) if d is not None and x is not None]);r['cell']=(H['latitude'],H['longitude'],round(math.hypot(*xy(la,lo,H['latitude'],H['longitude'])),1))
        except Exception: pass
        out[k]=r
        f=lambda v:'  --  ' if not v or v[0] is None else f'{v[0]:3.0f}({v[1]:.2f})'
        er=lambda v: '' if not v or v[0] is None or k not in TR else f"[{min(diff(v[0],t) for t in TR[k]):.0f}]"
        print(f"{k:12s} truth {TR.get(k)} | elev {f(r.get('elev'))}{er(r.get('elev'))} NE {f(r['ne'])}{er(r['ne'])} OSM2 {f(r.get('osm2'))}{er(r.get('osm2'))} OSM8 {f(r.get('osm8'))}{er(r.get('osm8'))} waves {f(r.get('wave'))}{er(r.get('wave'))} | shore {r.get('near',0):.1f}km cell {r.get('cell')}")
    json.dump(out,open('data/orient.json','w'))
    for k in T:
        b=beaches(k)
        if b: print(k,b[:9])
