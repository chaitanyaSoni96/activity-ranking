/// What a factor or limit measures. Stops one measurement being given as a reason twice.
enum Measure {
    case rain, temperature, sun, wind, gust, storm, waveHeight, wavePeriod, snowDepth, freshSnow
}

struct Factor {
    let measure: Measure
    let weight: Double
    let score: Double
    let text: String

    var points: Double { weight * score }
    var cost: Double { weight * (100 - score) }
}

/// Caps the whole day's score, because a weighted factor alone can't veto a bad day.
struct Limit {
    let measure: Measure
    let cap: Double
    let text: String
}

extension DayScore {
    /// `min(weighted average, every limit)`.
    init(factors: [Factor], limits: [Limit]) {
        let average = factors.reduce(0) { $0 + $1.points }
        let lowest = limits.min { $0.cap < $1.cap }
        let decisive = lowest.flatMap { $0.cap < average ? $0 : nil }
        let value = decisive?.cap ?? average
        self.init(value: value, reasons: Self.reasons(factors: factors, decisive: decisive, isGreat: ScoreLabel(value) == .great))
    }

    private static func reasons(factors: [Factor], decisive: Limit?, isGreat: Bool) -> [String] {
        // Anything that cost under 5 points isn't worth mentioning as a drawback.
        let drawbacks = factors.filter { $0.cost >= 5 }.sorted { $0.cost > $1.cost }
        let strengths = factors.sorted { $0.points > $1.points }
        var picked: [(measure: Measure, text: String)] = []
        if let decisive { picked.append((decisive.measure, decisive.text)) }
        if isGreat, let best = strengths.first(where: { factor in !picked.contains { $0.measure == factor.measure } }) {
            picked.append((best.measure, best.text))
        }
        for factor in drawbacks + (isGreat ? strengths : []) where !picked.contains(where: { $0.measure == factor.measure }) {
            picked.append((factor.measure, factor.text))
        }
        return picked.prefix(2).map(\.text)
    }
}
