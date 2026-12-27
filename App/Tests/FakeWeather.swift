import ActivityCore
import Foundation

actor FakeWeather: WeatherService {
    private(set) var searches: [String] = []
    private(set) var weekLoads = 0
    private var places: Result<[Place], URLError>
    private var weeks: [Result<WeekWeather, URLError>]
    private let isCancelledMidway: Bool

    /// `isCancelledMidway` cancels the caller while its request is under way, as typing another letter or leaving the screen does.
    init(places: Result<[Place], URLError> = .success([]), weeks: [Result<WeekWeather, URLError>] = [], isCancelledMidway: Bool = false) {
        self.places = places
        self.isCancelledMidway = isCancelledMidway
        self.weeks = weeks
    }

    func setPlaces(_ places: Result<[Place], URLError>) { self.places = places }

    func search(_ name: String) async throws -> [Place] {
        searches.append(name)
        cancelCallerIfNeeded()
        return try places.get()
    }

    private func cancelCallerIfNeeded() {
        guard isCancelledMidway else { return }
        withUnsafeCurrentTask { $0?.cancel() }
    }

    func week(for place: Place) async throws -> WeekWeather {
        weekLoads += 1
        cancelCallerIfNeeded()
        return try weeks.removeFirst().get()
    }
}

extension Place {
    static let newquay = Place(id: 1, name: "Newquay", region: "England", country: "United Kingdom", latitude: 50.4, longitude: -5.1)
}

extension WeekWeather {
    static func sample(rain: Double = 0, surf: SurfSource = .noSea, hasStormForecast: Bool = true) -> WeekWeather {
        let outdoor = OutdoorInputs(rain: rain, maxTemperature: 20, sunShare: 0.8, wind: 10, gust: 20, stormy: false)
        return WeekWeather(days: [DayWeather(day: CalendarDay("2026-12-24"), outdoor: outdoor, surf: nil, ski: nil)], ski: .noneNearby, surf: surf, hasStormForecast: hasStormForecast)
    }
}
