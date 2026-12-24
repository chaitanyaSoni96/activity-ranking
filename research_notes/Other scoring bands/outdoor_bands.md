# Outdoor sightseeing: temperature, rain and sunshine bands

Researched and measured 2026-12-24. Wind (weight 0.10) and the rain weight (0.40) were already decided; wind is only a control here.

**Turnout is not enjoyment.** The visitor data counts people on a Zurich shopping street, pedestrians across central Melbourne, and bikes on one Seattle bridge. All three include commuters, and none identifies tourists. They show how weather changes the number of people outside, not whether those people had a good time. Survey evidence is closer to enjoyment, but mostly comes from students.

Labels: **sourced** = taken from a paper; **measured** = from the visitor data below; **inferred** = reasoned from sourced or measured numbers; **judgement** = a choice with no direct evidence.

## Proposal

| Item | Draft | Proposed | Verdict |
|---|---|---|---|
| Rain band (mm) | (0,100) (1,85) (5,40) (10,0) | same | **Keep** |
| Rain window | 24-hour total | total for 08:00-18:00 | **Change** |
| Temperature band (daily max, C) | (0,0) (15,100) (25,100) (35,0) | (-10,0) (10,40) (15,60) (20,90) (24,100) (30,70) (35,0) | **Change** |
| Sunshine measure | hours, (0,30) (8,100) | sunshine / daylight, (0,10) (0.8,100) | **Change** |
| Weights: rain / temp / sun / wind | 0.40 / 0.25 / 0.25 / 0.10 | 0.40 / **0.35** / **0.15** / 0.10 | **Change** temp and sun |

Values outside the first and last points stay at the end value.

### Where each number comes from

| Number | Basis |
|---|---|
| Rain 1 mm = 85, 5 mm = 40, 10 mm = 0 | **Inferred.** Lies between the TCI and HCI rain tables, and matches the measured shape (see "Rain band check"). The 0 at 10 mm is **judgement**: turnout there fell 19-46%, not to nothing |
| Rain 08:00-18:00 | **Measured.** Lower prediction error than the 24-hour total in all three cities |
| Temp 10 C = 40, 15 C = 60, 20 C = 90, 24 C = 100, 30 C = 70 | **Sourced** from the HCI:Urban thermal table, applied to air temperature instead of effective temperature (that swap is **judgement**) |
| Temp 5 C = 30 | **Sourced** (HCI rating 3). It falls on the straight line from -10 to 10 |
| Temp -10 C = 0 | **Judgement**, to keep one straight line. HCI gives 10 at or below -6 C, 20 at -5 to -1 C and 30 at 0 C; this line gives 10-18 for -5 to -1 C and 20 at 0 C, so it is a little harsher |
| Temp 35 C = 0 | Draft value kept. **Inferred** from surveys calling 31-34 C and above unacceptable, and the 23-24% drop in turnout on days of 33 C or more in Zurich and Melbourne. **It departs from HCI**, which gives 40 at an effective temperature of 35 C |
| Sun 0 = 10 | **Sourced** (HCI rating 1 at 100% cloud) |
| Straight-line sun score | **Sourced** shape (the TCI rises one point per sunshine hour) |
| Sun full at 0.8 of daylight | **Judgement.** Surveys prefer about 25% cloud to a clear sky, and turnout was flat above 0.7 in Zurich and Melbourne; in Seattle it was still rising |
| Fraction instead of hours | **Judgement**, supported by one precedent (Beach Climate Index). The data cannot separate the two |
| Temp 0.35, sun 0.15 | **Inferred.** HCI's 2:1 ratio over the remaining 0.50 gives 0.33/0.17; the measured shares average about 0.36/0.13 (0.37/0.13 after scaling to 0.50) |

### The dry, cold, sunny December day

Max 5 C, 0 mm, 6 h of sun, 8.3 h of daylight, light wind (wind sub-score taken as 100).

| | Rain | Temp | Sun | Wind | Total | Label |
|---|---|---|---|---|---|---|
| Draft | 100 | 33 | 82 | 100 | **79.0** | Great |
| Proposed | 100 | 30 | 91 | 100 | **74.2** | Good, by less than 1 point |

- **It only just drops out of "Great".** With 8 h of sun the same day scores 75.5, which is still Great.
- **The weights do the work, not the bands.** The new bands with the draft weights would raise it to 80.3, because 6 h is most of the available winter daylight.
- **There is a floor.** Any dry day with light wind starts at 50 points, so temperature alone can never pull it below 50.
- **HCI itself is kind to this day.** It gives about 70, "Very good" in its own words: 4x3 (5 C) + 2x9 (assuming 21-30% cloud) + 3x10 (dry) + 10 (light wind). Its bands for 60-69, 70-79 and 80-89 are Good, Very good and Excellent.
- **If cold days should never be "Great"**, that needs a separate rule, such as a cap at 74 when the maximum is below 8 C, or a "Great" threshold of 80. Either would be **judgement**; the data does not call for it.

More examples (all light wind):

| Day | Draft | Proposed | With temp 0.40 / sun 0.10 |
|---|---|---|---|
| 5 C, dry, 6 h of 8.3 h | 79.0 | 74.2 | 71.1 |
| 5 C, dry, 8 h of 8.3 h | 83.3 | 75.5 | 72.0 |
| 5 C, dry, no sun | 65.8 | 62.0 | 63.0 |
| 0 C, dry, 6 h of 8.3 h | 70.6 | 70.7 | 67.1 |
| 15 C, dry, 8 h of 13 h | 100.0 | 82.9 | 81.9 |
| 23 C, dry, 11 h of 15 h | 100.0 | 98.0 | 98.2 |
| 33 C, dry, 13 h of 15 h | 80.0 | 74.8 | 71.2 |
| 35 C, dry, 13 h of 15 h | 75.0 | 65.0 | 60.0 |
| 18 C, 6 mm, 1 h of 13 h | 57.5 | 52.9 | 55.9 |

Effect over the year (wind sub-score taken as 100 every day, so real shares would be lower):

| City | Days "Great", draft | Days "Great", proposed | Dry days below 8 C that are "Great" |
|---|---|---|---|
| Zurich | 66% | 58% | 35% -> 15% (40 days) |
| Seattle | 79% | 66% | 59% -> 35% (17 days) |
| Melbourne | 83% | 84% | no such days |

## Part 1: published evidence

### Rating tables

From Scott et al. 2016, "An Inter-Comparison of the Holiday Climate Index (HCI) and the Tourism Climate Index (TCI) in Europe", https://www.mdpi.com/2073-4433/7/6/80. Extracted from the page's own HTML tables. The TCI values are as reproduced in that paper; the 1985 original was not opened.

Formulas (each variable rated 0-10 in HCI):

- `HCI:Urban = 4(TC) + 2(A) + (3(precipitation) + wind)`, so thermal 40%, cloud 20%, rain 30%, wind 10%.
- `TCI = 2 x (4(CID) + CIA + 2(precipitation) + 2(sunshine) + wind)`, so daytime comfort 40%, daily comfort 10%, rain 20%, sunshine 20%, wind 10%.

Thermal comfort, effective temperature in C:

| Rating | TCI | HCI:Urban |
|---|---|---|
| 10 | 20-26 | 23-25 |
| 9 | 19; 27 | 20-22; 26 |
| 8 | 18; 28 | 27-28 |
| 7 | 17; 29 | 18-19; 29-30 |
| 6 | 16; 30 | 15-17; 31-32 |
| 5 | 10-15; 31 | 11-14; 33-34 |
| 4 | 5-9; 32 | 7-10; 35-36 |
| 3 | 0-4; 33 | 0-6 |
| 2 | -1 to -5; 34 | -1 to -5; 37-39 |
| 1 | 35 | <= -6 |
| 0 | -6 to -10; >=36 | >=39 |
| below 0 | -1 at -11 to -15; -2 at -16 to -20; -6 at <= -21 | none |

(37-39 and >=39 overlap in the paper.)

Daily rain in mm:

| Rating | TCI | HCI:Urban |
|---|---|---|
| 10 | 0.00-0.49 | 0.00 |
| 9 | 0.50-0.99 | <3.00 |
| 8 | 1.00-1.49 | 3.00-5.99 |
| 7 | 1.50-1.99 | |
| 6 | 2.00-2.49 | |
| 5 | 2.50-2.99 | 6.00-8.99 |
| 4 | 3.00-3.49 | |
| 3 | 3.50-3.99 | |
| 2 | 4.00-4.49 | 9.00-12.00 |
| 1 | 4.50-4.99 | |
| 0 | >=5.00 | >12.00 |
| -1 | | >25.00 |

Sunshine and cloud:

| Rating | TCI, sunshine h/day | HCI:Urban, cloud % |
|---|---|---|
| 10 | >=10 | 11-20 |
| 9 | 9 | 1-10; 21-30 |
| 8 | 8 | 0; 31-40 |
| 7 | 7 | 41-50 |
| 6 | 6 | 51-60 |
| 5 | 5 | 61-70 |
| 4 | 4 | 71-80 |
| 3 | 3 | 81-90 |
| 2 | 2 | 90-99 |
| 1 | 1 | 100 |
| 0 | <1 | none |

HCI uses cloud because sunshine hours are "not widely available from standard meteorological stations", not because cloud is better. The forecast API used here does supply sunshine.

### Stated preferences for city trips

Table 1 of the same paper, columns relevant here:

| Sample | Ideal C | Unacceptable C | Ideal rain | Unacceptable rain | Ideal sky | Unacceptable sky |
|---|---|---|---|---|---|---|
| Global (Mieczkowski's TCI) | 20-26 | <=15; >=31 | 0 mm | >=75 mm | >=10 h sun | <=5 h sun |
| Canada (young adults) | 27.5 | - | - | - | 25% cloud | - |
| New Zealand (young adults) | 22.1 | - | - | - | - | - |
| Sweden (young adults) | 22.6 | - | - | - | 25% cloud | - |
| Europe (young adults) | 20-26 | <=16; >=31 | 0 h | >=2 h | 25% cloud | >=75% |
| Germany | 22-25 | <10; >=34 | 0 h | >=4 h | 25% cloud | all acceptable |
| China | 20 | <0; >=34 | <=15 min | >=2 h | 25% cloud | all acceptable |
| France | - | <=14; >=32 | - | - | - | - |

- The Europe row is Rutty and Scott 2010. A second paper describes it the same way: about 850 northern European students, 20-26 C ideal, above 30 C unacceptably hot, below 17 C unacceptably cold (https://www.mdpi.com/2073-4433/11/9/911). The original was blocked (403).
- The Canada, New Zealand and Sweden rows are Scott, Gossling and de Freitas 2008 (https://int-res.com/abstracts/cr/v38/n1/p61-73; page blocked with 429, values taken from the table above).
- **The cold limit varies widely**, from 16 C (European students) to 0 C (China). The hot limit is much tighter, 31-34 C. The surveys mostly asked about warm-season trips, so they say little about people who choose a December city break.

### Pedestrian studies

| Study | Finding | How seen |
|---|---|---|
| Boston and San Francisco, about 505,000 phone-tracked walks, https://pmc.ncbi.nlm.nih.gov/articles/PMC5555086 | 5 C warmer meant 6.5% (Boston) and 8.0% (San Francisco) more weekend trips; in winter 13.5% and 2.5%. Weekend trips reacted more than commutes (Boston: x1.013 against x1.006 per degree). Hourly rain results were mixed | Full text |
| Nine cities, November-May, de Montigny et al., https://www.theconversation.com/we-dont-walk-in-the-wet-2088 and https://www.medicalnewstoday.com/releases/229969 | 5 C warmer: 14% more pedestrians. Snow to dry: 23% more | News reports, not the paper |
| Same study, https://www.mcgill.ca/channels/news/walk-or-not-walk-question-175296 | 5% more sunlight: 2% more walkers | **Search snippet only** |
| Alameda County, California, 13 counters, https://its.berkeley.edu/node/3209 | Rain had the largest effect; cloud, wind, heat and cold also cut volumes | Abstract only |
| Montpelier, Vermont, https://swov.nl/en/publicatie/assessing-impact-weather-and-season-pedestrian-traffic-volumes | Weather and season affect no more than 20% of volume | **Search snippet only** |

### The three design questions

| Question | Answer |
|---|---|
| Rain amount or duration? | **Amount.** Surveys ask about hours (2-4 h is unacceptable), so duration clearly matters to people. But both indices use amount, and amount predicted turnout better in all three cities with month controls, where adding hours to amount did not help. Without season controls Zurich slightly favoured hours, and weekend results were mixed |
| Sunshine hours or fraction of daylight? | **Fraction, on design grounds.** They predict equally well. No study comparing them was found. The Beach Climate Index uses the proportion of sunshine hours (described in https://www.mdpi.com/2073-4433/11/9/911). December daylight in Zurich and Seattle is about 8.4-8.5 h at its shortest, and the sunniest December day had 7.4 h and 6.6 h, so an 8 h target was never met |
| "Feels like" instead of air temperature? | **No.** Swapping it in made prediction slightly worse in all three cities with month controls (without them, Zurich was a near tie). HCI does use effective temperature (max temperature with mean humidity), and allows other comfort measures. "Feels like" also includes wind, which would count wind twice |

## Part 2: visitor data, 24 December 2025 to 22 December 2026

**Method.** For each city, the log of daily visitors is explained by weekday, season, peak gust, and bins of temperature, rain and sunshine together. Each figure is the change against the reference bin with the other two held fixed. Brackets are 95% intervals from resampling whole weeks 300 times. 23 December-2 January and extreme outliers (mostly holidays) are left out. Weather is 08:00-18:00 except sunshine, which is the whole day. `*` means fewer than 10 days.

Days used: Zurich 340, Melbourne 349, Seattle 321.

### All days, with month controls (% change in visitors)

| Max temp C | Zurich | Melbourne | Seattle bikes |
|---|---|---|---|
| <5 | -5 [-13,+3] | - | -41 [-55,-25]* |
| 5-10 | -5 [-11,+2] | - | -27 [-34,-21] |
| 10-15 | 0 [-4,+4] | -2 [-5,0] | -15 [-21,-9] |
| 15-20 | reference | reference | reference |
| 20-25 | -2 [-6,+3] | +2 [0,+4] | +6 [+1,+10] |
| 25-30 | -7 [-12,-3] | -1 [-3,+1] | +4 [-2,+12] |
| 30-33 | -13 [-19,-8] | -7 [-9,-2] | -1 [-9,+8]* |
| >=33 | -24 [-30,-17] | -23 [-36,-8]* | - |

| Rain mm | Zurich | Melbourne | Seattle bikes |
|---|---|---|---|
| <0.1 | reference | reference | reference |
| 0.1-1 | -4 [-7,-1] | 0 [-2,+2] | -14 [-25,-5] |
| 1-2.5 | -9 [-14,-4] | -4 [-8,0] | -24 [-31,-14] |
| 2.5-5 | -12 [-19,-4] | -10 [-13,-7] | -31 [-44,-19] |
| 5-10 | -17 [-23,-9] | -15 [-19,-11] | -36 [-43,-27] |
| >=10 | -28 [-37,-19]* | -19 [-25,-14]* | -46 [-66,-29]* |

| Hours with rain (separate model, with sun hours) | Zurich | Melbourne | Seattle bikes |
|---|---|---|---|
| 0 | reference | reference | reference |
| 1-2 | -2 [-7,+1] | +1 [-1,+4] | -19 [-26,-12] |
| 3-4 | -11 [-18,-5] | -4 [-6,-1] | -27 [-34,-20] |
| 5-6 | -12 [-18,-7] | -4 [-7,0] | -33 [-44,-24] |
| 7 or more | -21 [-30,-12] | -11 [-15,-7] | -40 [-55,-18]* |

| Sunshine / daylight | Zurich | Melbourne | Seattle bikes |
|---|---|---|---|
| <0.1 | -8 [-12,-5] | -5 [-8,-1] | -18 [-24,-13] |
| 0.1-0.3 | 0 [-6,+5] | -2 [-9,+3]* | -17 [-22,-11] |
| 0.3-0.5 | 0 [-3,+3] | -4 [-7,0] | -8 [-12,-3] |
| 0.5-0.7 | -2 [-5,+1] | -1 [-3,+2] | -3 [-7,+2] |
| 0.7-0.85 | reference | reference | reference |
| >=0.85 | +1 [-1,+3] | 0 [-1,+2] | +6 [+2,+10] |

### Weekends only, with one smooth yearly wave

About 95-100 days per city. Rain bins hold too few wet days to use alone, so only the clearer cells are shown; the full output is wide and noisy.

| Bin | Zurich (94 days) | Melbourne (100) | Seattle (93) |
|---|---|---|---|
| <5 C | -19 [-36,+5] | - | - |
| 5-10 C | -8 [-24,+9] | - | -32 [-45,-20] |
| 10-15 C | -6 [-19,+8] | -4 [-9,+1] | -16 [-27,-4] |
| 20-25 C | +4 [-12,+17] | +7 [+2,+12] | +4 [-4,+13] |
| >=30 C | -18 [-33,+1] | -14 [-28,-6]* | -9 [-17,0]* |
| 5-10 mm | -30 [-54,+1]* | -10 [-19,+2]* | -44 [-52,-32]* |
| Sun <0.1 | -17 [-39,+11] | -12 [-22,+1]* | -22 [-35,-12] |

(Zurich's 15-20 C reference has only 5 weekend days, so its temperature row is weak. Shops there are closed on most Sundays.) Point estimates for dull skies are larger at weekends than over all days in every city, and in most cases so are those for cold, but the intervals overlap.

### With and without month controls

| Cold effect against 15-20 C | With month | Smooth yearly wave | No season control |
|---|---|---|---|
| Zurich, <5 C | -6 | -7 | -11 [-20,+5] |
| Zurich, >=30 C | -18 | -18 | -12 |
| Melbourne, 10-15 C | -3 | -3 | -4 |
| Seattle, 5-10 C | -27 | -27 | -38 |
| Seattle, 10-15 C | -15 | -13 | -23 |

- **With month controls**, a cold day is compared only with other days in the same month. This removes school terms, tourist seasons and Christmas shopping, but also hides most of the winter-against-summer difference. Treat it as a low estimate.
- **Without them**, the whole seasonal difference is credited to temperature, including dark evenings and holidays. Treat it as contaminated, and often too high.
- **What survives both:** heat above 30 C cuts turnout in Zurich and Melbourne; cold strongly cuts cycling in Seattle; cold barely cuts pedestrians on Zurich's shopping street. That last result is a warning against treating cold as disastrous, though shoppers can go indoors.

### Which measure predicts better

Prediction error on held-out weeks, month controls (lower is better):

| Model | Zurich | Melbourne | Seattle |
|---|---|---|---|
| Calendar and wind only | 0.1388 | 0.1030 | 0.2490 |
| Temp + rain amount + sun fraction | **0.1035** | **0.0709** | **0.1338** |
| ...without temperature | 0.1218 | 0.0888 | 0.1595 |
| ...without rain | 0.1182 | 0.0814 | 0.1653 |
| ...without sunshine | 0.1052 | 0.0717 | 0.1507 |
| Rain hours instead of amount | 0.1047 | 0.0748 | 0.1432 |
| 24-hour rain instead of 08:00-18:00 | 0.1093 | 0.0751 | 0.1395 |
| Sunshine hours instead of fraction | 0.1043 | 0.0711 | 0.1351 |
| "Feels like" instead of air temperature | 0.1041 | 0.0765 | 0.1366 |

Removing temperature or rain hurts a lot. Removing sunshine hurts little in Zurich and Melbourne, and moderately in Seattle. Dull days are often wet days (correlation of sun fraction with rain hours is -0.52 to -0.65), so part of sunshine's pull is already in the rain score.

### Rain band check

Measured effects rescaled so dry = 100 and the 10+ mm bin = 0. That rescaling assumes 10+ mm deserves 0.

| Bin (midpoint) | Zurich | Melbourne | Seattle | Average | Draft band at midpoint |
|---|---|---|---|---|---|
| 0.1-1 (0.5) | 86 | 100 | 70 | 85 | 93 |
| 1-2.5 (1.75) | 68 | 79 | 48 | 65 | 77 |
| 2.5-5 (3.75) | 57 | 47 | 33 | 46 | 54 |
| 5-10 (7.5) | 39 | 21 | 22 | 27 | 20 |

The draft follows the same shape and is slightly lenient for light rain. Not different enough to change.

### Weights

Log change in visitors as each proposed sub-score goes from 0 to 100, rescaled so the three add to 0.90 (month controls, all days):

| | Rain | Temp | Sun |
|---|---|---|---|
| Zurich | 0.48 | 0.35 | 0.07 |
| Melbourne | 0.38 | 0.40 | 0.12 |
| Seattle | 0.35 | 0.34 | 0.21 |
| Average | 0.40 | 0.36 | 0.13 |
| Proposed | 0.40 | 0.35 | 0.15 |

These shares depend on the bands and are not independent proof: with the draft bands and 24-hour rain, they were 0.34/0.34/0.22, 0.29/0.40/0.21 and 0.28/0.26/0.36.

Prediction error when the whole weather score is a single number, using daytime rain for every column except the first:

| | Draft (24 h rain) | Draft | New bands, 0.25/0.25 | New bands, 0.30/0.20 | **New bands, 0.35/0.15** | New bands, 0.40/0.10 |
|---|---|---|---|---|---|---|
| Zurich, all days | 0.1104 | 0.1055 | 0.1097 | 0.1073 | **0.1058** | 0.1056 |
| Melbourne, all days | 0.0843 | 0.0796 | 0.0795 | 0.0778 | **0.0767** | 0.0764 |
| Seattle, all days | 0.1598 | 0.1538 | 0.1479 | 0.1472 | **0.1488** | 0.1535 |
| Zurich, weekends | 0.1583 | 0.1592 | 0.1647 | 0.1617 | **0.1605** | 0.1615 |
| Melbourne, weekends | 0.0987 | 0.0904 | 0.0897 | 0.0877 | **0.0865** | 0.0863 |
| Seattle, weekends | 0.1690 | 0.1481 | 0.1481 | 0.1459 | **0.1462** | 0.1505 |

The proposal tracks turnout a little better than the draft in Melbourne and Seattle, and about the same or slightly worse in Zurich. **The case for the new cool-weather band rests on survey-based HCI ratings, not on turnout.**

## Caveats

- One year and three cities, all temperate. No tropical or very cold city was tested.
- Hot days (8 in Melbourne at 33 C or more) and very wet days (4-9 per city) are few.
- The candidate was adjusted after seeing the data: a first version copied HCI's 40 at 35 C, which scored a dry 35 C day 79, "Great". The fit figures above are therefore slightly flattering.
- HCI ratings apply to effective temperature. Using them on air temperature ignores humidity.
- Sunshine fraction is not simply "100% minus cloud". In the model data, 80% cloud went with 0.5-0.7 sunshine in Zurich and Melbourne, so HCI's cloud ratings cannot be converted directly.
- The weather is from a forecast-model archive, not stations. Forecasts several days ahead will be less accurate.
- Rain thresholds in the literature are 24-hour totals; applying the band to 08:00-18:00 is slightly more lenient.

## Script

Run with Python and numpy. It reuses `counts()` and `wx()` from the wind study (`research_notes/Wind data study/foot.py` and `lib.py`), plus one extra Open-Meteo request per city:
`https://historical-forecast-api.open-meteo.com/v1/forecast?...&hourly=apparent_temperature,cloud_cover&daily=daylight_duration,sunshine_duration,precipitation_sum,precipitation_hours,temperature_2m_max,apparent_temperature_max`

Loading, model and intervals:

```python
import sys,json,datetime as dt,math
sys.path.insert(0,'../Wind data study')
sys.argv=['x']
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from foot import counts          # existing loader, unmodified
from lib import wx,D
import numpy as np
rng=np.random.default_rng(1)
B=300
H='(temporary folder, not kept) outdoor-bands/'
def load(n):
    W=wx(n);C=counts(n);X=json.load(open(H+f'x_{n}.json'));dd=X['daily'];h=X['hourly'];R=json.load(open(D+f'wx_{n}.json'))['hourly']
    ap,cl,rh={}, {}, {}
    for t,a,c,p in zip(h['time'],h['apparent_temperature'],h['cloud_cover'],R['precipitation']):
        if 8<=int(t[11:13])<=18:
            k=t[:10];ap[k]=max(ap.get(k,-99),a if a is not None else -99);cl.setdefault(k,[]).append(c or 0);rh[k]=rh.get(k,0)+((p or 0)>=.1)
    out=[]
    for i,d in enumerate(dd['time']):
        if d not in W or C.get(d,0)<=0 or d[5:]>='12-23' or d[5:]<='01-02': continue
        w=W[d];q=dt.date.fromisoformat(d);L=dd['daylight_duration'][i]/3600
        out.append(dict(d=d,y=math.log(C[d]),wd=q.weekday(),m=q.month,wk=q.toordinal()//7,T=w['T'],AT=ap[d],rain=w['rain'],rh=rh[d],sun=w['sun'],sun24=dd['sunshine_duration'][i]/3600,L=L,
            frac=min(1,dd['sunshine_duration'][i]/3600/L),cloud=sum(cl[d])/len(cl[d]),g=w['g'],r24=dd['precipitation_sum'][i],T24=dd['temperature_2m_max'][i],doy=q.timetuple().tm_yday))
    return out
def cal(R,season):
    c=[[1.]+[float(r['wd']==i) for i in range(1,7)] for r in R]
    if season=='month': c=[a+[float(r['m']==m) for m in range(2,13)] for a,r in zip(c,R)]
    if season=='year': c=[a+[f(2*math.pi*r['doy']/365) for f in (math.sin,math.cos)] for a,r in zip(c,R)]
    return np.array([a+[r['g']/10] for a,r in zip(c,R)])
def fit(X,y): return np.linalg.lstsq(X,y,rcond=None)[0]
EDG={'T':[5,10,15,20,25,30],'AT':[5,10,15,20,25,30],'rain':[.1,1,2.5,5,10],'rh':[1,3,5,7],'frac':[.1,.3,.5,.7,.85],'sun':[1,3,5,7,9]}
REF={'T':3,'AT':3,'rain':0,'rh':0,'frac':4,'sun':3}   # reference bin
def lab(k,j):
    e=EDG[k];return f"<{e[0]}" if j==0 else (f">={e[-1]}" if j==len(e) else f"{e[j-1]}-{e[j]}")
def dum(R,k):
    b=np.digitize([r[k] for r in R],EDG[k]);js=[j for j in range(len(EDG[k])+1) if j!=REF[k] and (b==j).any()]
    return np.array([[float(v==j) for j in js] for v in b]).reshape(len(R),-1),js,b
def drop(R):
    X=np.hstack([cal(R,'month'),np.array([[r['T']/10,(r['T']/10)**2,math.log1p(r['rain']),r['frac']] for r in R])]);y=np.array([r['y'] for r in R]);e=y-X@fit(X,y);s=1.4826*np.median(abs(e));return [r for r,v in zip(R,e) if abs(v)<5*s]
def boot(R,X,y):
    w=np.array([r['wk'] for r in R]);u=np.unique(w);ix={k:np.where(w==k)[0] for k in u};o=[]   # resample whole weeks
    for _ in range(B):
        i=np.concatenate([ix[k] for k in rng.choice(u,len(u))]);f=fit(X[i],y[i]);f[~X[i].any(axis=0)]=np.nan;o.append(f)   # bin absent from draw -> ignore, not 0
    return np.array(o)
def table(R,keys,season,title):
    y=np.array([r['y'] for r in R]);X=cal(R,season);p=X.shape[1];spec=[]
    for k in keys:
        Z,js,b=dum(R,k);spec.append((k,js,b,X.shape[1]));X=np.hstack([X,Z])
    c=fit(X,y);S=boot(R,X,y);print(' ',title,f'n={len(R)}')
    for k,js,b,o in spec:
        out=[]
        for a in range(len(EDG[k])+1):
            n=int((b==a).sum())
            if not n: continue
            if a==REF[k]: out.append(f"{lab(k,a)}: ref (n={n})");continue
            q=o+js.index(a);lo,hi=np.nanpercentile(S[:,q],[2.5,97.5]);f=lambda v:100*(math.exp(v)-1)
            out.append(f"{lab(k,a)}: {f(c[q]):+.0f} [{f(lo):+.0f},{f(hi):+.0f}] (n={n})"+('*' if n<10 else ''))
        print('    ',k,' | '.join(out))
def cv(R,cols,season):
    y=np.array([r['y'] for r in R]);X=np.hstack([cal(R,season)]+[np.array([c(r) for r in R]) for c in cols]) if cols else cal(R,season);f=np.array([r['wk']%10 for r in R]);e=0
    for k in range(10):
        t=f!=k
        if (~t).any(): e+=((y[~t]-X[~t]@fit(X[t],y[t]))**2).sum()
    return (e/len(R))**.5
T=lambda r:[r['T']/10,(r['T']/10)**2]
AT=lambda r:[r['AT']/10,(r['AT']/10)**2]
AM=lambda r:[math.log1p(r['rain'])]
HR=lambda r:[r['rh']/5]
LH=lambda r:[math.log1p(r['rh'])]
FR=lambda r:[r['frac']]
SU=lambda r:[r['sun24']/10]
CL=lambda r:[r['cloud']/100]
```

Bands, weights and score comparison:

```python
def pw(p,x):
    if x<=p[0][0]: return p[0][1]
    for (a,b),(c,d) in zip(p,p[1:]):
        if x<=c: return b+(d-b)*(x-a)/(c-a)
    return p[-1][1]
RAIN=[(0,100),(1,85),(5,40),(10,0)]
T0=[(0,0),(15,100),(25,100),(35,0)];S0=[(0,30),(8,100)]
T1=[(-10,0),(10,40),(15,60),(20,90),(24,100),(30,70),(35,0)];S1=[(0,10),(.8,100)]
old=lambda r:(pw(RAIN,r['r24']),pw(T0,r['T24']),pw(S0,r['sun24']))
new=lambda r:(pw(RAIN,r['rain']),pw(T1,r['T24']),pw(S1,r['frac']))
tot0=lambda v:.4*v[0]+.25*v[1]+.25*v[2]+10
tot1=lambda v:.4*v[0]+.35*v[1]+.15*v[2]+10
def mk(T,S,f,wt,ws): return lambda r:[(.4*pw(RAIN,r['rain'])+wt*pw(T,r['T24'])+ws*pw(S,r[f])+10)/100]
V={'draft, 24h rain':lambda r:[tot0(old(r))/100],'draft, daytime rain':mk(T0,S0,'sun24',.25,.25),'draft weights + new bands':mk(T1,S1,'frac',.25,.25),'new bands .30/.20':mk(T1,S1,'frac',.30,.20),'new bands .35/.15':mk(T1,S1,'frac',.35,.15),'new bands .40/.10':mk(T1,S1,'frac',.40,.10),'draft bands .35/.15':mk(T0,S0,'sun24',.35,.15)}
for n in ('zurich','melbourne','seattle'):
    R=drop(load(n));y=np.array([r['y'] for r in R])
    table(R,['T','rain','frac'],'month',n)
    X=np.hstack([cal(R,'month'),np.array([[v/100 for v in new(r)] for r in R])]);print('effect of each score 0->1 (rain, temp, sun)',fit(X,y)[-3:])
    for k,f in V.items(): print(k,'%.4f'%cv(R,[f],'month'))
```
