import json,math,urllib.request,time
T=json.load(open('data/towns.json'));T['wrightsville']=(34.2085,-77.7964)
R=[1,2,3,4.5,6.5];B=[i*18 for i in range(20)]
def pt(la,lo,b,d):
    return la+d/111.2*math.cos(math.radians(b)),lo+d/(111.32*math.cos(math.radians(la)))*math.sin(math.radians(b))
if __name__=='__main__':
    o={}
    for k,(la,lo) in T.items():
        P=[pt(la,lo,b,r) for r in R for b in B]
        u='https://api.open-meteo.com/v1/elevation?latitude='+','.join(f'{a:.5f}' for a,_ in P)+'&longitude='+','.join(f'{b:.5f}' for _,b in P)
        for a in range(4):
            try: t=time.time();e=json.load(urllib.request.urlopen(u,timeout=20))['elevation'];break
            except Exception as x: e=None;print(k,x);time.sleep(2)
        o[k]=e
        if e: print(k,f'{time.time()-t:.1f}s','zeros',sum(v==0 for v in e),'|',' '.join(''.join('~' if e[i*20+j]==0 else ('-' if e[i*20+j]<0 else '#') for j in range(20)) for i in range(5)))
        time.sleep(.5)
    json.dump(o,open('data/elev.json','w'))
