import pull
from areas import T,pick
pull.J.clear()
W24=('2024-12-15','2025-03-31')
def q(n,k,y=''):
    a,o,e=T[n];d,x=pick(a,o);p={'_town':(a,o,None),'_ttop':(a,o,x['max']),'_atop':(x['la'],x['lo'],x['max'])}[k]
    pull.add(n+k+y,*p,*(W24 if y else ('2025-12-15','2026-03-31')))
for n in('saalbach','kitzbuehel','mayrhofen'): q(n,'_atop');q(n,'_ttop')
for n in('davos','engelberg','zermatt','aviemore','truckee'): q(n,'_atop');q(n,'_town')
for n in('saalbach','kitzbuehel','mayrhofen'): q(n,'_town','24');q(n,'_atop','24')

for k in pull.J: print(*pull.f(k),flush=True)
