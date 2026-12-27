# Activity Ranking: design

Started 2026-12-18, rewritten 2026-12-24. Status: approved by the user on 2026-12-24.
Who decided what, and why, is in `docs/decisions.md`. The evidence is in `reports/` and `research_notes/`.

## 1. What we're building

A native iOS app. The user searches for a city or town and sees skiing, surfing, outdoor sightseeing and indoor sightseeing ranked by how well the next 7 days suit each one, with a score for every day and the reasons behind it.

**Must be true**
- Every score can be explained on screen and is covered by a unit test.
- The app never shows a confident score it can't support: no surf score inland, no ski score without a ski area nearby, and a clear note where the data is weak.
- A reviewer can clone, set up and run it by following the README.

**Left out, listed in the README as next steps:** favourites, current location, offline cache, settings, scoring swell and wind direction, snowmaking, lift status, widgets, iPad layouts, translations.

## 2. Data

Weather comes from Open-Meteo, with no key needed. Its data is CC BY 4.0. The ski-area list comes from OpenSkiData under ODbL, so the extract is shared under ODbL too. The app and README credit both.

| Request | Used for | Fields |
|---|---|---|
| Geocoding | Search | id, name, latitude, longitude, country, admin1 to admin3, feature_code |
| Town forecast | Outdoor, surf wind, town snow | Hourly: wind_speed_10m, wind_gusts_10m, wind_direction_10m, precipitation, snow_depth, weather_code, cape. Daily: temperature_2m_max, snowfall_sum, sunshine_duration, daylight_duration |
| Storm forecast (`models=icon_seamless`) | Storm flag | Hourly: weather_code, cape, precipitation |
| Marine | Surf | Hourly: wave_height, wave_period |
| Ski-area forecast (`elevation` = top of the ski area) | Skiing | Hourly: wind_speed_10m, wind_gusts_10m, snow_depth. Daily: temperature_2m_max, snowfall_sum, sunshine_duration |

- Requests use `timezone=auto` and `forecast_days=7`: today plus 6 days, on the place's calendar.
- Opening a place sends 3 requests in parallel, or 4 near a ski area.
- A search with no matches returns no `results` key; treat it as an empty list.
- Keep only towns and cities (feature codes starting `PPL`), because the search also returns airports, islands and mountain ranges.

**Finding the ski area.** The app bundles 3,384 areas (174 KB): operating, downhill, at least one lift and 100 m of height difference. Among those within 25 km of the town, pick the highest `lifts / (km + 5)^2`. A committed script builds the list.

**When something is missing**

| Case | Result |
|---|---|
| Town forecast fails | Error with Retry |
| Marine fails | Surfing shows "Couldn't load"; the rest still ranks |
| Marine is all nulls (inland) | Surfing is "Not available here" |
| No ski area within 25 km | Skiing shows "No ski area within 25 km" |
| Ski-area forecast fails | Skiing shows "Couldn't load"; the rest still ranks |
| Storm forecast fails | Use the town forecast's storm fields, and say "Storm forecast didn't load, so storm warnings may be missing." |
| Storm forecast has empty hours | Use the town forecast's storm fields for those hours |
| A refresh fails, or brings back less than is already shown | Keep the earlier ranking and say "Couldn't refresh. Showing the earlier forecast." |
| One input missing for a day | No score for that activity that day; never treated as zero. One missing daytime hour of rain counts as missing |

**Hourly to daily (08:00-18:00 local, both ends included):** wind and gusts use the maximum; waves use the mean; rain uses the sum. Snow depth uses the full-day maximum. The wind direction shown is the one at the windiest hour.

**Repairs to odd values**
- Gust used = the higher of gust and sustained wind, because one weather model can report gusts below wind. If the gust is missing, use sustained wind.
- A day's snow depth can't exceed the day before plus that day's new snow. Open-Meteo changes weather models mid-week, and depth can jump with no snowfall: 0 to 29 cm in Mayrhofen, 75 to 156 cm at 2,000 m above it. This applies to town and ski area separately, before taking the deeper of the two.

## 3. Scoring

Each day: `score = min(weighted average of factors, every limit)`. Bands are linear between points and flat beyond the ends.

### Skiing

All inputs come from the ski-area forecast, except that snow depth also looks at the town. Temperature is adjusted from the top to mid-mountain by adding 0.0065 C per metre.

| Factor | Weight | Band |
|---|---|---|
| Snow depth, m: deeper of town and ski area | 0.35 | (0.05,0) (0.3,60) (0.5,85) (0.7,100) |
| Max temperature, C | 0.20 | (-30,0) (-20,30) (-10,100) (3,100) (10,30) (15,0) |
| Fresh snow, cm | 0.15 | (0,60) (10,100) (20,100) (40,60) |
| Max sustained wind, km/h | 0.15 | (15,100) (40,0) |
| Sunshine, h | 0.15 | (0,30) (5,100) |

Limits: snow depth (0.05,0) (0.15,100); gusts at the ski area's top height (60,100) (85,10).

### Surfing

| Factor | Weight | Band |
|---|---|---|
| Mean wave height, m | 0.5 | (0.3,0) (0.6,60) (1,100) (2,100) (3,50) (4,20) (5,0) |
| Mean wave period, s | 0.3 | (5,0) (8,60) (11,100) |
| Max sustained wind, km/h | 0.2 | (10,100) (40,0) |

Limits: the wave height score itself; 25 if the period is under 5.5 s; sustained wind (25,100) (45,10); 30 if a storm is flagged.

### Outdoor sightseeing

| Factor | Weight | Band |
|---|---|---|
| Rain, mm | 0.40 | (0,100) (1,85) (5,40) (10,0) |
| Max temperature, C | 0.35 | (-10,0) (10,40) (15,60) (20,90) (24,100) (30,70) (35,0) |
| Sunshine / daylight | 0.15 | (0,10) (0.8,100) |
| Max sustained wind, km/h | 0.10 | (20,100) (50,0) |

Limits: gusts (50,100) (80,10); max temperature (-25,10) (-10,100) (35,100) (42,10); 50 if a storm is flagged.

### Indoor sightseeing

`40 + 0.6 x (100 - outdoor)`: 40 on a perfect day outside, close to 100 on a terrible one.

### Storm flag

From the ICON model: weather code 95-99, or CAPE of 1000+ J/kg in an hour with at least 0.1 mm of rain, between 08:00 and 18:00.

### Week, ranking and labels

- **Week score:** mean of the best 3 days; for indoor, the mean of all 7. With fewer days available, use those. With none, the activity is unavailable.
- **Order:** highest week score first. Exact ties go skiing, surfing, outdoor, indoor. Unavailable activities go last.
- **Best day:** highest score, earliest if tied.
- **Labels:** 75+ Great, 50+ Good, 25+ Fair, otherwise Poor. The label is chosen from the rounded number the user sees.
- **Close call:** shown when the top two week scores are within 5 points.
- **Reasons:** up to 2 a day. If a limit decided the score, it comes first ("Gusts to 72 km/h"). Then the factor that cost the most points, or the strongest one on a good day.

## 4. Code

```
Project.swift, Tuist.swift   Tuist manifests; generated project is gitignored
.mise.toml                   pins Tuist
App/Sources/                 SwiftUI views, view models, AppDependencies
App/Tests/, App/UITests/     view-model tests, one UI smoke test
ActivityCore/                local Swift package, Foundation only
  API/                       client, response types, HTTPClient protocol
  Model/                     Place, DayWeather, ActivityRanking...
  SkiAreas/                  bundled list and nearest-area pick
  Scoring/                   Band, one scorer per activity, week ranking
  Tests/                     plus recorded API responses
```

- iOS 18, Swift 6 with strict concurrency, no third-party runtime dependencies.
- The ranker is pure: weather in, rankings out. No network, clock or UI.
- `HTTPClient` is a protocol, backed by `URLSession` in the app and a fake in tests.
- `AppDependencies` is a small hand-written container passed in at launch. UI tests launch with a flag that swaps in recorded data.
- Each screen has one `@Observable @MainActor` view model with an enum state.

## 5. Screens

**Search.** Searches as you type after a 300 ms pause and at least 2 letters; a new letter cancels the previous request. Rows show the name, region and country, plus the district when two rows would otherwise look the same. States: prompt, loading, no matches, error with Retry.

**Ranking.** The place, the date range, then four cards in ranked order. Each card shows rank, icon, name, week score with label, a 7-bar strip, and the best day with its reasons. Tapping a card expands its 7 days in place, each with date, score, label and reasons.

Notes on cards:
- Skiing: the ski area used and its height ("Mayrhofen Hippach, top 2,468 m"). When thin snow limits the score: "Little natural snow; check the resort".
- Surfing: the wind direction ("Wind from the NW"), and "Wind direction and shelter aren't scored".
- Unavailable surfing: "No surf here", muted.

**Uncertainty.** Bars for days 5-7 are lighter, with one line: "Days 5-7 are less certain: scores are typically about 10 points off." VoiceOver says "less certain" for those days. "Close call" appears above the cards when it applies.

Scores are guidance, not safety advice; the ranking screen says so once at the bottom, beside the Open-Meteo and OpenSkiData credits. Units are metric.

Accessibility: each bar reads as "Friday, 82, Great", cards announce expanded or collapsed, text scales with Dynamic Type, and colour never carries meaning alone.

## 6. Checking it works

- **Core tests (`swift test`):** band edges, every limit, each scorer on hand-built days, missing values, week score, ties, labels at 74.5 and 75, a recorded week in which the clocks change, and decoding recorded responses (coastal, inland, ski area, ICON storms, no matches, missing region), the snow-jump repair on the real Mayrhofen response, and the ski-area pick for 11 ski towns and for London and Madrid.
- **Cross-check:** the Swift scores must match a separate Python version on the same recorded days. The existing `score.py` predates the ski-area and ICON changes, so it is updated to the final rules first.
- **View-model tests:** short queries, cancellation, late results, partial failures, failed and partly failed refreshes, retry.
- **UI smoke test:** launch, search, open a place, expand a card, using recorded data.
- **By hand:** run in the iOS 27.2 simulator with live data for an alpine, a coastal and an inland town. iOS 18 is compiled for but not run unless we install that simulator.
- **CI:** one GitHub Actions macOS job runs all tests. It first runs when the repo is pushed, at the end.

## 7. Known limits, stated in the README

How each was tested, and the fixes considered, are in `reports/Overcoming scoring limits.md`.

- **Skiing:** modelled snow can be 50 cm off and leaves out machine-made snow, so low resorts can score 0 while open. The gust limits were set and checked on the same winter, at eight European mountains; gusts stand in for lift closures.
- **Surfing:** ignores wind direction, shelter, tide and seabed. The wave bands were compared with reports from one US beach, with almost nothing above 1.5 m, and the overall score didn't tell clean from messy water there.
- **Outdoor:** checked against 10,290 days of visitor counts in 10 cities. It orders two days in the same week correctly 71% of the time, against 50% for guessing. Turnout is not enjoyment.
- **Storms:** at short range, about half of flags are right and about two thirds of thunder days are caught. Expect worse later in the week.
- **Later days:** six days ahead, outdoor and surf scores were about 11 points off and 31% changed label. The winning activity changed in 6% of weeks. Measured before the ski and storm changes.
- **Model changes:** exact km/h limits depend on Open-Meteo's current weather models and may need resetting.
