# highest score Open-Meteo's thunderstorm formula can give when showers are always 0 (HRRR), latitude >= 30
# weights: cape .25, cin .15, li .15, precip fallback .25*.6, pbl .075, gust .075; then x0.7 because showers <= 0; code 95 needs > 60
W=dict(cape=.25,cin=.15,li=.15,rain=.15,pbl=.075,gust=.075);T=sum(W.values())
print('max',100*.7,'needs weighted mean >',60/.7)
S=lambda **k:70*sum(W[a]*k[a] for a in W)/T
print('CAPE 2500, CIN<=15, LI -8, rain 3.2 mm/h, PBL 1500 m, gust 9 m/s:',round(S(cape=1,cin=1,li=1,rain=1,pbl=1,gust=4/13),1))
print('CAPE 2000, CIN 15, LI -6, rain 3.2 mm/h, PBL 1200 m, gust 10 m/s:',round(S(cape=1700/2200,cin=1,li=.75,rain=1,pbl=.75,gust=5/13),1))
