# Open-Meteo wind variables: definitions, gust quality and measured gust/wind ratios

Live calls were made 2026-12-23 18:48-18:55 UTC (2026-12-24 local). Documentation, source code (commit `a974c73`, 2026-12-23) and GitHub issues were read the same day. All speeds are km/h. "Measured" means computed from the API responses listed in the last section. These are **model values, not weather-station observations**.

Options compared: (a) sustained 10 m wind, (b) gusts, (c) sustained wind plus a gust-based cap.

## 1. How does Open-Meteo define the wind variables?

### Takeaway
Hourly wind is an instantaneous model value; hourly gust is documented as the maximum of the preceding hour. The daily fields are simply the largest of the 24 hourly values in the local calendar day, night included.

### Cited Findings
- `wind_speed_10m`: "Instant", 10 m above ground. `wind_gusts_10m`: "Preceding hour max", 10 m above ground. Default unit km/h; `wind_speed_unit` accepts `ms`, `mph`, `kn` — [Forecast API docs](https://open-meteo.com/en/docs)
- `wind_speed_10m_max` and `wind_gusts_10m_max`: "Maximum wind speed and gusts on a day". "Aggregations are a simple 24 hour aggregation from hourly values", with day boundaries set by `timezone` — [Forecast API docs](https://open-meteo.com/en/docs)
- The source code does the same: each daily field is `.max` of its hourly variable — [VariableDaily.swift L164-171](https://github.com/open-meteo/open-meteo/blob/a974c73816a1b690d3e457b94a36f4bd2a6d8bb1/Sources/App/Controllers/VariableDaily.swift#L164-L171)
- Measured: for all 18 places x 7 days, the daily maximum equalled the maximum of the 24 hourly values for both variables — [live call A](https://api.open-meteo.com/v1/forecast)
- Gust definition varies by source model:
  - ECMWF: "Maximum 3 second wind at 10 m height ... as a maximum of the preceding 3 hours" — [ECMWF API docs](https://open-meteo.com/en/docs/ecmwf-api)
  - ICON: gust diagnosed from boundary-layer turbulence, "including a potential enhancement by the SSO parameterization over mountainous terrain", plus a convective part; maxima collected hourly — [IconVariable.swift L172](https://github.com/open-meteo/open-meteo/blob/a974c73816a1b690d3e457b94a36f4bd2a6d8bb1/Sources/App/Icon/IconVariable.swift#L172)
  - ERA5 in the historical weather (archive) API: documented as "Instant", unlike the forecast API — [Historical API docs](https://open-meteo.com/en/docs/historical-weather-api), [issue 237](https://github.com/open-meteo/open-meteo/issues/237)
  - HRRR: an open issue says hourly gusts can use the on-the-hour sample instead of the preceding-hour maximum; a fix was still open on 2026-12-23 — [issue 2187](https://github.com/open-meteo/open-meteo/issues/2187), [PR 2382](https://github.com/open-meteo/open-meteo/pull/2382)
- WMO observing convention: mean wind is a 10-minute average and peak gust is a 3-second average; in hourly reports the gust is the extreme of the last full hour — [WMO-No. 8, ch. 5, preliminary 2018 edition](https://old.wmo.int/extranet/pages/prog/www/IMOP/publications/CIMO-Guide/Prelim_2018_ed/8_I_5_en_MR_tc.pdf)

### Inferences
- "Sustained" is a fair everyday label for `wind_speed_10m`, but Open-Meteo does not call it a 10-minute mean. It is a grid-box model value at one instant per hour.
- The daily gust covers the whole day, while the daily wind samples 24 instants. This pushes API ratios above textbook 10-minute gust factors.
- Night-time wind counts. Measured in winter: of days with a gust of 60+, the share with no 60+ gust between 08:00 and 18:00 was 5 of 11 in London, 12 of 26 in Chicago, 12 of 40 in Biarritz, 10 of 47 in Newquay and 17 of 94 at Aiguille du Midi. A daytime-only score would need hourly data. An open feature request asks for daylight-only maxima ([issue 1238](https://github.com/open-meteo/open-meteo/issues/1238)).

### Gaps
- No Open-Meteo statement was found giving an averaging period for `wind_speed_10m`.

## 2. Are gusts always available, and how good are they?

### Takeaway
Gusts had no nulls in any default `best_match` call. They depend more on the source model than sustained wind does, GFS gusts are a known weak spot, and by days 4-7 both measures are only roughly right.

### Cited Findings

**Availability**
- `best_match` combines regional models over a global backbone of ICON, GFS and ECMWF IFS. If a model lacks a variable or its range ends, "the next coarser model fills the gap with a smooth transition" — [Forecast API docs, Best Match](https://open-meteo.com/en/docs)
- Measured, default model: 0 null gust hours across 18 places x 168 hours, and 0 null days across 15 places x 365 days in the historical forecast API.
- Measured, explicit `models=` (5 places): gusts were entirely null for `jma_seamless` and `ecmwf_aifs025_single`. `bom_access_global` was null for wind and gust. `meteofrance_seamless`, `cma_grapes_global` and `meteoswiss_icon_seamless` ended before day 7.
- Measured, `best_match` daily values were identical to: `icon_seamless` at Chamonix, `ukmo_seamless` at London and Newquay, `gfs_seamless` at Chicago, `ecmwf_ifs` at Wellington. The gust method therefore differs by location.

**Gust lower than wind (physically inconsistent)**
- A maintainer confirms GFS can show wind above gusts and that Open-Meteo does not correct it, to preserve source data — [issue 409](https://github.com/open-meteo/open-meteo/issues/409#issuecomment-1945722457). GFS wind is on a 13 km grid and gusts on a 25 km grid — [issue 1804](https://github.com/open-meteo/open-meteo/issues/1804#issuecomment-4212918260)
- Measured, live: hours with gust < wind were Aspen 57 of 168, Chicago 41, Whistler 27, Denver 13, Chamonix 2, Biarritz 2, Val d'Isere 1, and 0 at the other 11 places. Worst day: Chicago 2026-12-29, max wind 21.1 but max gust 9.7.
- Measured, one year of daily values: gust max < wind max on 5 of 365 days at Whistler village and 0 at the other 14 points.

**What model providers say**
- ECMWF: gust = 10 m wind + turbulence term + at times a convective term. The turbulence part is larger over rough surfaces. "Gusts can be as much as 2 to 3 times the mean wind speed" — [ECMWF Forecast User Guide 9.3](https://confluence.ecmwf.int/display/FUG/Section+9.3+Surface+Wind)
- ECMWF: extreme gusts from vigorous convection are "generally under-estimated, sometimes by a factor of 2"; spuriously large gusts can occur at strongly sheared warm fronts — [same](https://confluence.ecmwf.int/display/FUG/Section+9.3+Surface+Wind)
- ECMWF reduced its gust coefficients to address a growing positive bias. For 24-48 h forecasts over Europe, 12-21 Feb 2022, gust bias was close to 0, **with mountain and coastal stations excluded**. HRES gusts were generally a few m/s too strong for storm Eunice — [ECMWF Newsletter 171](https://www.ecmwf.int/en/newsletter/171/news/wind-gust-predictions-storm-eunice)
- NOAA: the gust is computed "by mixing down momentum from the level at the height of the PBL" — [UPP CALGUST](https://noaa-emc.github.io/UPP/CALGUST_8f.html)
- Meteo-France: a 2025 poster on one 2022 derecho reports the AROME gust diagnostic overestimates gusts at higher horizontal resolution. Read only as a search summary; the PDF was too large to fetch — [ECSS2025-125](https://presentations.copernicus.org/ECSS2025/ECSS2025-125_supplement.pdf)

**Accuracy against a station (weak evidence: one user, one rooftop station near Valencia, about 20 m high, 21-66 pairs per model, days 1-3)**
- Daily max gust, forecast/observed ratio: GFS 0.54, UKMO global 0.82, ICON-EU 1.00, ECMWF 1.08, AROME HD 1.08, ARPEGE 1.10. Mean absolute error 3.1-6.0, except GFS 15.8 — [issue 409 comment](https://github.com/open-meteo/open-meteo/issues/409#issuecomment-5606776686)

**Measured forecast drift by lead time** (1 Nov 2025 - 31 Mar 2026, 151 days; forecast issued k days earlier compared with Open-Meteo's latest run, **not with observations**). Mean absolute difference in daily max, as % of the mean:

| Place | Wind D1 | Wind D4 | Wind D6 | Gust D1 | Gust D4 | Gust D6 | Gust 60+ at D4: hit / miss / false |
|---|---|---|---|---|---|---|---|
| London | 9% | 17% | 23% | 9% | 18% | 23% | 5 / 6 / 8 |
| Newquay | 11% | 22% | 27% | 11% | 20% | 25% | 32 / 15 / 16 |
| Chamonix town | 20% | 37% | 35% | 20% | 36% | 47% | 0 / 1 / 2 |
| Chicago | 12% | 19% | 22% | 14% | 20% | 24% | 13 / 13 / 14 |
| Wellington | 6% | 12% | 20% | 18% | 20% | 21% | 78 / 38 / 4 |

- Correlation of gust with the latest run fell from 0.82-0.92 (D1) to 0.51-0.71 (D4) and 0.36-0.60 (D6). Wind fell similarly: 0.88-0.96, 0.43-0.81, 0.36-0.58.
- Wellington gusts forecast 1-7 days ahead averaged 10-17 km/h below the latest run while wind showed almost no bias. The cause was not established.
- `wind_gusts_10m_previous_day7` had no data at London and Newquay in this archive. The live 7-day forecast did have day-7 gusts there.

### Inferences
- Gust percentage error is similar to wind percentage error in most cases, so forecast error alone does not rule gusts out. In km/h it is about twice as large (London D4: 7.5 vs 3.1; Newquay D4: 10.7 vs 6.0).
- A hard gust cut-off will flip often at days 4-7. A sloped cap would be steadier than a single cliff.
- Gust-only scoring (b) is exposed to the GFS problem: Chicago on 2026-12-29 would look calm. Option (c), or using `max(wind, gust)`, avoids this.
- Handle a null gust by falling back to sustained wind, even though none appeared with `best_match`.

### Gaps
- No provider-published comparison of ECMWF, ICON, GFS and Meteo-France gust error at days 4-7 was found.
- No station comparison was done here; the drift table understates true error.

## 3. What are typical gust factors by setting?

### Takeaway
Reference gust factors (3 s gust / 10 min mean) run from about 1.2 at sea to about 1.7 over land, and above 2 in severe mountain wind. Open-Meteo's daily ratios are higher, with medians near 2.0-2.3.

### Cited Findings
- Draft WMO-supported factors, 3 s gust over 600 s mean, for tropical cyclone conditions: in-land roughly open terrain 1.66; coast with offshore wind 1.52; coast with onshore wind 1.38; more than 20 km out at sea 1.23 — [Harper, Kepert & Ginger 2008, Table 1](https://ams.confex.com/ams/pdfpapers/138064.pdf). WMO cites the final guideline as [WMO/TD-No. 1555](https://community.wmo.int/node/37087); the final table was not checked.
- "Values of 1.2-1.6 are typically observed in 'normal' weather conditions" at 10 m, and the ratio "may easily exceed 2 in extreme weather events" — [Agustsson & Olafsson](https://hrcak.srce.hr/file/96960)
- Mountains: in a 2003 East Iceland storm, gusts exceeded 50 m/s and were up to 2.5 times the mean wind — [Agustsson & Olafsson 2004](https://ams.confex.com/ams/pdfpapers/77318.pdf). Gusts in downslope windstorms are "often more than twice as strong as the mean wind speed", and mean factors above 1.7 are "common up to several km downstream of mountains" — [paper citing Agustsson & Olafsson 2004](https://hrcak.srce.hr/file/96970)
- Rougher surfaces give a larger gust-to-mean ratio in the ECMWF scheme — [ECMWF User Guide 9.3](https://confluence.ecmwf.int/display/FUG/Section+9.3+Surface+Wind)

**Measured Open-Meteo daily ratio, max gust / max wind**

| Setting | Live 7 days: median (range), n | Winter Nov-Mar: median (10th-90th pct), n | Full year: median (10th-90th pct) |
|---|---|---|---|
| Mountain towns | 2.26 (1.06-4.75), 42 | 1.97 (1.53-2.45), 585 | 1.98 (1.47-2.49) |
| Mountain summits (elevation set) | not in this call | 2.20 (1.60-3.07), 453 | 2.06 (1.42-3.03) |
| Coast | 1.93 (1.40-2.60), 42 | 2.01 (1.76-2.22), 604 | 1.99 (1.74-2.19) |
| City / inland | 2.15 (0.46-3.22), 42 | 2.33 (1.91-2.90), 595 | 2.21 (1.73-2.88) |

Historical rows exclude days with max wind below 5 km/h. The place sets differ between the live and historical columns.

- Correlation between daily max wind and daily max gust over the year: Newquay, Wellington, Edinburgh 0.99; London 0.98; Ericeira 0.97; Madrid 0.96; Biarritz, St Anton, Valluga 0.92; Zermatt, Whistler peak 0.90; Chamonix, Aiguille du Midi, Whistler village 0.85; Chicago 0.79.

### Inferences
- A rough conversion in this API is gust = 2 x sustained. A gust cap of 60 therefore bites at about 30 sustained in many places, but at about 21 in Madrid (median ratio 2.8).
- Where correlation is 0.96 or more, gusts mostly restate sustained wind. They add most independent information in mountains and in Chicago.
- Thresholds taken from observed 10-minute winds and gusts should not be applied through a textbook 1.4-1.6 factor to this data.

### Gaps
- No peer-reviewed city-centre gust factor was found.
- The original 2004 mountain gust-factor paper (Meteorol. Z. 13(2)) was not found; its result is quoted from a later paper.

## 4. Does `elevation` affect wind, and are ridges represented?

### Takeaway
`elevation` does not adjust wind the way it adjusts temperature. It can change wind indirectly by selecting a different grid cell. Summit sustained wind is unreliable, and gusts carry more of the mountain signal.

### Cited Findings
- Maintainer: "Only some variables are elevation corrected (e.g. temperature) and windspeed is not among them", but terrain-aware selection does change which grid cell is used for wind — [issue 1868](https://github.com/open-meteo/open-meteo/issues/1868#issuecomment-4563343848)
- In code, the correction applies only to variables in degrees Celsius — [GenericReader.swift L212-217](https://github.com/open-meteo/open-meteo/blob/a974c73816a1b690d3e457b94a36f4bd2a6d8bb1/Sources/App/Helper/Reader/GenericReader.swift#L212-L217). Grid selection searches nearby cells for a better elevation match when the centre cell is more than 100 m off — [Gridable.swift L223-285](https://github.com/open-meteo/open-meteo/blob/a974c73816a1b690d3e457b94a36f4bd2a6d8bb1/Sources/App/Domains/Gridable.swift#L223-L285)
- For wind at altitude, a maintainer advises pressure-level data instead of the `elevation` parameter — [issue 1550](https://github.com/open-meteo/open-meteo/issues/1550#issuecomment-3456972953)
- Measured, same Chamonix coordinates, 23-29 Dec 2026:

| `elevation` | Grid cell returned | Max temp day 1 | Max wind by day | Max gust by day |
|---|---|---|---|---|
| default (1041) | 45.920, 6.857 | 2.5 C | 8, 7, 8, 5, 6, 5, 9 | 13, 16, 14, 8, 14, 12, 27 |
| 1035 | same | 2.6 C | identical | identical |
| 3842 | 45.909, 6.915 | -12.6 C | 11, 15, 16, 13, 17, 13, 12 | 31, 44, 86, 76, 67, 66, 68 |
| `nan` | 45.920, 6.857 | 1.1 C | 8, 7, 10, 11, 11, 8, 12 | 13, 16, 92, 80, 67, 66, 68 |

- Measured at the Aiguille du Midi coordinates with `elevation=3842`: max wind by day 35, 48, 51, **13, 17, 13, 12**; max gust 97, 109, 119, **76, 67, 66, 68**. Sustained wind collapses from day 4 while gusts stay high.
- ECMWF: 10 m winds are "unrealistically weak over the rugged Norwegian mountains"; such values "might be realistic in sheltered valleys, but not on exposed mountain ranges" — [ECMWF User Guide 9.3](https://confluence.ecmwf.int/display/FUG/Section+9.3+Surface+Wind)
- Seven model datasets checked against 500+ European measurement campaigns: bias is more negative in mountainous regions and grows 0.1-0.9 m/s per 100 m of terrain-height error. WRF runs in the study were too weak on hilltops and too strong in valleys (preprint; turbine heights, not 10 m) — [Pogumirskis et al. 2026](https://doi.org/10.5194/wes-2026-24)
- ERA5 vs 90 Swedish stations, 2013-2017: mountain areas had the largest underestimation, "particularly" for mean wind — [Minola et al. 2020](https://link.springer.com/article/10.1007/s00382-020-05302-6)
- A 9 km resolution was judged far too low to simulate terrain effects on surface wind in East Iceland; 1 km generally reproduced them — [Agustsson & Olafsson 2004](https://ams.confex.com/ams/pdfpapers/77318.pdf)

### Inferences
- The day-4 drop at Aiguille du Midi fits a hand-over from a high-resolution model to a coarser one with a smoothed mountain. A sustained-only ski score could then improve on days 4-7 for no weather reason.
- A town-coordinate ski score is close to blind to summit wind under any option: Chamonix town had 1 winter day with a gust of 60+, against 94 at Aiguille du Midi.

### Gaps
- No Alpine station verification of `best_match` gusts on ridges was found, so whether the summit gust values are accurate is unknown.

## 5. How often would a gust cap change the outcome?

### Takeaway
It depends on where the sustained score already reaches its worst value. If that is 30 km/h, a 60 km/h gust cap adds few days outside summits. If it is 40-50, the cap changes many coastal, city and summit days.

### Cited Findings
Measured with the historical forecast API, `best_match`, 1 Nov 2025 - 31 Mar 2026 (151 days per place). Each cell is days with max gust at or above the level while max sustained wind was **below 30 / 40 / 50**.

| Place | Gust 50+ | Gust 60+ | Gust 70+ | Gust 80+ | Gust 90+ | All days 60+ |
|---|---|---|---|---|---|---|
| Chamonix town | 5/7/7 | 0/1/1 | 0/0/0 | 0/0/0 | 0/0/0 | 1 |
| St Anton town | 2/2/2 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0 |
| Zermatt town | 1/1/1 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0 |
| Whistler village | 26/30/30 | 6/10/10 | 1/4/4 | 0/1/1 | 0/0/0 | 10 |
| Aiguille du Midi 3842 m | 44/70/93 | 27/53/76 | 21/43/66 | 11/27/48 | 5/16/35 | 94 |
| Valluga 2811 m | 13/29/31 | 6/22/24 | 0/8/10 | 0/1/2 | 0/0/1 | 25 |
| Whistler peak 2181 m | 19/31/34 | 4/13/16 | 0/3/6 | 0/0/2 | 0/0/1 | 16 |
| Newquay | 48/87/95 | 4/37/45 | 0/14/22 | 0/1/7 | 0/0/2 | 47 |
| Biarritz | 18/38/52 | 6/20/33 | 1/8/17 | 0/1/8 | 0/0/0 | 40 |
| Ericeira | 23/56/60 | 1/31/35 | 0/13/17 | 0/6/10 | 0/1/3 | 36 |
| Wellington (summer half) | 32/89/126 | 12/69/106 | 0/35/72 | 0/7/44 | 0/0/19 | 116 |
| London | 31/32/32 | 10/11/11 | 2/2/2 | 0/0/0 | 0/0/0 | 11 |
| Edinburgh | 43/60/61 | 13/30/31 | 0/12/13 | 0/4/5 | 0/0/1 | 31 |
| Chicago | 41/57/62 | 12/21/26 | 3/7/11 | 0/3/5 | 0/0/1 | 26 |
| Madrid | 21/22/22 | 6/7/7 | 0/1/1 | 0/1/1 | 0/1/1 | 7 |

Share of all winter days in each setting (days / total):

| Setting | 60+ and wind <30 | 60+ and wind <40 | 60+ and wind <50 | 70+ and wind <40 | 80+ and wind <40 |
|---|---|---|---|---|---|
| Mountain towns (604) | 6 (1.0%) | 11 (1.8%) | 11 (1.8%) | 4 (0.7%) | 1 (0.2%) |
| Mountain summits (453) | 37 (8.2%) | 88 (19.4%) | 116 (25.6%) | 54 (11.9%) | 28 (6.2%) |
| Coast (604) | 23 (3.8%) | 157 (26.0%) | 219 (36.3%) | 70 (11.6%) | 15 (2.5%) |
| City / inland (604) | 41 (6.8%) | 69 (11.4%) | 75 (12.4%) | 22 (3.6%) | 8 (1.3%) |

Full year (1 Nov 2025 - 31 Oct 2026), 60+ with wind <40: towns 19 of 1460, summits 188 of 1095, coast 278 of 1460, city/inland 100 of 1460.

### Inferences
- **(a) Sustained only** is weakest on summits: at Aiguille du Midi, 27 of the 94 days with 60+ gusts had max wind below 30.
- **(b) Gusts only** covers those days but inherits GFS inconsistencies and makes the score depend on each model's gust method.
- **(c) Sustained plus gust cap** fits this data best: sustained wind gives a steady base and the cap catches the misses. Set the cap against the sustained curve. A cap near twice the sustained cut-off mostly repeats it; a lower one overrides it often, especially on coasts.
- Using town coordinates limits any ski wind rule. Requesting summit elevation, or upper-air wind, would change ski results more than choosing between (a), (b) and (c).

### Gaps
- One year, 15 points and model data only; counts will vary by year.
- These counts show how often a cap would act, not whether acting was right for the activity.

## 6. Reproducing the numbers

### Takeaway
Every figure marked "measured" comes from the calls below. Live forecasts change, so call A-D cannot be re-fetched exactly; the saved JSON is in a temporary folder.

### Cited Findings
- A. 18 places, live, 2026-12-23T18:48Z: `https://api.open-meteo.com/v1/forecast?latitude=45.9237,47.1297,46.0207,50.1163,45.4481,39.1911,50.4155,43.4832,38.963,-41.2866,36.0143,-33.8908,51.5085,55.9533,41.85,40.4165,52.52,39.7392&longitude=6.8694,10.2682,7.7491,-122.9574,6.9797,-106.8175,-5.0737,-1.5586,-9.417,174.7756,-5.6044,151.2743,-0.1257,-3.1883,-87.65,-3.7026,13.41,-104.9847&forecast_days=7&timezone=auto&daily=wind_speed_10m_max,wind_gusts_10m_max&hourly=wind_speed_10m,wind_gusts_10m`
- B. Per-model check: call A's variables for Chamonix, London, Chicago, Wellington and Newquay, plus `&models=best_match,ecmwf_ifs025,ecmwf_ifs,ecmwf_aifs025_single,gfs_seamless,icon_seamless,meteofrance_seamless,ukmo_seamless,gem_seamless,jma_seamless,metno_seamless,knmi_seamless,dmi_seamless,cma_grapes_global,bom_access_global,meteoswiss_icon_seamless`
- C. Elevation: `https://api.open-meteo.com/v1/forecast?latitude=45.9237&longitude=6.8694&forecast_days=7&timezone=auto&daily=temperature_2m_max,wind_speed_10m_max,wind_gusts_10m_max`, then with `&elevation=1035`, `3842` and `nan`
- D. Aiguille du Midi: `latitude=45.8786&longitude=6.8873&elevation=3842`, same daily variables (sent in one call with two comparison points)
- E. Historical, one call per place, 18:49-18:52Z: `https://historical-forecast-api.open-meteo.com/v1/forecast?latitude=45.9237&longitude=6.8694&start_date=2025-11-01&end_date=2026-10-31&timezone=auto&daily=wind_speed_10m_max,wind_gusts_10m_max&hourly=wind_speed_10m,wind_gusts_10m`. Summits: Aiguille du Midi 45.8786, 6.8873, `elevation=3842`; Valluga 47.1575, 10.2131, `2811`; Whistler peak 50.0590, -122.9570, `2181`. Other places use call A coordinates.
- F. Lead time, 5 places: `https://previous-runs-api.open-meteo.com/v1/forecast?latitude=51.5085&longitude=-0.1257&start_date=2025-11-01&end_date=2026-03-31&timezone=auto&hourly=wind_speed_10m,wind_gusts_10m,wind_speed_10m_previous_day1,wind_gusts_10m_previous_day1` and so on to `previous_day7`

**Live results, call A (max wind/max gust, seven days from the first date)**

| Place | Setting | First day | Daily wind/gust | Median ratio |
|---|---|---|---|---|
| Chamonix | mountain | 12-23 | 8/13 6/16 8/14 5/8 6/14 5/12 9/27 | 2.38 |
| St Anton | mountain | 12-23 | 14/27 30/58 22/42 8/23 10/23 10/41 9/30 | 2.32 |
| Zermatt | mountain | 12-23 | 7/12 11/21 17/36 6/29 13/30 10/26 10/24 | 2.32 |
| Whistler | mountain | 12-23 | 20/46 15/35 10/22 12/24 11/30 11/14 10/14 | 2.20 |
| Val d'Isere | mountain | 12-23 | 8/13 28/45 20/31 8/26 13/30 10/27 6/30 | 2.36 |
| Aspen | mountain | 12-23 | 27/43 12/16 12/37 17/23 16/42 14/15 15/21 | 1.43 |
| Newquay | coast | 12-23 | 24/45 24/45 27/45 35/60 33/55 28/46 32/55 | 1.69 |
| Biarritz | coast | 12-23 | 13/19 17/32 12/20 20/31 20/30 10/21 9/21 | 1.62 |
| Ericeira | coast | 12-23 | 14/32 11/23 13/26 12/25 22/49 15/28 7/13 | 2.10 |
| Wellington | coast | 12-24 | 51/108 42/89 29/64 19/44 41/86 40/81 28/61 | 2.11 |
| Tarifa | coast | 12-23 | 31/53 52/92 50/88 16/30 25/41 37/64 42/74 | 1.75 |
| Bondi (Sydney) | coast | 12-24 | 27/71 40/78 26/56 18/44 15/38 18/42 23/54 | 2.41 |
| London | city/inland | 12-23 | 20/44 19/41 16/35 27/54 17/35 18/36 19/38 | 2.02 |
| Edinburgh | city/inland | 12-23 | 34/71 26/54 22/46 24/48 30/59 30/60 26/53 | 2.02 |
| Chicago | city/inland | 12-23 | 28/54 34/62 28/68 28/68 14/27 6/11 21/10 | 1.89 |
| Madrid | city/inland | 12-23 | 6/17 5/16 4/10 4/10 15/43 11/32 5/14 | 2.82 |
| Berlin | city/inland | 12-23 | 14/30 20/44 10/23 9/23 18/43 16/45 16/38 | 2.42 |
| Denver | city/inland | 12-23 | 23/36 31/58 12/26 14/45 32/61 12/36 7/12 | 1.87 |

Edinburgh and Chicago are near water but were grouped as city/inland.

**Essential script (Python standard library) for the section 5 counts**

```python
import json, urllib.request, urllib.parse

def days(lat, lon, elevation=None, start="2025-11-01", end="2026-03-31"):
    q = dict(latitude=lat, longitude=lon, start_date=start, end_date=end, timezone="auto",
             daily="wind_speed_10m_max,wind_gusts_10m_max")
    if elevation is not None:
        q["elevation"] = elevation
    url = ("https://historical-forecast-api.open-meteo.com/v1/forecast?"
           + urllib.parse.urlencode(q, safe=","))
    d = json.load(urllib.request.urlopen(url, timeout=120))["daily"]
    return [(w, g) for w, g in zip(d["wind_speed_10m_max"], d["wind_gusts_10m_max"])
            if w is not None and g is not None]

for name, args in {"Newquay": (50.4155, -5.0737),
                   "Aiguille du Midi": (45.8786, 6.8873, 3842)}.items():
    x = days(*args)
    ratios = sorted(g / w for w, g in x if w >= 5)
    print(name, len(x), "median ratio", round(ratios[len(ratios) // 2], 2))
    for gust in (50, 60, 70, 80, 90):
        print(gust, [sum(g >= gust and w < cap for w, g in x) for cap in (30, 40, 50)])
```

### Inferences
- None.

### Gaps
- Full scripts (`live.py`, `hist.py`, `an1.py`, `an2.py`, `an3.py`) and raw JSON are in `(temporary folder, not kept) wind-research/`, which may be cleared.
