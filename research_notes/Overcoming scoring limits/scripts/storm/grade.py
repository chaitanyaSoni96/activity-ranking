# binary cap 50 against graded caps, for a day that would otherwise score 85
from ev import *
def cap_bin(f): return lambda r:50 if f(r) else 100
def ramp(lo,hi,floor): return lambda r:100-(100-floor)*min(1,max(0,(max(risk(r),.5 if r['code'] else 0)-lo)/(hi-lo)))
CAPS={'binary 50, current flag':cap_bin(RULES['current: code | CAPE500 in wet hour']),'binary 50, risk>=0.3':cap_bin(RULES['risk>=0.3']),
'graded 100 at .10 -> 50 at .50':ramp(.1,.5,50),'graded 100 at .20 -> 40 at .70':ramp(.2,.7,40),'graded 100 at .15 -> 30 at .60':ramp(.15,.6,30)}
def go(R,nm):
    y=np.array([r['y'] for r in R],bool);dry=np.array([r['rain']<1 for r in R]);print(f'{nm}: days {len(y)}, thunder {y.sum()}, thunder-free with <1 mm forecast {(~y&dry).sum()}')
    ix=boot(R,None)
    for k,f in CAPS.items():
        L=np.array([max(0,85-f(r)) for r in R])
        ratio=lambda i:L[i][y[i]].mean()/max(1e-9,L[i][~y[i]].mean())
        q=np.percentile([ratio(i) for i in ix],[2.5,97.5]);a=np.arange(len(y))
        print(f'  {k:32s} mean points off: thunder days {L[y].mean():4.1f}, thunder-free {L[~y].mean():4.2f}, ratio {ratio(a):4.1f} [{q[0]:.1f}-{q[1]:.1f}] | thunder days cut 10+ pts {100*(L[y]>=10).mean():.0f}% | thunder-free cut 10+ {100*(L[~y]>=10).mean():.1f}%, 25+ {100*(L[~y]>=25).mean():.1f}% | dry thunder-free cut 10+ {100*(L[~y&dry]>=10).mean():.1f}%')
if __name__=='__main__':
    H='atlanta denver houston kansascity munich vienna rome paris joburg saopaulo singapore tokyo sydney'.split()
    go(rows(TUNE),'tuning cities');go(rows(H),'held-out cities')
