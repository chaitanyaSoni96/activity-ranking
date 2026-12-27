/// Turns hourly and daily responses into one set of scoring inputs per day.
extension WeekWeather {
    init(town: ForecastResponse, storm: ForecastResponse?, sea: ForecastResponse?, skiArea: SkiArea?, ski: ForecastResponse?) throws {
        guard let townDaily = town.daily else { throw APIError.unexpectedResponse }
        let days = townDaily.times.map { CalendarDay($0) }

        let wind = Wind(town.hourly)
        let stormy = Self.stormyDays(town: town.hourly, icon: storm?.hourly)
        // A total with an hour missing would look drier than it is.
        let hours = town.hourly.daytimeHours
        let rain = town.hourly.byDay("precipitation").filter { $1.count == hours[$0] }.mapValues { $0.reduce(0, +) }
        let temperature = townDaily.daily("temperature_2m_max")
        let sunshine = townDaily.daily("sunshine_duration")
        let daylight = townDaily.daily("daylight_duration")
        let waveHeight = sea?.hourly.byDay("wave_height").mapValues(\.mean) ?? [:]
        let wavePeriod = sea?.hourly.byDay("wave_period").mapValues(\.mean) ?? [:]
        let skiDays = skiArea.flatMap { area in ski.map { Self.skiInputs(area: area, response: $0, town: town, days: days) } } ?? [:]

        self.init(
            days: days.map { day in
                var outdoor: OutdoorInputs?
                if let rain = rain[day], let temperature = temperature[day], let sunshine = sunshine[day],
                   let daylight = daylight[day], let speed = wind.speed[day], let gust = wind.gust[day], let stormy = stormy[day] {
                    // Daylight is zero in polar night.
                    let sunShare = daylight > 0 ? sunshine / daylight : 0
                    outdoor = OutdoorInputs(rain: rain, maxTemperature: temperature, sunShare: sunShare, wind: speed, gust: gust, stormy: stormy)
                }
                var surf: SurfInputs?
                if let height = waveHeight[day], let period = wavePeriod[day], let speed = wind.speed[day], let stormy = stormy[day] {
                    surf = SurfInputs(waveHeight: height, wavePeriod: period, wind: speed, windDirection: wind.direction[day], stormy: stormy)
                }
                return DayWeather(day: day, outdoor: outdoor, surf: surf, ski: skiDays[day])
            },
            ski: skiArea.map { ski == nil ? .failed : .area($0) } ?? .noneNearby,
            surf: sea == nil ? .failed : waveHeight.isEmpty ? .noSea : .available,
            hasStormForecast: storm != nil
        )
    }

    private static func skiInputs(area: SkiArea, response: ForecastResponse, town: ForecastResponse, days: [CalendarDay]) -> [CalendarDay: SkiInputs] {
        guard let daily = response.daily else { return [:] }
        let wind = Wind(response.hourly)
        let townDepth = snowDepth(town, days: days)
        let areaDepth = snowDepth(response, days: days)
        let temperature = daily.daily("temperature_2m_max")
        let snowfall = daily.daily("snowfall_sum")
        let sunshine = daily.daily("sunshine_duration")
        // The forecast is for the top; skiers spend the day around mid-mountain, which is warmer.
        let topToMiddle = 0.0065 * (area.top - area.base) / 2

        var result: [CalendarDay: SkiInputs] = [:]
        for day in days {
            guard let depth = [townDepth[day], areaDepth[day]].compactMap({ $0 }).max(), let temperature = temperature[day],
                  let snowfall = snowfall[day], let sunshine = sunshine[day], let speed = wind.speed[day], let gust = wind.gust[day] else { continue }
            result[day] = SkiInputs(
                snowDepth: depth, maxTemperature: temperature + topToMiddle, freshSnow: snowfall,
                wind: speed, gust: gust, sunshineHours: sunshine / 3600
            )
        }
        return result
    }

    /// Daily snow depth in metres. Open-Meteo changes weather models mid-week, and depth can jump by
    /// 30 cm or more with no snowfall, so a day can't exceed the day before plus its new snow.
    static func snowDepth(_ response: ForecastResponse, days: [CalendarDay]) -> [CalendarDay: Double] {
        let raw = response.hourly.byDay("snow_depth", daytimeOnly: false).compactMapValues { $0.max() }
        let snowfall = response.daily?.daily("snowfall_sum") ?? [:]
        var result: [CalendarDay: Double] = [:]
        var previous: Double?
        for day in days {
            var depth = raw[day]
            if let today = depth, let previous, let new = snowfall[day] {
                depth = min(today, previous + new / 100)
            }
            result[day] = depth
            previous = depth
        }
        return result
    }

    /// Uses the ICON model, whose storm codes work worldwide, and the town forecast for any hour ICON lacks.
    static func stormyDays(town: WeatherTable, icon: WeatherTable?) -> [CalendarDay: Bool] {
        let iconRows = Dictionary((icon?.times ?? []).enumerated().map { ($0.element, $0.offset) }, uniquingKeysWith: { first, _ in first })
        var result: [CalendarDay: Bool] = [:]
        for (row, time) in town.times.enumerated() where WeatherTable.isDaytime(time) {
            guard let stormy = iconRows[time].flatMap({ row in icon.flatMap { isStormy($0, row: row) } }) ?? isStormy(town, row: row) else { continue }
            result[WeatherTable.day(time), default: false] = result[WeatherTable.day(time), default: false] || stormy
        }
        return result
    }

    private static func isStormy(_ table: WeatherTable, row: Int) -> Bool? {
        guard let code = table.value("weather_code", at: row), let cape = table.value("cape", at: row),
              let rain = table.value("precipitation", at: row) else { return nil }
        return (95...99).contains(code) || (cape >= 1000 && rain >= 0.1)
    }

    /// Daytime maxima, and the direction at the windiest hour.
    private struct Wind {
        let speed: [CalendarDay: Double]
        let gust: [CalendarDay: Double]
        let direction: [CalendarDay: Double]

        init(_ table: WeatherTable) {
            let speed = table.byDay("wind_speed_10m").compactMapValues { $0.max() }
            let gusts = table.byDay("wind_gusts_10m").compactMapValues { $0.max() }
            var direction: [CalendarDay: Double] = [:]
            for (row, time) in table.times.enumerated() where WeatherTable.isDaytime(time) {
                let day = WeatherTable.day(time)
                if direction[day] == nil, let value = table.value("wind_speed_10m", at: row), value == speed[day] {
                    direction[day] = table.value("wind_direction_10m", at: row)
                }
            }
            self.speed = speed
            // One of the models can report gusts below the sustained wind.
            gust = speed.merging(gusts, uniquingKeysWith: max).filter { speed[$0.key] != nil }
            self.direction = direction
        }
    }
}

private extension [Double] {
    var mean: Double { reduce(0, +) / Double(count) }
}
