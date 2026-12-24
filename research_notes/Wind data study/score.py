import json,math
from lib import *
def band(x,p):
    if x<=p[0][0]: return p[0][1]
    if x>=p[-1][0]: return p[-1][1]
    for (a,b),(c,e) in zip(p,p[1:]):
        if a<=x<=c: return b+(e-b)*(x-a)/(c-a)
R0=[(0,100),(1,85),(5,40),(10,0)]
def out(rain,T,sun,day,w,g,mode,rain24=None,sun24=None):
    if mode=='draft': return .3*band(rain24 if rain24 is not None else rain,R0)+.25*band(T,[(0,0),(15,100),(25,100),(35,0)])+.2*band(w,[(20,100),(50,0)])+.25*band(sun24 if sun24 is not None else sun,[(0,30),(8,100)])
    r=band(rain,R0);t=band(T,[(-10,0),(10,40),(15,60),(20,90),(24,100),(30,70),(35,0)])
    s=min(.4*r+.35*t+.15*band(sun/day,[(0,10),(.8,100)])+.1*band(w,[(20,100),(50,0)]),band(g,[(50,100),(80,10)]))
    return min(s,40+.6*min(r,t)) if mode=='ceil' else s
def ski(dep,sf,T,sun,w,mode,up=0):
    if mode=='draft': return 0 if dep<.05 and sf<1 else .35*band(dep,[(.05,0),(.5,100)])+.2*band(sf,[(0,40),(5,100),(20,100),(40,60)])+.2*band(T,[(-20,30),(-10,100),(0,100),(5,40),(10,0)])+.15*band(w,[(20,100),(50,0)])+.1*band(sun,[(0,50),(6,100)])
    s=.35*band(dep,[(.05,0),(.3,60),(.5,85),(.7,100)])+.15*band(sf,[(0,60),(10,100),(20,100),(40,60)])+.2*band(T,[(-30,0),(-20,30),(-10,100),(3,100),(10,30),(15,0)])+.15*band(w,[(15,100),(40,0)])+.15*band(sun,[(0,30),(5,100)])
    return min(s,band(dep,[(.05,0),(.15,100)]),band(up,[(50,100),(70,10)]))
def surf(h,p,w,mode,pc=6):
    if mode=='draft': s=.5*band(h,[(.3,0),(.6,100),(2.5,100),(4,20)])+.3*band(p,[(5,0),(8,60),(12,100)])+.2*band(w,[(10,100),(40,0)])
    else:
        H=band(h,[(.3,0),(.6,60),(1,100),(2,100),(3,50),(4,20),(5,0)]);s=min(.5*H+.3*band(p,[(5,0),(8,60),(11,100)])+.2*band(w,[(10,100),(40,0)]),H,band(w,[(25,100),(45,10)]))
    return min(s,25) if p<pc else s
if __name__=='__main__':
    print('OUTDOOR example days: draft / new / new+ceiling')
    for nm,a in {'ideal 23C dry sunny':(0,23,10,13,12,25),'mild 15C dry sunny':(0,15,8,13,12,25),'cold 5C dry sunny Dec':(0,5,6,8.3,12,25),'cold 5C very sunny':(0,5,8,8.3,12,25),'-10C dry sunny':(0,-10,6,8.3,12,25),'heat 36C dry sunny':(0,36,12,14.5,12,25),'washout 15mm 20C':(15,20,0,13,15,30),'showers 3mm 20C':(3,20,4,13,15,30)}.items(): print(f"  {nm}:",*[round(out(*a,m)) for m in('draft','new','ceil')])
    import runpy,types
    src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'foot.py')).read();ns={};exec(src[:src.index("for n in ('zurich'")],ns)
    for n in('zurich','melbourne','seattle'):
        W=wx(n);C=ns['counts'](n);X=json.load(open(D+f'ex_{n}.json'))['daily'];E={t:(X['daylight_duration'][i]/3600,X['precipitation_sum'][i],X['sunshine_duration'][i]/3600) for i,t in enumerate(X['time'])}
        S={m:{d:out(W[d]['rain'],W[d]['T'],W[d]['sun'],E[d][0],W[d]['w'],W[d]['g'],m,E[d][1],E[d][2]) for d in W if d in E} for m in('draft','new','ceil')}
        K=[d for d in S['new'] if C.get(d,0)>0 and not(d[5:]>='12-23' or d[5:]<='01-02')];y=[math.log(C[d]) for d in K]
        B=[]
        for d in K:
            q=dt.date.fromisoformat(d);B.append([1]+[float(q.weekday()==i) for i in range(1,7)]+[float(q.month==m) for m in range(2,13)])
        b=ns['solve'](B,y);r=[v-sum(p*q for p,q in zip(b,x)) for v,x in zip(y,B)]
        wk=[i for i,d in enumerate(K) if dt.date.fromisoformat(d).weekday()>4]
        print(f"{n}: % days Great/Good/Fair/Poor",{m:[round(100*sum(lo<=v<hi for v in S[m].values())/len(S[m])) for lo,hi in((75,101),(50,75),(25,50),(-1,25))] for m in S},'| rank corr with visitors',{m:(round(spear([S[m][d] for d in K],r),2),'weekend',round(spear([S[m][K[i]] for i in wk],[r[i] for i in wk]),2)) for m in S},'| Dec-Feb Great %',{m:round(100*sum(v>=75 for d,v in S[m].items() if d[5:7] in('12','01','02'))/sum(d[5:7] in('12','01','02') for d in S[m])) for m in S})
    print('SKI');
    for n in('davos','zermatt','engelberg','truckee'):
        W=wx(n);X=json.load(open(D+f'ex_{n}.json'))['daily'];E={t:(X['snowfall_sum'][i],X['sunshine_duration'][i]/3600,X['temperature_2m_max'][i]) for i,t in enumerate(X['time'])};H=json.load(open(D+f'up_{n}.json'))['hourly'];U={}
        for t,v in zip(H['time'],H['wind_speed_700hPa']):
            if 8<=int(t[11:13])<=18: U[t[:10]]=max(U.get(t[:10],0),v)
        k=[d for d in W if d[5:7] in('12','01','02','03')];a=[ski(W[d]['snow'],E[d][0],E[d][2],E[d][1],W[d]['w'],'draft') for d in k];b=[ski(W[d]['snow'],E[d][0],E[d][2],E[d][1],W[d]['w'],'new',U[d]) for d in k]
        su=[ski(W[d]['snow'],E[d][0],E[d][2],E[d][1],W[d]['w'],'new',U[d]) for d in W if d[5:7] in('06','07','08')]
        print(f"  {n} Dec-Mar n={len(k)} median draft {median(a):.0f} new {median(b):.0f}; Great% {100*sum(x>=75 for x in a)/len(a):.0f}->{100*sum(x>=75 for x in b)/len(b):.0f}; zero% {100*sum(x==0 for x in a)/len(a):.0f}->{100*sum(x<=0 for x in b)/len(b):.0f}; summer max {max(su):.0f}")
    print('SURF: daily max inputs (draft) vs 08-18 mean inputs (new)')
    for n in('newquay','biarritz','santacruz','bondi','barcelona','telaviv','chicago'):
        H=json.load(open(D+f'sea_{n}.json'))['hourly'];A={}
        for t,h,p in zip(H['time'],H['wave_height'],H['wave_period']):
            if h is None or p is None: continue
            z=A.setdefault(t[:10],[0,0,[],[]]);z[0]=max(z[0],h);z[1]=max(z[1],p)
            if 8<=int(t[11:13])<=18: z[2].append(h);z[3].append(p)
        try: W=wx(n)
        except Exception: W={}
        q=[(z[0],z[1],sum(z[2])/len(z[2]),sum(z[3])/len(z[3]),W.get(d,{}).get('w',10)) for d,z in A.items() if z[2]]
        o=[surf(a,b,w,'draft') for a,b,_,_,w in q];v={c:[surf(h,p,w,'new',c) for _,_,h,p,w in q] for c in(5,5.5,6)};N=len(q)
        print(f"  {n}{'' if W else ' (calm wind assumed)'}: capped by chop: max<6s {100*sum(x[1]<6 for x in q)/N:.0f}% | mean<6 {100*sum(x[3]<6 for x in q)/N:.0f}% <5.5 {100*sum(x[3]<5.5 for x in q)/N:.0f}% <5 {100*sum(x[3]<5 for x in q)/N:.0f}% | median draft {median(o):.0f} new {median(v[5]):.0f}; Great% {100*sum(x>=75 for x in o)/N:.0f}->{100*sum(x>=75 for x in v[5])/N:.0f}")
