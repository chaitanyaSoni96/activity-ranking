import json,urllib.request,urllib.parse,time
Q=[('newquay','Newquay','GB'),('biarritz','Biarritz','FR'),('santacruz','Santa Cruz','US'),('bondi','Bondi Beach','AU'),('ericeira','Ericeira','PT'),('jbay','Jeffreys Bay','ZA'),('hossegor','Soorts-Hossegor','FR'),('barcelona','Barcelona','ES'),('telaviv','Tel Aviv','IL'),('madrid','Madrid','ES'),('huntington','Huntington Beach','US'),('muizenberg','Muizenberg','ZA'),('byron','Byron Bay','AU'),('raglan','Raglan','NZ'),('lahinch','Lahinch','IE'),('sansebastian','San Sebastián','ES')]
o={}
for k,n,c in Q:
    u='https://geocoding-api.open-meteo.com/v1/search?count=10&language=en&name='+urllib.parse.quote(n)
    for a in range(4):
        try: r=json.load(urllib.request.urlopen(u,timeout=12)).get("results",[]);break
        except Exception as e: r=[];time.sleep(1)
    r=[x for x in r if x.get('country_code')==c]
    if k=='santacruz': r=[x for x in r if x.get('admin1')=='California']
    if not r: print(k,'NONE');continue
    x=r[0];o[k]=(x['latitude'],x['longitude']);print(k,x['name'],x.get('admin1'),x['latitude'],x['longitude'],x.get('elevation'),x.get('population'));time.sleep(.2)
json.dump(o,open('data/towns.json','w'))
