enum SkiScoring {
    private static let depth = Band((0.05, 0), (0.3, 60), (0.5, 85), (0.7, 100))
    private static let temperature = Band((-30, 0), (-20, 30), (-10, 100), (3, 100), (10, 30), (15, 0))
    private static let freshSnow = Band((0, 60), (10, 100), (20, 100), (40, 60))
    private static let wind = Band((15, 100), (40, 0))
    private static let sunshine = Band((0, 30), (5, 100))
    private static let depthLimit = Band((0.05, 0), (0.15, 100))
    /// Gusts swing chairlifts, so they decide whether lifts are likely to run.
    private static let gustLimit = Band((60, 100), (85, 10))

    static func score(_ day: SkiInputs) -> DayScore {
        DayScore(
            factors: [
                Factor(measure: .snowDepth, weight: 0.35, score: depth(day.snowDepth), text: Text.depth(day.snowDepth)),
                Factor(measure: .temperature, weight: 0.20, score: temperature(day.maxTemperature), text: Text.high(day.maxTemperature)),
                Factor(measure: .freshSnow, weight: 0.15, score: freshSnow(day.freshSnow), text: day.freshSnow < 0.5 ? "No fresh snow" : "\(Text.whole(day.freshSnow)) cm of fresh snow"),
                Factor(measure: .wind, weight: 0.15, score: wind(day.wind), text: Text.wind(day.wind)),
                Factor(measure: .sun, weight: 0.15, score: sunshine(day.sunshineHours), text: "\(Text.whole(day.sunshineHours)) h of sun"),
            ],
            limits: [
                Limit(measure: .snowDepth, cap: depthLimit(day.snowDepth), text: "Little natural snow; check the resort"),
                Limit(measure: .gust, cap: gustLimit(day.gust), text: Text.gusts(day.gust)),
            ]
        )
    }
}
