# Overcoming the surf score's direction, shelter and validation limits

Researched and tested 24 December 2026. Labels: **[M]** measured here, **[S]** read at the source through an extraction tool, **[snippet]** seen only in a search result, **[J]** judgement.
Scripts, data and logs: `scripts/surf/` (temporary folder). Main files: `elev.py`, `orient.py`, `nul.py`, `rules.py`, `valid.py`, `v2.py`, `impact.py`.

## 1. How can the app work out which way a coast faces?

### Takeaway
Ask the Open-Meteo Elevation API for 100 points around the town in one request, treat 0 m as sea, and take the average direction of the sea points. It matched published beach directions about as well as map coastlines did (median error 14°), with no new provider, no bundled data and one small request. It cannot pick between beaches in a town that faces several ways.

### Cited Findings

**Test against surf-guide directions [M].** "Truth" is the opposite of the offshore wind named by Surf-Forecast. Guides give compass points only, so differences under about 15° mean little. Each cell shows the estimate and its error in degrees.

| Town | Guide facing | Elevation API | Natural Earth 10m | OSM coastline near town | Average wave direction |
|---|---|---|---|---|---|
| Newquay (Town Beach) | 315 | 329 (14) | 326 (11) | 328 (13) | 274 (41) |
| Biarritz (Grande Plage) | 270 | 307 (37) | 300 (30) | 303 (33) | 303 (33) |
| Santa Cruz (nearest of 135, 180, 225) | 180 | 165 (15) | 167 (13) | 167 (13) | 276 (51) |
| Bondi | 157 | 97 (60) | 78 (79) | 110 (47) | 127 (30) |
| Ericeira (Ribeira d'Ilhas) | 315 | 266 (49) | 270 (45) | request failed | 304 (11) |
| Jeffreys Bay | 112 | 102 (10) | 94 (18) | request failed | 165 (53) |
| Hossegor (La Graviere) | 270 | 279 (9) | 288 (18) | 279 (9) | 300 (30) |
| Barcelona (Barceloneta) | 112 | 120 (8) | 117 (5) | 124 (12) | 134 (22) |
| Huntington Beach | 225 | 225 (0) | 225 (0) | 221 (4) | 235 (10) |
| **Median error** | | **14** | **18** | **13 (7 towns)** | **30** |

- Santa Cruz is scored against the nearest of three published directions, which flatters every method. Against 225 alone, the elevation error is 60.
- Other towns, no guide direction used: Tel Aviv 290 (OSM beaches there face 269-294); Wrightsville Beach 131 (guide: offshore wind from the northwest, so 135 [snippet]); Madrid returned no sea points, so no direction, which is correct.
- **Clear failure:** Raglan came out at 4, while its surf beach Ngarunui faces 313 in OSM. Harbour water behind the town misled it. The sea points there also agreed poorly (0.29 on a 0-1 scale). Bondi scored 0.44, Wrightsville 0.33 (yet its answer was right), and the rest 0.53-0.94. [M]
- **Several beaches, OSM beach shapes [M]:** Biarritz's Grande Plage faces 320, Port Vieux 279. Byron Bay's beaches range from Belongil 52 to Tallow 110 to Wategos 340. One direction per town cannot be right for all of them. OSM and Surf-Forecast also disagree by 50° on Grande Plage, so the "truth" itself is loose.

**Comparison of methods**

| Method | Licence | Size and calls | Accuracy | Main failures |
|---|---|---|---|---|
| **Elevation API** | Copernicus GLO-90, 90 m, "free licence", credit needed; 100 points a request [S: [Open-Meteo](https://open-meteo.com/en/docs/elevation-api)] | 0 MB, 1 request per town, 0.7-1.6 s when it succeeded [M] | Median 14 | Harbours and lagoons count as sea; land at or below 0 m would too (not tested) |
| **OSM via Overpass** | ODbL (from memory, not opened) | 52-370 KB per town [M] | Median 13; also names each beach | See below |
| **Natural Earth 10m** | Public domain [S: [terms](https://www.naturalearthdata.com/about/terms-of-use/)] | 10 MB GeoJSON, 446,175 points [M]; roughly 2-4 MB packed [J] | Median 18 | Smooths out small bays: worst at Bondi |
| **GSHHG** | LGPL [S: [GSHHG](https://www.soest.hawaii.edu/pwessel/gshhg/)] | 118.6 MB zip, all resolutions [M] | Not tested | Size, licence care, custom file format |
| **Marine API empty cells** | CC BY 4.0, as now | 1 request, 25 points, about 0.9 s [M] | 4, 0, 59, 17, 47, 40 off at Newquay, Santa Cruz, Bondi, Hossegor, Barcelona, Jeffreys Bay | About 9 km cells are too coarse |
| **Average wave direction** | As now | A long history call | Median 30 | Finds where swell comes from, not where the beach faces |

- **Overpass is not suitable for an app.** Its guidance lists "setting up an app for more than just OSM mappers and relying on the public instances as backend" as a problem [S: [Overpass](https://dev.overpass-api.de/overpass-doc/en/preface/commons.html)]. In my batch, 9 of 33 requests succeeded; the rest were timeouts, 502s or 429s. Two mirrors said they were overloaded. My own request rate may have caused some of the 429s. [M]
- Open-Meteo's free limits are 600 calls a minute and 10,000 a day, for non-commercial use [S: [terms](https://open-meteo.com/en/terms)]. I got a 429 after about 11 elevation requests in roughly a minute, so each point probably counts as a call. That is inferred; the terms page does not say.
- **Wrong stretch of coast?** At nine beaches the wave-model cell was 2-12 km from the town, and always within 64° of the estimated facing direction. None sat on an opposite coast. [M]

### Inferences
- Methods agree with each other better than with the guides, so the remaining error is mostly "which beach?", not map quality.
- Town facing never changes, so the app can store it after the first lookup.
- If the sea points agree poorly (below about 0.4), use the direction-blind score. This cut-off is judgement: it catches Raglan, wrongly drops Wrightsville, and misses Bondi.

### Gaps
- Nine towns is a small test. Islands, fjords, lakes and polders were not tested.
- OSM failed for Ericeira and Jeffreys Bay, and GSHHG accuracy was not measured.

## 2. What is a simple, defensible rule for wind direction and swell exposure?

### Takeaway
Score wind by its angle from the beach: offshore within 30° of straight out is lenient, and everything from cross-shore to onshore is strict. Do **not** add a swell-exposure rule: the obvious one wrongly ruins Santa Cruz.

### Cited Findings
- The Met Office uses three classes, onshore, cross-shore and offshore, and gives no angles [S: [Met Office](https://weather.metoffice.gov.uk/guides/coast-and-sea/beach-and-tide-times)]. No published angle cut-offs for surf quality were found.
- Onshore wind is called blown out from about 19-28 km/h, while offshore stays good to about 28 km/h and gets hard to paddle in at 28-37 (sources in `research_notes/Wind measures for activity scores/surf_wind.md`).
- Surf-Forecast lowers its rating in proportion to onshore wind speed, and gives 0 for very strong wind from any direction [[FAQ](https://www.surf-forecast.com/pages/faq), from the earlier notes].
- Real beach reports support treating cross-shore like onshore. At 19-37 km/h, reports called the surface clean this often [M, section 3]:

| Wind angle from straight onshore | Clean reports |
|---|---|
| 0-60° (onshore) | 0 of 15 |
| 60-90° | 0 of 22 |
| 90-120° (cross-shore, slightly offshore) | 1 of 17 |
| 120-150° | no reports |
| 150-180° (offshore) | 10 of 10 |

**Proposed wind rule**

1. For each hour from 08:00 to 18:00: `angle = difference between the wind's "from" direction and the way the beach faces`.
2. `effective wind = wind x factor`, where the factor is 1.33 up to 90°, 1.0 at 120°, 0.67 from 150°, and linear between.
3. Use the day's highest effective wind in the existing wind factor, (10,100) (40,0).
4. Limits: keep (25,100) (45,10) on the real wind, and add (20,100) (37,30) (45,10) on the effective wind.

The 2:1 ratio between strict and lenient sits at the top of the published 1.25-2 range. The 120-150° slope is judgement.

| 1.3 m, 10 s waves; wind km/h | 8 | 15 | 19 | 22 | 28 | 35 | 45 |
|---|---|---|---|---|---|---|---|
| Today, any direction | 96 | 93 | 90 | 88 | 84 | 55 | 10 |
| New, onshore or cross-shore | 96 | 89 | 78 | 62 | 29 | 10 | 10 |
| New, offshore | 96 | 96 | 94 | 93 | 86 | 55 | 10 |

**Swell exposure**
- The Met Office says nearly all wave energy arrives when waves point at the beach, and much less when they run parallel or away [S, same page]. Standard theory reduces height by the square root of a cosine ratio [snippet: [Apsley](https://personalpages.manchester.ac.uk/staff/david.d.apsley/lectures/hydraulics3/slidesWaveTransformation.pdf)].
- I turned this into a height factor, allowing for waves arriving from a spread of directions (my own formula): 1.0 at 0°, 0.85 at 45°, 0.73 at 60°, 0.45 at 90°, 0.19 at 120°.
- **It fails the test [M].** At Santa Cruz the median swell arrives 112° off the beach direction, so the median score fell from 91 to 16. Yet guides call west swell best at Cowells and northwest best at Middle Peak [snippets: [Surfnerd](https://surfnerd.com/surf-forecast/cowells), [Surf-Forecast](https://www.surf-forecast.com/breaks/Steamer-Lane-Middle-Peak)]. At Jeffreys Bay, "Great" days fell from 70% to 43%.

### Inferences
- Swell wraps around headlands into point breaks, which a single angle cannot show. The wave model may also have already reduced waves near the coast, so the rule could count shelter twice.

### Gaps
- No study was found that gives surf quality by wind angle.
- The score must not imply safety: offshore wind can carry surfers out to sea, and this rule scores offshore wind higher.

## 3. Is there open data on observed surf quality, and do the bands hold up?

### Takeaway
There is one usable but imperfect dataset: written surf reports, apparently from Wrightsville Beach, North Carolina. It strongly supports the direction rule for clean versus messy water and supports the height input. It does not show that the overall score improved.

### Cited Findings

**What exists**

| Data | Verdict |
|---|---|
| [Surf reports on Hugging Face](https://huggingface.co/datasets/pfost-bit/surf_forecaster_dataset), 716 rows, Sep 2024 - Oct 2025 | **Used.** Tagged GPL-3.0, but the text looks copied from a surf shop's reports and I found no proof the uploader had the right to license it. Fine for a private check; do not ship it. |
| [Goddard-Caldwell, Oahu](https://www.ncei.noaa.gov/archive/accession/Goddard-Caldwell_Database), daily, 1968-2020 | Open government archive of surf height; no quality rating found [snippet]. Best next check for larger waves. |
| [Glassy app sessions, Iberia](https://www.mdpi.com/2077-1312/8/8/599) | Real surf sessions, but the paper gives no public download or licence. Surfed days averaged 0.96 m against 0.49 m on other days [S]. |
| Surf-Forecast, Surfline | Not used. Surf-Forecast bars commercial use and allows personal extracts only [S: [terms](https://www.surf-forecast.com/pages/terms)]. Surfline's terms returned an error. |
| Camera, attendance, contest and wearable data | No usable open set found in two dataset searches. Attendance and contest calls were not searched separately. |

**Method [M].** I removed 176 repeated texts, leaving 540 reports on 344 days. Word lists for clean or messy, size, and overall tone were fixed before any comparison. The beach direction (131) came from the Elevation API and was not tuned. AUC is the chance that a clean report ranks above a messy one: 0.5 is a coin toss, 1 is perfect. Brackets are 95% ranges, resampled by day.

| Question | Result |
|---|---|
| Does the wind the reporter stated separate clean from messy? (128 reports) | Speed only 0.87 [0.80-0.93]; with the direction rule 0.94 [0.90-0.98] |
| Same, split by date | First half 0.76 to 0.91; second half 0.95 to 0.97 |
| Using Open-Meteo wind for that part of the day? (296 reports) | 0.80 to 0.88; gain 0.05 to 0.11 |
| Does the model's wave height match the size words? (359 reports) | Rank correlation 0.78 [0.73-0.82] |
| Does the **whole score** separate clean from messy, on 0.6-2 m days? (136 reports) | 0.70 to 0.78; ranges overlap |
| Does the **whole score** match overall tone? (540 reports) | 0.38 before, 0.37 after: no improvement |

| Model wave height | Reports | Negative tone | Positive tone |
|---|---|---|---|
| under 0.3 m | 32 | 44% | 6% |
| 0.3-0.6 m | 272 | 29% | 24% |
| 0.6-1.0 m | 187 | 10% | 32% |
| 1.0-1.5 m | 43 | 2% | 51% |

Only 6 reports had model waves of 1.5-2 m, and none had more.

- **How wrong can the facing be?** The rule scored 0.90-0.94 with the direction off by up to 40°, but only 0.84-0.87 when off by 60°, no better than ignoring direction. [M]

### Inferences
- The low end of the height band is supported: tone improves steadily from 0.3 m to 1.5 m. Overall tone follows wave size more than surface, which may be why direction does not lift it.
- I tried several versions of the rule. Treating cross-shore as onshore was chosen after seeing these reports, so the split-half result is a consistency check, not independent proof.

### Gaps
- One beach, small waves, one group of writers. **Nothing above 2 m was tested**, nor long-period swell or reef and point breaks.
- Reporters know the wind direction, which may colour their words. A surf shop may also be upbeat.
- The location is inferred: the text names Wrightsville five times, and the wind and size patterns fit.
- Best honest substitute elsewhere: about 10 hand-written cases from surf guides (for example "Hossegor, 1.5 m, 20 km/h east: good; west: poor") as unit tests.

## 4. How much does the direction rule change scores over a year?

### Takeaway
At exposed ocean beaches it changes the label on 7-30% of days and moves the week's best day in roughly a fifth to a third of weeks. In the Mediterranean it changes little.

### Cited Findings
24 Dec 2025 - 22 Dec 2026, 364 days per town, current spec against the rule in section 2, facing from the Elevation API [M]. The storm limit was left out of both.

| Town | "Great" days before, after | Mean change, points | Days moved 10+ | Label changed | Best day changed (of 52 weeks) |
|---|---|---|---|---|---|
| Newquay | 37%, 30% | 8.6 | 23% | 24% | 14 |
| Biarritz | 52%, 40% | 7.2 | 19% | 20% | 12 |
| Santa Cruz | 87%, 82% | 4.2 | 10% | 7% | 15 |
| Bondi | 70%, 54% | 6.3 | 16% | 21% | 10 |
| Ericeira | 50%, 37% | 7.7 | 24% | 24% | 10 |
| Jeffreys Bay | 78%, 55% | 10.1 | 29% | 30% | 18 |
| Hossegor | 53%, 46% | 4.3 | 10% | 11% | 15 |
| Barcelona | 11%, 10% | 1.1 | 1% | 5% | 3 |
| Tel Aviv | 19%, 13% | 1.5 | 1% | 8% | 2 |

- On days with 19-28 km/h wind, the new score separates offshore from other directions: Newquay 70 against 50 (63 today), Jeffreys Bay 81 against 62 (81 today), Hossegor 76 against 48 (63 today, but only 7 offshore days).
- Using the guide's direction instead of the estimated one changed 0-9% of labels, worst at Bondi. That is smaller than the rule's own effect there (21%).
- A milder version, without the new limit, changes less (Newquay 37% to 34% Great) but still gives 22 km/h onshore days about 80, which the reports contradict.

### Inferences
- The rule mostly removes false "Great" days rather than finding new ones.

### Gaps
- Huntington Beach has no result: its wind download timed out every time.
- These figures show how much scores move, not how much more accurate they are.

## 5. Recommendation

### Takeaway
Add wind direction using the Elevation API. If time is short, show the wind direction without scoring it. Leave swell shelter as a stated limit.

### Cited Findings

| | Recommended: score wind direction | Cheaper fallback: show it only |
|---|---|---|
| What | Elevation lookup, stored per town, plus the section 2 rule | Add "24 km/h from the SW" to the surf card and keep the current note |
| Gain | Clean/messy AUC 0.80 to 0.88 at one beach; removes many false "Great" days | None in the score; a local can judge |
| Extra code [J] | About 80-120 lines of Swift, plus tests | About 10 lines |
| App size | None | None |
| Network | One request per new town, plus `wind_direction_10m` in the forecast call | One more field |
| If it fails | Use today's score and note | Nothing new can fail |

### Inferences
- **Show the assumption:** "Assumes the beach faces NW". It makes a wrong guess visible, and a tap to correct it would be the natural next step.
- **Use today's score** when there are no sea points, when they agree poorly (below about 0.4), or when the lookup fails, and say that direction was not used.
- Credit Copernicus as well as Open-Meteo.
- Not worth it here: Overpass (usage guidance, failures), GSHHG (size), a swell-exposure rule (wrong at point breaks).

### Gaps
**Still unsolved**
- Swell shelter, headlands, reefs, tide and seabed.
- Which beach a surfer would pick in a town that faces several ways; Bondi was 60° off.
- Whether the bands are right above 2 m, or for overall enjoyment anywhere outside one US beach.
