public struct WeekRanking: Equatable, Sendable {
    /// Best first; unavailable activities last.
    public let activities: [RankedActivity]
    /// The top two are too close for the order to mean much.
    public let isCloseCall: Bool
    /// Forecasts that didn't load. The town forecast is never here, because nothing ranks without it.
    public let missing: Set<Source>

    public enum Source: Sendable {
        case ski, sea, storms
    }

    private static let closeCallMargin = 5.0

    public init(_ week: WeekWeather) {
        activities = Activity.allCases
            .map { RankedActivity($0, week: week) }
            .sorted { a, b in
                switch (a.weekScore, b.weekScore) {
                case let (x?, y?) where x != y: x > y
                case (.some, nil): true
                case (nil, .some): false
                default: a.activity.rawValue < b.activity.rawValue
                }
            }
        var missing: Set<Source> = []
        if week.ski == .failed { missing.insert(.ski) }
        if week.surf == .failed { missing.insert(.sea) }
        if !week.hasStormForecast { missing.insert(.storms) }
        self.missing = missing
        let scores = activities.compactMap(\.weekScore)
        isCloseCall = scores.count >= 2 && scores[0] - scores[1] <= Self.closeCallMargin
    }
}

public struct RankedActivity: Equatable, Identifiable, Sendable {
    public enum Unavailable: Equatable, Sendable {
        case noSea, noSkiArea, couldNotLoad, noData
    }

    public struct Day: Equatable, Identifiable, Sendable {
        public let day: CalendarDay
        /// Nil when an input was missing.
        public let score: DayScore?
        /// Surfing only.
        public let windFrom: CompassPoint?

        public var id: CalendarDay { day }
    }

    public let activity: Activity
    public let days: [Day]
    /// Nil when no day could be scored.
    public let weekScore: Double?
    /// Set exactly when `weekScore` is nil.
    public let unavailable: Unavailable?
    /// Skiing only.
    public let skiArea: SkiArea?

    public var id: Activity { activity }

    /// The highest-scoring day, or the earliest of them if tied.
    public var bestDay: Day? {
        days.filter { $0.score != nil }.max { a, b in
            let (x, y) = (a.score?.value ?? 0, b.score?.value ?? 0)
            return x == y ? a.day > b.day : x < y
        }
    }

    init(_ activity: Activity, week: WeekWeather) {
        self.activity = activity
        days = week.days.map { day in
            Day(
                day: day.day,
                score: Self.score(activity, day),
                windFrom: activity == .surfing ? day.surf?.windDirection.map(CompassPoint.init(degrees:)) : nil
            )
        }
        // One storm shouldn't sink a good week, but indoor only wins if the whole week is poor.
        let counted = days.compactMap(\.score?.value).sorted(by: >).prefix(activity == .indoor ? 7 : 3)
        weekScore = counted.isEmpty ? nil : counted.reduce(0, +) / Double(counted.count)
        unavailable = counted.isEmpty ? Self.reasonUnavailable(activity, week) : nil
        if activity == .skiing, case let .area(area) = week.ski { skiArea = area } else { skiArea = nil }
    }

    private static func score(_ activity: Activity, _ day: DayWeather) -> DayScore? {
        switch activity {
        case .skiing: day.ski.map(SkiScoring.score)
        case .surfing: day.surf.map(SurfScoring.score)
        case .outdoor: day.outdoor.map(OutdoorScoring.score)
        case .indoor: day.outdoor.map { IndoorScoring.score(outdoor: OutdoorScoring.score($0)) }
        }
    }

    private static func reasonUnavailable(_ activity: Activity, _ week: WeekWeather) -> Unavailable {
        switch (activity, week.ski, week.surf) {
        case (.skiing, .noneNearby, _): .noSkiArea
        case (.surfing, _, .noSea): .noSea
        case (.skiing, .failed, _), (.surfing, _, .failed): .couldNotLoad
        default: .noData
        }
    }
}
