import json
for f in('divvymeta','austinmeta','brooklynmeta'):
    try:
        j=json.load(open(f'probe/{f}.json'));print(f,j.get('name'),j.get('license'),j.get('licenseId'),j.get('attribution'),(j.get('description')or'')[:200])
    except Exception as e: print(f,e)
for f in('melcat','seacat'):
    try:
        j=json.load(open(f'probe/{f}.json'))
        for r in j['results']: print((r['dataset_id'],r['metas']['default'].get('records_count'),r['metas']['default'].get('license')) if f=='melcat' else (r['resource']['id'],r['resource']['name'],r['resource'].get('data_updated_at')))
    except Exception as e: print(f,repr(e))
