import sys;sys.path.insert(0,'.')
from om import *
W='cape,precipitation,showers,weather_code'
pull('ic','houston kansascity newyork seattle'.split(),W,m='icon_seamless')
pull('ic','joburg saopaulo melbourne sydney'.split(),W,m='icon_seamless')
D=','.join(f'{v}_previous_day{k}' for k in(3,6) for v in('cape','precipitation','weather_code'))
pull('pr','miami atlanta houston munich rome denver'.split(),D,m='icon_seamless',a='2026-04-01',b='2026-09-30',host='previous-runs-api')
