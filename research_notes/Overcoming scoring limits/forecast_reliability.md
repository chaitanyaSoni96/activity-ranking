# Forecast reliability: day-7 accuracy, one year of evidence, and how to show it

Researched 24 Dec 2026. **Sourced** findings carry a link. **Measured** findings come from scripts in `scripts/lead/` (temporary; outputs in `r_*.txt`). **Judgement** is in the Inferences sections. "N days ahead" means the value forecast N x 24 hours before. The app's day 1 is 0 days ahead and its day 7 is 6 days ahead, so 7-day-ahead figures are extra.

## 1. How much do scores drift over 7 days?

### Takeaway
By the app's days 6-7, outdoor and surf day scores are typically about 10 points off and about 3 in 10 show the wrong label. The week ranking is much steadier: the order changed in 8% of simulated weeks and the winner in 6%.

### Cited Findings

**What the API offers**
- `_previous_dayN` is the value predicted N x 24 hours before valid time, up to N = 7. Most models are archived from January 2024 — [Previous Runs docs](https://open-meteo.com/en/docs/previous-runs-api)
- Measured (default `best_match`): temperature, rain, snowfall, sunshine, wind, gusts, weather code and CAPE all returned data at 6 days ahead. `snow_depth` was accepted but all null. `wind_speed_700hPa` was rejected as an invalid variable. Gusts and CAPE were null at 7 days ahead in Newquay. — [Previous Runs API](https://previous-runs-api.open-meteo.com/v1/forecast)
- Measured: the Marine API accepts the same suffix for `wave_height` and `wave_period`, with a full year of data. This is not in the Previous Runs docs. — [Marine API](https://marine-api.open-meteo.com/v1/marine)

**Method.** Nine places, 24 Dec 2025 - 22 Dec 2026, scored with the design's formulas including the storm flag. "Truth" is Open-Meteo's latest run unless a station is named. A simulated week uses 0-days-ahead data for day 1 up to 6-days-ahead for day 7: 3,222 overlapping weeks. — [Previous Runs API](https://previous-runs-api.open-meteo.com/v1/forecast), [Marine API](https://marine-api.open-meteo.com/v1/marine)

Inputs, mean absolute difference from the latest run (nine places):

| Days ahead | Max temp, C | Rain, mm | Sun, h | Wind, km/h | Gust, km/h |
|---|---|---|---|---|---|
| 1 | 0.7 | 0.9 | 1.1 | 2.3 | 4.8 |
| 3 | 1.2 | 1.2 | 1.7 | 3.1 | 6.7 |
| 5 | 1.8 | 1.4 | 2.2 | 3.9 | 8.5 |
| 6 | 2.2 | 1.5 | 2.5 | 4.4 | 9.3 |
| 7 | 2.5 | 1.6 | 2.7 | 5.0 | 12.8 (partly missing data) |

Day scores, mean points off / label changed:

| Days ahead | Outdoor (n=3,276) | Surf (n=1,092) | Indoor (n=3,276) | Ski, Dec-Apr, **snow depth and 3,000 m wind held fixed** (n=450) |
|---|---|---|---|---|
| 1 | 5.1 / 16% | 4.4 / 12% | 3.0 / 12% | 0.8 / 1% |
| 3 | 7.5 / 23% | 7.8 / 24% | 4.5 / 18% | 1.1 / 3% |
| 5 | 9.8 / 28% | 9.6 / 28% | 5.9 / 23% | 1.4 / 4% |
| 6 | 11.1 / 31% | 10.7 / 31% | 6.6 / 27% | 1.7 / 6% |

- 1 outdoor day in 10 is at least 32 points off at 6 days ahead. Moves of two or more labels are rare: 4% outdoor, 5% surf.
- Wet days are the problem. Mean outdoor error 4-6 days ahead was 5.9 points with under 0.1 mm of rain forecast, 12.1 at 0.1-1 mm, 16.2 at 1-5 mm and 20.4 above 5 mm.
- By place at 6 days ahead, outdoor error ran from 8.1 (Truckee) to 13.1 (Biarritz); surf from 9.8 (Biarritz) to 12.4 (Newquay).
- Day-score bias was small: within 0.7 points for outdoor, up to -2.2 for surf.

**Against real weather stations** (outdoor score, no storm flag, MeteoSwiss data, about 350 days each) — [MeteoSwiss open data](https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn/sma/ogd-smn_sma_h_recent.csv)

| Mean points off / label differs | 0 days ahead | 1 | 3 | 5 | 6 |
|---|---|---|---|---|---|
| Zurich | 5.4 / 16% | 6.2 / 17% | 7.3 / 23% | 10.2 / 31% | 10.6 / 31% |
| Davos | 5.7 / 23% | 6.1 / 22% | 7.2 / 22% | 9.1 / 29% | 9.1 / 29% |
| Engelberg | 6.5 / 23% | 7.7 / 27% | 7.6 / 26% | 10.3 / 36% | 10.8 / 34% |

- Even today's score is about 5-7 points off station weather, and 3-5 points too high. Lead time roughly doubles an error that is already there.

**Week scores and ranking**

| | Mean points off | Label changed | Forecast best day was not the true best | Points lost by going that day |
|---|---|---|---|---|
| Outdoor | 2.1 | 5% | 48% | 3.2 |
| Surf | 3.3 | 7% | 35% | 3.2 |
| Indoor | 2.4 | 14% | 46% | 4.5 |
| Ski (Dec-Apr, two inputs fixed) | 0.8 | 2% | 14% | 0.4 |

- Order changed in 8% of weeks and the winner in 6%. Picking the "wrong" winner cost 0.2 points on average across all weeks. Newquay (24% any change, 15% winner) and Biarritz (17%, 15%) are the unstable ones, because surf and outdoor compete there. The rest were 0-7%.
- Swaps depend on the gap between neighbours: 38% swapped at a gap under 3 points, 16% at 3-5, 9% at 5-10, 3% at 10-15, 1% at 15-20.

**Is the best-3 average biased upwards?**
- Against the true best 3 days, no: outdoor -0.3 points, surf -1.4, ski -0.2.
- Against what the 3 *chosen* days turned out to be, slightly: outdoor +2.3 points, surf +1.3. This is the "optimizer's curse": choosing the highest of several estimates leads to disappointment on average even if each estimate is unbiased — [Smith & Winkler 2006, abstract](https://econpapers.repec.org/RePEc:inm:ormnsc:v:52:y:2006:i:3:p:311-322)

### Inferences
- The known limit is real for single days but small for the ranking, the app's main output. Averaging 3 days cancels much of the error.
- A 1-2 point upward bias does not justify a correction.
- "Best day" is nearly a coin toss for outdoor, but the chosen day is almost as good. It is worth keeping and not worth over-selling.

### Gaps
- Day 1 in the simulated weeks has zero error by construction, and truth is mostly a model run, so real drift is somewhat larger.
- Weeks overlap, so the effective sample is far smaller than 3,222. Station checks are Swiss only.
- The ski columns understate error; section 2 estimates what is missing.

## 2. What about 3,000 m wind, snow depth, CAPE and waves?

### Takeaway
All can be tested after all, using other Open-Meteo endpoints. 3,000 m wind loses much of its value beyond about 3 days; waves hold up well to about day 5.

### Cited Findings
- The Single Runs API returns one whole forecast run. ECMWF IFS runs go back to 14 March 2024, most other models to 2 April 2026 — [Single Runs docs](https://open-meteo.com/en/docs/single-runs-api)
- Measured: `best_match` and `gfs_seamless` single runs returned 700 hPa wind. `ecmwf_ifs` runs returned CAPE and snow depth, but null 700 hPa wind. — [Single Runs API](https://single-runs-api.open-meteo.com/v1/forecast)

**3,000 m wind** (25 `best_match` runs, Apr and Oct-Dec 2026, Davos, Zermatt, Engelberg; 75 town-days per row, so the last column rests on 10-12 windy days) — [Single Runs API](https://single-runs-api.open-meteo.com/v1/forecast), [MeteoSwiss](https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn/)

| Days ahead | Mean error vs short-range, km/h | Bias, km/h | Correlation with measured summit gust | Days of 50+ still forecast as 50+ |
|---|---|---|---|---|
| 1 | 4.6 | -2.9 | 0.83 | 80% |
| 3 | 7.7 | -4.1 | 0.62 | 67% |
| 5 | 10.9 | -3.9 | 0.50 | 20% |
| 6 | 11.3 | -4.8 | 0.43 | 30% |

- **Snow depth** (ECMWF runs every 3 days, 15 Dec - 15 Mar, Davos, Engelberg, Truckee; mean depth 32 cm): 4 cm off at 3 days and 8 cm at 6 days, no bias. Through its weight alone that is 1.7 and 3.3 score points. — [Single Runs API](https://single-runs-api.open-meteo.com/v1/forecast)
- **Ski with realistic 3,000 m wind errors.** Adding resampled errors from the table raised the ski day-score error at 6 days from 1.7 to 5.1 points and label changes from 6% to 15%. In ski towns from December to April the order changed in 11% of weeks and the winner in 7%. This is a simulation, and it excludes snow-depth error.
- **CAPE** has previous-run data and is inside the storm flag used in section 1. Its separate error was not measured.
- **Waves**, drift from the latest run. Height was 2-3% off at 1 day, 10-12% at 5 days and 12-15% at 6 days. Period was 0.15-0.21 s off at 1 day and 0.7-0.8 s at 6 days. Heights came out 2-6 cm low at 6 days. (Newquay, Biarritz, Bondi, 364 days each.) — [Marine API](https://marine-api.open-meteo.com/v1/marine)
- **Published wave checks, ECMWF against northern hemisphere buoys.** Error spread as a share of mean wave height, read by eye from the recent end of Figure 39: about 15% at 1 day, 20% at 3, 31% at 5 and 43% at 7. The same chart for 10 m wind over the sea gives about 21%, 29%, 40% and 49%. — [ECMWF Technical Memorandum 938, Fig. 39](https://www.ecmwf.int/sites/default/files/elibrary/092026/81748-evaluation-of-ecmwf-forecasts.pdf)
- **Published land checks, ECMWF against European stations**, Aug 2025 - Jul 2026, typical (RMS) error read by eye from Figure 38: temperature about 2.1 C at 1 day and 2.8 C at 5 days; 10 m wind about 2.0 and 2.3 m/s. — [ECMWF Technical Memorandum 938, Fig. 38](https://www.ecmwf.int/sites/default/files/elibrary/092026/81748-evaluation-of-ecmwf-forecasts.pdf)

### Inferences
- The ski wind limit works for days 1-4. On days 5-7 it will often miss a windy day, and since later forecasts run about 4 km/h low, it errs towards scores that are too high. The note on ski cards should say so.
- Published buoy errors are larger than our drift figures because they include the model's error on the day itself. Real surf uncertainty is therefore higher than section 1 shows.

### Gaps
- No published figure for 700 hPa wind error by lead time was extracted.
- Chart readings are approximate; no table was found.

## 3. Is the Ensemble API usable, and does its spread predict score error?

### Takeaway
Yes, it is free, keyless and covers 7 days. But spread predicted outdoor score error only moderately (correlation 0.39-0.49), and simply checking whether rain is forecast did almost as well at no cost.

### Cited Findings
- No key is needed for non-commercial use. ECMWF IFS has 51 members for 15 days, ICON 40 for 7.5 days, GFS 31 for 10 days — [Ensemble docs](https://open-meteo.com/en/docs/ensemble-api)
- Free limits are 600 calls a minute, 5,000 an hour and 10,000 a day, non-commercial only. More than 10 variables or 2 weeks counts as extra calls — [Pricing](https://open-meteo.com/en/pricing). The ensemble docs show an example counted as 4.0 calls — [Ensemble docs](https://open-meteo.com/en/docs/ensemble-api)
- Measured live for Davos, 7 days, 10 variables. — [Ensemble API](https://ensemble-api.open-meteo.com/v1/ensemble)

| Model | Members | Missing fields | Download (compressed / decoded) |
|---|---|---|---|
| ECMWF `ecmwf_ifs025` | 51 | none, 700 hPa wind included | 56 KB / 423 KB, 0.9 s |
| GFS `gfs025` | 31 | 700 hPa wind | 31 KB / 260 KB |
| ICON `icon_global` | 40 | gusts, CAPE, snow depth, 700 hPa wind | 27 KB / 341 KB |

- For comparison, the app's current forecast request is 2 KB compressed.
- A lighter option returns only the mean and spread, for example `models=ecmwf_ifs025_ensemble_mean` with `temperature_2m_spread` — [Ensemble Mean docs](https://open-meteo.com/en/docs/ensemble-mean-api). Measured: it works and accepts `_previous_dayN` for the past 3 months, except gust spread.

**Does spread predict error?** Six places, 90 days (24 Sep - 22 Dec 2026), 540 place-days. Stored ECMWF spread was converted to a range in outdoor score. — [Ensemble API](https://ensemble-api.open-meteo.com/v1/ensemble)

| Days ahead | Correlation with score error | Mean error, lowest / middle / highest third of spread |
|---|---|---|
| 2 | 0.49 | 4.0 / 5.2 / 11.2 |
| 4 | 0.46 | 4.8 / 8.0 / 13.4 |
| 6 | 0.39 | 6.7 / 10.5 / 14.6 |

- By variable, spread tracked rain error well (0.65-0.81) but temperature (0.23-0.32) and wind (0.18-0.31) poorly.
- Free alternatives on the same days, at 4 / 6 days ahead: amount of rain forecast 0.41 / 0.39; change since yesterday's forecast 0.33 / 0.32. Dry days averaged 5.2 / 7.0 points off, wet days 12.8 / 14.7.

### Inferences
- The ensemble adds a network call, about 27 times the download, decoding for 51 members per variable, and a new failure state, for little more than "rain is forecast" already tells you. Not worth it here.
- With a backend or more time, scoring every member and showing "Good or better in 38 of 51 runs" would be the principled version.

### Gaps
- One autumn only, outdoor only. Surf and ski spread were not tested.
- Spread was compared with drift from the latest run, not with observations.
- The licence page returned no readable text. The design's CC BY 4.0 statement was not re-checked for ensemble data.

## 4. Which way of handling uncertainty is best?

### Takeaway
Recommend two cheap things: a "Close call" note when the top two week scores are within 5 points, and visibly lighter days 5-7 with a plain sentence. Do not alter the scores and do not add the ensemble.

### Cited Findings
- A systematic review of 327 studies concludes that average people can make sense of probability information and that, presented appropriately, it generally improves decisions. Study count from a search summary; conclusion from the [abstract page, Ripberger et al. 2022](https://repository.library.noaa.gov/view/noaa/60526)
- The authors' guidance: put numbers next to words, use ranges to stress uncertainty, use ranked words such as low/medium/high, and avoid vague phrases like "it is possible" — [Ripberger et al. 2020, pp. 12-20](https://repository.library.noaa.gov/view/noaa/29110/noaa_29110_DS1.pdf)
- In an experiment with 354 participants, adding a probability to a temperature forecast improved both compliance with advice and decision quality, and slightly raised trust (d = 0.26) — [LeClerc & Joslyn 2015](https://www.stat.berkeley.edu/users/aldous/157/Papers/leclerk.pdf)
- A US public survey found most people already read a range into a single-number forecast. Search summary only — [Morss et al. 2008 record](https://data.ucar.edu/dataset/a0cb00ea-7c43-46c5-9e1f-7986c1b66678)
- Trust in weather apps rises with perceived accuracy and consistency, and the authors note that apps often show very detailed forecasts without enough disclaimers about confidence — [Weather app trust study, abstract](https://repository.library.noaa.gov/view/noaa/61161)

**Measured, "Close call" rule** (3,222 weeks):

| Top-two gap under | Shown on | Winner really changes when shown | Winner changes when not shown |
|---|---|---|---|
| 3 | 9% of screens | 40% | 2.3% |
| **5** | **14%** | **30%** | **1.5%** |
| 8 | 23% | 22% | 0.6% |
| 10 | 28% | 19% | 0.4% |

**Measured, pulling later days towards the place's monthly average.** The best mix cut outdoor error at 6 days from 11.1 to 10.3 points and at 5 days from 9.8 to 9.4. Surf improved by at most 0.2. Label accuracy barely moved. The averages came from the same year being tested, which flatters this option.

### Inferences

Code sizes are estimates for SwiftUI including a test, not built.

| Option | Added code | Extra calls | New failure modes | Verdict |
|---|---|---|---|---|
| README line only | 0 | 0 | none | Not enough: users never see it |
| Lighter days 5-7 plus one sentence | about 15 lines | 0 | colour or opacity must not be the only cue | **Do** |
| "Close call" when top two are within 5 | about 15 lines | 0 | none | **Do; best value** |
| Mark wet later days as less certain | about 10 lines | 0 | one more rule to explain | Optional |
| Pull later days to a norm | about 30 lines plus climate data | 1 or bundled data | hidden adjustment; scores no longer explainable | No |
| Ensemble spread | about 80-120 lines | 1 | slow, partial or missing ensemble | No; name as next step |

- Suggested wording for the sentence: "Days 5-7 are less certain: scores are typically about 10 points off." It follows the advice to give a number. VoiceOver: "Friday, 82, Great, less certain".
- The Close call rule should compare displayed week scores, skip unavailable activities, and leave the order alone.
- Suggested README text: "Tested on a year of past forecasts at nine places: 6 days ahead, outdoor and surf day scores were about 11 points off the latest forecast and 31% changed label; the winning activity changed in 6% of weeks."

### Gaps
- No study was found that tested a confidence label on activity scores, or on later days of a 7-day app forecast. The 5-point rule is measured on forecasts, not on users.

## 5. Is one year enough?

### Takeaway
The main directions hold over four to five years: 3,000 m wind beats town wind for mountain danger, and gusts beat sustained wind for official warnings. The exact km/h limits are less solid, because the archive's 3,000 m wind changed sharply in 2023 and the 70+ gust figure was inflated.

### Cited Findings
- Open-Meteo says its historical forecast archive is "not suitable for long time series due to model version changes". ICON starts 24 Nov 2022, ECMWF IFS 0.25 3 Feb 2024, GFS 23 Mar 2021 — [Historical Forecast docs](https://open-meteo.com/en/docs/historical-forecast-api)
- ECMWF's model also changed inside the study year: Cycle 50r1 went live on 12 May 2026 — [Single Runs docs](https://open-meteo.com/en/docs/single-runs-api)

**Swiss summits.** November-April, Davos, Zermatt, Engelberg combined; dangerous = measured summit gust of 72+ km/h. — [Historical Forecast API](https://historical-forecast-api.open-meteo.com/v1/forecast), [MeteoSwiss](https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn/)

| Season | Days (dangerous) | How well each separates dangerous days (0.5 = chance, 1 = perfect): town wind / town gust / 3,000 m | 3,000 m of 50+: right / caught | Town gust of 50+: caught |
|---|---|---|---|---|
| 2021-22 | 543 (86) | 0.60 / 0.71 / **0.92** | 82% / 43% | 37% |
| 2022-23 | 543 (82) | 0.75 / 0.72 / **0.91** | 86% / 59% | 2% |
| 2023-24 | 546 (152) | 0.79 / 0.78 / **0.92** | 75% / 76% | 6% |
| 2024-25 | 542 (76) | 0.85 / 0.82 / **0.93** | 67% / 67% | 0% |
| 2025-26 (from 24 Dec) | 384 (45) | 0.80 / 0.81 / **0.94** | 66% / 64% | 9% |

- Dangerous share by 3,000 m wind, all seasons: under 30 km/h 3%, 30-40 10%, 40-50 29%, 50-60 56%, 60-70 79%, 70+ 96% (119 days). The one-year study had 14%, 27%, 73% and 100% for the last four bands.
- **The archive is not consistent.** Mean daytime 3,000 m wind at Davos was 15 km/h in the first two seasons and 41 and 32 in the next two, while measured summit gusts barely changed (47, 44, 53, 42). At Davos the 50 km/h limit would have fired on 1 day in 2021-22 and none in 2022-23. Town gusts also dropped after 2021-22.
- **Zermatt reads low in every season:** mean 17-26 km/h against 36-48 at Engelberg. At 30-50 km/h, 33-48% of Zermatt days were dangerous in three of four seasons, against 10-28% at Engelberg.

**US wind warnings.** Seattle, Chicago, New York, Truckee, Santa Cruz, about 1,825 city-days a year. — [Historical Forecast API](https://historical-forecast-api.open-meteo.com/v1/forecast), [Iowa Environmental Mesonet](https://mesonet.agron.iastate.edu/json/vtec_events_bypoint.py)

| Year ending Dec | Warning days | Separation: sustained / gust | Warned at gust 50-60 | 60-70 | 70-80 | 80+ |
|---|---|---|---|---|---|---|
| 2023 | 29 | 0.947 / **0.957** | 8% | 23% | 27% | 0% (5 days) |
| 2024 | 32 | 0.960 / **0.973** | 7% | 23% | 50% | 27% (11) |
| 2025 | 48 | 0.954 / **0.973** | 7% | 37% | 50% | 44% (16) |
| 2026 (original) | 36 | 0.941 / **0.975** | 9% | 24% | 69% | 67% (6) |

- Under 40 km/h, no warnings in any year. Sustained wind was under 40 km/h on 130 of 145 warning days across the four years.

### Inferences

| Conclusion from the one-year study | Verdict |
|---|---|
| 3,000 m wind is a much better ski danger signal than town wind | **Holds** in all 5 seasons |
| Start limiting at 50 km/h | **Holds for Davos and Engelberg since late 2023.** Too lenient for Zermatt |
| Lowest score at 70 km/h | **Holds**: 96% dangerous over five seasons |
| Gusts beat sustained wind for official warnings | **Holds** in all 4 years, by a small margin |
| Outdoor gust limit starts at 50 km/h | **Holds**: warnings are rare below it every year |
| "69% of 70-80 km/h days had a warning" | **Does not hold**: 44% over the three earlier years (55 days). The limit is still reasonable but the evidence is weaker |
| Town gust of 50+ catches few dangerous ski days | **Holds since late 2022**; 2021-22 differed, probably because of different source models |

- Keep both limits. README wording could be: "Wind limits were re-checked on 3-4 earlier seasons. The pattern held; exact km/h levels depend on the weather model and may need re-tuning when it changes."
- More years reduce the weather-luck problem but add a model-change problem. The bigger long-term risk is a silent model change, not the sample size.

### Gaps
- The cause of the 2023 jump at Davos was not identified.
- Not re-tested on other years: pedestrian counts, surf chop, thunderstorm flag, snow bands. These still rest on one year.
- Snow and lift closures were not checked; summit gusts remain a stand-in.
