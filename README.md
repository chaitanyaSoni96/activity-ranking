# Activity Ranking

An iOS app that ranks how well the next 7 days in a city or town suit skiing, surfing, outdoor sightseeing and indoor sightseeing, using [Open-Meteo](https://open-meteo.com).

Search for a place and you get four cards, best first. Each has a score out of 100 for the week, a bar for each day, and the reasons behind the best day. Tap a card to see all 7 days.

## Run it

You need Xcode 27.2 with an iOS 27.2 simulator, and [Homebrew](https://brew.sh). There are no API keys.

```sh
brew install mise
mise trust && mise install          # installs the pinned Tuist
mise exec -- tuist generate         # creates the Xcode project and opens it
```

Pick an iPhone simulator and press Run. If a command says it can't find Xcode, run `export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer` first.

**Tests:** Cmd-U in Xcode runs the view-model tests and a UI smoke test. The scoring core needs no simulator:

```sh
swift test --package-path ActivityCore
```

The app targets iOS 18, but has only been run on iOS 27.2.

## How scoring works

Each day's score is a weighted average of a few weather factors. Limits then cap it, because an average can hide a dangerous day: gusts of 80 km/h hold outdoor sightseeing to 10, however sunny it is.

| Activity | Factors | What caps the day |
|---|---|---|
| Skiing | snow depth, temperature, fresh snow, wind, sun | thin snow, gusts |
| Surfing | wave height, wave period, wind | flat or huge seas, short chop, strong wind, storms |
| Outdoor | rain, temperature, sun, wind | gusts, storms, extreme heat or cold |
| Indoor | the reverse of outdoor, never below 40 | |

A week's score is the average of its best 3 days, or of all 7 for indoor. The exact numbers are in the [design](docs/superpowers/specs/2026-12-18-activity-ranking-design.md#3-scoring).

## Assumptions

- "Rank" means ordering the four activities for the week, with each day's score shown too.
- One bad day shouldn't sink a good week, so the best 3 days count. Indoor is the fallback, so all 7 count.
- Skiers go to the slopes, not the town. The app scores the best ski area within 25 km, at its top height, from a bundled [OpenSkiData](https://openskidata.org) list.
- Surfing needs wave data, which the Forecast API lacks, so the app also uses Open-Meteo's Marine API.
- Daytime is what matters: wind, rain, waves and storms count from 08:00 to 18:00 at the place.
- Missing data gives no score rather than a zero. If the ski or wave request fails, only that activity is affected. If the storm request fails, the app uses the town forecast instead, which catches fewer storms, and says so. If a refresh fails, the earlier ranking stays, with a note.

## Known limits

- **Skiing:** modelled snow can be 50 cm off and leaves out machine-made snow, so a low resort can score 0 while it's open. Gusts stand in for lift closures, checked at eight European mountains over one winter.
- **Surfing:** ignores wind direction, shelter, tide and seabed. At the one beach with usable surf reports, the score didn't tell clean from messy water.
- **Outdoor:** compared with 10,290 days of visitor counts in 10 cities, it puts two days of the same week in the right order 71% of the time (guessing gets 50%). Turnout isn't the same as enjoyment. The heat and cold limits come from official warning levels, not visitor counts, and don't adjust for what locals are used to.
- **Storms:** about half of the warnings are right, and about two thirds of thunder days are caught. Expect worse later in the week.
- **Later days:** six days ahead, outdoor and surf scores were about 11 points off, measured before the final ski and storm rules. The app draws days 5-7 lighter and says so.
- **Weather models:** the km/h limits were set against Open-Meteo's current models and may need resetting when those change.
- **Clock changes:** Open-Meteo uses one UTC offset per response, so in a week when the clocks change, later days are read an hour off.

[This report](reports/Overcoming%20scoring%20limits.md) covers how each was measured and which fixes were tried. Scores are guidance, not safety advice.

## Code

`ActivityCore` is a Swift package with the API client, scoring and ranking. It can't depend on app code, and its tests run in seconds without a simulator. `App` is a thin SwiftUI layer with one observable view model per screen. There are no third-party runtime dependencies.

## How this was built

I made the decisions; Claude Code did the research, wrote the code and ran the checks. To follow the thinking:

1. [Decision log](docs/decisions.md): each choice, who made it, what else was considered, and corrections
2. [Design](docs/superpowers/specs/2026-12-18-activity-ranking-design.md) and [build plan](docs/superpowers/plans/2026-12-24-activity-ranking.md)
3. [Reports](reports) and [research notes](research_notes), with the scripts and results behind the scoring

I started with a hunch about wind (sustained speed plus a gust limit) but no expertise in skiing or surfing, so the rules were tested on a year of weather against visitor counts, official warnings, mountain stations and wave data before any app code was written.

How the result was checked:

- **Two implementations.** [A Python scorer](scripts/reference_score.py) written separately from the Swift must match it to within 0.01 on recorded responses for four places.
- **Breaking it on purpose.** An independent AI reviewer made 21 small breaks in the core, and 12 got past the tests. Tests were added for those, and all 21 are now caught.
- **Live data.** On 25 December, all 88 day and week scores the app showed for Mayrhofen, Newquay, London and Sydney matched the Python scorer on the same forecasts.
- **Bad data.** Open-Meteo switches models mid-week, and snow depth can jump 30 cm with no snowfall. The app corrects this, and a test covers it using a real response.

The commits follow the build plan step by step, but were often made in batches after several steps were finished, so their times don't show how long each took.

## Next steps

Favourites, current location, an offline cache, settings and units, scoring swell and wind direction, snowmaking, lift status, widgets, iPad layouts and translations.

## Data

Weather by [Open-Meteo.com](https://open-meteo.com) (CC BY 4.0). Ski areas from OpenSkiData / [OpenSkiMap.org](https://openskimap.org), © OpenStreetMap contributors ([ODbL](ActivityCore/Sources/ActivityCore/SkiAreas/Resources/LICENSE-ski_areas.txt)), Skimap.org, Who's On First, © Mapterhorn.
