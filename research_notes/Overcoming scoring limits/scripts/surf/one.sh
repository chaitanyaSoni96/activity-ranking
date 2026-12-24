# name lat lon start end
[ -s data/wx_$1.json ] && exit
for i in 1 2 3; do curl -s -m 45 -o data/t_$1.json -w "$1 %{http_code} %{time_total}\n" "https://historical-forecast-api.open-meteo.com/v1/forecast?latitude=$2&longitude=$3&start_date=$4&end_date=$5&timezone=auto&hourly=wind_speed_10m,wind_direction_10m"; if grep -q '"hourly"' data/t_$1.json; then mv data/t_$1.json data/wx_$1.json; exit; fi; head -c 200 data/t_$1.json; sleep 3; done
