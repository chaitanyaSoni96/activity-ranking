while read n a o; do for t in 1 2 3; do c=$(curl -s -m 14 -w '%{http_code}' -o "data/up_$n.json" "https://historical-forecast-api.open-meteo.com/v1/forecast?latitude=$a&longitude=$o&start_date=2025-12-24&end_date=2026-12-22&timezone=auto&hourly=wind_speed_700hPa"); echo "$n $c"; [ "$c" = 200 ] && break; sleep 5; done; done <<L
zermatt 46.0207 7.7491
engelberg 46.8200 8.4010
truckee 39.3280 -120.1833
L
