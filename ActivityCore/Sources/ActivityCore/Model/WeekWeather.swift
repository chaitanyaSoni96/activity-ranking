public struct WeekWeather: Equatable, Sendable {
    public enum SkiSource: Equatable, Sendable {
        case area(SkiArea), noneNearby, failed
    }

    public enum SurfSource: Equatable, Sendable {
        case available, noSea, failed
    }

    public let days: [DayWeather]
    public let ski: SkiSource
    public let surf: SurfSource
    /// False when storms had to come from the town forecast, which catches fewer of them.
    public let hasStormForecast: Bool

    public init(days: [DayWeather], ski: SkiSource, surf: SurfSource, hasStormForecast: Bool = true) {
        self.days = days
        self.ski = ski
        self.surf = surf
        self.hasStormForecast = hasStormForecast
    }
}
