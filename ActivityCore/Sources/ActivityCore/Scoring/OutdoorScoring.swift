enum OutdoorScoring {
    private static let rain = Band((0, 100), (1, 85), (5, 40), (10, 0))
    private static let temperature = Band((-10, 0), (10, 40), (15, 60), (20, 90), (24, 100), (30, 70), (35, 0))
    private static let sun = Band((0, 10), (0.8, 100))
    private static let wind = Band((20, 100), (50, 0))
    private static let gustLimit = Band((50, 100), (80, 10))
    /// A dry, calm, sunny day would otherwise score 65 at any temperature.
    private static let temperatureLimit = Band((-25, 10), (-10, 100), (35, 100), (42, 10))
    private static let stormCap = 50.0

    static func score(_ day: OutdoorInputs) -> DayScore {
        DayScore(
            factors: [
                Factor(measure: .rain, weight: 0.40, score: rain(day.rain), text: Text.rain(day.rain)),
                Factor(measure: .temperature, weight: 0.35, score: temperature(day.maxTemperature), text: Text.high(day.maxTemperature)),
                Factor(measure: .sun, weight: 0.15, score: sun(day.sunShare), text: Text.sun(day.sunShare)),
                Factor(measure: .wind, weight: 0.10, score: wind(day.wind), text: Text.wind(day.wind)),
            ],
            limits: [
                Limit(measure: .temperature, cap: temperatureLimit(day.maxTemperature), text: Text.high(day.maxTemperature)),
                Limit(measure: .gust, cap: gustLimit(day.gust), text: Text.gusts(day.gust)),
                Limit(measure: .storm, cap: day.stormy ? stormCap : 100, text: Text.storm),
            ]
        )
    }
}

enum IndoorScoring {
    /// 40 on a perfect day outside, rising as the weather gets worse.
    static func score(outdoor: DayScore) -> DayScore {
        let isGreatOutside = ScoreLabel(outdoor.value) == .great
        return DayScore(
            value: 40 + 0.6 * (100 - outdoor.value),
            reasons: isGreatOutside ? ["Better weather for being outside"] : outdoor.reasons.enumerated().map { $0 == 0 ? "Outside: \($1)" : $1 }
        )
    }
}
