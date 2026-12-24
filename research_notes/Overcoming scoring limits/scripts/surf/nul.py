import json,urllib.request,math,time
from orient import T,vm,diff
D=1/12
for k in ('newquay','santacruz','bondi','hossegor','barcelona','jbay','madrid'):
    la,lo=T[k];P=[(la+i*D,lo+j*D) for i in(-2,-1,0,1,2) for j in(-2,-1,0,1,2)]
    u='https://marine-api.open-meteo.com/v1/marine?latitude='+','.join(f'{a:.4f}' for a,_ in P)+'&longitude='+','.join(f'{b:.4f}' for _,b in P)+'&current=wave_height&cell_selection=nearest'
    for a in range(4):
        try: t=time.time();r=json.load(urllib.request.urlopen(u,timeout=20));break
        except Exception as x: r=None;print(k,x);time.sleep(3)
    if not r: continue
    L=[];g=''
    for (a,b),x in zip(P,r):
        s=x['current']['wave_height'] is not None;g+='~' if s else '#'
        e=(b-lo)*math.cos(math.radians(la));n=a-la
        if s and (e or n): L.append((math.degrees(math.atan2(e,n)),1))
    print(k,f'{time.time()-t:.1f}s',vm(L),'N->S rows',' '.join(g[i:i+5] for i in(20,15,10,5,0)))
