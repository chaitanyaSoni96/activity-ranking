# Fix skiing first, disclose the rest

**Only one of the six known limits needs real work: skiing scored from snow and wind in the town.** A small bundled list of ski areas plus one extra weather request fixes it, and replaces the untested 900 m wind switch as well. In tests, days wrongly stuck at zero fell from 61% to 0% at Mayrhofen, but only from 44% to 31% at Kitzbuehel. The storm flag improves with a better weather model, at the cost of one more request. Less reliable later days need only a note on screen. Surf direction should be shown, not scored, for now. The outdoor limit in the design is wrong: the new bands do track visitor numbers slightly better than the first draft, and the earlier test was at fault. With the recommended package, opening a place takes 3 weather requests, or 4 near a ski area, against 2 today.

| Known limit | Best fix | Measured gain | Cost | Evidence | Verdict |
|---|---|---|---|---|---|
| **1. Skiing uses snow in town** | Find a ski area within 25 km, request its weather at its top height, use the deeper of town and ski-area snow | Zero-score days: Mayrhofen 61% to 0%, Kitzbuehel 44% to 31%, Saalbach 36% to 19% | About 70 lines of Swift, a 40-line build script, 153 KB of data, 1 request. ODbL licence and credit | **Medium.** One winter, 7 towns; no record of open lifts | **Fix now** |
| **2. 3,000 m wind and the 900 m switch** | Use forecast gusts at the ski area's top height, for all towns | Low mountains: dangerous days caught 70% to 82%, correct flags 54% to 75%. High mountains: 60% to 67%, and 86% to 85% | None beyond fix 1; removes a rule | **Medium.** 8 mountains, one winter, short-range forecasts; limits set and checked on the same data | **Fix now**, with 1 |
| **3. Surf bands untested; wind direction ignored** | Show wind direction on the card, unscored. Scoring it is a later step | Display: none. Scoring: telling clean from messy water rose from 0.80 to 0.88 (0.5 is a coin toss, 1 is perfect), but the match with overall surf reports did not improve | Display: about 10 lines, 1 extra field. Scoring: 80-120 lines, 1 request per new town, Copernicus credit | **Low.** One US beach, small waves | **Handle cheaply** |
| **4. New outdoor bands "no better than the draft"** | Correct the claim and keep the score | Match with visitor numbers: 0.618 against 0.600 for the draft; better in 9 of 10 cities | No code | **High** for ordering days, **none** for enjoyment | **Accept and disclose**, corrected |
| **5. Storm flag misses many thunder days** | Take storm inputs from the German ICON model and raise the storm-energy (CAPE) threshold from 500 to 1000 | On 8 fresh cities: correct flags 41% to 50%, false flags on thunder-free days 10.3% to 6.9%, thunder days caught 70% to 67% | A few lines, 1 request | **Medium** for days 1-2, **untested** later | **Fix now**, after 1 |
| **6a. Days 5-7 are less accurate** | Lighter bars, one plain sentence, and a "Close call" note when the top two are within 5 points | The note appeared in 14% of weeks; the winner changed in 30% of those, against 1.5% of the rest | About 30 lines, no requests | **Medium.** 9 places, one year | **Handle cheaply** |
| **6b. Evidence covers one year** | Update the wording: wind limits and outdoor scores now have several years behind them | The main wind findings held in every season checked | No code | **Mixed**: storms and surf still rest on one year | **Accept and disclose** |

Gains are measured and come from the [ski](../research_notes/Overcoming%20scoring%20limits/ski_elevation.md), [surf](../research_notes/Overcoming%20scoring%20limits/surf_direction.md), [outdoor](../research_notes/Overcoming%20scoring%20limits/outdoor_validity.md), [storm](../research_notes/Overcoming%20scoring%20limits/storm_flag.md) and [forecast reliability](../research_notes/Overcoming%20scoring%20limits/forecast_reliability.md) notes. Line counts are estimates. Evidence ratings and verdicts are my judgement.

## Build four changes, in this order

The app itself is not built yet, so every fix competes with core work. By the notes' estimates the package is about 110 lines of Swift and a 40-line build script, plus the small storm change. I judge that to fit, but only after the core app works. I ranked by how visibly wrong the app would be without each one.

| Order | Build | Why here |
|---|---|---|
| 1 | Ski areas with gusts at height (limits 1 and 2) | A zero for a ski town with open slopes is the error a reviewer is most likely to notice |
| 2 | "Close call" note, lighter days 5-7 and one sentence (6a) | No requests and nothing new that can fail |
| 3 | ICON storm inputs (5) | Real but moderate gain, and none expected where the app already uses ICON, such as Zurich and Rome |
| 4 | Wind direction shown on the surf card (3) | Lets someone who knows the beach judge for themselves |
| Only with time to spare | Snowmaking floor, then scored surf direction | Both rest on thinner evidence |

**If time runs short, drop from the bottom: surf direction text first, then ICON storms.** Keep the ski fix longest. If even that must go, keep the town score but replace a bare 0 with "Slopes higher up may have snow", and add the snow repair described in the next section. The corrected README wording costs nothing and should ship in every case.

### What the ski fix involves

The data comes from OpenSkiData, a free worldwide list built daily under the ODbL licence ([OpenSkiData](https://openskidata.org)). Filtering to operating downhill areas with at least one lift and 100 m of height difference leaves 3,384 areas. It gave a usable area for all 11 ski towns checked and found none near 18 non-ski cities ([ski notes](../research_notes/Overcoming%20scoring%20limits/ski_elevation.md)). The licence requires the credit line, and the adapted list must itself be shared under ODbL ([licence summary](https://opendatacommons.org/licenses/odbl/summary/)). The notes read this as not affecting the app's own code, which is not legal advice.

**Take every skiing input from the ski-area request, not only snow and gusts.** The notes describe the fix as "snow and gusts". The test script also took fresh snow, sunshine and sustained wind from there, with temperature adjusted to mid-mountain. The measured gains belong to that full version.

Where no ski area is found, say "No ski area within 25 km", not "No skiing here". Salt Lake City, Munich and Denver have resorts beyond that distance, so the broader claim would be false.

### Why I left out the snowmaking floor

The ski notes recommend one more step: if the past 30 days were cold enough to make snow, let thin natural snow limit the score to 40 instead of 0. I would hold it back. It removes the remaining zeros by design, not by better information. The weather condition was properly tested at only two towns, its temperature threshold was seen only in a search snippet, and 40 points, 72 hours and 30 days are all judgement. It also gives a score without natural snow, which strains the design's own rule of "no ski score without snow".

The cost of leaving it out is real: Kitzbuehel still scores zero on 31% of days and Aviemore on 44%. A card line covers this honestly: "Little natural snow; check the resort."

### These changes reopen decisions you already made

Adopting the package changes four entries in the [decision log](../docs/decisions.md): town elevation for skiing (6), the ski wind rule (11), the storm flag (21) and the "left out" list (28), which excludes resort lookups and wind direction. Each needs your approval.

The planned cross-check against `score.py` will also stop matching for skiing unless that script changes too.

## The fixes affect each other in four places

**Ski-area gusts replace a better-tested signal.** The 3,000 m wind rule separated dangerous from safe days well in all five seasons checked. Gusts at height have one winter behind them. I still prefer gusts, because 3,000 m wind fails on low mountains. At Niseko it would have cut 58 of 107 days below 50 points, against 2 with gusts ([ski notes](../research_notes/Overcoming%20scoring%20limits/ski_elevation.md)).

The 3,000 m rule also fades quickly. Five or six days ahead it still flagged only 20-30% of windy days, based on just 10-12 such days ([forecast notes](../research_notes/Overcoming%20scoring%20limits/forecast_reliability.md)). Gusts at height have not been tested that far ahead, so do not claim they do better.

The proposed limit runs from no effect at 60 km/h to a maximum score of 10 at 85. By my arithmetic it only takes a perfect day below "Great" at about 67 km/h, so it is a gentle rule.

If the ski-area request fails, the notes suggest falling back to the old town rule. I would show "Couldn't load" instead, as the design already does for surfing. Otherwise the 3,000 m rule and the 900 m switch both stay in the code.

**Open-Meteo changes weather models partway through the week, and that causes several of these errors.** Its default forecast blends a detailed short-range model with coarser ones later on. Three problems fit that pattern, although the cause is inferred:

| Symptom | Where it was seen | Remedy |
|---|---|---|
| Snow depth jumps from 0 to 36 cm with no snowfall forecast | Mayrhofen town, day 3 | A day's depth may not exceed the previous day's depth plus new snow |
| Storm flags on thunder-free days rise from 13% to 43% three days ahead | Miami | Use one model, ICON, for storms |
| The benefit of asking for ski-area height fades after about day 3 | Aspen | None; disclose |

The snow repair matters even with the ski fix, and must be applied to both places. A separate live check on 24 December 2026 found the same jump at 2,000 m above Mayrhofen: 75 to 156 cm with no new snow forecast.

**Storm and score uncertainty both grow through the week, so show it once.** Six days ahead, outdoor day scores were 11.1 points off on average and 31% showed a different label. The current storm flag fell from 59% correct on day 1 to 41% six days ahead. Those score errors already include storm-flag changes, so a separate storm warning would count the same doubt twice.

The storm notes suggest a softer limit of about 70 for days 4-7. I would keep 50 throughout. The 70 was not tuned, and both values read "Good" in the app. That exposes a separate choice for you: **a storm-flagged outdoor day can currently be labelled "Good"**, because the limit is 50 and "Good" starts at 50. A limit of 49 would make it "Fair".

The "Close call" figures were measured with the current scoring rules, and with two ski inputs held fixed. The 5-point threshold is still sensible after these changes, but the 30% and 1.5% should not be quoted for the new version.

**Requests add up, but stay small.** Place search is separate and sends one request per typing pause.

| Request when opening a place | Today | Recommended | Everything scored | When |
|---|---|---|---|---|
| Town forecast | 1 | 1 | 1 | Always |
| Marine | 1 | 1 | 1 | Always |
| ICON storms | - | 1 | 1 | Always |
| Ski-area forecast | - | 0-1 | 0-1 | Only with a ski area within 25 km |
| Elevation, for beach direction | - | - | 0-1 | First visit to a town, then stored |
| **Total** | **2** | **3-4** | **3-5** | |

ICON could share the town request, which would save one. The notes did not record how the combined reply is laid out, so check that before relying on it. The snowmaking floor adds no request, but it asks for 30 past days, and Open-Meteo counts anything over two weeks as extra calls ([pricing](https://open-meteo.com/en/pricing)). The beach lookup asks for 100 points and probably counts as many calls, because the tests were refused after about 11 in a minute. The free limits are 600 calls a minute and 10,000 a day, for non-commercial use ([terms](https://open-meteo.com/en/terms)).

## The outdoor bands do beat the first draft, slightly

**The design's statement that the new outdoor bands predict visitor numbers no better than the draft should be withdrawn.** The earlier test removed the effect of season from visitor numbers but not from the score. A score that is naturally higher in summer was therefore compared with numbers that had summer taken out.

With both sides treated the same way, across 10,290 days in 10 cities, the current score's average rank correlation with turnout is **0.618, against 0.600 for the draft** (0 means no link, 1 a perfect match). The difference is 0.018, with a 95% range of 0.001 to 0.036, and Dublin is the one city where the draft wins ([outdoor notes](../research_notes/Overcoming%20scoring%20limits/outdoor_validity.md)). Seven of the ten cities played no part in choosing the bands, and the current score wins in six of those.

The practical gain is small. The app puts two days from the same week in the right order **71% of the time**, against 70% for the draft and 50% for guessing. The stronger finding is that little is left to win: the score reaches about 90% of what a model trained on each city's own history achieves. Fifteen hand-built alternatives, including the published tourism index that inspired the bands, did no better, apart from a tiny gain from removing the gust limit.

One earlier choice survives the correction. Limiting a day by its worst factor was rejected using the flawed test, and similar rules still lose under the fair one.

Turnout still cannot show whether people enjoyed themselves, whether 75 deserves "Great", or whether tourists behave like residents. The test also used archived weather, not forecasts made days ahead.

## Where the notes disagree, use the larger or fresher sample

| Question | Figures found | Use | Why |
|---|---|---|---|
| How often do 70-80 km/h gusts bring an official US warning? | [Wind data study](Wind%20data%20study.md): 69%. Three earlier years: 44% | **44%**, ranging from 27% to 69% by year | The 69% rests on 16 days in the year used to set the limit; the 44% on 55 other days. The 50 km/h starting point still holds |
| How many thunder days does the current flag catch? | Wind data study: 39%. Same cities, better records: 37%. Ten other cities: 59%. Fourteen cities: 53% | **53%**, with 44% of flags correct | Largest sample. The design's "misses about 60%" becomes "misses about half". Results depend heavily on the city |
| How good is the ICON storm rule? | Fourteen cities: 52% correct, 70% caught. Eight fresh cities: 50% and 67% | **50% and 67%** | The fourteen include the six cities where ICON was first picked out. On fresh cities the gain is fewer false alarms, not more storms caught |
| How reliable is 3,000 m wind of 50+ km/h? | Wind data study: 60% correct, 70% caught. Ski notes, high peaks: 86% and 60%. Five seasons: 66-86% and 43-76% | **The five-season ranges** | The others cover shorter or different dates. Use the ski notes only to compare rules on the same days |
| How often is a mountain day dangerous at a given 3,000 m wind? | At 50-60 km/h: 27% in one year, 56% over five seasons. At 70+: 100% and 96% | **96% at 70+**; no single figure lower down | The archive changed in 2023: average wind at Davos went from 15 to 41 km/h while measured gusts barely moved |
| Can 3,000 m wind be checked days ahead? | Wind data study: no. Forecast notes: yes, through another Open-Meteo service | **Yes** | Its link with measured gusts fell from 0.83 one day ahead to 0.43 at six |
| Are gusts useless for skiing? | Wind data study: town gusts caught 6% of dangerous days. Ski notes: gusts at height caught 67-82% | **Both** | The weakness was reading gusts at town height, not using gusts |
| Should the outdoor gust limit start at 50 or 60 km/h? | Outdoor notes: 60 fits turnout slightly better. Forecast notes: 50 holds | **50** | It is a safety rule, and turnout does not measure safety |

The 2023 change carries a wider lesson: **the exact km/h limits belong to a particular version of the weather model.** They may need resetting when Open-Meteo changes its sources, however many years are tested.

## What to say in the README

These lines assume the recommended package is built.

| Limit | Suggested wording |
|---|---|
| Skiing | "Uses the weather at the top of a ski area within 25 km. Modelled snow can be 50 cm off, and machine-made snow is not included, so low resorts can score 0 while open." |
| Ski wind | "Limits use forecast gusts at the ski area's height, set on one winter at eight European mountains. Mountaintop gusts stand in for lift closures." |
| Surfing | "Ignores wind direction, shelter, tide and seabed. The wave bands were compared with written reports from one US beach, with nothing above 2 m." |
| Outdoor | "Checked against 10,290 days of visitor counts in 10 cities. Orders two days in the same week correctly 71% of the time, against 50% for guessing. Turnout is not enjoyment, and tourists may differ." |
| Storms | "On days 1-2, about half of flags are right and about two thirds of thunder days are caught. Expect worse later in the week." |
| Later days | "Six days ahead, outdoor and surf day scores were about 11 points off the latest forecast and 31% changed label. The winning activity changed in 6% of weeks. Measured before the ski and storm changes." |

On screen, use "Days 5-7 are less certain: scores are typically about 10 points off." That figure fits outdoor and surfing. Indoor moved less, and skiing was only partly tested. Giving a number follows published advice on communicating uncertainty ([Ripberger et al. 2020](https://repository.library.noaa.gov/view/noaa/29110/noaa_29110_DS1.pdf)).

### Evidence to handle with care

**Surf direction is promising but not proven.** The rule for treating cross-shore wind as bad was chosen after seeing the reports it was then tested on. The method for guessing which way a beach faces was typically 14 degrees off, which is good enough, but 60 degrees off at Bondi, where it would help no more than ignoring direction ([surf notes](../research_notes/Overcoming%20scoring%20limits/surf_direction.md)). The test log also shows something the notes leave out: across all wave sizes, the whole score did no better than chance at telling clean from messy water, with or without the rule. The improvement appears only on days with 0.6-2 m waves. Do not add a rule for swell direction either; the obvious one wrongly ruined Santa Cruz.

**Do not ship the surf reports.** They are tagged GPL-3.0, but the text looks copied from a surf shop, and no proof was found that the uploader could license it. Keep the data out of the public repository.

**Fewer zeros is not proven accuracy.** No open record of lift openings was found, so the ski gain shows more plausible scores, not confirmed ones. Aviemore's 47 wind-limited days are unverified, and no Japanese or American mountain was checked for wind.

**The scripts and main result files are saved** in `research_notes/Overcoming scoring limits/scripts/`. The raw downloads and the surf reports are not included.

## Conclusion

The most useful result is how little scoring work remains. The outdoor score is close to its practical ceiling. The storm flag is limited by thunderstorm forecasting itself: the US weather service's own 24-hour guidance peaked at 0.43 on a combined hit-and-false-alarm score, where the ICON rule reaches about 0.40, though the two define thunder differently ([Harrison et al. 2022](https://repository.library.noaa.gov/view/noaa/47667)). More tuning would add little to either.

What remains is mostly about place: where the slopes are and which way the beach faces. The first now has a cheap, checkable answer; the second has a promising one that needs more than one beach behind it. For a submission judged first on reasoning, the corrected outdoor claim may be worth as much as any of the code. It shows a test being questioned, found faulty and fixed.
