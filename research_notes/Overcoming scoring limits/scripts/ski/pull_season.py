import pull
from areas import T,pick
pull.J.clear()
for n in('mayrhofen','saalbach'):
    a,o,e=T[n];d,x=pick(a,o);pull.add('season_'+n,a,o,(x['min']+x['max'])/2,'2025-10-01','2026-06-30','temperature_2m,relative_humidity_2m')
for k in pull.J: print(*pull.f(k),flush=True)
