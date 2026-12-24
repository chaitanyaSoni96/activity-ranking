import json,collections
F=json.load(open('ski/osm/ski_areas.geojson'))['features']
print(len(F)); C=collections.Counter
P=[f['properties'] for f in F]
print(C(p['status'] for p in P)); print(C(','.join(sorted(p['activities'])) for p in P))
D=[p for p in P if 'downhill' in p['activities']]
print('downhill',len(D),C(p['status'] for p in D))
def el(p):
    s=p.get('statistics') or {}; return s.get('minElevation'),s.get('maxElevation')
def lifts(p):
    s=(p.get('statistics') or {}).get('lifts',{}).get('byType',{}); return sum(x['count'] for x in s.values())
O=[p for p in D if p['status']=='operating']
print('operating downhill',len(O),'with elev',sum(el(p)[1] is not None for p in O),'with lifts',sum(lifts(p)>0 for p in O),'named',sum(bool(p['name']) for p in O))
print('sources',C('+'.join(sorted({s['type'] for s in p['sources']})) for p in O))
print('geom',C(f['geometry']['type'] for f in F))
print('drop>=100',sum((el(p)[1] or 0)-(el(p)[0] or 0)>=100 for p in O if el(p)[1]))
print('country',C((p['places'][0]['iso3166_1Alpha2'] if p['places'] else None) for p in O if lifts(p)>0).most_common(25))
