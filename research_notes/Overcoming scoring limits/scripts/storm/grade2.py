# simple breakpoint version of the graded cap, paired against the binary cap
from ev import *
from grade import CAPS
X=lambda r:r['cape']**.5/14+min(r['rain'],10)**.5
def bp(a,b,fl,code=None):
    def f(r):
        c=100-(100-fl)*min(1,max(0,(X(r)-a)/(b-a)))
        return min(c,code) if r['code'] and code else c
    return f
O={'binary 50, current flag':CAPS['binary 50, current flag'],'x (3.5,100)(5.8,30), code->50':bp(3.5,5.8,30,50),'x (4,100)(6,30), code->50':bp(4,6,30,50),'x (4,100)(6,30), no code':bp(4,6,30),'x (4,100)(6,40), code->60':bp(4,6,40,60)}
def go(R,nm):
    y=np.array([r['y'] for r in R],bool);dry=np.array([r['rain']<1 for r in R]);ix=boot(R,None);base=None;print(nm,len(y),y.sum())
    for k,f in O.items():
        L=np.array([max(0,85-f(r)) for r in R]);g=lambda i:np.array([L[i][y[i]].mean(),L[i][~y[i]].mean()])
        B=np.array([g(i) for i in ix]);B=np.c_[B,B[:,0]/B[:,1]]
        if base is None: base=B
        d=np.percentile(B-base,[2.5,97.5],axis=0);a=g(np.arange(len(y)))
        print(f'  {k:32s} thunder days -{a[0]:.1f} thunder-free -{a[1]:.2f} ratio {a[0]/a[1]:.1f} | vs binary: thunder [{d[0,0]:+.1f},{d[1,0]:+.1f}] thunder-free [{d[0,1]:+.2f},{d[1,1]:+.2f}] ratio [{d[0,2]:+.1f},{d[1,2]:+.1f}] | thunder-free cut 25+: {100*(L[~y]>=25).mean():.1f}%, dry ones cut 10+: {100*(L[~y&dry]>=10).mean():.1f}%')
if __name__=='__main__':
    H='atlanta denver houston kansascity munich vienna rome paris joburg saopaulo singapore tokyo sydney'.split()
    go(rows(TUNE),'tuning');R=rows(H);go(R,'held-out')
    for n in dict.fromkeys(r['city'] for r in R): 
        Q=[r for r in R if r['city']==n];y=np.array([r['y'] for r in Q],bool);p=np.array([risk(r) for r in Q]);print(n,'AUC %.2f'%auc(p,y),'mean risk %.3f seen %.3f'%(p.mean(),y.mean()))
