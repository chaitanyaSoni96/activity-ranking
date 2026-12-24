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

    public init(days: [DayWeather], ski: SkiSource, surf: SurfSource) {
        self.days = days
        self.ski = ski
        self.surf = surf
    }
}
