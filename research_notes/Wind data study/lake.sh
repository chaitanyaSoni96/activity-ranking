while read n a o; do for t in 1 2 3; do c=$(curl -s -m 12 -w '%{http_code}' -o "data/lake_$n.json" "https://marine-api.open-meteo.com/v1/marine?latitude=$a&longitude=$o&start_date=2025-12-24&end_date=2026-12-22&timezone=auto&daily=wave_height_max,wave_period_max"); [ "$c" = 200 ] && break; sleep 2; done; echo "$n $c"; done <<L
chicago 41.8781 -87.6298
toronto 43.6532 -79.3832
cleveland 41.4993 -81.6944
newquay 50.4155 -5.0732
biarritz 43.4832 -1.5586
santacruz 36.9741 -122.0308
bondi -33.8915 151.2767
barcelona 41.3851 2.1734
telaviv 32.0853 34.7818
L
