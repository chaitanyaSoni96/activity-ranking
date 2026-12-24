# Scoring skiing at the ski area instead of in the town

Collected 2026-12-24. Labels: **[measured]** = tested for this note; **[read]** = page, file or source code opened (some pages through a summarising reader); **[snippet]** = search-result text only; **[judgement]** = opinion. Scripts and data: `scripts/ski/`.

## Which solution to choose?

### Takeaway
Bundle a 153 KB list of ski areas made from OpenSkiData. When one lies within 25 km of the town, make one extra Open-Meteo call at that ski area with `elevation` set to its top. Use that call's snow and **gusts**, and drop the 700 hPa rule. Never score a known ski area 0 for thin natural snow while snowmaking weather has been present.

### Comparison

Size, code and call figures for the bundle are measured; code lines are estimates [judgement].

| Solution | What it fixes | Added code, size, calls | Main failure | Verdict |
|---|---|---|---|---|
| **A. Bundled ski areas + one call at the top + snowmaking floor** | Zero days, wind, and "is there skiing here?" | About 100 Swift lines plus a 40-line build script; 153 KB JSON (73 KB gzipped); +1 call | Natural snow at the slope is still a rough estimate | **Recommended** |
| **B. A without the floor** | Mayrhofen fully; Kitzbuehel and Saalbach partly | About 70 lines, same data and call | Low resorts living on machine-made snow still score 0 | Good first step |
| **C. Terrain only: Elevation API around the town, then a call at the highest point** | Zero days, wind | About 50 lines, no data; +2 calls | Invented skiing at 15 of 19 places without a ski area within 25 km | Reject as a detector |
| **D. Town call only, with a fixed raised `elevation`** | Some zero days | A few lines; +1 call | Height is a guess; no idea whether skiing exists | Reject |
| **E. Live Overpass query** | Same as A | No bundle; +1 call to a donated server | All 3 servers failed when tried; policy discourages app backends | Reject |
| **F. Apple MapKit `.skiing` places (iOS 18)** | Location only | About 20 lines; no key | Returns ski schools and hotels; nothing at Truckee; hits in Miami | Reject |
| **G. Wikidata** | Location only | Small bundle | 243 of 1,974 resorts have an elevation | Reject |
| **H. Choose pressure level by height** | Wind on low mountains | About 15 lines, more fields | No better than plain gusts at the right height | Not needed |

### Recommended design
1. **Build script (run once, committed):** from `ski_areas.geojson`, keep operating downhill areas with at least 1 lift and at least 100 m of drop. Take minimum and maximum elevation **across lifts, runs and the area**. Save name, latitude, longitude, base, top, lifts: 3,384 areas.
2. **Pick:** within 25 km, the highest `lifts / (km + 5)^2`. None found: skiing is "Not available here", like surfing inland.
3. **Extra call:** ski area coordinates, `elevation=top`, `past_days=30`.
4. **Snow depth:** the larger of town and ski area. **Temperature:** the returned value plus 0.0065 C per metre from top down to mid-height.
5. **Wind limit:** gusts from the same call, (60, 100) to (85, 10) km/h, replacing both the 700 hPa rule and the 900 m switch.
6. **Snowmaking floor:** with at least 72 hours of wet-bulb at or below -2 C in the last 30 days, thin snow limits the score to 40 instead of 0. The card says "Little natural snow; check the resort".
7. **If the call fails:** use today's town rule and today's note.

### Cheaper fallback
Option B: skip step 6 and `past_days`. If even the bundle is too much, keep the town score but show "Slopes higher up may have snow" instead of a bare 0.

### What stays unsolved
- Whether lifts are open. No open, keyless worldwide source was found, and it was not searched for in depth.
- Snow depth on the piste. Machine-made snow is not in the forecast model.
- Snow error at a given resort can be 50 cm (next sections).
- Resorts more than 25 km from the town, such as those near Salt Lake City, Denver, Munich and Madrid.

## Which open data gives ski-area locations and elevations?

### Takeaway
OpenSkiData is clearly the best: daily, worldwide, with base and top elevation. It gave a usable area for all 11 resorts checked and none for London or Madrid.

### Cited Findings

| Source | Licence | Coverage and content | Freshness, size | Bundle or live? |
|---|---|---|---|---|
| **OpenSkiData** (behind OpenSkiMap) | ODbL; free, including commercial use; share-alike [read](https://openskidata.org) | 12,398 areas, 5,642 operating downhill, 5,313 of those with elevation [measured] | Built daily; CSV 3.4 MB, GeoJSON 21 MB [read](https://tiles.openskimap.org/metadata.json) | **Bundle.** Automated download at most once a day |
| **OpenStreetMap via Overpass** | ODbL | Raw lifts and pistes; elevation must be added | Live | Neither: see below |
| **Wikidata** | CC0 (from general knowledge, not checked) | 1,974 ski resorts, 1,792 with coordinates, 243 with an elevation, 1 with a highest point [measured](https://query.wikidata.org/) | Live | Too sparse |
| **MapKit `.skiing`** | Apple terms, not reviewed | iOS 18 and later, from the SDK header [measured] | Live, no key | Too noisy |

- OpenSkiData asks for this credit wherever the data is shown: "Data from OpenSkiData / OpenSkiMap.org, © OpenStreetMap contributors (ODbL), Skimap.org, Who's On First, © Mapterhorn". It warns that the format is not stable — [OpenSkiData](https://openskidata.org) [read]
- ODbL requires attribution, and an adapted database used publicly must be offered under ODbL — [ODbL summary](https://opendatacommons.org/licenses/odbl/summary/) [read]
- Share-alike covers only the OSM-derived part of a "collective database" — [OSMF guideline](https://osmfoundation.org/wiki/Licence/Community_Guidelines/Collective_Database_Guideline_Guideline) [read]
- Overpass lists running an app for a general audience on its public servers as a problem use — [Overpass manual](https://dev.overpass-api.de/overpass-doc/en/preface/commons.html) [read]
- **[measured]** overpass-api.de refused every connection during the test and two mirrors answered 504 "overloaded". One evening, one network.
- **[measured]** MapKit returned 27 places at Zermatt, including Skigebiet Muenster-Geschinen, but an error at Truckee and Granada (as at Madrid and Paris). It returned "Altitude Comedy Festival" in London and "My Ski Lessons" in Miami.

**What the recommended filter and pick return** [measured]

| Town (elevation) | Areas within 25 km | Picked area | Base to top |
|---|---|---|---|
| Chamonix (1,042 m) | 21 | Brevent/Flegere, 3 km | 1,047-2,505 m |
| Mayrhofen (633 m) | 14 | Mayrhofen Hippach, 5 km | 616-2,468 m |
| Kitzbuehel (764 m) | 13 | KitzSki, 8 km | 762-1,992 m |
| Saalbach (1,003 m) | 12 | Skicircus, 2 km | 694-2,090 m |
| Zermatt (1,616 m) | 16 | Zermatt/Cervinia, 7 km | 1,558-3,892 m |
| Whistler (670 m) | 2 | Whistler Blackcomb, 5 km | 649-2,282 m |
| Truckee (1,773 m) | 9 | Northstar, 9 km (Palisades is 16 km) | 1,921-2,625 m |
| Aspen (2,405 m) | 4 | Aspen Mountain, 3 km | 2,425-3,435 m |
| Niseko (180 m) | 4 | Niseko United, 6 km | 257-1,186 m |
| Are (380 m) | 4 | Are, 3 km | 373-1,417 m |
| Aviemore (215 m) | 1 | Cairngorm, 13 km | 627-1,144 m |
| London, Madrid | 0 | none | - |

- **[measured]** No false positives in 18 non-ski cities, even at 35 km: London, Madrid, Paris, Rome, Amsterdam, Berlin, Miami, Sydney, Singapore, Dubai, New York, Barcelona, Newquay, Biarritz, Melbourne, Tokyo, Chicago, Milan.
- **[measured] The filter matters.** Unfiltered, London has an unnamed 15 m slope and Amsterdam a 7-lift dry slope within 25 km.
- **[measured] One data trap.** Cairngorm's headline elevation is 782-784 m. Its lifts give the right 627-1,144 m, so use the widest range of the three.

### Inferences
- An extract is a derivative database, so publish it under ODbL: keep the build script and JSON in the repository with a licence note. Scores computed from it do not make the app's code ODbL. This is a reading of the guidance, not legal advice.
- 25 km is a judgement. At 35 km Salt Lake City gains 7 areas, but Nice and Como pick up distant ones too.
- Base elevation can be too low where valley lifts are linked: Davos Parsenn shows 810 m.

### Gaps
- Skimap.org's own licence was not found.
- Accuracy was checked on named resorts, not on a random sample.
- Dubai's indoor slope is excluded by the 100 m rule.

## Could terrain alone work?

### Takeaway
No. It finds every mountain but cannot tell skiing from hiking.

### Cited Findings
- **[measured]** One [Elevation API](https://open-meteo.com/en/docs/elevation-api) call with 100 points, up to 15 km out, at 40 towns. Rule: "ski" if any point is at least 500 m above the town. Truth: a lift-served area with 100 m of drop within 25 km.

| | Ski area exists | None exists |
|---|---|---|
| Terrain says ski | 21 | **15** |
| Terrain says no | 0 | 4 |

- The 15 false alarms: Chiang Mai, La Paz, Cusco, Kathmandu, Tenerife, Palma, Funchal, Cape Town, Hakone, Bogota, Lhasa, Moab, plus Salt Lake City, Boulder and Nice, which do have resorts at 28-35 km.

### Inferences
- The non-ski places were chosen to be hard, so 15 of 19 is not a world rate. Flat cities pass easily.
- Snow would hide most tropical errors, because a snow-free peak scores 0. Snowy peaks without lifts would still be wrong.

### Gaps
- Not tested with snow added as a second condition.

## What does Open-Meteo's `elevation` parameter really change?

### Takeaway
More than the documentation suggests. It corrects temperature **and** moves the request to a nearby model cell of similar height, so snow depth, snowfall and gusts change too. It is good at "is there 30 cm up there?" and poor at the exact depth.

### Cited Findings
- Documented: `elevation` is used for "statistical downscaling", and the default cell choice prefers "similar elevation" — [Open-Meteo docs](https://open-meteo.com/en/docs) [read]
- In the source, temperature is shifted 0.65 C per 100 m — [GenericReader.swift](https://github.com/open-meteo/open-meteo/blob/main/Sources/App/Helper/Reader/GenericReader.swift) [read]. In the ICON model file, air and soil temperatures are the variables marked for this correction; snow depth is not — [IconVariable.swift](https://github.com/open-meteo/open-meteo/blob/main/Sources/App/Icon/IconVariable.swift) [read]
- If the nearest cell is more than 100 m off the requested height, it searches neighbours, and each km of distance must buy 30 m of better match — [Gridable.swift](https://github.com/open-meteo/open-meteo/blob/main/Sources/App/Domains/Gridable.swift) [read]

**Same Mayrhofen coordinates, live 7-day forecast** [measured]

| Requested height | Cell moved? | Mean temperature | Snowfall | Rain | Snow depth now | Freezing level |
|---|---|---|---|---|---|---|
| Town, 633 m | no | 5.4 C | 0 cm | 102 mm | 0 cm | 1,959 m |
| Middle, 1,500 m | yes | 0.8 C | 52 cm | 20 mm | 38 cm | 1,959 m |
| Top, 2,400 m | yes | -4.4 C | 50 cm | 34 mm | 49 cm | 2,045 m |

- Freezing level barely moves; the difference comes from the new cell.
- **[measured] Cells are lower than peaks.** A request for 1,992 m at Kitzbuehel used a 1,724 m cell; 2,090 m at Saalbach used 1,602 m; 2,468 m at Mayrhofen used 2,166 m.

**Snow depth against stations, 15 Dec 2025 to 31 Mar 2026, 07:00** [measured]

| Station | Measured median | Model at station | Average error | From town coordinates + station height |
|---|---|---|---|---|
| Davos, Kreuzweg (2,290 m) | 76 cm | 61 cm | -17 cm | -20 cm |
| Zermatt, Stafelalp (2,408 m) | 74 cm | 112 cm | +51 cm | +51 cm |
| Engelberg, Titlisboden (2,149 m) | 109 cm | not retrieved | - | -25 cm |
| Rudolfshuette (2,317 m) | 69 cm | 66 cm | -4 cm | not tested |
| Obertauern (1,772 m) | 78 cm | 39 cm | -36 cm | not tested |

- At station coordinates (4 stations, 428 station-days): mean absolute error 27 cm, average error -1 cm. Model and station agreed on "30 cm or more" on 96% of days, and all 17 disagreements were the model reading too low. Only 17 measured days were below 30 cm and none below 19 cm, so bare slopes are untested.
- Station data: [SLF](https://measurement-data.slf.ch/), [GeoSphere Austria](https://dataset.api.hub.geosphere.at/).

**A flaw in the current town forecast** [measured]
- Mayrhofen's live town depth reads 0, 0, 36, 35, 31, 40, 40 cm for days 1-7 with **no snowfall forecast**. Saalbach town jumps 18 to 34 cm the same way.
- Two coarser models on their own showed 38-82 cm in Mayrhofen town that week (`icon_global`, `ecmwf_ifs`).
- Aspen's ski-area forecast drops from 34 to 20 cm on day 4 and then equals the town's.

### Inferences
- The jump fits Open-Meteo switching from a fine model to a coarse one with a higher cell. So the draft's town score can leave 0 on day 3 for no real reason.
- Cheap repair, needed for the fallback: a day's depth may not exceed the previous day's depth plus that day's snowfall. Falls cannot be repaired this way, because melting looks the same.
- After about day 3, `elevation` helps less wherever only a coarse model is available.

### Gaps
- The US SNOTEL service timed out on every attempt, so no US check.
- Schmittenhoehe, Hahnenkamm and Patscherkofel report no snow depth in the open Austrian data, so Kitzbuehel and Saalbach could not be checked directly.
- One winter, short-range archived forecasts.

## Does choosing the wind level by height work for low mountains?

### Takeaway
Yes, but plain gusts requested at the mountain's height work as well or better, on low and high mountains alike. One rule can replace the 700 hPa rule and its 900 m switch.

### Cited Findings
**Rank correlation of forecast with measured daytime maximum gust, 1 Dec to 31 Mar** [measured]

| Station | Height | Days | 72+ km/h days | 850 hPa | 700 hPa | Level by height | Gust at height |
|---|---|---|---|---|---|---|---|
| Sylarna, Sweden | 1,030 m | 120 | 45 | 0.88 | 0.52 | 0.90 | 0.86 |
| Blahammaren, Sweden | 1,087 m | 115 | 35 | 0.85 | 0.43 | 0.85 | 0.85 |
| Brocken, Germany | 1,135 m | 121 | 39 | 0.93 | 0.71 | 0.94 | 0.92 |
| Napf, Switzerland | 1,404 m | 121 | 13 | 0.90 | 0.78 | 0.90 | 0.91 |
| Chasseral, Switzerland | 1,599 m | 121 | 37 | 0.90 | 0.83 | 0.91 | 0.94 |
| Weissfluhjoch | 2,691 m | 90 | 11 | 0.85 | 0.84 | 0.86 | 0.88 |
| Titlis | 3,040 m | 90 | 21 | 0.86 | 0.91 | 0.91 | 0.90 |
| Gornergrat | 3,129 m | 90 | 10 | 0.54 | 0.73 | 0.80 | 0.80 |

"Level by height" interpolates between 925, 850, 800, 700 and 600 hPa. The Swiss peaks run from 1 Jan, because the existing files start there.

**How well each signal flags dangerous days (72+ km/h), 868 station-days, 211 dangerous** [measured]

| Rule | Low mountains: right / caught | High mountains: right / caught |
|---|---|---|
| 700 hPa at 50+ (today's rule) | 54% / 70% | 86% / 60% |
| Level by height at 50+ | 87% / 40% | 90% / 67% |
| **Gust at height at 65+** | **75% / 82%** | **85% / 67%** |
| Gust at height at 75+ | 88% / 62% | 100% / 43% |

| Forecast gust at height, km/h | under 40 | 40-50 | 50-60 | 60-70 | 70-80 | 80-90 | 90+ |
|---|---|---|---|---|---|---|---|
| Dangerous days | 2% | 6% | 22% | 38% | 70% | 92% | 98% |

**As the app would really use it (Davos; Parsenn centre at top height, against Weissfluhjoch, 90 days, 11 dangerous)** [measured]: rank correlation 0.86, against 0.67 for the town gust and 0.83-0.84 for 700 hPa. At 65+ it flagged 7 days and caught 5; at 50+, 17 days and caught 9.

- Station data: [MeteoSwiss](https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn), [DWD](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/extreme_wind/), [SMHI](https://opendata.smhi.se/).

### Inferences
- The earlier study found town gusts weak because they were read at town height, not because gusts are a poor signal.
- The (60, 100) to (85, 10) band follows the danger table. It was set and checked on the same data, so treat it as provisional.

### Gaps
- No Japanese or US mountain. Cairngorm's open record has no gusts, and its forecast did not download. Are's own summit station has no recent data, so two hills about 50-60 km away stand in.
- Forecasts several days ahead were not tested.
- Mountaintop gusts stand in for lift closures.

## How much does it improve the scores?

### Takeaway
Zero-score days fall from 61% to 0% at Mayrhofen, 44% to 31% at Kitzbuehel and 36% to 19% at Saalbach using height alone. The snowmaking floor removes the rest.

### Cited Findings
**15 Dec 2025 to 31 Mar 2026, 107 days, design-spec bands** [measured]

| Town | Zero days today | Ski-area snow and gusts (B) | Plus floor (A) | Median score: today / B / A |
|---|---|---|---|---|
| Mayrhofen | 65 (61%) | 0 | 0 | 0 / 78 / 78 |
| Kitzbuehel | 47 (44%) | 33 (31%) | 0 | 30 / 55 / 55 |
| Saalbach | 38 (36%) | 20 (19%) | 0 | 23 / 63 / 63 |
| Aviemore | 95 (89%) | 47 (44%) | 0 | 0 / 10 / 40 |
| Niseko | 2 (2%) | 0 | 0 | 85 / 89 / 89 |
| Are | 0 | 0 | 0 | 83 / 84 / 84 |
| Davos | 0 | 0 | 0 | 77 / 88 / 88 |

The 65%, 46% and 29% in the brief cover two winters; this table covers one.

- **Column A assumes the snowmaking condition is always met.** Tested with wet-bulb only at Mayrhofen and Saalbach: 72 hours in 30 days was met on 100% of these days, from 20 Nov 2025 to about 1 May 2026, and never after 15 May. A stricter stand-in (48 hours of air at -3 C) was met on 83% of days at Kitzbuehel and 100% at Aviemore.
- **The top is not always better than the town.** At Kitzbuehel the ski-area cell alone gave 55% zero days, worse than the town's 44%. Taking the larger of the two gives 31%.
- **Middle height alone is weaker:** 11% zero at Mayrhofen, 31% at Kitzbuehel, 36% at Saalbach.
- **Wind limit below 50, days out of 107.** Niseko: 58 with 700 hPa everywhere, 2 with gusts at height. Are: 26 and 6. Saalbach: 18 today, 2 with gusts at height. Aviemore rises from 7 to 47.
- Mayrhofen's 2025/26 season start is listed as 5 December 2025 — [austria.info](https://www.austria.info/de-at/highlights/winteropenings/) [snippet]
- An Austrian study used -2 C wet-bulb as the snowmaking threshold — [Boundary Conditions for Artificial Snow Production](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........13921d04089b8a4b24b369fe46b04f91) [snippet]
- 59% of Austria's ski area had snowmaking in a 2008 paper — [Steiger and Mayer](https://bioone.org/journals/Mountain-Research-and-Development/volume-28/issue-3/mrd.0978/Snowmaking-and-Climate-Change/10.1659/mrd.0978.full) [snippet; the page came back empty when opened]
- `past_days` accepts 0-92 — [Open-Meteo docs](https://open-meteo.com/en/docs) [read]. A live call with `past_days=30` and `wet_bulb_temperature_2m` returned all 888 hours [measured].

### Inferences
- What remains at Kitzbuehel and Saalbach is mostly missing machine-made snow, not height. The model shows medians of only 12-17 cm there.
- The floor of 40 lands in "Fair" (25-49): possible, not recommended. The 40, the 72 hours and the 30 days are all judgement.
- The floor assumes the resort has snow guns. That is weakest at small, remote or Southern Hemisphere areas.

### Gaps
- Zermatt, Engelberg, Whistler, Truckee, Aspen, Chamonix and the 2024/25 winter were planned, but Open-Meteo answered "Too many concurrent requests" for much of the session.
- Days when lifts were really open were not available, so "fewer zeros" is an improvement in plausibility, not proven accuracy.
- Aviemore's 47 wind-limited days are unverified. Cairngorm is known to be windy, but no gust record was available.
