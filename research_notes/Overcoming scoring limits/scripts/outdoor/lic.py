import json,urllib.request,re
for u in('https://data.seattle.gov/api/views/4qej-qvrz.json','https://data.cityofchicago.org/api/views/fg6s-gzvg.json'):
    try: j=json.load(urllib.request.urlopen(u,timeout=20));print(u,j.get('licenseId'),j.get('license'),j.get('name'))
    except Exception as e: print(u,repr(e)[:80])
for u,p in(('https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset','Creative Commons[^<]{0,80}'),('https://archive.ics.uci.edu/dataset/560/seoul+bike+sharing+demand','Creative Commons[^<]{0,80}'),('https://data.stadt-zuerich.ch/dataset/hystreet_fussgaengerfrequenzen','(?i)(cc0|creative commons|cc-zero)[^<]{0,60}'),('https://data.kent.ac.uk/558/','(?i)(creative commons|cc by|restricted|licen[cs]e)[^<]{0,60}')):
    try: h=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read().decode('utf8','ignore');print(u,sorted(set(m.group(0) for m in re.finditer(p,h)))[:4])
    except Exception as e: print(u,repr(e)[:80])
