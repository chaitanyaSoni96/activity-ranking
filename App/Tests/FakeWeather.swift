import ActivityCore
import Foundation

actor FakeWeather: WeatherService {
    private(set) var searches: [String] = []
    private(set) var weekLoads = 0
    private var places: Result<[Place], URLError>
    private var weeks: [Result<WeekWeather, URLError>]

    init(places: Result<[Place], URLError> = .success([]), weeks: [Result<WeekWeather, URLError>] = []) {
        self.places = places
        self.weeks = weeks
    }

    func setPlaces(_ places: Result<[Place], URLError>) { self.places = places }

    func search(_ name: String) async throws -> [Place] {
        searches.append(name)
        return try places.get()
    }

    func week(for place: Place) async throws -> WeekWeather {
        weekLoads += 1
        return try weeks.removeFirst().get()
    }
}

extension Place {
    static let newquay = Place(id: 1, name: "Newquay", region: "England", country: "United Kingdom", latitude: 50.4, longitude: -5.1)
}

extension WeekWeather {
    static func sample(rain: Double = 0, surf: SurfSource = .noSea) -> WeekWeather {
        let outdoor = OutdoorInputs(rain: rain, maxTemperature: 20, sunShare: 0.8, wind: 10, gust: 20, stormy: false)
        return WeekWeather(days: [DayWeather(day: CalendarDay("2026-12-24"), outdoor: outdoor, surf: nil, ski: nil)], ski: .noneNearby, surf: surf)
    }
}
