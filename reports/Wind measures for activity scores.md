# Score sustained wind, cap with gusts

**Your instinct is right: use option (c), sustained wind for the everyday score plus a gust-based cap.** The evidence is strongest for outdoor sightseeing, reasonable for skiing and thin for surfing. The cap matters more than the choice of measure. In the current draft, wind carries a weight of 0.15–0.2, so even hurricane-force wind can remove only 15–20 points, and an otherwise perfect day still scores 80–85. No sustained-only *weighted* rule can fix that. I recommend keeping the draft sustained bands for surfing and outdoor, tightening skiing slightly, and starting all three caps at a 50 km/h gust, with a different end point for each activity. Skiing has one important limit: a town forecast will miss most days when lifts close for wind, so the ski cap is a cheap backstop and not a lift-closure prediction. The breakpoints below lean on published figures; the scores attached to them are my judgement, because no source found validates a wind score against real behaviour or closures.

| Activity | Sustained wind sub-score (daily max, km/h) | Weight | Cap on the whole day's score (max gust, km/h) | Confidence |
|---|---|---|---|---|
| Skiing | 15 = 100, 40 = 0 (draft: 20 to 50) | 0.15 | 50 = no cap, 70 or more = 10 | Medium on the design, low on how often it helps |
| Surfing | 10 = 100, 40 = 0 (unchanged) | 0.2 | 50 = no cap, 80 or more = 10 | Medium on the band, low on the cap |
| Outdoor | 20 = 100, 50 = 0 (unchanged) | 0.2 | 50 = no cap, 90 or more = 10 | Medium to high |

Values between the points are linear. The final score is the lower of the weighted score and the cap.

## A weighted wind factor cannot veto a dangerous day

Sustained wind is the ordinary forecast wind speed. A gust is a short peak on top of it. By weather-service convention, sustained wind is a 10-minute average and a gust is a 3-second average ([WMO](https://old.wmo.int/extranet/pages/prog/www/IMOP/publications/CIMO-Guide/Prelim_2018_ed/8_I_5_en_MR_tc.pdf)). People feel sustained wind as general discomfort. Gusts knock them off balance, swing chairlifts and bring down branches.

Two decisions are bundled into your question: which wind to measure, and how much power to give it. A weight only nudges the score, while a cap limits it. The table applies both designs to real days from a live Open-Meteo call on 23 December 2026, assuming every non-wind factor is perfect ([Forecast API](https://api.open-meteo.com/v1/forecast); scores are my calculation).

| Day | Sustained / gust, km/h | Draft score | Proposed score |
|---|---|---|---|
| Outdoor, Wellington | 51 / 108 | 80 | **10** |
| Outdoor, Edinburgh | 34 / 71 | 91 | **53** |
| Surfing, Bondi | 40 / 78 | 80 | **16** |
| Surfing, Newquay | 35 / 60 | 83 | **70** |
| Skiing, St Anton | 30 / 58 | 95 | **64** |
| Outdoor, London | 27 / 54 | 95 | **91** |

The draft would label the first five days "Great" (75 or above). You could put the cap on sustained wind instead, and that would catch Wellington. It would miss days with modest sustained wind and strong gusts. **In London last winter, all 11 days with gusts of 60 km/h or more had sustained wind below 40, and 10 of them were below 30** (measured from Open-Meteo's [historical forecast API](https://historical-forecast-api.open-meteo.com/v1/forecast), November to March). That is the case for using gusts in the cap.

Gusts alone, option (b), would be worse. Comfort scales are not written in gusts, and Open-Meteo's gust method varies by location because it blends different weather models. The cap also has a limited effect on the weekly ranking. The draft averages an activity's best three days, so one capped day matters only if it would have been in that top three. It always matters for the daily strip and the "best day" pick.

## Outdoor sightseeing gives the clearest support for both parts

**Sustained wind describes how pleasant walking is.** On the Beaufort scale, umbrellas become difficult at 41–51 km/h and walking into the wind becomes inconvenient at 52–62 ([Hong Kong Observatory](https://www.hko.gov.hk/en/education/weather/wind-and-pressure/00112a-Beaufort_Land_Sea_Criterion.html)). The Holiday Climate Index, a published tourism score, rates wind 8 out of 10 at 20–29 km/h, 6 at 30–39, 3 at 40–49 and 0 from 50 ([Scott et al. 2016](https://www.mdpi.com/2073-4433/7/6/80)). Your draft band gives 83, 50 and 17 at the middle of the first three ranges. At a 0.2 weight, those gaps are worth under three points, so the band can stay.

**Gusts decide when places close.** Oxburgh Estate in Norfolk shuts its parkland at forecast gusts of 64 km/h and the whole site at 72 ([National Trust](https://www.nationaltrust.org.uk/visit/norfolk/oxburgh-estate/high-wind-policy)). Inner Temple Garden in London closes at 61 ([Inner Temple](https://www.innertemple.org.uk/wp-content/uploads/2026/08/Inner-Temple-Wind-Policy.pdf)). Germany's lowest wind warning starts above 50 km/h gusts and its severe-gust tier at 90 ([DWD](https://www.dwd.de/DE/wetter/warnungen_aktuell/kriterien/warnkriterien.html)). The US high wind warning starts at 93 km/h gusts ([NWS](https://www.weather.gov/mhx/NonThunderstormWindHazards)).

Those figures set the cap's start at 50 and end at 90. A 64 km/h gust limits the day to about 69 and a 72 km/h gust to about 51. I kept the slope gradual for two reasons. The closure evidence is mostly for English parks and gardens, where falling branches are the risk, and streets and museums stay open. Forecasts can also overshoot: in a small sample of seven Hampstead Heath events, forecast gusts exceeded actual gusts every time ([City of London Corporation](https://democracy.cityoflondon.gov.uk/documents/s218480/Appendix%201%20-%20Tables%20on%20wind%20speed%20threshold%20closures.pdf)).

## Skiing needs a gust cap that will rarely fire

Wind affects a ski day in two ways. The first is gradual: dry snow starts to blow at about 14 km/h, and sustained 40 km/h is "very unpleasant" ([University of British Columbia](https://www.eoas.ubc.ca/courses/atsc113/snow/met_concepts/06-met_concepts/06f-winds-exposed/)). This supports a 15-to-40 band. The change from the draft is worth at most five points.

The second is sudden: lifts stop. Palisades Tahoe says most operating decisions rest on chair swing, which gusts make worse ([Palisades Tahoe](https://blog.palisadestahoe.com/?p=1543)). There is no universal limit. Mt. Ashland expects some closures at forecast gusts of 72 km/h and near-certain full closure at 89 ([Mt. Ashland](https://www.mtashland.com/?p=61595)), while Monarch's equivalents are 97 and 113 ([Monarch](https://skimonarch.com/wind-hold/)). Many other published limits do not say whether they mean sustained wind or gusts. OpenSnow, a ski forecaster, uses both measures for its wind tiers and gusts alone for its lift-closure alert at 72 km/h ([OpenSnow tiers](https://support.opensnow.com/faq/how-to-read-the-weather-tab), [alerts](https://support.opensnow.com/faq/how-to-read-daily-forecast-alerts)). That is a direct precedent for option (c), but for mountain locations and not for towns.

### The Swiss measurements and Open-Meteo counts answer different questions

The research notes appear to disagree. Swiss station measurements suggest capping from a town gust of about 45–50 km/h. Open-Meteo data shows Alpine towns rarely reach that level. Both can be true.

**The Swiss data says what a strong town gust means.** Across four pairs of town and high-mountain stations, when the town's peak gust was 40–50 km/h, the high station exceeded 60 on 48–83% of days. At 50–60 in town, it did so on 83–100% of days (our calculation from [MeteoSwiss data](https://data.geo.admin.ch/api/stac/v1/collections/ch.meteoschweiz.ogd-smn), about 720 winter days per pair, with some small groups). Town gusts also tracked mountain gusts better than town sustained wind did at all four pairs.

**The Open-Meteo data says how often the app will see one.** These counts cover 151 days last winter and are model values, not observations ([historical forecast API](https://historical-forecast-api.open-meteo.com/v1/forecast)).

| Town | Days with gust 50+ (sustained under 50) | Days with gust 60+ | Days with gust 70+ (sustained under 50) |
|---|---|---|---|
| Chamonix | 7 | 1 | 0 |
| St Anton | 2 | 0 | 0 |
| Zermatt | 1 | 0 | 0 |
| Whistler village | 30 | 10 | 4 |

So the cap is **informative when it fires but misses most windy mountain days**. The high stations exceeded 60 km/h on 17–43% of winter days, often while the town was fairly calm. At the Engelberg–Titlis pair, even a perfect town reading with a 40 km/h trigger would have missed more than half of them (my calculation from the notes' day counts). For comparison, Open-Meteo's own values for the Aiguille du Midi summit above Chamonix show 94 days at 60+, against one in the town.

My resolution is to start at 50, not 60, because a 60 km/h start would almost never act in the Alpine towns. I would not go lower to force more triggers. At town gusts of 30–40, the high station exceeded 60 on only 28–53% of days, so a cap there would often punish good days. We have no Open-Meteo counts for 40 or 45. The end point of 70 is judgement: it is close to the 72 km/h mountain-level alerts, and a town that windy probably has much stronger wind above it.

The cap still earns its place because outdoor and surfing need the same mechanism, so skiing costs one extra line of values. If skiing were the only activity, I would call it optional. Three things remain unknown: whether Open-Meteo's town gusts match station readings in these valleys, how a 60 km/h gust at an exposed peak maps to actual closures, and how typical last winter was. The ski card should say something like "Town-level wind. Lifts higher up may be affected."

Requesting a summit elevation is not an easy fix. The app does not know where the slopes are, and Open-Meteo does not height-correct wind ([maintainer comment](https://github.com/open-meteo/open-meteo/issues/1868#issuecomment-4563343848)).

## Surfing depends on sustained wind, and its cap is mostly judgement

Surfers care about wind because it shapes the wave face. Wind blowing from sea to land (onshore) makes waves crumbly, while wind from land to sea (offshore) holds them up. Your app cannot tell which is which, and that is a bigger error than the choice between sustained wind and gusts.

Surf guides broadly agree that under about 9 km/h is glassy in any direction ([Lazy Surfer](https://lazysurfer.app/guides/how-to-read-a-surf-forecast.html)) and about 19 is usually still fine ([Surf Learner](https://surflearner.com/wind-for-surfing-explained/)). Onshore wind ruins most spots somewhere around 19–28, while offshore stays good to about 28 ([WindUp](https://www.windup.live/blog/wind-speed-for-surfing/)). These are blogs that may repeat each other, and most do not say which wind they mean. I read them as sustained. The notes' author read these pages through a summarising tool, so check wording before quoting it. **Your draft band already matches a fair compromise**, giving 70 at 19 km/h, 40 at 28 and 10 at 37, so leave it alone.

Support for a cap exists, but not for a gust number. Surf-Forecast gives zero stars for "very strong winds in any direction", with no threshold and no mention of gusts ([Surf-Forecast](https://www.surf-forecast.com/pages/faq)). The only explicit surf-school gust limit found, cancelling beginners above 37 km/h, comes from one promotional article ([Boston Surf Adventures](https://agents.bostonsurfadventures.com/the-offshore-wind-safety-audit-verifying-a-surf-school-s-dri)).

The surf notes suggested starting the cap at 40. I disagree, because **Open-Meteo's daily gust is typically about twice its daily sustained wind** on coasts (measured winter median 2.01). A 40 km/h gust therefore often means about 20 sustained, which guides call fine. Starting at 50 corresponds to roughly 25 sustained, inside the range where onshore wind ruins waves. Ending at 80 corresponds to roughly 40, where the sustained band reaches zero.

This cap will be active often. Last winter, gusts reached 60 km/h, where the cap is 70, on 47 of 151 days in Newquay, 40 in Biarritz and 36 in Ericeira. Gusts add little new information at some coasts: the correlation with sustained wind was 0.97–0.99 at Newquay, Ericeira and Wellington, though 0.92 at Biarritz (full year). For surfing, the benefit comes from having a cap at all; one based on sustained wind would work nearly as well at those three. Using gusts simply keeps one mechanism for all activities.

A high surf score must not read as a safety rating. Moderate offshore wind can carry surfers out to sea, and the app cannot detect it.

## Two data problems have small fixes

**Night-time wind can trigger the cap.** Open-Meteo's daily maximum covers all 24 hours ([docs](https://open-meteo.com/en/docs)). Last winter, 5 of London's 11 days with 60+ gusts had none between 08:00 and 18:00. The same was true of 12 of 26 in Chicago and 10 of 47 in Newquay. A cap makes that error costly, so I recommend requesting hourly wind and gusts and taking the 08:00–18:00 maximum. The draft already reduces hourly snow depth to a daily value, so this extends existing code. The counts in this report use full-day maxima, so a daytime cap would fire less often. If time runs short, use the daily fields and label the reason "Windiest point of the day, including overnight".

Daytime hours do not solve surfing's sea-breeze problem. At Monterey Bay, wind rises from about 9 km/h in the early morning to 29 at 1:30 pm (NOAA, seen only as a [search snippet](https://montereybay.noaa.gov/sitechar/clim2.html); the page is now gone). A clean dawn can still be scored on its windy afternoon. A note in the app is enough for this project.

**The GFS model can report gusts below sustained wind**, which is physically inconsistent. Open-Meteo's maintainer confirms this and leaves it uncorrected ([issue 409](https://github.com/open-meteo/open-meteo/issues/409#issuecomment-1945722457)). In the live check, Chicago on 29 December showed 21 km/h sustained and a 10 km/h gust. Use `max(sustained, gust)` as the cap's input, and use sustained wind if the gust is missing. This prevents nonsense values but does not repair a gust forecast that is simply too low.

Forecast error is a further reason to slope the caps. For days 4–6, gust forecasts differed from the latest model run by roughly 18–47% on average across five places ([previous runs API](https://previous-runs-api.open-meteo.com/v1/forecast)). A hard cut-off would make scores jump as the forecast updates.

## Conclusion

The design reduces to one rule: sustained wind says how pleasant the day is, and gusts say how good it is allowed to be. In code, each cap can reuse the draft's existing piecewise-linear band, so the addition is one shared function, three pairs of numbers and one new reason such as "Gusts to 72 km/h".

The remaining weaknesses are about location, not wind measures: skiing is scored in the valley and surfing without knowing which way the beach faces. Stating both limits in the app and README will do more for credibility than further tuning. The most useful next check is to compare Open-Meteo's town gusts with MeteoSwiss readings for the same days, which would show whether the ski cap's 50 km/h start is set correctly.
