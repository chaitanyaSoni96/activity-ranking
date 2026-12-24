# Surfing: wave height and wave period bands

Researched 24 December 2026. Wind is out of scope. "Snippet only" means the source was seen in a search result, not opened.

## Short answer

- **Height: change.** Published skill limits and one published surf index put the best range at about 1–2 m offshore significant height. The draft gives full marks from 0.6 m to 2.5 m, which is too generous at both ends.
- **Period: change one number.** Open-Meteo's default `wave_period` is a mean (energy) period. Surf forecasts quote peak period, which was about 1.1–1.2 times longer in a year of data at four beaches. Full marks should start at 11 s, not 12 s.
- **Weights: keep 0.5 / 0.3 / 0.2.** No source gives these exact weights.
- **Main problem found: adding the parts lets flat or dangerous seas score about 50–60.** A 6 m day with long-period swell and light wind scores 60 in the draft. The day's score should not exceed its height score.

## 1. What Open-Meteo's numbers mean

| Item | Finding | Status |
|---|---|---|
| `wave_height` | Significant height of the total sea, offshore at the grid point. The docs warn "Accuracy at coastal areas is limited." [1] | Sourced |
| `wave_period`, Météo-France MFWAM | Mapped from `VTM10` in Open-Meteo's code [2] | Sourced (code read) |
| What `VTM10` is | Tm-1,0, the energy period, a kind of mean. Copernicus help page [3] | Snippet only |
| `wave_period`, ECMWF WAM | Mapped from `mwp` (mean period); `wave_peak_period` is `pp1d` (peak) [4] | Sourced (code read) |
| `wave_period`, NCEP GFS Wave | Mapped from `PERPW` [5]. It read 15.2 s at Newquay when MFWAM read 11.0 s, so it behaves like a peak period. | Code read; peak meaning inferred |
| Default model | `best_match` returned the same height and period as MFWAM at Newquay, Biarritz and Bondi. The Santa Cruz call timed out. | Live check |
| `wave_peak_period` | Null under `best_match`; filled by the ECMWF models | Live check |
| `swell_wave_peak_period` | Under `best_match`, filled at Newquay and Biarritz but null at Bondi, so it is not safe worldwide | Live check |
| Daily maxima | Equal the highest hourly values of the local day. The two maxima can come from different hours. | Live check, 3 days at Newquay |

**Do not switch models without re-setting the period bands.** GFS periods are not on the same scale as MFWAM periods.

### Converting to the peak period surfers quote

One year of hourly data (24 Dec 2025 – 22 Dec 2026), ECMWF WAM 0.25°, peak divided by mean:

| Beach | Median | 10th–90th percentile |
|---|---|---|
| Newquay | 1.19 | 1.05–1.40 |
| Biarritz | 1.15 | 1.06–1.34 |
| Santa Cruz | 1.12 | 0.97–1.35 |
| Bondi | 1.14 | 0.99–1.31 |

Theory agrees: energy period is about 0.90 of peak period for a standard JONSWAP spectrum, a ratio of 1.11 [6, snippet only].

MFWAM `wave_period` (the app's input) against ECMWF peak period at the same hour, four beaches pooled:

| App period (s) | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|
| Median peak period (s) | 5.1 | 6.4 | 7.5 | 8.8 | 9.9 | 11.0 | 12.3 | 13.4 | 14.6 |

The gap is small at 5–7 s and about 1–1.5 s from 10 s up. It compares two different models, so some of the spread is model disagreement.

## 2. Wave height evidence

### Skill limits (breaking height)

Hutt, Black and Mead (2001), as reproduced in Lewis et al. (2015), Table 3 [7]. The original paper was not opened.

| Surfer | Min / max breaking height (m) |
|---|---|
| 1. Beginner, not yet riding the face | 0.70 / 1.0 |
| 2. Learner, riding along the wave | 0.65 / 1.5 |
| 3. Can generate speed on the face | 0.60 / 2.5 |
| 4. Starting standard manoeuvres | 0.55 / 4.0 |
| 5 and above | 0.50 or less / over 4.0 |

### A published index with explicit bands

Regional Surfing Index for Cantabria, from a master's thesis by Tausía Hoyal [8]. It says it adapts Espejo Hermosa (2011) with some changes. Each part is out of 10.

| Breaking height (m) | Score | | Peak period (s) | Score |
|---|---|---|---|---|
| under 0.4 | 0 | | under 6 | 2 |
| 0.4–0.8 | 4 | | 6–8 | 5 |
| 0.8–1.0 | 6 | | 8–11 | 7 |
| 1.0–1.5 | 8 | | 11–14 | 8 |
| 1.5–2.5 | 10 | | 14–16 | 9 |
| 2.5–3.0 | 9 | | over 16 | 10 |
| 3.0–3.5 | 7 | | | |
| 3.5–4.5 | 4 | | | |
| 4.5–5.5 | 2 | | | |
| over 5.5 | 0 | | | |

Height, period, breaker shape and directional spread are added with equal weight, then multiplied by a wind factor of 0.4–1.5.

Espejo, Losada and Méndez (2014) describe a global index based on expert judgement [9, snippet only]. Its bands were not found, so nothing here relies on them.

### Other thresholds

| Source | Figure | Height type |
|---|---|---|
| Iberian surfing-day study [10] | A surfing day needs more than 0.9 m. Median was 0.9 m on surfed days and 0.4 m on days not surfed at one Mediterranean site. | Significant |
| Mead et al. (2004), quoted in a New Zealand council report [11] | Surfable: height over 0.75 m and period over 6 s | Not defined there |
| Surf-Forecast FAQ [12] | About 100 kJ "just about surfable"; 200–1,000 kJ "increasingly punchy"; 1,000–5,000+ kJ "really heavy and even dangerous at some breaks". Flat seas get 0 stars. | Open water |
| Surf-Forecast blog [13] | 100 or below "tiny"; 100–300 longboard; above 300 shortboard | Open water |
| Surf-school and general guides | Beginners about 0.3–1 m; intermediates about 1–1.5 m [14, snippets only; low authority] | Mostly face height |
| New Zealand rip study [15] | Rip incidents rose clearly above 1 m; top hazard level above 2.5 m. Covers all water users, not surfers alone. | Breaking |

### Converting offshore height to breaking height

Formula: Komar and Gaughan, as given in Caldwell and Aucan (2007) [16]. `Hb = H^0.8 × [(1/√g)(gT/4π)]^0.4`, with T as peak period. It ignores refraction, shelter and friction, so a sheltered beach will be smaller.

| Offshore significant height (m) | Breaking height at 8 s | 10 s | 12 s | 14 s |
|---|---|---|---|---|
| 0.3 | 0.50 | 0.55 | 0.59 | 0.63 |
| 0.6 | 0.88 | 0.96 | 1.03 | 1.10 |
| 1.0 | 1.32 | 1.44 | 1.55 | 1.65 |
| 1.5 | 1.82 | 1.99 | 2.14 | 2.28 |
| 2.0 | 2.29 | 2.51 | 2.70 | 2.87 |
| 2.5 | 2.74 | 3.00 | 3.23 | 3.43 |
| 3.0 | 3.17 | 3.47 | 3.73 | 3.97 |
| 4.0 | 4.00 | 4.37 | 4.70 | 5.00 |

Set waves are bigger again: the mean of the highest tenth is about 1.27 times significant height (from the paper's 0.79 ratio). Local conventions differ too. The Hawaiian scale is roughly half the face height [17, snippet only].

At a 10 s peak period, the skill limits become these offshore heights:

- 1.0 m breaking (beginner limit): about 0.6 m offshore
- 1.5 m (learner limit): about 1.05 m
- 2.5 m (level 3 limit): about 2.0 m
- 4.0 m (level 4 limit): about 3.6 m

## 3. Wave period evidence (all peak or unspecified periods)

| Source | Figure |
|---|---|
| Surf-Forecast FAQ [12] | Under 9 s tends to be local wind waves and is "less likely to produce good surf" |
| Countryfile [18] | Surfers favour roughly 10 s or more |
| Surfshack surf school [19] | About 6 s is windswell; about 10 s or more is groundswell |
| Rapture Camps [20] | 5–8 s wind swell; 9–12 s "can produce decent surf"; 13–16 s most surfers' preferred conditions |
| Ombe [21] | 1–5 s not enjoyable; 6–8 s can suit beginners; 8–10 s suits most; 10–16 s good for intermediates and up at point breaks, but beach breaks tend to close out; 16+ s advanced only |
| Iberian study [10] | Atlantic convention: low under 8 s, medium 8–13 s, high over 13 s. Mediterranean: under 4, 4–8, over 8. |

Sources disagree on where groundswell starts, from about 10 to 13 s. Surfline's own explainer was not found.

## 4. Combining height and period

- **Wave power** is proportional to H² × T, so a given percentage change in height matters twice as much as the same change in period. The draft's 0.5 : 0.3 ratio is 1.7 to 1. The Cantabria index uses 1 to 1. The draft sits between them.
- **Surf-Forecast energy** on one Bondi forecast page (23 readings) fitted roughly 1.9 × H² × T². This is our fit, not a published formula, and nearly all the large readings were at 10–11 s.

| Energy | Height at 8 s | 10 s | 12 s | 14 s |
|---|---|---|---|---|
| 100 kJ (barely surfable) | 0.9 m | 0.7 m | 0.6 m | 0.5 m |
| 300 kJ (shortboard) | 1.6 m | 1.3 m | 1.05 m | 0.9 m |
| 1,000 kJ (starting to get heavy) | 2.9 m | 2.3 m | 1.9 m | 1.65 m |

- **Surf-Forecast stars** run 1–10 on "swell size and character", reduced for onshore wind [12]. No formula is published there.
- **Surfline ratings** use surf height and wind, and are relative to each spot [22, snippet only].

## 5. Daily maximum or daytime mean?

One year at four beaches, daily maximum against the 08:00–18:00 mean:

| Beach | Height ratio, median (90th percentile) | Period difference, median (90th percentile) |
|---|---|---|
| Newquay | 1.20 (1.52) | 0.9 s (2.1 s) |
| Biarritz | 1.19 (1.51) | 0.7 s (2.0 s) |
| Santa Cruz | 1.10 (1.30) | 0.6 s (1.5 s) |
| Bondi | 1.16 (1.38) | 0.6 s (1.4 s) |

It matters on changeable days. With the proposed bands and height limit, the score moved by more than 10 points on 46% of days at Newquay, 43% at Biarritz, 19% at Santa Cruz and 22% at Bondi. Wind was held at full marks in this test.

The published thresholds describe the sea at a point in time, so a daytime mean fits them better. It would also match the 08:00–18:00 hours already chosen for wind. If the app switches, recheck the 6 s chop cap, because daytime mean periods are lower and more days would trip it.

## 6. Proposal

### Height, weight 0.5, offshore significant height

| Point | Draft | Proposed | Basis |
|---|---|---|---|
| 0.3 m | 0 | **0, keep** | Judgement. Days not surfed had a median of 0.4 m [10]. The Cantabria index would give about 40 here. |
| 0.6 m | 100 | **60, change** | Inferred. Breaks at about 0.9–1.0 m, which scores 6 out of 10 [8]. Near 100 kJ, "just about surfable" [12]. |
| 1.0 m | 100 | **100, new point** | Inferred. Just above the 0.9 m surfing-day threshold [10]; breaks at about 1.3–1.5 m, which scores 8 out of 10 [8]. |
| 2.0 m | 100 | **100, new end of full marks** | Inferred. Breaks at about 2.5 m, the level 3 limit [7] and the top of the best band [8]. |
| 2.5 m | 100 | **75, falls out of the line** | Inferred. Above the level 3 limit. |
| 3.0 m | 73 | **50, new point** | Inferred. Breaks at about 3.5 m, between scores of 7 and 4 [8]. |
| 4.0 m | 20 | **20, keep** | Inferred. Breaks at about 4.4–5.0 m, scores 4 to 2 [8]. |
| 5.0 m | 20 | **0, new point** | Inferred. Breaks at about 5.2–6.0 m; the index gives 0 above 5.5 m [8]. |

### Period, weight 0.3, Open-Meteo `wave_period` from MFWAM

| Point | Draft | Proposed | Basis |
|---|---|---|---|
| 5 s | 0 | **0, keep** | Inferred. Peak about 5 s; "won't be enjoying yourself" [21]. |
| 8 s | 60 | **60, keep** | Position inferred: peak about 8.8 s, close to Surf-Forecast's 9 s line [12]. The value 60 is judgement; the Cantabria index gives 70. |
| 12 s → 11 s | 100 | **100 at 11 s, change** | Inferred. 11 s here is a peak of about 12.3 s, inside most groundswell definitions. The draft's 12 s is a peak of about 13.4 s. |

No reduction for very long periods. They can close out beach breaks [21], but no source gives a usable number.

### Weights and limits

| Item | Draft | Proposed | Basis |
|---|---|---|---|
| Height weight | 0.5 | **0.5, keep** | Judgement, between wave power (2:1) and the Cantabria index (1:1) |
| Period weight | 0.3 | **0.3, keep** | Judgement, same basis |
| Wind weight | 0.2 | Already decided | Not reviewed |
| Chop cap | 25 under 6 s | Already decided | 6 s matches published lower limits [11] |
| Height limit | none | **Day score cannot exceed the height score** | The rule is judgement. Surf-Forecast gives flat seas 0 stars [12]. |

### What changes (full wind marks assumed)

| Day | Draft | New bands only | New bands and height limit |
|---|---|---|---|
| 0.25 m, 11 s | 47 | 50 | 0 |
| 0.6 m, 8 s | 88 | 68 | 60 |
| 1.0 m, 9 s | 91 | 92 | 92 |
| 1.5 m, 11 s | 97 | 100 | 100 |
| 3.0 m, 12 s | 87 | 75 | 50 |
| 4.0 m, 13 s | 60 | 60 | 20 |
| 6.0 m, 14 s | 60 | 50 | 0 |

Share of days scoring 80 or more, with full wind marks and the 6 s cap:

| Beach | Draft | New bands and height limit |
|---|---|---|
| Newquay | 67% | 42% |
| Biarritz | 79% | 50% |
| Santa Cruz | 93% | 81% |
| Bondi | 98% | 88% |

These shares show how the bands behave. They are not proof that the bands are right, because no observed surf-quality data was used.

## 7. Limits

- The bands suit a surfer who can already ride along a wave. For a beginner, about 0.6 m offshore is already near the limit, so a score of 100 at 1–2 m does not mean safe for beginners.
- The score cannot see beach direction, shelter, tide or seabed. A sheltered beach may be flat when the model shows 1.5 m.
- The Cantabria index is one master's thesis for one region, and it leans on expert judgement.
- The height conversion assumes an exposed beach facing the swell.
- Enclosed seas have shorter periods, and local surfers accept them. These bands will score the Mediterranean lower than locals might.

## Sources

1. Open-Meteo Marine docs: https://open-meteo.com/en/docs/marine-weather-api
2. Open-Meteo code, MFWAM: https://github.com/open-meteo/open-meteo/blob/main/Sources/App/MfWave/MfWaveDownload.swift
3. Copernicus Marine, wave parameters (snippet only; page returned empty): https://help.marine.copernicus.eu/en/articles/6175153-how-to-describe-the-wave-height-and-wave-period-parameters
4. Open-Meteo code, ECMWF WAM: https://github.com/open-meteo/open-meteo/blob/main/Sources/App/EcmwfEcpds/EcmwfEcdpsWamVariable.swift
5. Open-Meteo code, GFS Wave: https://github.com/open-meteo/open-meteo/blob/main/Sources/App/Gfs/GfsWaveVariable.swift
6. Apsley, University of Manchester lecture notes (snippet only): https://personalpages.manchester.ac.uk/staff/david.d.apsley/lectures/hydraulics3/WavesStatistics.pdf
7. Lewis, Hunt and Evans (2015), Table 3, quoting Hutt et al. (2001): https://www.coastalconference.com/2015/papers2015/James%20Lewis.pdf
8. Tausía Hoyal, master's thesis, Tables 2.2 and 2.3: https://javitausia.github.io/DeliWaves/TausiaHoyalJavier-Surfing.pdf
9. Espejo, Losada and Méndez (2014) (snippet only): https://web.unican.es/portal-investigador/en/publications/publication-detail?pi=ART1696
10. Expected Distribution of Surfing Days in the Iberian Peninsula (2020): https://www.mdpi.com/2077-1312/8/8/599
11. MetOcean Solutions report for Napier, section 1.3.5: https://www.napier.govt.nz/assets/Documents/westshore-erosion-surf-conditions.pdf
12. Surf-Forecast FAQ: https://www.surf-forecast.com/pages/faq
13. Surf-Forecast blog on wave energy: https://www.surf-forecast.com/greenroom/how-surf-forecasts-wave-energy-tool-is-like-volume-for-surfboards/
14. Beginner and level guides (snippets only): https://thegromlife.com/?p=16436 and https://climeradar.com/blog/surfing-weather-cheat-sheet
15. New Zealand rip incident study, NHESS 26 (2026): https://nhess.copernicus.org/articles/26/5873/2026/
16. Caldwell and Aucan (2007), hosted copy: https://www.16streets.com/MacLaren/Travel%20and%20Surfing/Hawaii/Sunset%20Beach/Empirical%20Method%20fo%20Estimating%20Surf%20Heights%20-%20caldwell2007.pdf
17. Hawaiian scale (snippet only): https://en.wikipedia.org/wiki/Hawaiian_scale
18. Countryfile beach forecast guide: https://www.countryfile.com/how-to/how-to-understand-beach-forecasts
19. Surfshack: https://surfshack.zendesk.com/hc/en-nz/articles/8811957790351
20. Rapture Camps swell basics: https://www.rapturecamps.com/learn-to-surf/wave-knowledge/swell-basics
21. Ombe surf report guide: https://ombe.co/guides/how-to-read-surf-reports
22. Surfline ratings (snippet only): https://www.surfline.com/lp/whatsnew/releases/apr-25

The web pages marked as opened were mostly read through an automated extraction tool. The code, items 7, 8, 11 and 16, and the Surf-Forecast Bondi page were read directly: https://www.surf-forecast.com/breaks/Bondi-Beach/forecasts/latest
