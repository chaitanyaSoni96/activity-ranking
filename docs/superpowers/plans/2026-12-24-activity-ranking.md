# Activity Ranking: build plan

Status: approved by the user on 2026-12-24. Builds `docs/superpowers/specs/2026-12-18-activity-ranking-design.md`.

**How each step works:** write the tests first, then the code. A step is committed only when its check passes. If a check fails for a reason the design didn't foresee, that goes in `docs/decisions.md`, and anything that changes the design goes to the user first.

**Order:** the scoring core comes first because everything depends on it and it tests in seconds without a simulator. The ski-area list, storm model and uncertainty notes are built as separate pieces, so any of them can be dropped without undoing the rest.

## Part 1: the core (`ActivityCore`, no UI)

| # | Commit | What it contains | Check before committing |
|---|---|---|---|
| 1 | Reference scorer and recorded responses | Python version of the final rules, plus real API responses: Newquay, Mayrhofen town and ski area, London, Chicago storms, and place searches (many matches, none, missing region) | Python scores for the design's example days match hand calculations |
| 2 | Bands and weather model | `Band`, `Place`, `DayWeather`, `ActivityKind`, `DayScore` | Band edges, midpoints and out-of-range values |
| 3 | Outdoor and indoor scoring | Factors, gust and storm limits, reasons | Every limit; a missing input gives no score |
| 4 | Surf scoring | Wave height limit, chop limit, wind limit, storm limit, no-sea case | Flat sea and 6 m sea score 0; 5.4 s and 5.5 s periods differ |
| 5 | Ski scoring | Snow-depth ramp, gusts at height, mid-mountain temperature | Bare ground scores 0; ramp at 5, 10 and 15 cm |
| 6 | Week ranking | Best 3 or all 7 days, order, ties, labels, best day, close call | 74.5 rounds to "Great"; unavailable goes last; close call at 5 and 5.1 points |
| 7 | API client | Requests, decoding, 08:00-18:00 roll-up, gust and snow-jump repairs, storm fallback | Recorded responses decode; the Mayrhofen jump is removed; a clock-change day still works |
| 8 | Ski areas | Build script, bundled list with its ODbL notice, nearest-area pick | Finds an area for all 11 ski towns, none for London and Madrid |
| 9 | Cross-check | Swift scores compared with step 1 on the recorded weeks | Every day matches to within 0.01 points |

## Part 2: the app

| # | Commit | What it contains | Check before committing |
|---|---|---|---|
| 10 | Project setup | `.mise.toml` pinning Tuist 4.220.1, Tuist manifests, empty app linked to the core | `tuist generate` and a simulator build succeed from a clean clone |
| 11 | Search screen | View model and view: debounce, cancel, four states | View-model tests with a fake client |
| 12 | Ranking screen | Parallel loading, ranked cards that expand, day bars, partial failures, notes, close call, credits | View-model tests for each failure case; screenshots reviewed |
| 13 | Accessibility and UI test | VoiceOver labels, largest text size, light and dark; one smoke test on recorded data | UI test passes; screenshots at the largest text size |

## Part 3: finish

| # | Commit | What it contains | Check before committing |
|---|---|---|---|
| 14 | Live check | Fixes from running Mayrhofen, Newquay and London on live data in the iOS 27.2 simulator | Scores match the Python version on the same live responses |
| 15 | README and CI | What it is, setup, assumptions, limits, how it was built, next steps; one macOS GitHub Actions job | The README steps work from a clean clone |
| 16 | Review fixes | A code review of the whole app, with real problems fixed | All tests pass again |

Then the user reviews the app and repo. Only after that: install `gh`, sign in, create the public repo, push, and fix CI if it fails. Two things to settle at that point: the repo's name, and which email address appears on the commits, since it becomes public.

## If time runs short

Drop in this order: the surf wind direction text, then the ICON storm request (keep the town forecast's storm fields), then "Close call". Never drop the cross-check, the README or the known limits.

## Risks

| Risk | Plan |
|---|---|
| Tuist may not support Xcode 27.2 yet | Step 10 finds out early in Part 2. If it fails, ask the user about committing an Xcode project instead |
| GitHub's macOS runners may lack Xcode 27.2 or an iOS 27 simulator | CI picks an installed Xcode; the app targets iOS 18, so an older simulator is fine |
| `xcode-select` points at the Command Line Tools | Set `DEVELOPER_DIR` for each command; the README mentions it |
| Open-Meteo refuses requests during testing | Tests use recorded responses only; live calls are limited to step 14 |
