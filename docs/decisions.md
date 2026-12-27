# Decision log

Each entry gives the choice, who made it, the options and why. "User" means the user chose it from options the AI presented.

## 2026-12-24

| # | Decision | Choice | Who | Other options | Why |
|---|---|---|---|---|---|
| 1 | Ranking shape | Rank the 4 activities for the week, each with a 7-day strip and best day | User (reconfirmed) | Rank days per activity; rank activities per day | Most literal reading of the brief |
| 2 | Surf data | Add the Open-Meteo Marine API | User (reconfirmed) | Only the brief's two APIs | The Forecast API has no wave data |
| 3 | Week score | Mean of best 3 days; all 7 for indoor | User (reconfirmed) | One rule for all | One storm shouldn't sink a good week; indoor is the fallback |
| 4 | Indoor score | 40 + 0.6 x (100 - outdoor) | User (reconfirmed) | - | Better when outside is bad, never terrible |
| 5 | Scoring method | Rule-based, with visible reasons | User (reconfirmed) | - | Transparent and testable |
| 6 | Ski elevation | Town elevation, shown on the card | User (reconfirmed) | Fixed offset above town | We don't know where the slopes are |
| 7 | Code structure | `ActivityCore` Swift package plus thin SwiftUI app | User | Single app target | Fast tests; the build enforces the boundary |
| 8 | Project file | Tuist, generated project gitignored | User (AI recommended committing `.xcodeproj`) | Commit `.xcodeproj`; Tuist with project committed | User's preference; reviewers will need Tuist, so the README must cover it |
| 9 | Minimum iOS | iOS 18 | User (AI recommended 17) | 17; 26 | User's preference |
| 10 | Outdoor wind | Sustained wind as a small factor, plus a gust gate: no limit at 50 km/h, max score 10 at 80 | User | Gate 50 to 90; no gate | See below |
| 11 | Ski wind | Towns at 900 m or higher: gate on 700 hPa (about 3,000 m) wind, no limit at 50 km/h, max score 10 at 70. Lower towns: the town gust gate | User | Town gust gate only; no gate | See below |
| 12 | Surf wind | Sustained wind gate: no limit at 25 km/h, max score 10 at 45 | User | Gust gate 50 to 80; weight only | See below |
| 13 | Wind hours | Maximum over 08:00-18:00 local time | User | Full-day maximum | Closer match to surf conditions; night storms shouldn't spoil a calm day |

### How the wind decisions (10-13) were reached

1. The AI recommended sustained wind only. The user leaned towards sustained wind plus a gust gate and asked for research.
2. The research supported a gust gate for all three activities (`reports/Wind measures for activity scores.md`).
3. The user asked for a data-driven check instead of accepting it. A year of data (`reports/Wind data study.md`) supported the gust gate for outdoor only. It showed that a town gust gate would miss 94% of dangerous ski days, and that gusts add nothing for surfing.
4. The gates' end points are judgement guided by that data, not measured optimums. The 900 m limit is judgement too: the 3,000 m wind was tested only for towns at about 1,000-1,800 m.

## 2026-12-24, second round

| # | Decision | Choice | Who | Other options | Why |
|---|---|---|---|---|---|
| 14 | Short wind chop | Cap surf at 25 when the wave period is under 6 s | User | Under 5 s; treat as no surf | Separates lakes (94-100% of days) from ocean beaches (0-5%) |
| 15 | Outdoor weights | Rain 40%, wind 10%, temperature 25%, sunshine 25% (last two still under review) | User | Draft: rain 30%, wind 20% | Rain cut visitor numbers 16-36%; ordinary wind barely changed them |
| 16 | Thunderstorms | Open: find a better signal than weather codes 95-99 | User (AI recommended keeping the cap) | Cap at 20 and 10; drop the rule | The codes almost never appear in US forecasts |
| 17 | Remaining bands | Research and data before any code | User (AI recommended draft values plus a later tuning pass) | Tuning pass; keep the draft | User wants evidence behind every factor |

## 2026-12-24, final scoring rules

All chosen by the user from options the AI presented, after the evidence in `reports/Wind data study.md` and `research_notes/Other scoring bands/`. These replace decision 14's 6 s limit and close 15-17.

Bands are linear between points. Hourly inputs use 08:00-18:00 local time. A limit caps the whole day's score; the lowest limit wins.

| # | Activity | Factors (weight) | Limits on the day |
|---|---|---|---|
| 18 | Surfing | Daytime mean wave height, m (0.5): (0.3,0) (0.6,60) (1,100) (2,100) (3,50) (4,20) (5,0). Daytime mean period, s (0.3): (5,0) (8,60) (11,100). Max sustained wind, km/h (0.2): (10,100) (40,0) | The wave height score itself; 25 if the period is under 5.5 s; wind (25,100) (45,10); 30 if a storm is flagged |
| 19 | Skiing | Town snow depth, m (0.35): (0.05,0) (0.3,60) (0.5,85) (0.7,100). Fresh snow, cm (0.15): (0,60) (10,100) (20,100) (40,60). Daily max temperature, C (0.2): (-30,0) (-20,30) (-10,100) (3,100) (10,30) (15,0). Max sustained wind, km/h (0.15): (15,100) (40,0). Sunshine, h (0.15): (0,30) (5,100) | Snow depth (0.05,0) (0.15,100); wind as in decision 11 |
| 20 | Outdoor | Rain, mm (0.40): (0,100) (1,85) (5,40) (10,0). Daily max temperature, C (0.35): (-10,0) (10,40) (15,60) (20,90) (24,100) (30,70) (35,0). Sunshine as a share of daylight (0.15): (0,10) (0.8,100). Max sustained wind, km/h (0.10): (20,100) (50,0) | Gusts (50,100) (80,10); 50 if a storm is flagged |
| 21 | Storm flag | Weather code 95-99, or CAPE of 500+ J/kg in an hour with rain, between 08:00 and 18:00 | - |

Known weaknesses, accepted:
- **Corrected later the same day.** The user was told the new outdoor bands predict visitor numbers no better than the draft. That test was faulty: the AI removed season from the visitor numbers but not from the scores. Tested fairly on 10,290 days in 10 cities, the new bands do slightly better (0.618 against 0.600) and win in 9 of 10 cities. See `reports/Overcoming scoring limits.md`.
- Skiing scores 0 when the town has little snow, even if higher slopes are open. The card must say the score reflects snow in town.
- The surf bands were not tested against observed surf quality, and ignore wind direction and shelter.
- The storm flag misses about 60% of thunder days and is wrong about half the time, hence the soft limits.

Rejected on evidence: limiting an outdoor day by its rain or temperature score (the AI's idea). It made scores match visitor numbers less well in all three cities. That used the same faulty test, but similar rules also lost in the corrected one.

## 2026-12-24, the app

| # | Decision | Choice | Who | Other options |
|---|---|---|---|---|
| 22 | Screens | Search, then ranking with expandable cards | User (AI recommended a third day-list screen) | Three screens |
| 23 | Behaviour | Great/Good/Fair/Poor at 75/50/25; today plus 6 days in local time; tie order ski, surf, outdoor, indoor; metric; as-you-type search; partial result if Marine fails; accessible | User | Device units; start tomorrow |
| 24 | Engineering | Swift 6 strict concurrency, URLSession, no third-party libraries, Swift Testing, hand-written dependencies, `@Observable` view models | User | TCA; Swift 5 mode |
| 25 | Tests and CI | Core, view-model and one UI test; one macOS GitHub Actions job | User | No UI test; no CI |
| 26 | Tuist setup | mise with a pinned version | User | Homebrew, unpinned |
| 27 | Process trail | Commit log, design, plan, reports and notes; no AI transcript; `HANDOFF.md` left out | User | Include transcript; essentials only |
| 28 | Left out | Everything in design section 1 | User | Add recent searches |
| 29 | GitHub repo | Create it publicly at the end, after the user reviews | User | Private first; public now |

## 2026-12-24, overcoming the known limits

The user paused approval of the design and asked for research into its known limits. Evidence: `reports/Overcoming scoring limits.md`.

| # | Decision | Choice | Who | Other options | Why |
|---|---|---|---|---|---|
| 30 | Ski location | Score the best ski area within 25 km, from a bundled OpenSkiData list, at its top height. Gust limit (60,100) (85,10). Replaces 6, 11 and the ski part of 28 | User | Add a snowmaking floor; keep town snow | Days scoring 0 fell from 61% to 0% at Mayrhofen, 44% to 31% at Kitzbuehel, 36% to 19% at Saalbach. Gusts at height beat 3,000 m wind on low mountains |
| 31 | Later days | Lighter bars and a note for days 5-7; "Close call" within 5 points | User | Note only; README only | Scores drift about 11 points six days ahead, but the winner rarely changes |
| 32 | Storm model | ICON: weather code, or CAPE of 1000+ with rain. Limits stay at 50 and 30. Replaces 21 | User | Outdoor limit 49; keep the old flag | On eight fresh cities, correct flags rose from 41% to 50%; storms caught slipped from 70% to 67% |
| 33 | Surf wind direction | Show it, don't score it | User | Score it; leave it out | Scoring it did not improve the overall score at the one beach tested |
| 34 | Design | Approved, including the AI's small calls on snow jumps, missing data, storm backup, reasons and wording | User | - | - |
| 35 | Build process | The user reviews the plan, then the AI builds it straight through, stopping for decisions | User | Check in after each stage; skip the plan review | - |
| 36 | Build plan | Approved: 16 steps, scoring core first | User | Show a screen sooner; trim it first | - |

## 2026-12-25, found while building

- **One retry added (AI, for the user to review).** On a live run the Mayrhofen ski request failed, so the app's top activity went missing. A request is now tried a second time if the connection drops or the server fails. Being offline is not retried.
- **Say when storm data is missing (settled on 27 December, decision 39).** On another live run the ICON request appears to have failed twice. The app fell back to the town forecast, as designed, and showed Newquay surfing at 61 for a day that ICON's storm forecast limits to 30, with nothing on screen to say so.
- **Dates checked across time zones.** With the Mac at 25 December in India, Mayrhofen, Newquay and London started on the 24th and Sydney on the 25th.

**From an independent code review (a fresh AI reviewer that hadn't seen the reasoning).** Its claims were checked before anything was changed.

- **Fixed: polar night.** Tromsø had no sightseeing scores because daylight was zero. No daylight now counts as no sun. The Python version had the same mistake, so the cross-check missed it: two versions written from the same rules can share a blind spot.
- **Fixed: slow requests.** The wait per try is now 6 seconds, so a stalled request holds the screen for about 12 seconds at most.
- **Fixed: weak tests.** The ski-area test now names the expected area, and the wind direction shown for surfing is tested.
- **Accepted as a known limit: clock changes.** Open-Meteo uses one UTC offset per response, so days after a change are read an hour off.
- **Failed refresh (settled on 27 December, decision 39).** If a refresh failed, the old ranking stayed with no message.

## 2026-12-27, a second independent review

The user asked for a review of the finished app. A fresh AI reviewer checked it against the design, and its main claims were checked again before the user decided what to do.

| # | Decision | Choice | Who | Other options | Why |
|---|---|---|---|---|---|
| 37 | Extreme heat and cold | Limit outdoor sightseeing by the day's high: no limit from -10 to 35 C, sloping to 10 at 42 C and at -25 C | User, after seeing before and after scores | Only document it; start the cold limit at -15 C; reach 10 at 40 C and -20 C | A dry, calm, sunny day scored 65 at any temperature, so Marble Bar at 43-45 C ranked outdoor first |
| 38 | Review findings | Fix all of them | User | Only the main ones; correct the documents only | - |
| 39 | Missing data | Say when the storm forecast didn't load. Say when a refresh failed, and keep the earlier ranking if a refresh brings back less than is shown. "No sun" replaces "Sunny 0% of daylight" | User | Storm message only; neither | The app shouldn't look surer than its data |

**Heat and cold evidence.** Earlier research rejected limiting a day by its temperature score, but it only covered mild climates, and this limit does nothing between -10 and 35 C.

- Spain's [warning thresholds](https://www.aemet.es/documentos/es/eltiempo/prediccion/avisos/plan_meteoalerta/METEOALERTA_ANX1_Umbrales_y_niveles_de_aviso.pdf) have medians of 36 C (yellow), 39 C (orange) and 42 C (red) across 173 zones.
- India [declares a heat wave](https://internal.imd.gov.in/section/nhac/dynamic/FAQ_heat_wave.pdf) at 45 C whatever is normal locally. [Finland](https://en.ilmatieteenlaitos.fi/warnings-on-hot-and-cold-weather) is stricter: its red heat warning starts at 35 C.
- Finland's yellow cold warnings start at -20 C in the south and -30 C in the north.

| Place | Daily highs | Outdoor | Indoor | Days outdoor is "Good" or better |
|---|---|---|---|---|
| Marble Bar, 7 days from 27 December | 43 to 45 C | 65 to 10 | 62 to 94 | 7 to 0 of 7 |
| Yakutsk, same week | -42 to -37 C | 61 to 10 | 65 to 94 | 7 to 0 of 7 |
| Harbin, same week | -20 to -6 C | 65 to 65 | 63 to 66 | 7 to 6 of 7 |
| Phoenix, July 2026 | 34 to 47 C | 65 to 62 | 62 to 86 | 31 to 6 of 31 |
| Delhi, 10 May to 10 June 2026 | 33 to 44 C | 67 to 67 | 62 to 81 | 30 to 8 of 32 |
| Seville, 15 July to 15 August 2026 | 33 to 41 C | 70 to 70 | 61 to 67 | 32 to 22 of 32 |
| Winnipeg, 10 January to 10 February 2026 | -26 to 4 C | 68 to 68 | 64 to 68 | 30 to 25 of 32 |

Scores are before and after the limit, without the storm rule. Outdoor is the best 3 days and indoor the average of all days in the period.

What was fixed:

- **Search:** airports, islands and mountain ranges are gone, and towns that would look the same show their district. "Zermatt" used to list a heliport as a second, identical row.
- **UI test:** it failed if the repo was cloned into a folder with a space in its path.
- **A false claim:** the design and plan said a clock-change week was tested, and it wasn't. A recorded London week now covers it.
- **Test gaps:** the reviewer made 21 small breaks and 12 got past the tests. All 21 are now caught. Of four more breaks in the new code, one got through until a test was added.
- **Rain:** a day with an hour of rain data missing gets no score. Before, the missing hour counted as dry.
- **Light mode:** bars now have at least 4:1 contrast with their track, and supporting text about 6:1, up from about 3.4:1 (calculated from the colour values).
