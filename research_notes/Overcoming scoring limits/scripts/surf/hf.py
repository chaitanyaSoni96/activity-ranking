import json,urllib.request,time
o=[]
for off in range(0,716,100):
    for a in range(4):
        try: o+= [r['row'] for r in json.load(urllib.request.urlopen(f"https://datasets-server.huggingface.co/rows?dataset=pfost-bit/surf_forecaster_dataset&config=default&split=train&offset={off}&length=100",timeout=20))['rows']];break
        except Exception as e: print(off,e);time.sleep(2)
for r in o: r.pop('Instruct')
json.dump(o,open('dl_hf/all.json','w'));print(len(o))
