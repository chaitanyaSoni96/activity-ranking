from areas import G,km,T
C={'saltlake':(40.76078,-111.89105),'denver':(39.73915,-104.9847),'boulder':(40.01499,-105.27055),'grenoble':(45.17869,5.71479),'geneva':(46.20222,6.14569),'zurich':(47.36667,8.55),'munich':(48.13743,11.57549),'oslo':(59.91273,10.74609),'sapporo':(43.06667,141.35),'vancouver':(49.24966,-123.11934),'granada':(37.18817,-3.60667),'queenstown':(-45.03023,168.66271),'santiago':(-33.45694,-70.64827),'bariloche':(-41.14557,-71.30822),'seattle':(47.60621,-122.33207),'reykjavik':(64.13548,-21.89541),'sofia':(42.69751,23.32415),'como':(45.80819,9.0832),'nice':(43.70313,7.26608),'fortwilliam':(56.8165,-5.1121),'keswick':(54.6013,-3.1347),
'london':(51.50853,-.12574),'madrid':(40.4165,-3.70256),'paris':(48.85341,2.3488),'rome':(41.89193,12.51133),'amsterdam':(52.37403,4.88969),'berlin':(52.52437,13.41053),'miami':(25.77427,-80.19366),'sydney':(-33.86785,151.20732),'singapore':(1.28967,103.85007),'dubai':(25.07725,55.30927),'newyork':(40.71427,-74.00597),'barcelona':(41.38879,2.15899),'newquay':(50.41557,-5.07319),'biarritz':(43.48012,-1.55558),'melbourne':(-37.814,144.96332),'tokyo':(35.6895,139.69171),'chicago':(41.85003,-87.65005),'milan':(45.46427,9.18951)}
C={**{k:v[:2] for k,v in T.items()},**C}
print('place: areas (lift, >=100 m drop) within 15/20/25/35/50 km ; best at 35')
for n,(a,o) in C.items():
    d=[(km(a,o,x['la'],x['lo']),x) for x in G if abs(x['la']-a)<.7]
    q=[(x['lifts']/(k+5),k,x) for k,x in d if k<=35];b=max(q,key=lambda t:t[0]) if q else None
    print(f"{n:11}",*[sum(k<=r for k,_ in d) for r in(15,20,25,35,50)],'|',(f"{b[2]['n'][:32]} {b[1]:.0f}km {b[2]['min']:.0f}-{b[2]['max']:.0f} lifts {b[2]['lifts']}" if b else '-'))
