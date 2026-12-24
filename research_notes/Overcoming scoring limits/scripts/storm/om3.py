import sys;sys.path.insert(0,'.')
from om import *
D=','.join(f'{v}_previous_day{k}' for k in(1,3,6) for v in('cape','precipitation','weather_code'))
pull('pd','miami atlanta houston munich rome denver'.split(),D,a='2026-04-01',b='2026-09-30',host='previous-runs-api')
