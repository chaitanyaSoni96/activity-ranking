import pull
from areas import T,B
S={'davos':(46.85172,9.80484,2290),'rudolf':(47.13492,12.62594,2317),'zermatt':(45.99799,7.70239,2408),'engelberg':(46.78601,8.40948,2149),'obertauern':(47.24889,13.55972,1772)}
OLD={'kitzbuehel':(47.41831,12.35928,1794),'saalbach':(47.32872,12.73794,1956),'innsbruck':(47.20889,11.46222,2251),'davos':(46.85172,9.80484,2290),'zermatt':(45.99799,7.70239,2408),'engelberg':(46.78601,8.40948,2149)}
pull.J.clear()
for n,(a,o,e) in S.items():
    n in T and pull.add('s_'+n+'_town',T[n][0],T[n][1],e,v='snow_depth,temperature_2m'); pull.add('s_'+n+'_sta',a,o,e,v='snow_depth,temperature_2m')
for k in pull.J: print(*pull.f(k),flush=True)
