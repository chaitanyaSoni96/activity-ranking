import sys;sys.path.insert(0,'.')
from om import *
V='cape,lifted_index,convective_inhibition,precipitation,showers,weather_code'
pull('bm','munich vienna rome'.split(),V)
pull('bm','kansascity joburg saopaulo'.split(),V)
# second models: weather code + ingredients, cities in and out of the tuning set
W='cape,precipitation,showers,weather_code'
pull('mm','chicago miami zurich'.split(),W,m='icon_seamless,ecmwf_ifs025,gfs_seamless')
pull('mm','atlanta denver rome'.split(),W,m='icon_seamless,ecmwf_ifs025,gfs_seamless')
pull('bm','paris singapore tokyo'.split(),V)
# forecasts made 3 and 6 days before
D=','.join(f'{v}_previous_day{k}' for k in(3,6) for v in('cape','precipitation','weather_code'))
pull('pr','chicago miami atlanta'.split(),D,a='2026-04-01',b='2026-10-31',host='previous-runs-api')
pull('pr','munich rome denver'.split(),D,a='2026-04-01',b='2026-10-31',host='previous-runs-api')
pull('b5','chicago newyork miami'.split(),V,a='2025-01-01',b='2025-12-23')
