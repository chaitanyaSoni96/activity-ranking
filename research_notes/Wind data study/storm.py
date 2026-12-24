import re
src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'foot.py')).read().replace("def base(d):","def base(d):",1)
# replace the wind section with a storm-day residual check
i=src.index("    def cv(extra):");exec(src[:i]+'''
    X=[base(d) for d in K];b=solve(X,y);r=[v-sum(p*q for p,q in zip(b,x)) for v,x in zip(y,X)]
    st_=[(v,d) for v,d in zip(r,K) if W[d]['storm']]
    if len(st_)>1:
        z=[v for v,_ in st_];m=sum(z)/len(z);se=(sum((q-m)**2 for q in z)/(len(z)-1)/len(z))**.5
        print(f"{n}: storm days {len(z)}, visitors vs expected given their rain/sun {100*(math.exp(m)-1):+.0f}% +-{196*se:.0f}; median rain {median(W[d]['rain'] for _,d in st_):.1f} mm, median gust {median(W[d]['g'] for _,d in st_):.0f}")
        dry=[W[d] for _,d in st_ if W[d]['rain']<2 and W[d]['g']<50];print(f"   storm days with <2 mm rain and gust<50: {len(dry)}")
    else: print(n,'storm days',len(st_))
''')
from lib import *
import datetime as dt
tot=[0,0,0,0]
for n,z in {'seattle':-8,'chicago':-6,'newyork':-5,'truckee':-8,'santacruz':-8}.items():
    W=wx(n);F=set()
    for e in json.load(open(D+f'warn_{n}.json'))['events']:
        if e['phenomena'] in('SV','TO') and e['significance']=='W': F.add((dt.datetime.fromisoformat(e['issue'].rstrip('Z'))+dt.timedelta(hours=z)).date().isoformat())
    s={d for d in W if W[d]['storm']};F&=set(W);tot=[tot[0]+len(s),tot[1]+len(F),tot[2]+len(s&F),tot[3]+len(W)]
    print(n,'forecast storm days (08-18)',len(s),'severe storm/tornado warning days',len(F),'both',len(s&F))
print('pooled',tot)
