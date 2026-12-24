import sys,math;0
from lib import *
def solve(X,y,l=1e-6):
    p=len(X[0]);A=[[sum(r[i]*r[j] for r in X)+(l if i==j else 0) for j in range(p)]+[sum(r[i]*v for r,v in zip(X,y))] for i in range(p)]
    for i in range(p):
        k=max(range(i,p),key=lambda q:abs(A[q][i]));A[i],A[k]=A[k],A[i]
        for q in range(p):
            if q!=i and A[i][i]:
                f=A[q][i]/A[i][i];A[q]=[a-f*b for a,b in zip(A[q],A[i])]
    return [A[i][p]/A[i][i] for i in range(p)]
def counts(n):
    o={}
    if n=='seattle':
        for r in json.load(open(D+'count_seattle.json')):
            if int(r['h'])>=10: o[r['d'][:10]]=float(r['n'])
    elif n=='melbourne':
        for i in range(4):
            for r in json.load(open(D+f'count_melbourne{i}.json'))['results']:
                if r['h']>500: o[r['sensing_date'][:10]]=r['n']/r['h']
    else:
        c={}
        for r in csv.DictReader(open(D+'zurich.csv',encoding='utf-8')):
            if r['timestamp']<'2025-12-23' or 'Bahnhofstrasse' not in r['location_name']: continue
            t=dt.datetime.fromisoformat(r['timestamp'].rstrip('Z'));s=dt.datetime(2026,3,29,1)<=t<dt.datetime(2026,10,25,1);t+=dt.timedelta(hours=2 if s else 1)
            if 8<=t.hour<=18 and r['pedestrians_count']: x=c.setdefault(t.date().isoformat(),[0,0]);x[0]+=float(r['pedestrians_count']);x[1]+=1
        m=median(v[1] for v in c.values());o={k:v[0] for k,v in c.items() if v[1]>=.9*m}
    return o
for n in ('zurich','melbourne','seattle'):
    W=wx(n);C=counts(n);K=[d for d in sorted(W) if C.get(d,0)>0 and not(d[5:]>='12-23' or d[5:]<='01-02')]
    def base(d):
        w=W[d];q=dt.date.fromisoformat(d);T=w['T']/10
        return [1]+[float(q.weekday()==i) for i in range(1,7)]+[float(q.month==m) for m in range(2,13)]+[T,T*T,math.log1p(w['rain']),w['sun']/10]
    y=[math.log(C[d]) for d in K]
    # drop holidays/closures: large residuals from a calendar-only fit
    X=[base(d) for d in K];b=solve(X,y);r=[v-sum(p*q for p,q in zip(b,x)) for v,x in zip(y,X)];s=1.4826*median(abs(v) for v in r)
    keep=[i for i,v in enumerate(r) if abs(v)<5*s];drop=len(K)-len(keep);K=[K[i] for i in keep];y=[y[i] for i in keep]
    week=[dt.date.fromisoformat(d).toordinal()//7%10 for d in K]
    def cv(extra):
        X=[base(d)+extra(W[d]) for d in K];e=0
        for f in range(10):
            tr=[i for i in range(len(K)) if week[i]!=f];b=solve([X[i] for i in tr],[y[i] for i in tr]);e+=sum((y[i]-sum(p*q for p,q in zip(b,X[i])))**2 for i in range(len(K)) if week[i]==f)
        return (e/len(K))**.5
    V={'no wind':lambda w:[],'sustained':lambda w:[w['w']/10],'gust':lambda w:[w['g']/10],'sust+gust>50':lambda w:[w['w']/10,max(0,w['g']-50)/10],'full-day sust':lambda w:[w['w24']/10],'full-day gust':lambda w:[w['g24']/10]}
    print(f"{n}: days={len(K)} dropped={drop} | CV error:",', '.join(f"{k} {cv(v):.4f}" for k,v in V.items()))
    X=[base(d) for d in K];b=solve(X,y);r=[v-sum(p*q for p,q in zip(b,x)) for v,x in zip(y,X)]
    for key in('g','w'):
        out=[]
        for lo,hi in (((0,30),(30,40),(40,50),(50,60),(60,70),(70,200)) if key=='g' else ((0,10),(10,20),(20,30),(30,40),(40,99))):
            x=[v for v,d in zip(r,K) if lo<=W[d][key]<hi]
            if x:
                m=sum(x)/len(x);se=(sum((q-m)**2 for q in x)/max(1,len(x)-1)/len(x))**.5;out.append(f"{lo}-{hi}: {100*(math.exp(m)-1):+.0f}% ±{196*se:.0f} (n={len(x)})")
        print('   visitors vs expected by','gust' if key=='g' else 'sustained',' | '.join(out))
    wet=[v for v,d in zip(r,K) if W[d]['rain']>=5]
    Xc=[base(d)[:-2] for d in K];b2=solve(Xc,y);r2=[v-sum(p*q for p,q in zip(b2,x)) for v,x in zip(y,Xc)];z=[v for v,d in zip(r2,K) if W[d]['rain']>=5]
    print(f"   for scale: rain>=5mm days {100*(math.exp(sum(z)/len(z))-1):+.0f}% (n={len(z)})")
