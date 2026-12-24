import os,json,sys
from wind import *
sys.path.insert(0,B)
from score import days
from areas import T
R=[];per={}
for n,(e,f,off) in S.items():
    if not os.path.exists(B+f'om/w_{n}.json') or n=='cg': continue
    ob=daily(f(),off);F=fc(n)
    for d in F:
        if d in ob and ob[d][1]>=9 and d[5:7] in('12','01','02','03'): R.append((n,e,F[d]['g'],interp(F[d],e),ob[d][0],F[d].get(700,0)))
print(len(R),'station-days',sorted({r[0] for r in R}),'dangerous',sum(r[4]>=72 for r in R))
for lab,sel in(('all',lambda r:1),('low <1700',lambda r:r[1]<1700),('high',lambda r:r[1]>=2400)):
    Q=[r for r in R if sel(r)];b=sum(r[4]>=72 for r in Q)
    print(lab,len(Q),'gust-at-height bins (n, % dangerous):',[(f"{lo}-{hi}",len(q),round(100*sum(r[4]>=72 for r in q)/len(q))) for lo,hi in((0,30),(30,40),(40,50),(50,60),(60,70),(70,80),(80,90),(90,400)) if False])
    for lo,hi in((0,40),(40,50),(50,60),(60,70),(70,80),(80,90),(90,400)):
        q=[r for r in Q if lo<=r[2]<hi]
        if q: print(f"   {lo}-{hi}: n={len(q)} dangerous {100*sum(r[4]>=72 for r in q)/len(q):.0f}%",end=';')
    print()
    for nm,i,t in(('gust@height',2,65),('gust@height',2,70),('gust@height',2,75),('level wind',3,45),('level wind',3,50),('700',5,50),('700',5,60)):
        q=[r for r in Q if r[i]>=t];h=sum(r[4]>=72 for r in q);print(f"   {nm}>={t}: flagged {len(q)}, right {100*h/max(1,len(q)):.0f}%, caught {100*h/b:.0f}%")
print('REAL USE: ski-area centroid + top elevation, vs measured summit gust')
for t,s in(('davos','wfj'),('engelberg','tit'),('zermatt','gor')):
    for c in('_town','_atop'):
        if not os.path.exists(B+f'om/{t}{c}.json'): continue
        D=days(t+c);ob=daily(S[s][1](),1);k=[d for d in D if d in ob and ob[d][1]>=9];y=[ob[d][0] for d in k];g=[D[d]['g'] for d in k];b=[v>=72 for v in y]
        print(t,c,len(k),'dangerous',sum(b),f"spearman gust {spear(g,y):.2f} 700 {spear([D[d]['lv'].get(700,0) for d in k],y):.2f}; gust>=50 flagged {sum(v>=50 for v in g)} caught {sum(v>=50 and q for v,q in zip(g,b))}; >=65 flagged {sum(v>=65 for v in g)} caught {sum(v>=65 and q for v,q in zip(g,b))}; 700>=50 flagged {sum(D[d]['lv'].get(700,0)>=50 for d in k)} caught {sum(D[d]['lv'].get(700,0)>=50 and q for d,q in zip(k,b))}")
