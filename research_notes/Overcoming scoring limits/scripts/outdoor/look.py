import json,re,os
for f in('chicago','austin','brooklyn','elliott','fremont'):
    try: j=json.load(open(f'data/{f}.json'));print(f,len(j),j[0],j[-1])
    except Exception as e: print(f,repr(e))
print(open('data/austin_types.json').read()[:3500])
print(open('data/mel_daily.csv').read()[:300]);print(open('data/mel_sensors.csv').read()[:400])
j=json.load(open('probe/bris.json'));print([(r['dataset_id'],r['metas']['default'].get('license')) for r in j.get('results',[])])
j=json.load(open('probe/dub.json'));
for r in j['result']['results'][:4]: print(r['name'],r.get('license_title'),[(x['name'],x['url']) for x in r['resources']][:14])
h=open('probe/lametro.html',errors='ignore').read();print(sorted(set(re.findall(r'https?://[^"\']+\.zip',h)))[:45])
print(open('probe/bergen.csv',errors='ignore').read()[:300],os.path.getsize('probe/bergen.csv'))
