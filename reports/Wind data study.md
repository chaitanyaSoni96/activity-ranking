# What a year of data says about scoring wind

Data: 24 Dec 2025 to 22 Dec 2026, daytime (08:00-18:00) maxima unless stated. Follows "Wind measures for activity scores" and overrides its gate values where they differ. Scripts and full output: `research_notes/Wind data study/`.

## Method

Wind was compared with outcomes that are not the forecast itself wherever open data existed.

| Activity | Places | Outcome compared |
|---|---|---|
| Outdoor | Zurich, Melbourne (pedestrian counters), Seattle (Fremont Bridge bike counter) | Visitors versus expected for that weekday, month, temperature, rain and sun |
| Danger | Seattle, Chicago, New York, Truckee, Santa Cruz | US National Weather Service wind advisories and high wind warnings |
| Skiing | Davos/Weissfluhjoch, Zermatt/Gornergrat, Engelberg/Titlis | Measured mountaintop gusts; 72 km/h or more counted as dangerous (Mt. Ashland and OpenSnow use this level for likely lift closures) |
| Surfing | Newquay, Biarritz, Santa Cruz, Bondi | Share of wave energy that is wind chop rather than swell (Open-Meteo Marine model) |

## Findings

**Outdoor: wind barely changes how many people go out, but gusts signal danger.**
- Adding wind improved the visitor prediction by about 1% or less in every city. Days with 60-70 km/h gusts had about 5% fewer visitors in Zurich (3 days) and Melbourne (18 days). Days with 5 mm or more of rain had 16-36% fewer.
- Official warnings (36 warning days in 1,820 city-days) followed gusts slightly better than sustained wind in all five cities. Sustained wind was below 40 km/h on 31 of the 36.

| Gust, km/h | under 40 | 40-50 | 50-60 | 60-70 | 70-80 | 80+ |
|---|---|---|---|---|---|---|
| Days with an official warning | 0% | 2% | 9% | 24% | 69% | 67% (6 days) |

**Skiing: town wind is a weak signal; forecast wind at about 3,000 m (700 hPa) is a strong one.**

| Correlation with measured mountaintop gust | Town sustained | Town gust | 3,000 m wind |
|---|---|---|---|
| Davos | 0.50 | 0.57 | 0.80 |
| Zermatt | 0.65 | 0.71 | 0.81 |
| Engelberg | 0.62 | 0.67 | 0.90 |

- 67 of 509 ski-season days were dangerous. A town gust of 50+ flagged 5 days and caught 6% of them. 3,000 m wind of 50+ flagged 78 days and caught 70%.
- Share of dangerous days by 3,000 m wind: 14% at 40-50 km/h, 27% at 50-60, 73% at 60-70, 100% at 70+ (19 days).

**Surfing: gusts add nothing useful.** Correlation with chop, sustained versus gust: Newquay 0.71/0.72, Biarritz 0.78/0.74, Santa Cruz 0.36/0.30, Bondi 0.82/0.77. Median chop share was near zero below 20 km/h sustained, 17% at 25-30 and about 31% above 30. At 25-30 km/h it was 27% onshore and 15% offshore.

**Hours:** daytime maxima matched surf chop better than full-day maxima at all four beaches. For visitors and warnings the difference was small and mixed.

## Limits

- One year. High-wind groups are small.
- Visitor counts include commuters and measure turnout, not enjoyment. Twenty outlier days, nearly all holidays or events, were removed; none looked like a wind closure.
- NWS advisories are partly defined by wind speed, so agreement with wind is expected. The comparison between gust and sustained is the useful part.
- Mountaintop gusts are a stand-in for lift closures. No open lift-status history was found or searched for in depth.
- Chop share comes from a wave model driven by wind, so it is not independent evidence. Beach directions are approximate.
- Weather values are archived short-range forecasts. Accuracy of 3,000 m wind several days ahead is untested, because the previous-runs API does not offer it.
- 3,000 m wind was tested only for towns at about 1,000-1,800 m. It would over-penalise low resorts: Niseko showed 66-106 km/h on all 7 days of the live check.

## Follow-up checks: lake chop and thunderstorms

**A 6-second wave period separates lakes from ocean coasts.** The daily maximum period was under 6 s on 94-100% of days at Chicago, Toronto and Cleveland, and on 0-5% at Newquay, Biarritz, Santa Cruz and Bondi. Without a cap, the lakes would score 50 or more on 134-158 such days, assuming calm wind. The Mediterranean falls in between: Barcelona 67%, Tel Aviv 32%. People do surf there, so "not available" would be wrong for them.

**Thunderstorm codes (95-99) are unreliable in the US.** They appeared in daytime forecasts on 2 of 1,820 US city-days. Severe thunderstorm or tornado warnings (at any hour) were issued on 39 days, and only 1 matched. In Zurich (6 storm days) and Melbourne (10), visitor numbers on storm days were no lower than their rain and sun already explained.

## A better thunderstorm signal

Forecast signals were compared with thunder actually reported by airport weather stations between 08:00 and 18:00: 114 thunder days in 1,571. Chicago, New York and Seattle cover the full year. Miami (183 days), Zurich and Barcelona (123 each) and Melbourne (52) are partial, because the archive limited downloads. Sydney has no data.

| Signal | Days flagged | Flags that were right | Thunder days caught |
|---|---|---|---|
| Weather code 95-99 | 16 | 69% | 10% |
| CAPE of 200+ J/kg in an hour with rain | 111 | 41% | 40% |
| Weather code, or CAPE of 500+ in an hour with rain | 92 | 48% | 39% |
| CAPE of 500+ at any hour | 437 | 20% | 75% |

- **The codes work in Europe but not in the US.** They caught 10 of 27 thunder days in Zurich and Barcelona, with 10 of 11 flags right. In the four US cities they caught 1 of 84.
- **Combining both is the best balance**, but it still misses about 6 in 10 thunder days and is wrong about half the time. That supports a soft cap, not a hard one.
- An airport can miss thunder over the city, and these are short-range forecasts, so later days will be less accurate.

## Corrections

- **70-80 km/h gusts and US warnings:** the 69% above comes from 16 days in one year. Three earlier years gave 44%.
- **Storm flag:** on a larger sample of 14 cities, the combined flag caught 53% of thunder days with 44% of flags right.
- **3,000 m wind:** its accuracy several days ahead can be tested, and it fades: the correlation with measured gusts fell from 0.83 one day ahead to 0.50 at five.
- **Outdoor comparison in `result_score.txt`:** faulty, because season was removed from visitor numbers but not from scores.

Details are in `reports/Overcoming scoring limits.md`.
