import json,urllib.request,statistics as st
def get(u): return json.load(urllib.request.urlopen(u,timeout=25))
V='temperature_2m,snowfall,rain,snow_depth,freezing_level_height,wind_gusts_10m,wind_speed_10m,wind_speed_700hPa'
P=[('Mayrhofen town',47.16716,11.86293,(None,633,1500,2400,'nan')),('Mayrhofen skiarea',47.155,11.82,(None,1550,2400)),('Zermatt town',46.02126,7.74912,(None,2700,3800)),('Niseko town',42.808,140.684,(None,700,1150)),('Aspen town',39.1911,-106.81754,(None,2900,3400))]
for n,a,o,E in P:
    for e in E:
        r=get(f"https://api.open-meteo.com/v1/forecast?latitude={a}&longitude={o}&hourly={V}&forecast_days=7&timezone=auto"+(f"&elevation={e}" if e else ''))
        h=r['hourly'];m=lambda k:[x for x in h[k] if x is not None]
        print(f"{n:18} elev={e} -> resp elev {r['elevation']} cell {r['latitude']:.3f},{r['longitude']:.3f} | T mean {st.mean(m('temperature_2m')):.1f} snowfall {sum(m('snowfall')):.1f} cm rain {sum(m('rain')):.1f} depth0 {m('snow_depth')[0]} depthmax {max(m('snow_depth'))} FL {st.mean(m('freezing_level_height')):.0f} gustmax {max(m('wind_gusts_10m'))} 700 {max(m('wind_speed_700hPa'))}")
