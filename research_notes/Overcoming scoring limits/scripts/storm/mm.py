# does another model fix the weather code? 08-18 local, same days for every model
import sys
from ev import *
M={'default':('bm',''),'icon_seamless':('mm','_icon_seamless'),'ecmwf_ifs025':('mm','_ecmwf_ifs025'),'gfs_seamless':('mm','_gfs_seamless')}
def one(names):
    D={k:{(r['city'],r['d']):r for r in rows(names,*v)} for k,v in M.items()};K=set.intersection(*[set(d) for d in D.values()]);K=sorted(K)
    print(names,'days',len(K),'thunder',sum(D['default'][q]['y'] for q in K));y=np.array([D['default'][q]['y'] for q in K],bool)
    Rb=[D['default'][q] for q in K];ix=boot(Rb,None);base=None
    def line(k,F):
        nonlocal base
        F=np.array(F,bool);s=st(F,y);b=np.array([st(F[i],y[i])[2] for i in ix])
        if base is None: base=b
        print(f'  {k:40s} flags {F.sum():4d} right {100*s[0]:3.0f}% catch {100*s[1]:3.0f}% CSI {s[2]:.2f} thunder-free flagged {100*s[3]:4.1f}% | CSI change '+'[{:+.2f},{:+.2f}]'.format(*np.percentile(b-base,[2.5,97.5])))
    cur=lambda r:r['code'] or r['cwet']>=500
    line('default current',[cur(D['default'][q]) for q in K])
    for k in M: line(k+' code only',[D[k][q]['code'] for q in K])
    for k in list(M)[1:]: line(k+' current rule',[cur(D[k][q]) for q in K])
    for k in list(M)[1:]: line('default current OR '+k+' code',[cur(D['default'][q]) or D[k][q]['code'] for q in K])
    for w in(.5,1,2,4): line(f'default code | ecmwf showers>={w} mm',[D['default'][q]['code'] or D['ecmwf_ifs025'][q]['sh']>=w for q in K])
    for k in M: print('  AUC',k,'risk %.3f'%auc(np.array([risk(D[k][q]) for q in K]),y),'showers %.3f'%auc(np.array([D[k][q]['sh'] for q in K]),y),'cape %.3f'%auc(np.array([D[k][q]['cape'] for q in K]),y))
    a=np.mean([[risk(D[k][q]) for q in K] for k in M],axis=0);print('  AUC mean risk of 4 models %.3f'%auc(a,y),'| best CSI: default %.2f, mean %.2f'%(bestcsi(np.array([risk(D['default'][q]) for q in K]),y)[0],bestcsi(a,y)[0]))
import glob
N=[p.split('mm_')[1][:-5] for p in glob.glob('data/mm_*.json')];one(sorted(N))
for n in sorted(N): one([n])
