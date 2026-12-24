# Outdoor sightseeing score: does a better one exist?

Researched and measured 2026-12-24. Data and scripts: `scripts/outdoor/`.

**Short answer: keep the current score.**

- **The known limit was mostly a fault in the test.** With both turnout and score adjusted for the calendar, the current score beats the draft in 9 of 10 cities (mean rank correlation 0.618 against 0.600). The old test adjusted only turnout.
- **Nothing simple reliably beats it.** 15 hand-built alternatives, including HCI, multiplicative scoring and relative temperature, are level or worse. The one exception is dropping the gust limit (+0.013).
- **A version with refitted bands gains +0.037** on unseen cities, but most of that is bike riders, above all in Chicago and Washington. For walkers it is +0.012, with an interval spanning zero.
- **The current score already reaches about 90%** of what a model trained on each city's own history reaches.
- **Turnout cannot validate enjoyment.** That needs survey data.

Labels: **sourced** = read on the linked page or in the paper; **snippet** = search summary only, page not opened; **measured** = computed here; **judgement** = my view.

## What better outcome data is openly available?

### Takeaway
Plenty. I built a 10-city set of 10,290 days, using riverside, tourist-street and casual-rider counts where they exist. No open daily data set of sightseeing satisfaction was obtained, but one published study measures happiness outdoors directly.

### Cited Findings

Data used (**measured** from the downloads):

| City | Outcome | Days used | Kind | Licence |
|---|---|---|---|---|
| Zurich | 3 Bahnhofstrasse counters, 2022-25 | 1,343 | walkers, shopping street | [CC Attribution](https://data.stadt-zuerich.ch/dataset/hystreet_fussgaengerfrequenzen) |
| Dublin | 9 central counters (Grafton St, College Green, quays), 2022-25 | 1,409 | walkers | [CC Attribution](https://data.smartdublin.ie/dataset/dublin-city-centre-footfall-counters) |
| Melbourne | 14 river, garden and waterfront counters, 2025-26 | 699 | walkers | [CC BY](https://data.melbourne.vic.gov.au/explore/dataset/pedestrian-counting-system-monthly-counts-per-hour/) |
| Brisbane | 6 river-path and garden counters, 2023-25, 24-hour counts | 989 | walkers | [CC BY 4.0](https://data.brisbane.qld.gov.au/explore/dataset/bikeway-counts/) |
| New York | Brooklyn Bridge walkway, Oct 2017-2019 | 635 | walkers, tourist sight | [No licence field in the metadata](https://data.cityofnewyork.us/d/6fi9-q3ta) |
| Seattle | Elliott Bay waterfront trail, 2016-19 | 1,392 | bikes and walkers | [Public domain](https://data.seattle.gov/d/4qej-qvrz) |
| Chicago | Divvy riders without a subscription, 2014-17 | 1,403 | casual bikes | [City terms of use](https://data.cityofchicago.org/d/fg6s-gzvg) |
| Washington DC | Capital Bikeshare casual riders, 2011-12 | 699 | casual bikes | [CC BY 4.0](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset) |
| Austin | B-cycle walk-up, day and weekend passes, 2014-17 | 1,392 | casual bikes, hot city | [Public domain](https://data.austintexas.gov/d/tyfh-5r8s) |
| Seoul | All bike-share rentals, Dec 2017-Nov 2018 | 329 | bikes, includes commuters | [CC BY 4.0](https://archive.ics.uci.edu/dataset/560/seoul+bike+sharing+demand) |

- Weather is the Open-Meteo archive: about 30 city-years in total, inside the 40 allowed.
- **Sourced:** the closest thing to enjoyment is a London phone study that asked people how happy they felt at random moments. Extra effect on a 0-100 scale when outdoors, on top of the general weather effect: rain -0.98, continuous sun +1.68, wind of 15 knots or more -0.87, 25 C or warmer +2.85 against below freezing. The 20-24 C band (+0.63) is not significant — [World Happiness Report 2020, ch. 5 appendix, table A4](https://files.worldhappiness.report/WHR20_Ch05_Appendix.pdf)
- **Snippet:** the RUROS survey database covers outdoor comfort interviews in European open spaces — [University of Kent](https://data.kent.ac.uk/558/). The abstract of its main paper reports nearly 10,000 records from 14 sites in 5 countries (**sourced**) — [Nikolopoulou and Lykoudis 2006](https://kar.kent.ac.uk/28458)

### Inferences
- RUROS is the best next step for testing comfort instead of turnout.
- The happiness study gives sun at least as much weight as rain. That hints the 0.15 sun weight may be low, but it measures "raining now", not mm per day, so it cannot set a weight.

### Gaps
- The RUROS site timed out twice, so its licence and contents are unchecked.
- Los Angeles bike-share files returned 403 (automated downloads refused) and were dropped.
- No tropical or desert city, and no attraction ticket counts, were included.

## Does any alternative reliably beat the current score on unseen cities?

### Takeaway
No simple one does. Refitting the bands helps a little on paper, mostly for cyclists, and does not improve the choice of best day.

### Cited Findings

All **measured**. Method:

- Weekday, month-by-year and weekend-by-season effects are removed from both turnout and score. The result is rank correlation within a month, which is close to the app's job of ranking days in one week.
- Fitted versions are trained on the other nine cities and tested on the one left out.
- Brackets are 95% intervals across cities. 23 Dec-2 Jan and extreme outliers are dropped. The storm limit was not applied.

| Score | Mean rank correlation | Difference from current | Cities better |
|---|---|---|---|
| **Current** | **0.618** | - | - |
| Draft | 0.600 | -0.018 [-0.036, -0.001] | 1/10 |
| Holiday Climate Index (urban) | 0.541 | -0.078 [-0.133, -0.023] | 2/10 |
| Weights refitted, same bands, no gust limit | 0.631 | +0.012 [+0.001, +0.024] | 7/10 |
| Bands refitted, no gust limit | 0.655 | +0.037 [+0.006, +0.068] | 8/10 |
| Multiplicative | 0.619 | +0.001 [-0.019, +0.020] | 5/10 |
| Worst of rain and temperature | 0.515 | -0.103 [-0.157, -0.050] | 0/10 |
| Half average, half worst | 0.589 | -0.029 [-0.055, -0.003] | 2/10 |
| Rain hours instead of mm | 0.590 | -0.028 [-0.052, -0.005] | 2/10 |
| Daytime mean temperature (+2 C) | 0.615 | -0.003 [-0.011, +0.006] | 5/10 |
| Feels-like maximum | 0.600 | -0.019 [-0.036, -0.001] | 3/10 |
| Relative temperature, k = 0.3 | 0.619 | +0.001 [-0.011, +0.012] | 5/10 |

By city, current against draft: Zurich 0.63/0.60, Dublin 0.45/0.49, Seattle 0.80/0.77, Chicago 0.64/0.61, New York 0.74/0.70, Washington 0.58/0.58, Seoul 0.68/0.63, Melbourne 0.60/0.59, Austin 0.49/0.46, Brisbane 0.58/0.56.

- **Weekend days only:** same picture. Current 0.632, draft 0.620, refitted bands 0.664 (+0.032 [-0.008, +0.072]).
- **Walkers and bikes differ.** Refitted bands gain +0.062 [+0.012, +0.112] on the five bike cities, but +0.012 [-0.027, +0.050] on the five walking cities. Trained on walkers only: +0.021 [-0.012, +0.054].
- **Frozen check.** I fixed four candidates on 7 cities before downloading weather for Dublin, Seattle and Brisbane. Refitted bands then gained +0.022 [-0.000, +0.046], +0.032 [+0.018, +0.045] and +0.025 [+0.011, +0.040]. Rounded weights 0.30/0.35/0.20/0.15 gained +0.003 to +0.007. Multiplicative lost in all three.
- **Practical effect:**

| | Random | Draft | Current | HCI | Refitted bands | Perfect |
|---|---|---|---|---|---|---|
| Two days within 6 days of each other, ordered correctly | 50% | 70.0% | 71.0% | 68.5% | 71.7% | 100% |
| Day ranked first is in the week's busiest 3 | 43% | 71% | 72% | 68% | 72% | 100% |
| Turnout on that day against the week's average | -1% | +20% | +22% | +19% | +23% | +40% |

- **Why the earlier test showed no gain.** It removed season from turnout but not from the score. Repeating that method here also puts the current score about level with or below the draft (Seattle 2018: 0.45 against 0.53). Adjusting both reverses it (0.80 against 0.77). The ordered-pairs measure uses the raw score and also favours the current score, in 8 of 10 cities.
- **The gust limit costs a little.** Without it: +0.013 [+0.001, +0.025], better in 9 of 10 cities. That accounts for the whole gain of the refitted weights: the rounded refit weights with the limit kept score +0.000. Starting the limit at 60 instead of 50 km/h recovers most of it (0.629). On the days it decides the score (1-13% by city), turnout matched what the other factors predict: Dublin -0% ±1, Melbourne -0% ±3.
- **The 08:00-18:00 rain window is confirmed.** Going back to 24-hour rain costs -0.027 [-0.047, -0.007].
- **Small band edits do nothing.** 35 C scoring 20 or 40, 10 mm scoring 20, and 1 mm scoring 70 all move the mean by 0.002 or less.

### Inferences
- **Do not adopt the refitted bands (judgement).** The gain is about 0.7 points in 100 ordered pairs, uncertain for walkers, and comes with bands that have no published source.
- **Refitted weights land near the current ones:** about 0.30/0.35/0.19/0.16 for rain/temperature/sun/wind. That supports the existing design.
- **The gust limit is a safety and comfort rule**, so turnout alone should not remove it. Whether it should start nearer 60 km/h is worth one look by whoever owns the wind decision.

### Gaps
- About 25 variants were tried, so an isolated small gain such as +0.013 could be chance.
- Tests used archived weather, not forecasts. Real accuracy will be lower, more so later in the week.
- The bands were partly informed by Zurich, Melbourne and Seattle. Only Melbourne 2026 overlaps that period. On the other seven cities the current score beats the draft in 6, by 0.016 on average.
- My HCI uses an approximate humidity correction for its effective temperature.

## Should the ideal temperature depend on place or season?

### Takeaway
Comfort research says residents do adapt. The turnout data does not support a relative-temperature rule, and travellers do not clearly share local adaptation. Keep one fixed band.

### Cited Findings
- **Sourced:** neutral temperature varied by more than 10 C across European sites, driven mainly by recent experience and expectations — [Nikolopoulou and Lykoudis 2006](https://kar.kent.ac.uk/28458)
- **Sourced:** the neutral threshold rises about 0.6 C per 1 C of mean annual temperature; significant for one of the two indices tested (PET) — [Pantavou et al. 2018](https://kar.kent.ac.uk/68868). An erratum exists and was not read.
- **Snippet:** across 19 outdoor studies, neutral temperature stays close to background air temperature, within limits of 12.9-32.3 C — [Int. J. Climatology 2018](https://repository.eduhk.hk/en/publications/global-pattern-of-human-thermal-adaptation-and-limit-of-thermal-n/)
- **Snippet:** visitors' place of origin significantly affected thermal sensation and preference in Warsaw — [Int. J. Biometeorology 2016](https://link.springer.com/article/10.1007/s00484-016-1220-1)
- **Sourced:** in a Harbin winter survey (692 people), visitors from milder regions were more comfortable than locals over a wide cold range — [Atmosphere 2023](https://mdpi.com/2073-4433/14/8/1306)
- **Snippet:** tweets grow less happy above about 21-22 C (70-72.5 F) — [Baylis, working paper](https://haas.berkeley.edu/energy-institute/research/abstracts/wp-265/)

**Measured:**

| City | Mean daily max, C | Turnout peaks at, C [95%] |
|---|---|---|
| Dublin | 14 | 15 [10, 25] |
| Seattle | 15 | 25 [20, 25] |
| Zurich | 16 | 20 [20, 20] |
| New York | 16 | 20 [20, 25] |
| Seoul | 16 | 25 [20, 26] |
| Melbourne | 20 | 20 [20, 25] |
| Washington (bikes) | 20 | 30 [25, 30] |
| Brisbane | 26 | 25 [25, 25] |
| Austin (bikes) | 26 | 25 [25, 30] |
| Chicago (bikes) | 14 | 30, the hottest it could test |

- The peak rises 0.22 C per 1 C of city mean, but the interval is [-0.51, +1.07], so no pattern is established. Temperatures were grouped in 5 C steps, so peaks are coarse.
- **Relative rule:** shifting the band by k x (normal maximum for the date - 20 C) gives means of 0.618 (k = 0), 0.619 (k = 0.3), 0.610 (k = 0.5) and 0.528 (k = 1). Choosing k on the other cities gives -0.004 [-0.011, +0.002]. For the walking cities, k = 0 is best.
- **Same temperature, different season:** no consistent difference. At 12-20 C, 5 C more adds +8% ±3 in the cool half and +2% ±3 in the warm half in Zurich, but +9% ±4 and +9% ±8 in Melbourne.

### Inferences
- The current band's top (90 at 20 C, 100 at 24 C, 70 at 30 C) sits inside the measured peaks of 15-30 C.
- **For travellers (judgement):** a relative rule would tell a Londoner in Austin that 36 C is normal. That suits residents, not visitors. It would also need each place's climate normals, an extra request, and it is harder to explain.

### Gaps
- Removing month effects also removes most evidence on whether a mild day feels better in winter. Turnout data cannot separate that from daylight, holidays and tourist seasons.
- None of these counters separates tourists from residents.

## Is there a ceiling?

### Takeaway
Yes. Once the calendar is removed, weather explains about 56% of what is left (34-72% by city). A realistic target is a rank correlation of about 0.6-0.7, and the current score is at 0.62.

### Cited Findings
- **Measured:** the best model trained on each city's own history averages about 0.68 on held-out weeks (0.52 in Dublin to 0.84 in Seattle) and explains 56% of the remaining variation (34-72%).
- **Measured:** the current score reaches 90% of the best local model on average (range 78-98%).
- **Measured:** the calendar alone explains 31-95% of raw day-to-day variation, 69% on average.
- **Measured:** counter noise caps the possible correlation at about 0.71 in Zurich, 0.73 in Brisbane, 0.86 in Dublin and 0.97 in Melbourne, judged by how well two halves of the counters agree.
- **Sourced:** on 16 Dutch cycle paths, weather described about 80% of daily fluctuations, and recreational cycling was much more weather-sensitive than commuting — [Thomas et al. 2013](https://ideas.repec.org/a/kap/transp/v40y2013i1p1-22.html)
- **Sourced:** Hong Kong hotel guests tracked by GPS for 57 summer days were "very active regardless of the weather conditions"; about a quarter changed plans — [PolyU summary](https://www.hospitalitynet.org/news/4078323/polyu-study-finds-tourists-resilient-to-hong-kong-weather)

### Inferences
- The 0.38-0.53 in the earlier test understated the score. 0.62 is the fairer figure.
- Tourists probably react to weather less than these counts suggest, because their dates are fixed. For them the score is a comfort guide more than a prediction of behaviour.

### Gaps
- The local model is a practical ceiling, not a proven maximum. Events, school holidays and forecasts were not modelled.

## Which parts of the limit cannot be solved with turnout data?

### Takeaway
Turnout can check the order of days. It cannot check enjoyment, the meaning of "Great", or what is safe.

### Cited Findings
- **Sourced:** in the Hong Kong study, weather affected satisfaction more than behaviour, and heat was the most cited cause — [PolyU summary](https://www.hospitalitynet.org/news/4078323/polyu-study-finds-tourists-resilient-to-hong-kong-weather)
- **Measured:** the day the score puts first is outside the week's busiest three 28% of the time.

### Inferences
- **Enjoyment:** people go out in poor weather because they must, and stay in on pleasant days for other reasons.
- **Label thresholds:** rank correlation says nothing about whether 75 deserves "Great".
- **Comparing places or seasons:** the test only compares days in the same city and month.
- **Tourists against residents:** the counts mix both.
- **Danger:** busy streets do not make gusts or storms safe.
- **Suggested wording for the known limit:** "Checked against 10,290 days of visitor counts in 10 cities. The score orders two days in the same week correctly 71% of the time, against 50% for guessing. Turnout is not enjoyment, and tourists may differ."

### Gaps
- Testing enjoyment needs survey votes matched to weather, such as RUROS, or ratings collected in the app. Neither fits the one-evening scope.
