import Foundation

public protocol WeatherService: Sendable {
    func search(_ name: String) async throws -> [Place]
    func week(for place: Place) async throws -> WeekWeather
}

public struct OpenMeteoClient: WeatherService {
    private let http: any HTTPClient
    private let skiAreas: SkiAreaFinder

    public init(http: any HTTPClient, skiAreas: SkiAreaFinder) {
        self.http = http
        self.skiAreas = skiAreas
    }

    public func search(_ name: String) async throws -> [Place] {
        let response: SearchResponse = try await get(Self.searchURL, ["name": name, "count": "10", "language": "en", "format": "json"])
        return (response.results ?? []).map {
            Place(id: $0.id, name: $0.name, region: $0.admin1, country: $0.country, latitude: $0.latitude, longitude: $0.longitude)
        }
    }

    /// Only the town forecast is essential. If another request fails, just the activity that needs it is affected.
    public func week(for place: Place) async throws -> WeekWeather {
        let area = skiAreas.area(latitude: place.latitude, longitude: place.longitude)
        let town = Self.location(place.latitude, place.longitude)

        async let townForecast: ForecastResponse = get(Self.forecastURL, town.merging([
            "hourly": "wind_speed_10m,wind_gusts_10m,wind_direction_10m,precipitation,snow_depth,weather_code,cape",
            "daily": "temperature_2m_max,snowfall_sum,sunshine_duration,daylight_duration",
        ]) { $1 })
        async let stormForecast: ForecastResponse? = try? get(Self.forecastURL, town.merging([
            "hourly": "weather_code,cape,precipitation", "models": "icon_seamless",
        ]) { $1 })
        async let seaForecast: ForecastResponse? = try? get(Self.marineURL, town.merging(["hourly": "wave_height,wave_period"]) { $1 })
        async let skiForecast = skiForecast(area)

        let week = try await WeekWeather(town: townForecast, storm: stormForecast, sea: seaForecast, skiArea: area, ski: skiForecast)
        // A cancelled request looks like a failed one above, so don't pass it off as a partial result.
        try Task.checkCancellation()
        return week
    }

    private func skiForecast(_ area: SkiArea?) async -> ForecastResponse? {
        guard let area else { return nil }
        return try? await get(Self.forecastURL, Self.location(area.latitude, area.longitude).merging([
            "elevation": String(area.top),
            "hourly": "wind_speed_10m,wind_gusts_10m,snow_depth",
            "daily": "temperature_2m_max,snowfall_sum,sunshine_duration",
        ]) { $1 })
    }

    private static let searchURL = "https://geocoding-api.open-meteo.com/v1/search"
    private static let forecastURL = "https://api.open-meteo.com/v1/forecast"
    private static let marineURL = "https://marine-api.open-meteo.com/v1/marine"

    private static func location(_ latitude: Double, _ longitude: Double) -> [String: String] {
        ["latitude": String(latitude), "longitude": String(longitude), "timezone": "auto", "forecast_days": "7"]
    }

    private func get<Response: Decodable>(_ base: String, _ query: [String: String]) async throws -> Response {
        guard var components = URLComponents(string: base) else { throw APIError.unexpectedResponse }
        components.queryItems = query.sorted { $0.key < $1.key }.map { URLQueryItem(name: $0.key, value: $0.value) }
        guard let url = components.url else { throw APIError.unexpectedResponse }
        return try JSONDecoder().decode(Response.self, from: await load(URLRequest(url: url, timeoutInterval: 10)))
    }

    /// Tries a second time if the connection drops or the server has a problem, because Open-Meteo does both now and then.
    private func load(_ request: URLRequest) async throws -> Data {
        do {
            return try await loadOnce(request)
        } catch let error where Self.isWorthRetrying(error) {
            try Task.checkCancellation()
            return try await loadOnce(request)
        }
    }

    private func loadOnce(_ request: URLRequest) async throws -> Data {
        let (data, response) = try await http.data(for: request)
        guard let status = (response as? HTTPURLResponse)?.statusCode else { throw APIError.unexpectedResponse }
        guard status == 200 else { throw APIError.badStatus(status) }
        return data
    }

    private static func isWorthRetrying(_ error: any Error) -> Bool {
        switch error {
        case APIError.badStatus(500...): true
        case let error as URLError: ![.cancelled, .notConnectedToInternet].contains(error.code)
        default: false
        }
    }
}
