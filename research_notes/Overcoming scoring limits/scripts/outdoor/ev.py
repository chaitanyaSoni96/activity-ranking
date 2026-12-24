import numpy as np,pandas as pd,warnings,sys;warnings.filterwarnings('ignore')
sys.path.insert(0,'outdoor/scripts')
from load import cal,B,CITY
from scipy.stats import rankdata
from scipy.optimize import nnls
def bd(x,p): return np.interp(x,[a for a,_ in p],[b for _,b in p])
R0=[(0,100),(1,85),(5,40),(10,0)];T1=[(-10,0),(10,40),(15,60),(20,90),(24,100),(30,70),(35,0)];S1=[(0,10),(.8,100)];W1=[(20,100),(50,0)];G=[(50,100),(80,10)]
T0=[(0,0),(15,100),(25,100),(35,0)];S0=[(0,30),(8,100)]
RH=[(0,100),(1,85),(4,40),(8,0)]           # rain hours: same shape, judgement
def sub(R,T=None): T=R['T'] if T is None else T;return bd(R.rain,R0),bd(T,T1),bd(R.frac,S1),bd(R.w,W1)
def mix(r,t,s,w,R,W=(.4,.35,.15,.1)): return np.minimum(W[0]*r+W[1]*t+W[2]*s+W[3]*w,bd(R.g,G))
def hci(R):
    T=R['T'];h=R.RHmin;E=np.where(T>26,T-.55*(1-h/100)*(T-14.5),T)   # effective temperature: Thom-type humidity correction, hot side only
    tc=np.select([E>=39,E>=37,E>=35,E>=33,E>=31,E>=29,E>=27,E>=26,E>=23,E>=20,E>=18,E>=15,E>=11,E>=7,E>=0,E>=-5],[0,2,4,5,6,7,8,9,10,9,7,6,5,4,3,2],1)
    c=R.cloud;a=np.select([c<1,c<=10,c<=20,c<=30,c<=40,c<=50,c<=60,c<=70,c<=80,c<=90,c<99.5],[8,9,10,9,8,7,6,5,4,3,2],1)
    p=R.rain24;q=np.select([p<.1,p<3,p<6,p<9,p<=12,p<=25],[10,9,8,5,2,0],-1)
    w=R.w;v=np.select([w<1,w<10,w<20,w<30,w<40,w<50,w<=70],[8,10,9,8,6,3,0],-10)
    return (4*tc+2*a+3*q+v).astype(float)
def fixed(R):
    r,t,s,w=sub(R);o={}
    o['draft']=.3*bd(R.rain24,R0)+.25*bd(R['T'],T0)+.2*w+.25*bd(R.sunh,S0)
    o['current']=mix(r,t,s,w,R)
    o['HCI']=hci(R)
    o['multiplicative']=np.minimum(np.exp(.4*np.log(np.maximum(r,1))+.35*np.log(np.maximum(t,1))+.15*np.log(np.maximum(s,1))+.1*np.log(np.maximum(w,1))),bd(R.g,G))
    o['worst factor']=np.minimum(np.minimum(r,t),bd(R.g,G))
    o['half avg half worst']=np.minimum(.5*o['current']+.5*np.minimum(r,t),bd(R.g,G))
    o['rain ceiling']=np.minimum(o['current'],40+.6*np.minimum(r,t))
    o['rain hours']=mix(bd(R.rh,RH),t,s,w,R)
    o['mm+hours avg']=mix((bd(R.rh,RH)+r)/2,t,s,w,R)
    o['mean temp']=mix(r,bd(R.Tmean+2,T1),s,w,R)
    o['feels-like max']=mix(r,bd(R.ATmax,T1),s,w,R)
    o['feels-like mean']=mix(r,bd(R.ATmean+2,T1),s,w,R)
    o['equal weights']=mix(r,t,s,w,R,(.25,)*4)
    o['sun .25 rain .30']=mix(r,t,s,w,R,(.30,.35,.25,.10))
    for k in(.3,.5): o[f'relative T k={k}']=mix(r,bd(R['T']-k*(R.norm-20),T1),s,w,R)
    o['relative T cold side only']=mix(r,bd(R['T']-.5*np.minimum(R.norm-20,0),T1),s,w,R)
    return o
def rs(X,v): return v-X@np.linalg.lstsq(X,v,rcond=None)[0]
def pc(a,b): a=a-a.mean();b=b-b.mean();return (a@b)/np.sqrt((a@a)*(b@b)) if a.std()>0 and b.std()>0 else 0.
def sp(a,b): return pc(rankdata(a),rankdata(b))
KT=[0,5,10,15,20,25,30,35]
def basis(R,kind):
    r,t,s,w=sub(R)
    if kind=='w4': return np.column_stack([r,t,s,w])/100
    T=np.clip(R['T'].values,-10,40);H=np.column_stack([np.maximum(0,1-abs(T-k)/5) for k in KT]);H[:,0]=np.where(T<0,1,H[:,0]);H[:,-1]=np.where(T>35,1,H[:,-1])
    rr=R.rain.values;K=[0,1,3,6,10];Q=np.column_stack([np.interp(rr,K,np.eye(5)[i]) for i in range(1,5)])
    return np.column_stack([H,Q,R.frac.values,np.maximum(0,R.w.values-20)/10])
class City:
    def __init__(s,R):
        s.R=R;s.X=cal(R);s.y=R.y.values;s.ry=rs(s.X,s.y);s.S={k:np.asarray(v,float) for k,v in fixed(R).items()}
        s.day=np.array([pd.Timestamp(d).toordinal() for d in R.d]);i,j=np.triu_indices(len(R),1);m=(abs(s.day[i]-s.day[j])<=6);s.i,s.j=i[m],j[m];s.wk=R.wk.values
        # weekend + calendar for within-week pairs uses residual turnout; score left raw
    def rho(s,v,ix=None):
        rv=rs(s.X,v);return sp(rv,s.ry) if ix is None else sp(rv[ix],s.ry[ix])
    def pick(s,v,mask=None):
        a=v[s.i]-v[s.j];b=s.ry[s.i]-s.ry[s.j];ok=np.ones(len(a),bool) if mask is None else mask[s.i]&mask[s.j];a,b=np.round(a[ok]),b[ok];return np.mean(np.where(a==0,.5,(a>0)==(b>0)))
def loco(C,kind,train_mask=None,lam=2.):
    """fit pooled on all other cities, predict the left-out one"""
    out={};w={}
    for c in C:
        A=[];Y=[]
        for o in C:
            if o==c: continue
            z=C[o];F=rs(z.X,basis(z.R,kind));y=z.ry/z.ry.std();k=1/np.sqrt(len(y));A.append(F*k);Y.append(y*k)   # each city counts equally
        A,Y=np.vstack(A),np.concatenate(Y)
        if kind=='w4': b,_=nnls(A,Y)
        else: b=np.linalg.solve(A.T@A+lam*1e-3*np.eye(A.shape[1]),A.T@Y)
        out[c]=basis(C[c].R,kind)@b*(100/b.sum() if kind=='w4' else 100);w[c]=b
    return out,w
def allcities():
    A=pd.read_pickle(B+'all.pkl');return {c:City(A[A.city==c]) for c in CITY if (A.city==c).any()}
def summary(D):  # city-level t interval of a difference
    from scipy.stats import t as tt
    D=np.asarray(D);n=len(D);h=tt.ppf(.975,n-1)*D.std(ddof=1)/np.sqrt(n);return D.mean(),D.mean()-h,D.mean()+h,int((D>0).sum()),n
