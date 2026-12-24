from score import *
# known ski area + snowmaking season: snow limit never below 40; snow = max(town, area top)
for n,(a,o,e) in T.items():
    if not all(os.path.exists(B+f'om/{n}{s}.json') for s in('_town','_atop')): continue
    d,x=pick(a,o);top=x['max'];mid=(x['min']+top)/2;t=days(n+'_town');q=adj(days(n+'_atop'),top-mid);k=[d for d in t if d in q]
    def sc(r,fl,g):
        dd=max(r['d']);c=band(r['g'],g);free=dict(r,d=[max(dd,.15)]);
        s=score(r,100) if band(dd,[(.05,0),(.15,100)])>=fl else min(fl,score(dict(r,d=[.15]),100)-.35*band(.15,[(.05,0),(.3,60)]))
        return min(max(s,min(fl,s) ),c)
    G=[(60,100),(85,10)]
    m=[dict(q[d],d=[max(max(t[d]['d']),max(q[d]['d']))]) for d in k]
    a=[score(t[d],capt(t[d],e)) for d in k];b=[sc(r,0,G) for r in m];c=[sc(r,40,G) for r in m]
    z=lambda v:f"{sum(y<=.5 for y in v)} ({100*sum(y<=.5 for y in v)/len(v):.0f}%)"
    print(f"{n:11} n={len(k)} zero days: today {z(a)} | area snow {z(b)} | +snowmaking floor {z(c)} | median {st.median(a):.0f} / {st.median(b):.0f} / {st.median(c):.0f} | wind<50 today {sum(capt(t[d],e)<50 for d in k)}, gust@top 60-85 {sum(band(r['g'],G)<50 for r in m)}")
