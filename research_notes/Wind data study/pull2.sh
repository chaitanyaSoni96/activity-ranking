wx(){ for t in 1 2 3; do curl -s -f -m 15 -o "wx_$1.json" "https://historical-forecast-api.open-meteo.com/v1/forecast?latitude=$2&longitude=$3&start_date=2025-12-24&end_date=2026-12-22&timezone=auto&hourly=wind_speed_10m,wind_gusts_10m,wind_direction_10m,temperature_2m,precipitation,sunshine_duration,snow_depth,weather_code" && break; sleep 4; done; }
(wx davos 46.8043 9.8372; sleep 1; wx engelberg 46.8200 8.4010) &
for s in dav wfj zer gor eng tit; do curl -s -f -m 40 --retry 1 -o "st_$s.csv" "https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn/$s/ogd-smn_${s}_h_recent.csv" & done
curl -s -f -m 50 --compressed -L -o zurich.csv "https://data.stadt-zuerich.ch/dataset/hystreet_fussgaengerfrequenzen/download/hystreet_fussgaengerfrequenzen_seit2021.csv" &
wait
ls -la wx_davos.json wx_engelberg.json st_*.csv zurich.csv
head -2 zurich.csv; tail -1 zurich.csv; head -1 st_wfj.csv; for s in dav wfj zer gor eng tit; do sed -n '2p' st_$s.csv | cut -c1-60; tail -1 st_$s.csv | cut -c1-60; done
