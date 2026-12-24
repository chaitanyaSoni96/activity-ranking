# Daytime thunderstorm flag from Open-Meteo data

Labels: **[S]** sourced, **[M]** measured here, **[J]** judgement, **[snippet]** seen only in a search result.
Terms: "right" = share of flagged days with thunder (1 - FAR). "Caught" = share of thunder days flagged (POD). CSI = hits / (hits + misses + false alarms). "Lead 0" = the short-range forecast archive.
Scripts, data and outputs: `scripts/storm/` (temporary folder). Brackets are 95% intervals from resampling whole city-weeks.

**Short answer**
- The best simple change is to take the storm inputs from the ICON model (`models=icon_seamless`) and raise the CAPE threshold: **ICON weather code 95-99, or ICON CAPE of 1000+ J/kg in an hour with at least 0.1 mm of rain.** On 14 cities (4,504 days, 469 thunder days) flags were right 52% of the time (current flag 44%) and caught 70% of thunder days (current 53%), with the same share of thunder-free days flagged (7.5% against 7.8%). [M]
- That result is for short-range forecasts only. Three to six days ahead every rule tested was right about 40-50% of the time, and the ICON CAPE part could not be tested there. [M]
- Retuning thresholds on the default model did not help: no rule reliably beat the current flag on new cities. [M]

## What do forecasters use, and what skill is realistic?

### Takeaway
Services combine instability, model rain and moisture. The US National Weather Service's own 24-hour thunder guidance peaks at a CSI of 0.43, so 0.35-0.45 on day 1 is a realistic ceiling for a simple flag, and less is realistic by days 4-7.

### Cited Findings
- **US operational guidance:** the calibrated thunder product (chance of a cloud-to-ground flash within 20 km) had a maximum CSI of 0.43 [0.41-0.45] for 24-hour windows, 0.28 for 4-hour and 0.19 for 1-hour. Its best inputs were radar reflectivity at -10C, accumulated rain and most-unstable lifted index — [Harrison et al. 2022](https://repository.library.noaa.gov/view/noaa/47667)
- **Southwest Germany, observed soundings, whole region:** lifted index (lowest 100 hPa) caught 81% with 39% false alarms, CSI 0.53. Total totals: 67% / 42% / 0.45. CAPE: 63% / 41% / 0.44. K-index: 63% / 42% / 0.44. About 26% of days had thunder (807 of 3,058), which makes high scores easier — [Kunz 2007](https://nhess.copernicus.org/articles/7/327/2007/nhess-7-327-2007.pdf)
- **Netherlands, soundings:** lifted index was best of 32 predictors (66% caught, 59% false alarms, CSI 0.34). CAPE reached CSI 0.29 and K-index 0.20 — [Haklander and Van Delden 2003](https://webspace.science.uu.nl/~delde102/Thunderst.Predictors.pdf)
- **KNMI's operational system** used logistic regression. Its most important input was the square root of ECMWF 6-hour convective rain — [Schmeits et al. 2005](https://cdn.knmi.nl/system/data_center_publications/files/000/066/060/original/skv2005.pdf)
- **Medium range, Europe:** a statistical lightning model on ECMWF reforecasts scored AUC 0.92 at 60 h and 0.82 at 180 h, falling almost linearly. Inputs: CAPE, lifted index, wind shear, humidity, convective rain — [Battaglioli et al. 2023](https://nhess.copernicus.org/articles/23/3651/2023/)
- **A neural network on a 2 km ensemble** (15 km / 30 min tolerance) reached POD 0.40, FAR about 0.60, CSI 0.25 — [SALAMA](https://arxiv.org/html/2303.08736v3)

### Inferences
- The current flag (CSI 0.32-0.35 here) is already not far below the operational ceiling. The definitions differ (flash within 20 km against thunder at an airport), so compare loosely. [J]
- CIN, shear, K-index and total totals need pressure-level fields and did not beat lifted index or CAPE in these studies. They are not worth the extra fields. [J]

### Gaps
- No published POD, FAR or CSI for plain thunder on each of days 1-7 was found. The lead-time figures below are measured here.

## What does Open-Meteo offer, and why are storm codes missing in the US?

### Takeaway
In the US the default short-range model is HRRR. Open-Meteo derives its weather code with a formula that needs "showers", and HRRR showers are always 0, so code 95 is almost unreachable. ICON supplies its own thunderstorm code everywhere.

### Cited Findings
- Docs: codes 96 and 99 come only from models with a hail forecast (DWD ICON, UKMO). All other models derive thunderstorms from instability. `lightning_potential` comes only from ICON-D2 (15-minute data). Forecast length: ICON 7.5 days, GFS 16, ECMWF 15 — [Open-Meteo docs](https://open-meteo.com/en/docs)
- Derived code: a weighted score from CAPE, CIN, lifted index, rain or showers, boundary-layer height and gusts. Above 60 gives 95 and above 85 gives 96. The score is multiplied by 0.7 when showers are 0 — [WeatherCode.swift](https://github.com/open-meteo/open-meteo/blob/main/Sources/App/Helper/WeatherCode.swift)
- The formula was reworked on 15 June 2026 and changed again on 3 July 2026 — [commit history](https://github.com/open-meteo/open-meteo/commits/main/Sources/App/Helper/WeatherCode.swift)
- Default model order in code: ICON-D2 and ICON-EU in central Europe, HRRR then GFS then ICON in the contiguous US, ECMWF IFS then ICON in the rest of the world — [ForecastapiController.swift](https://github.com/open-meteo/open-meteo/blob/main/Sources/App/Controllers/ForecastapiController.swift). The docs page now names RRFS for North America, so the live service may differ from this code.
- ICON's code is DWD's own hourly "ww" product, made by post-processing with 95 = thunderstorm — [DWD ICON database reference](https://www.dwd.de/DWD/forschung/nwv/fepub/icon_database_main.pdf)
- **[M] Live check on 24 December 2026 (15 cities, 7 days, default model):** cape, convective_inhibition, showers, precipitation, precipitation_probability, weather_code and 850/700/500 hPa temperature and dew point were filled everywhere (CIN missed 4 hours in Oslo). lifted_index was empty in London, Oslo and Amsterdam. lightning_potential covered only Zurich, Paris and Amsterdam, for 65 hours.
- **[M] ICON live:** 153-168 of 168 hours were filled across 8 cities. The gap is the end of day 7 (Singapore, Tokyo, Melbourne worst).
- **[M]** Archived default-model showers summed to exactly 0 mm over a year in all seven US cities checked (Miami had 2,569 mm of rain).

### Inferences
- With showers at 0 the score cannot exceed 70 and needs an 86% weighted average to pass 60, so only extreme hours qualify. This explains the US gap. [J from code and data]
- CAPE is not the same quantity across models: the source requests surface CAPE for GFS and HRRR, most-unstable CAPE for ECMWF. One threshold on the default model therefore means different things by city and by forecast day. Using one model everywhere removes that. [J]

### Gaps
- Which code version the live server runs, and exactly how DWD diagnoses code 95, were not confirmed.

## Would a second model's weather code fix the US gap?

### Takeaway
Yes at short range, but only ICON does. Its code alone caught 47% of thunder days in four US confirmation cities, against 2% for the default. ECMWF and GFS codes do not fix it.

### Cited Findings
**[M] First look, 6 cities** (Atlanta, Chicago, Denver, Miami, Rome, Zurich; 2,026 days, 239 thunder), weather code only:

| Model | Right | Caught | CSI |
|---|---|---|---|
| Default | 51% | 8% | 0.07 |
| `icon_seamless` | 66% | 54% | 0.42 |
| `ecmwf_ifs025` | 81% | 16% | 0.15 |
| `gfs_seamless` | 62% | 4% | 0.04 |
| Current flag, for comparison | 52% | 38% | 0.28 |

**[M] Confirmation, 8 other cities** (Houston, Kansas City, New York, Seattle, Johannesburg, Sao Paulo, Melbourne, Sydney; 2,478 days, 230 thunder):

| Rule | Right | Caught | CSI | Thunder-free days flagged | CSI change against current |
|---|---|---|---|---|---|
| Current flag, default model | 41% | 70% | 0.35 | 10.3% | - |
| ICON code only | 52% | 45% | 0.32 | 4.3% | -0.08 to +0.04 |
| Current rule, all fields from ICON | 45% | 77% | 0.40 | 9.6% | +0.01 to +0.10 |
| ICON code, or ICON CAPE 1000+ in a wet hour | 50% | 67% | 0.40 | 6.9% | 0.00 to +0.11 |

- The gain shrank from the first look to the confirmation cities, so use the confirmation figures as the honest estimate.
- In Rome and Zurich the default already uses ICON at short range, so nothing changes there.

### Inferences
- A separate ICON code is not enough by itself. The gain comes from using ICON for code, CAPE and rain together. [J]

### Gaps
- `icon_seamless` was not tested in Asia, the tropics or northern Europe. Downloads for Paris, Singapore, Tokyo and London were dropped because Open-Meteo kept refusing requests ("Too many concurrent requests").

## Which flag or graded limit holds up on new cities?

### Takeaway
Rules tuned on the default model tied with the current flag. ICON inputs gave the only clear gain. A graded cap wastes fewer points on thunder-free days, but its advantage fades by day 6.

### Cited Findings
**[M] Rules tuned on 7 cities, tested on 10 others** (3,346 days, 357 thunder; default model):

| Rule | Right | Caught | CSI | Thunder-free days flagged |
|---|---|---|---|---|
| Weather code only | 57% | 23% | 0.19 | 2.0% |
| Current flag | 45% [40-49] | 59% [52-66] | 0.34 [0.30-0.38] | 8.8% |
| Code, or lifted index <= -2 with 0.5+ mm | 48% | 56% | 0.35 | 7.1% |
| Code, or CAPE 300+ with 0.5+ mm | 42% | 58% | 0.32 | 9.4% |
| Logistic score (CAPE, rain), risk 0.3+ | 47% | 53% | 0.33 | 7.1% |

- No CSI difference from the current flag excluded zero in its favour. On the tuning cities the logistic score had looked much better (CSI 0.38 against 0.26), but most of that came from Miami.
- With fuller ground truth, the current flag on the original 7 cities was right 47% and caught 37% (2,054 days, 166 thunder), close to the earlier 48% and 39%.

**[M] Final candidates, 14 cities pooled** (4,504 days, 469 thunder):

| Rule | Right | Caught | CSI | Thunder-free days flagged |
|---|---|---|---|---|
| Current flag | 44% [40-49] | 53% [47-60] | 0.32 [0.28-0.35] | 7.8% |
| ICON code, or ICON CAPE 500+ in a wet hour | 46% [43-50] | 77% [72-81] | 0.41 [0.37-0.44] | 10.4% |
| **ICON code, or ICON CAPE 1000+ in a wet hour** | 52% [48-56] | 70% [65-74] | 0.42 [0.39-0.46] | 7.5% |
| Same, CAPE threshold chosen without the test city | 51% [47-55] | 65% [59-70] | 0.40 [0.36-0.44] | 7.2% |
| Logistic on ICON fields, risk 0.3+, city left out | 57% [52-61] | 62% [56-67] | 0.42 [0.37-0.46] | 5.5% |

- Thresholds from 500 to 1500 score almost the same (CSI 0.41-0.43), so 1000 is a round number on a flat top. Without Miami: CSI 0.40 against 0.33.
- Thunder was seen on 59% of days with an ICON code, 33% of days with only CAPE 500+ in a wet hour, and 3% of the rest.
- Weak spots of the 1000 rule: Denver (27% caught), Zurich (35%), Sydney (42%), Johannesburg (47%). Sydney and Johannesburg were caught more often by the current flag (84% and 80%), at the price of more false alarms.

**[M] Binary against graded caps.** Points removed from a day that would otherwise score 85, same 14 cities:

| Limit | Thunder days | Thunder-free days | Thunder-free days losing 25+ points |
|---|---|---|---|
| Cap 50, current flag | 18.7 | 2.74 | 7.8% |
| Cap 50, ICON rule at 1000 | 24.4 | 2.61 | 7.5% |
| Graded, ICON fields | 22.3 | 1.64 | 4.2% |

- Graded version: x = sqrt(day's highest CAPE) / 14 + sqrt(daytime rain in mm, at most 10). The cap falls from 100 at x = 4 to 30 at x = 6, and an ICON storm code limits it to 50. Its breakpoints were adjusted after seeing part of the test data, so treat its edge as slightly flattering.
- Among thunder-free days with under 1 mm of rain forecast (the likely good days), the current flag cut 4.6%, the ICON rule 2.4% and the graded cap none by 10+ points.

**[M] Skill by lead time** (Atlanta, Denver, Houston, Miami, Munich, Rome; April-September 2026; 1,079 days, 229 thunder):

| Rule | Lead 0 | 3 days | 6 days |
|---|---|---|---|
| Current flag: right / caught | 59% / 40% | 47% / 52% | 41% / 43% |
| Current flag: thunder-free days flagged | 7.5% | 15.8% | 16.5% |
| Current flag: CSI | 0.31 | 0.33 | 0.27 |
| ICON code only: right / caught | 73% / 52% | 53% / 25% | 38% / 14% |
| Current flag or ICON code: right / caught | not run on this sample | 48% / 59% | 41% / 47% |

- In Miami the current flag marked 13% of thunder-free days at lead 0 but 43% three days ahead, probably because the default switches from HRRR to GFS.
- At lead 0 the ICON 1000 rule scored CSI 0.50 on this sample.
- The graded cap's ratio of thunder-day to thunder-free-day points was better than the binary cap's at leads 1 and 3, and not clearly better at 6 (3.0 against 2.6).

### Inferences
- **Recommendation [J]:** add one request (or `models=best_match,icon_seamless` in the same one) for `weather_code,cape,precipitation` from ICON, use it only for storms, and fall back to the default fields when ICON is null late on day 7.
- **Realistic claim [J]:** on days 1-2, about half of flags are right and about two thirds of thunder days are caught. By days 4-7, expect about 40% right and under half caught.
- **Cap strength [J]:** 50 for outdoor is defensible for days 1-3. A softer cap (about 70) for days 4-7 matches the evidence that about 6 in 10 flags are wrong there. That number was not tuned.
- Choose the graded cap only if a smoother score matters more than an easy explanation. "Thunderstorms likely" is simpler to show than a formula. [J]

```swift
// ICON fields, hours 08-18
let storm = hours.contains { (95...99).contains($0.code) || ($0.cape >= 1000 && $0.rain >= 0.1) }
```

### Gaps
- Open-Meteo's previous-runs archive returned no ICON CAPE, so the recommended rule is untested beyond short range. ICON code alone weakens sharply by day 3.
- One year only (24 December 2025 to 20 December 2026). A second year was planned but not downloaded.
- About 40 year-long calls were used, plus failed or cut-off attempts.

## Can ground truth be improved cheaply?

### Takeaway
Yes. NOAA's GHCNh files replace the throttled Mesonet downloads, and free US lightning counts show that about 3 in 10 "false alarms" had lightning nearby.

### Cited Findings
- **GHCNh** gives one file per station per year with present-weather codes, no key. Chicago's 2026 file is 33 MB and took 23 s — [NOAA example file](https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/access/by-year/2026/psv/GHCNh_USW00094846_2026.psv)
- **[M]** It agreed with Mesonet on every shared thunder day in Atlanta, Chicago, Denver, Miami and New York. In Munich it had 7 thunder days that Mesonet missed (21 against 14 on 123 shared days), so Mesonet can under-report in Europe.
- **[M]** 2026 files were not found for the station IDs tried for Zurich, Barcelona, Milan, Melbourne, Sydney and Brisbane. Mesonet covered these in part once it recovered.
- **US lightning:** NOAA publishes free daily flash counts per 0.1 degree tile, through at least August 2026 — [file list](https://www.ncei.noaa.gov/pub/data/swdi/database-csv/v2/), [description](https://www.ncei.noaa.gov/products/lightning-products)
- **[M] US cities, April-September 2026** (1,464 days): 91% of airport thunder days had a flash within 20 km of the city on the same UTC day. So did 30% of the current flag's "false alarms", against 14% of unflagged thunder-free days.
- **Hearing range:** human thunder reports at De Bilt matched lightning within 20 km best — [Haklander and Van Delden 2003](https://webspace.science.uu.nl/~delde102/Thunderst.Predictors.pdf)
- **[M] GOES GLM** is open on Amazon S3 but heavy: 180 files and 71 MB for one hour — [bucket](https://noaa-goes19.s3.amazonaws.com/?list-type=2&prefix=GLM-L2-LCFA/2026/200/20/)

### Inferences
- Part of the measured error is the airport's limited view. The flag is somewhat better than "half wrong" suggests, but the tiles cover whole UTC days including nights, so 30% is an upper estimate. [J]
- For more evidence, GHCNh for more cities and years is the cheapest step. GLM is not worth it for a one-evening app. [J]

### Gaps
- No free, simple lightning source for Europe was tested.
