# terrain-only test: highest of 100 points (one Elevation API call) within 15 km of town; compare to lift data
import json,math,random,time,urllib.request,sys
sys.path.insert(0,'ski')
from areas import G,A,km,T
P={k:v for k,v in T.items()}
P.update({'london':(51.50853,-.12574,11),'madrid':(40.4165,-3.70256,657),'granada':(37.18817,-3.60667,738),'denver':(39.73915,-104.9847,1609),'sheffield':(53.38297,-1.4659,75),
'fortwilliam':(56.8165,-5.1121,10),'keswick':(54.6013,-3.1347,85),'chiangmai':(18.79038,98.98468,310),'laPaz':(-16.5,-68.15,3782),'cusco':(-13.52264,-71.96734,3399),'kathmandu':(27.70169,85.3206,1317),'tenerife':(28.46824,-16.25462,4),'palma':(39.56939,2.65024,17),'funchal':(32.66568,-16.92547,10),'capetown':(-33.92584,18.42322,25),'saltlake':(40.76078,-111.89105,1288),'grenoble':(45.17869,5.71479,214),'como':(45.80819,9.0832,201),'nice':(43.70313,7.26608,10),'hakone':(35.23288,139.10697,600),'bogota':(4.60971,-74.08175,2582),'boulder':(40.01499,-105.27055,1624),'zakopane':(49.29899,19.94885,838),'reykjavik':(64.13548,-21.89541,37),'lhasa':(29.65,91.1,3651),'moab':(38.57332,-109.54984,1227)})
def grid(a,o,R=15):
    q=[(a,o)]
    for r,n in((4,12),(7,20),(10,27),(R,40)):
        for i in range(n): t=2*math.pi*i/n;q.append((a+r/111.2*math.cos(t),o+r/111.2/math.cos(math.radians(a))*math.sin(t)))
    return q[:100]
tp=fp=fn=tn=0
for n,(a,o,e) in P.items():
    q=grid(a,o);u="https://api.open-meteo.com/v1/elevation?latitude=%s&longitude=%s"%(','.join(f"{x:.4f}" for x,_ in q),','.join(f"{y:.4f}" for _,y in q))
    for t in range(10):
        try: h=json.load(urllib.request.urlopen(u,timeout=20))['elevation'];break
        except Exception as x: time.sleep(3);h=None
    if not h: print(n,'fail');continue
    top=max(h);near=[x for x in G if abs(x['la']-a)<.4 and km(a,o,x['la'],x['lo'])<=25];guess=top-e>=500;real=bool(near)
    tp+=guess and real;fp+=guess and not real;fn+=(not guess) and real;tn+=(not guess) and not real
    print(f"{n:12} town {e:5} highest sampled {top:5.0f} (+{top-e:.0f}) guess {'SKI' if guess else '-':4} real {len(near)} {'<<< WRONG' if guess!=real else ''}",flush=True);time.sleep(.5)
print('tp',tp,'fp',fp,'fn',fn,'tn',tn)
