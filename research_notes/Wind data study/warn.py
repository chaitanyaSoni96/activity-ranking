import sys;0
from lib import *
Z={'seattle':-8,'chicago':-6,'newyork':-5,'truckee':-8,'santacruz':-8};A=[]
for n,z in Z.items():
    W=wx(n);F={};names={}
    for e in json.load(open(D+f'warn_{n}.json'))['events']:
        if e['phenomena'] in('HW','WI','EW') and e['significance'] in('W','Y'):
            a,b=[dt.datetime.fromisoformat(e[k].rstrip('Z'))+dt.timedelta(hours=z) for k in('issue','expire')];d=a.date()
            while d<=b.date():
                s=dt.datetime.combine(d,dt.time(8));t=dt.datetime.combine(d,dt.time(18))
                if a<t and b>s: F[d.isoformat()]=1;names[e['name']]=names.get(e['name'],0)+1
                d+=dt.timedelta(1)
    k=list(W);y=[d in F for d in k];A+=[(W[d]['w'],W[d]['g'],d in F) for d in k]
    print(f"{n}: warning days {sum(y)} {names} | AUC sustained {auc([W[d]['w'] for d in k],y):.3f} gust {auc([W[d]['g'] for d in k],y):.3f} full-day gust {auc([W[d]['g24'] for d in k],y):.3f} | median gust on warning days {median([W[d]['g'] for d in F if d in W] or [0]):.0f}")
print('pooled % of days with an official wind warning, by gust:',' | '.join(f"{lo}-{hi}: {100*sum(x[2] for x in b)/len(b):.0f}% (n={len(b)})" for lo,hi in((0,40),(40,50),(50,60),(60,70),(70,80),(80,200)) if (b:=[x for x in A if lo<=x[1]<hi])))
p=sum(x[2] for x in A)
for t in(45,50,55,60,65,70):
    f=[x for x in A if x[1]>=t];h=sum(x[2] for x in f);print(f"  gust>={t}: flags {len(f)}, precision {100*h/len(f):.0f}%, catches {100*h/p:.0f}%")
for t in(25,30,35,40):
    f=[x for x in A if x[0]>=t];h=sum(x[2] for x in f);print(f"  sustained>={t}: flags {len(f)}, precision {100*h/max(1,len(f)):.0f}%, catches {100*h/p:.0f}%")
w=[x for x in A if x[2]];print('warning days with sustained<30:',sum(x[0]<30 for x in w),'<40:',sum(x[0]<40 for x in w),'of',len(w))
