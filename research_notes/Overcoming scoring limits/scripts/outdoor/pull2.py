import json,urllib.request,urllib.parse,concurrent.futures as cf,time,os,sys
os.chdir(sys.argv[1]);UA={'User-Agent':'Mozilla/5.0'}
def get(u,o,t=100):
    if os.path.exists(o) and os.path.getsize(o)>1000: return o,'cached'
    for k in range(2):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t).read();open(o,'wb').write(b);return o,len(b)
        except Exception as e: err=repr(e)[:150];time.sleep(2)
    return o,'FAIL '+err
J=[]
q=urllib.parse.quote
for y in range(2014,2020):
    J.append(("https://data.austintexas.gov/resource/tyfh-5r8s.json?$select="+q("checkout_date as d,membership_type as t,count(*) as n")+"&$where="+q(f"checkout_date between '{y}-01-01T00:00:00' and '{y}-12-31T23:00:00' and membership_type in('24 Hour Walk Up Pass','Walk Up','Explorer','Weekender','3-Day Weekender','Single Trip Ride','Single Trip ','Single Trip','24-Hour Kiosk (Austin B-cycle)','7-Day')")+"&$group="+q('d,t')+"&$limit=50000",f'data/austin_{y}.json'))
D='https://data.smartdublin.ie/dataset/cc421859-1f4f-43f6-b349-f4ca0e1c60fa/resource/'
for y,p in {2025:'ca145381-cedf-475a-9b96-6e43b76c8a98/download/pedestrian-counts-1-jan-31-december-2025.csv',2024:'49a7c9a7-715e-4284-b1f4-05f03cd07ddb/download/pedestrian-counts-1-jan-31-december-2024.csv',2023:'0d0f0de2-d82d-404e-8da2-d238de985532/download/pedestrian-counts-1-jan-31-december-2023.csv',2022:'2beeedcc-7fe6-4ae2-b8c7-ee8179686595/download/pedestrian-counts-2022.csv'}.items(): J.append((D+p,f'data/dublin_{y}.csv'))
L='https://bikeshare.metro.net/wp-content/uploads/'
for k,p in {'18q1':'2018/04/metro-bike-share-trips-2018-q1.csv.zip','18q2':'2018/08/metro-bike-share-trips-2018-q2.csv.zip','18q3':'2018/10/metro-bike-share-trips-2018-q3.csv.zip','18q4':'2019/01/metro-bike-share-trips-2018-q4.csv.zip','19q1':'2019/04/metro-bike-share-trips-2019-q1.csv.zip','19q2':'2019/08/metro-bike-share-trips-2019-q2.csv.zip','19q3':'2019/10/metro-bike-share-trips-2019-q3-1.zip','19q4':'2020/01/metro-bike-share-trips-2019-q4.csv.zip'}.items(): J.append((L+p,f'data/la_{k}.zip'))
B='https://data.brisbane.qld.gov.au/api/explore/v2.1/catalog/datasets/'
J+=[(B+'bikeway-counts/exports/csv','data/brisbane.csv'),(B+'bikeway-counts-counter-locations/exports/csv','data/brisbane_loc.csv')]
with cf.ThreadPoolExecutor(10) as p:
    for r in p.map(lambda a:get(*a),J): print(*r)
