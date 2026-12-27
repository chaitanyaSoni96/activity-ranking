import Foundation
import Testing
@testable import ActivityCore

struct WeatherDecodingTests {
    private func forecast(hourly: [String: Any], daily: [String: Any]) throws -> ForecastResponse {
        try JSONDecoder().decode(ForecastResponse.self, from: JSONSerialization.data(withJSONObject: ["hourly": hourly, "daily": daily]))
    }

    @Test func falseSnowJumpIsRemovedFromARealResponse() throws {
        let town = try Fixture.forecast("mayrhofen_town")
        let days = try #require(town.daily).times.map { CalendarDay($0) }
        let raw = town.hourly.byDay("snow_depth", daytimeOnly: false).compactMapValues { $0.max() }
        let snowfall = try #require(town.daily).daily("snowfall_sum")
        let repaired = WeekWeather.snowDepth(town, days: days)
        var jumps = 0
        for (yesterday, today) in zip(days, days.dropFirst()) {
            let new = try #require(snowfall[today]) / 100
            if try #require(raw[today]) > #require(raw[yesterday]) + new + 0.1 { jumps += 1 }
            #expect(try #require(repaired[today]) <= #require(repaired[yesterday]) + new + 1e-9)
        }
        #expect(jumps > 0, "The recording should contain the jump this guards against")
    }

    @Test func realSnowfallStillCounts() throws {
        let response = try forecast(
            hourly: ["time": ["2026-01-01T12:00", "2026-01-02T12:00", "2026-01-03T12:00"], "snow_depth": [0.2, 0.5, 0.9]],
            daily: ["time": ["2026-01-01", "2026-01-02", "2026-01-03"], "snowfall_sum": [0, 30, 10]]
        )
        let depth = WeekWeather.snowDepth(response, days: ["2026-01-01", "2026-01-02", "2026-01-03"].map { CalendarDay($0) })
        #expect(depth.sorted { $0.key < $1.key }.map { ($0.value * 100).rounded() } == [20, 50, 60])
    }

    @Test func onlyDaytimeHoursCount() throws {
        let times = ["01:00", "07:00", "08:00", "18:00", "19:00"].map { "2026-11-01T\($0)" }
        let table = try forecast(hourly: ["time": times, "x": [90, 80, 1, 3, 99]], daily: ["time": ["2026-11-01"]]).hourly
        #expect(table.byDay("x") == [CalendarDay("2026-11-01"): [1, 3]])
    }

    /// Recorded for London over 25 October 2026. The whole response has one UTC offset, so every day still
    /// has 24 hours and a score, but the days on the other side of the change are read an hour off.
    @Test func aWeekWhenTheClocksChangeHasSevenFullDays() throws {
        let town = try Fixture.forecast("london_clock_change")
        #expect(town.hourly.byDay("wind_speed_10m", daytimeOnly: false).values.map(\.count) == Array(repeating: 24, count: 7))
        #expect(town.hourly.byDay("wind_speed_10m").values.map(\.count) == Array(repeating: 11, count: 7))
        let week = try WeekWeather(town: town, storm: nil, sea: nil, skiArea: nil, ski: nil)
        #expect(week.days.map(\.day.iso) == (23...29).map { "2026-10-\($0)" })
        #expect(week.days.allSatisfy { $0.outdoor != nil })
    }

    @Test func columnsOfDifferentLengthsAreRejected() {
        #expect(throws: APIError.unexpectedResponse) { try forecast(hourly: ["time": ["2026-07-01T12:00"], "x": [1, 2]], daily: ["time": ["2026-07-01"]]) }
    }

    @Test(arguments: [(0.6, 0.2), (0.2, 0.6)])
    func skiingUsesTheDeeperOfTownAndSkiArea(town: Double, area: Double) throws {
        func response(depth: Double) throws -> ForecastResponse {
            try forecast(
                hourly: ["time": ["2026-01-01T12:00"], "wind_speed_10m": [10], "wind_gusts_10m": [20], "wind_direction_10m": [0],
                         "precipitation": [0], "snow_depth": [depth], "weather_code": [1], "cape": [0]],
                daily: ["time": ["2026-01-01"], "temperature_2m_max": [0], "snowfall_sum": [0], "sunshine_duration": [0], "daylight_duration": [36000]]
            )
        }
        let hill = SkiArea(name: "Hill", latitude: 47, longitude: 11, base: 1000, top: 2000, lifts: 5)
        let week = try WeekWeather(town: response(depth: town), storm: nil, sea: nil, skiArea: hill, ski: response(depth: area))
        #expect(week.days[0].ski?.snowDepth == 0.6)
    }

    private func storm(_ code: Any, _ cape: Any, _ rain: Any) throws -> WeatherTable {
        try forecast(hourly: ["time": ["2026-07-01T15:00"], "weather_code": [code], "cape": [cape], "precipitation": [rain]], daily: ["time": ["2026-07-01"]]).hourly
    }

    @Test func stormFlagUsesIconAndFallsBackPerHour() throws {
        let day = CalendarDay("2026-07-01")
        let calm = try storm(3, 0, 0), thunder = try storm(95, 0, 0)
        #expect(WeekWeather.stormyDays(town: calm, icon: thunder)[day] == true)
        #expect(WeekWeather.stormyDays(town: thunder, icon: calm)[day] == false)
        #expect(WeekWeather.stormyDays(town: thunder, icon: nil)[day] == true)
        #expect(try WeekWeather.stormyDays(town: thunder, icon: storm(NSNull(), 0, 0))[day] == true)
        #expect(try WeekWeather.stormyDays(town: storm(NSNull(), 0, 0), icon: nil)[day] == nil)
    }

    @Test(arguments: [(94, false), (95, true), (96, true), (97, true), (98, true), (99, true)])
    func thunderCodesAreStorms(code: Int, expected: Bool) throws {
        #expect(try WeekWeather.stormyDays(town: storm(code, 0, 0), icon: nil)[CalendarDay("2026-07-01")] == expected)
    }

    @Test func instabilityNeedsRain() throws {
        let day = CalendarDay("2026-07-01")
        #expect(try WeekWeather.stormyDays(town: storm(3, 1000, 0.1), icon: nil)[day] == true)
        #expect(try WeekWeather.stormyDays(town: storm(3, 3000, 0), icon: nil)[day] == false)
        #expect(try WeekWeather.stormyDays(town: storm(3, 999, 5), icon: nil)[day] == false)
    }

    @Test func gustsBelowSustainedWindAreRaisedAndMissingInputsGiveNoScore() throws {
        let hours = ["2026-07-01T12:00", "2026-07-02T12:00"]
        let town = try forecast(
            hourly: ["time": hours, "wind_speed_10m": [30, 20], "wind_gusts_10m": [10, NSNull()], "wind_direction_10m": [270, 90],
                     "precipitation": [0, 0], "snow_depth": [0, 0], "weather_code": [1, 1], "cape": [0, 0]],
            daily: ["time": ["2026-07-01", "2026-07-02"], "temperature_2m_max": [20, NSNull()], "snowfall_sum": [0, 0],
                    "sunshine_duration": [3600, 3600], "daylight_duration": [36000, 36000]]
        )
        let week = try WeekWeather(town: town, storm: nil, sea: nil, skiArea: nil, ski: nil)
        #expect(week.days[0].outdoor?.gust == 30)
        #expect(week.days[1].outdoor == nil)
    }

    private func townDay(daylight: Double, wind: [Double] = [10, 10], directions: [Double] = [0, 0], rain: [Any] = [0, 0]) throws -> WeekWeather {
        let town = try forecast(
            hourly: ["time": ["2026-12-24T09:00", "2026-12-24T15:00"], "wind_speed_10m": wind, "wind_gusts_10m": [20, 20], "wind_direction_10m": directions,
                     "precipitation": rain, "snow_depth": [0, 0], "weather_code": [1, 1], "cape": [0, 0]],
            daily: ["time": ["2026-12-24"], "temperature_2m_max": [2], "snowfall_sum": [0], "sunshine_duration": [0], "daylight_duration": [daylight]]
        )
        let sea = try forecast(hourly: ["time": ["2026-12-24T09:00", "2026-12-24T15:00"], "wave_height": [1, 1], "wave_period": [9, 9]], daily: ["time": ["2026-12-24"]])
        return try WeekWeather(town: town, storm: nil, sea: sea, skiArea: nil, ski: nil)
    }

    @Test func polarNightCountsAsNoSunNotMissingData() throws {
        #expect(try townDay(daylight: 0).days[0].outdoor?.sunShare == 0)
    }

    @Test func aMissingRainHourGivesNoScoreRatherThanADryDay() throws {
        #expect(try townDay(daylight: 3600).days[0].outdoor?.rain == 0)
        #expect(try townDay(daylight: 3600, rain: [0, NSNull()]).days[0].outdoor == nil)
    }

    @Test func windDirectionComesFromTheWindiestHour() throws {
        #expect(try townDay(daylight: 3600, wind: [10, 30], directions: [90, 270]).days[0].surf?.windDirection == 270)
        #expect(try townDay(daylight: 3600, wind: [30, 10], directions: [90, 270]).days[0].surf?.windDirection == 90)
    }
}
