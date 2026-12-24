"""Build one tidy daily table per city: leisure-ish daytime count index + 08:00-18:00 weather."""
import json,math,os,zipfile,io,sys
import numpy as np,pandas as pd
B='outdoor/';D=B+'data/'
def soc(f,key='n'):
    j=pd.DataFrame(json.load(open(D+f)));j['d']=j.d.str[:10];j[key]=j[key].astype(float);return j
def index(wide):
    """many counters -> one index: median over counters of log(count / counter's own monthly median); needs half of counters"""
    L=np.log(wide.where(wide>0));L.index=pd.to_datetime(L.index)
    M=L.groupby([L.index.year,L.index.month]).transform('median');R=L-M
    keep=R.columns[R.notna().mean()>.5];R=R[keep];ok=R.notna().sum(axis=1)>=max(1,len(keep)/2)
    # restore the common month level so season is not removed here
    lev=(M[keep]-M[keep].mean()).mean(axis=1)
    s=(R.median(axis=1)+lev)[ok];s.index=s.index.strftime('%Y-%m-%d')
    a,b=R.iloc[:,::2].median(axis=1),R.iloc[:,1::2].median(axis=1)
    return s,len(keep),(a,b)
HALF={}
def counts(c):
    if c=='chicago': j=soc('chicago.json');return np.log(j.set_index('d').n)
    if c=='austin':
        j=pd.concat([soc(f'austin_{y}.json') for y in range(2014,2018)]);return np.log(j.groupby('d').n.sum())
    if c=='nyc': j=soc('brooklyn.json');j=j[(j.h.astype(int)==11)&(j.n>50)];return np.log(j.set_index('d').n)
    if c=='seattle': j=soc('elliott.json');j=j[(j.h.astype(int)>=11)&(j.n>5)];return np.log(j.set_index('d').n)
    if c=='dc':
        z=zipfile.ZipFile(B+'probe/uci.zip');h=pd.read_csv(io.BytesIO(z.read('hour.csv')));h=h[h.hr.between(8,18)];return np.log(h.groupby('dteday').casual.sum().clip(lower=1))
    if c=='seoul':
        z=zipfile.ZipFile(B+'probe/seoul.zip');h=pd.read_csv(io.BytesIO(z.read('SeoulBikeData.csv')),encoding='latin1');h=h[(h['Hour'].between(8,18))&(h['Functioning Day']=='Yes')]
        h['d']=pd.to_datetime(h.Date,format='%d/%m/%Y').dt.strftime('%Y-%m-%d');g=h.groupby('d')['Rented Bike Count'];return np.log(g.sum()[g.size()==11])
    if c=='zurich':
        z=pd.read_csv('wind-year/data/zurich.csv',usecols=['timestamp','location_name','pedestrians_count']);z=z[z.location_name.str.contains('Bahnhofstrasse')]
        t=pd.to_datetime(z.timestamp,utc=True).dt.tz_convert('Europe/Zurich');z=z.assign(d=t.dt.strftime('%Y-%m-%d'),h=t.dt.hour);z=z[z.h.between(8,18)]
        g=z.groupby(['d','location_name']).pedestrians_count.agg(['sum','count']).reset_index();g=g[g['count']>=11];w=g.pivot(index='d',columns='location_name',values='sum')
    if c=='melbourne':  # river, gardens, waterfront, tourist bridges
        m=pd.read_csv(D+'mel_daily.csv',sep=';',encoding='utf-8-sig');m=m[m.h>=11];m['d']=m.sensing_date.str[:10];w=m[m.location_id.isin([5,14,35,29,123,124,161,8,10,11,12,72,95,138,139,136])].pivot(index='d',columns='location_id',values='n')
    if c=='brisbane':   # river walks, gardens, cliffs - pedestrians, full day
        b=pd.read_csv(D+'brisbane.csv',sep=';',encoding='utf-8-sig');w=b.set_index('date')[[k for k in b if k in('a008_pedestrian','a013_pedestrian','a021_pedestrian','a023_pedestrian','a025_pedestrian','a028_pedestrian','a016e_pedestrian','a016w_pedestrian','a019_pedestrian','a030_pedestrian','a032_pedestrian')]]
    if c=='dublin':
        P=[]
        for y in range(2022,2026):
            x=pd.read_csv(D+f'dublin_{y}.csv',encoding='utf-8-sig',low_memory=False);t=pd.to_datetime(x.iloc[:,0],dayfirst=True,errors='coerce',format='mixed')
            k=[q for q in x.columns if any(s in q for s in('Grafton','College Green','Dame Street','Westmoreland','Liffey','Bachelors','Aston Quay','Temple','Connell')) and not q.strip().endswith((' IN',' OUT','IN','OUT')) and 'Cycl' not in q]
            z=x[k].apply(pd.to_numeric,errors='coerce').assign(d=t.dt.strftime('%Y-%m-%d'),h=t.dt.hour);z=z[z.h.between(8,18)];g=z.groupby('d')[k];s=g.sum(min_count=11);s.columns=[q.replace(' Pedestrian','').strip()+f'|{y}' for q in s];P.append(s)
        w=pd.concat(P)
        # columns are per-year, so index within each year then join
        out=[];hs=[]
        for y in range(2022,2026):
            u=w[[q for q in w if q.endswith(str(y))]];u=u[u.index.str.startswith(str(y))];s,n,h=index(u);out.append(s);hs.append(h)
        HALF[c]=(pd.concat([h[0] for h in hs]),pd.concat([h[1] for h in hs]),n);return pd.concat(out)
    s,n,h=index(w);HALF[c]=(h[0],h[1],n);return s
def weather(c):
    j=json.load(open(D+f'wx_{c}.json'));h=pd.DataFrame(j['hourly']);h['d']=h.time.str[:10];h['hr']=h.time.str[11:13].astype(int);dd=pd.DataFrame(j['daily']).set_index('time')
    x=h[h.hr.between(8,18)];g=x.groupby('d');o=pd.DataFrame(dict(rain=g.precipitation.sum(),rh=g.precipitation.apply(lambda v:(v>=.1).sum()),rh5=g.precipitation.apply(lambda v:(v>=.5).sum()),Tmean=g.temperature_2m.mean(),ATmax=g.apparent_temperature.max(),ATmean=g.apparent_temperature.mean(),
        w=g.wind_speed_10m.max(),g=g.wind_gusts_10m.max(),cloud=g.cloud_cover.mean(),RHmin=g.relative_humidity_2m.min(),RH=g.relative_humidity_2m.mean()))
    f=h.groupby('d');o['rain24']=f.precipitation.sum();o['sunh']=f.sunshine_duration.sum()/3600;o['T']=dd.temperature_2m_max;o['L']=dd.daylight_duration/3600;o['frac']=(o.sunh/o.L).clip(0,1)
    o['g']=o[['g','w']].max(axis=1)
    t=pd.to_datetime(o.index);doy=t.dayofyear.values;T=o['T'].values
    # "normal" max for the time of year: harmonic fit over the city's own series
    H=np.column_stack([np.ones(len(T))]+[f(2*np.pi*k*doy/365.25) for k in(1,2) for f in(np.sin,np.cos)]);ok=~np.isnan(T);b=np.linalg.lstsq(H[ok],T[ok],rcond=None)[0];o['norm']=H@b
    o['last30']=o['T'].rolling(30,min_periods=20).mean().shift(1)
    return o.dropna(subset=['T','rain','norm'])
HOL={'chicago':'US','austin':'US','nyc':'US','dc':'US','seattle':'US'}
def table(c):
    W=weather(c);y=counts(c).rename('y');R=W.join(y,how='inner');R=R[np.isfinite(R.y)];t=pd.to_datetime(R.index);R['wd']=t.dayofweek;R['ym']=t.year*100+t.month;R['m']=t.month;R['yr']=t.year;R['wk']=t.map(lambda q:q.toordinal()//7)
    md=t.strftime('%m-%d');R=R[~((md>='12-23')|(md<='01-02'))].copy();R['city']=c;R['d']=R.index
    # drop holidays, closures and sensor faults: residual > 4.5 robust SD from calendar + simple weather fit (weather in, so bad-weather days are not dropped)
    for _ in range(2):
        X=np.hstack([cal(R),np.column_stack([R['T']/10,(R['T']/10)**2,np.log1p(R.rain),R.frac])]);e=R.y-X@np.linalg.lstsq(X,R.y,rcond=None)[0];s=1.4826*np.median(abs(e));n0=len(R);R=R[abs(e)<4.5*s].copy()
    return R
def cal(R):
    """weekday, each calendar month of each year, and weekend x season"""
    M=pd.get_dummies(R.ym).values.astype(float);w=pd.get_dummies(R.wd).values.astype(float)[:,1:];we=(R.wd>=5).values.astype(float);a=2*np.pi*R.m.values/12
    return np.column_stack([M,w,we*np.sin(a),we*np.cos(a)])
def resid(R,v):
    X=cal(R);return v-X@np.linalg.lstsq(X,v,rcond=None)[0]
CITY=['zurich','dublin','seattle','chicago','nyc','dc','seoul','melbourne','austin','brisbane']
if __name__=='__main__':
    A=[]
    for c in CITY:
        if not os.path.exists(D+f'wx_{c}.json'): print(c,'no weather yet');continue
        W=weather(c);n0=len(W.join(counts(c).rename('y'),how='inner'));R=table(c);A.append(R)
        h=HALF.get(c);print(f"{c}: {R.d.min()}..{R.d.max()} days={len(R)} (of {n0}) counters={h[2] if h else 1} Tmax p5/50/95={np.percentile(R['T'],[5,50,95]).round(1)} wet>=1mm={100*(R.rain>=1).mean():.0f}% >=30C={100*(R['T']>=30).mean():.0f}% sd(y)={R.y.std():.2f} sd(resid)={resid(R,R.y.values).std():.2f}")
    pd.concat(A).to_pickle(B+'all.pkl')
    import pickle;pickle.dump(HALF,open(B+'half.pkl','wb'))
