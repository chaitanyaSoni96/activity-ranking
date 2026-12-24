enum SurfScoring {
    private static let height = Band((0.3, 0), (0.6, 60), (1, 100), (2, 100), (3, 50), (4, 20), (5, 0))
    private static let period = Band((5, 0), (8, 60), (11, 100))
    private static let wind = Band((10, 100), (40, 0))
    private static let windLimit = Band((25, 100), (45, 10))
    /// Shorter periods are wind chop, typical of lakes.
    private static let chopPeriod = 5.5
    private static let chopCap = 25.0
    private static let stormCap = 30.0

    static func score(_ day: SurfInputs) -> DayScore {
        let heightScore = height(day.waveHeight)
        let periodText = "\(Text.whole(day.wavePeriod)) s wave period"
        return DayScore(
            factors: [
                Factor(measure: .waveHeight, weight: 0.5, score: heightScore, text: Text.waves(day.waveHeight)),
                Factor(measure: .wavePeriod, weight: 0.3, score: period(day.wavePeriod), text: periodText),
                Factor(measure: .wind, weight: 0.2, score: wind(day.wind), text: Text.wind(day.wind)),
            ],
            limits: [
                // Flat or dangerous seas can't be rescued by a long period and light wind.
                Limit(measure: .waveHeight, cap: heightScore, text: Text.waves(day.waveHeight)),
                Limit(measure: .wavePeriod, cap: day.wavePeriod < chopPeriod ? chopCap : 100, text: "Short wind chop"),
                Limit(measure: .wind, cap: windLimit(day.wind), text: Text.wind(day.wind)),
                Limit(measure: .storm, cap: day.stormy ? stormCap : 100, text: Text.storm),
            ]
        )
    }
}
