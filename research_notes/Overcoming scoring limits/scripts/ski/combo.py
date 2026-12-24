import os,json,statistics as st
from score import *
def run():
  print('resort: % score 0 | town ; area top ; max snow of (town, area top) ; + soft gate (known ski area: snow limit floor 40)')
  for n,(a,o,e) in T.items():
    d,x=pick(a,o);top=x['max'];mid=(x['min']+top)/2
    for y in('','24'):
      if not all(os.path.exists(B+f'om/{n}{s}{y}.json') for s in('_town','_atop')): continue
      t=days(n+'_town'+y);q=adj(days(n+'_atop'+y),top-mid);k=[d for d in t if d in q]
      dt=[max(t[d]['d']) for d in k];dq=[max(q[d]['d']) for d in k]
      m={d:dict(q[d],d=[max(max(t[d]['d']),max(q[d]['d']))]) for d in k}
      f0=lambda r:score(r,capt(r,e));f1=lambda r:score(r,capl(r,top));f2=lambda r:score(r,band(r['g'],[(50,100),(80,10)]))
      soft=lambda r:max(f1(r),min(40,capl(r,top)))
      print(f"{n+y:13}{e}->{mid:.0f}/{top:.0f} n={len(k)} zero {Z(t,f0)}% ; {Z(q,f1)}% ; {Z(m,f1)}% | depth med {100*st.median(dt):.0f} ; {100*st.median(dq):.0f} ; {100*st.median(max(a,b) for a,b in zip(dt,dq)):.0f} | median score {M(t,f0)} ; {M(q,f1)} ; {M(m,f1)} | days >=30cm: {round(100*sum(v>=.3 for v in dt)/len(k))}% ; {round(100*sum(v>=.3 for v in dq)/len(k))}% | wind limit below 50 on: today {sum(capt(t[d],e)<50 for d in k)} ; 700 everywhere {sum(band(q[d]['lv'].get(700,0),[(50,100),(70,10)])<50 for d in k)} ; level@top {sum(capl(q[d],top)<50 for d in k)} ; gust@top 50-80 {sum(band(q[d]['g'],[(50,100),(80,10)])<50 for d in k)}")
run()
