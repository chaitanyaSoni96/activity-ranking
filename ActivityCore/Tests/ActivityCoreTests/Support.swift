import Foundation
@testable import ActivityCore

enum Fixture {
    static func data(_ name: String) throws -> Data {
        let url = Bundle.module.url(forResource: name, withExtension: "json", subdirectory: "Fixtures")
        guard let url else { throw CocoaError(.fileNoSuchFile) }
        return try Data(contentsOf: url)
    }

    static func forecast(_ name: String) throws -> ForecastResponse {
        try JSONDecoder().decode(ForecastResponse.self, from: data(name))
    }

    static let coordinates = ["newquay": (50.4155, -5.0732), "mayrhofen": (47.1667, 11.8667), "london": (51.5085, -0.1257), "chicago": (41.85, -87.65)]

    static func place(_ name: String) -> Place {
        let (latitude, longitude) = coordinates[name] ?? (0, 0)
        return Place(id: 1, name: name, region: nil, country: nil, latitude: latitude, longitude: longitude)
    }
}

/// Answers from recorded responses and remembers what was asked for.
actor FakeHTTP: HTTPClient {
    enum Kind: String, CaseIterable { case town, storm, sea, ski, search }

    private let place: String
    private let failing: Set<Kind>
    private var dropsLeft: [Kind: Int]
    private(set) var urls: [URL] = []

    /// `drops` is how many times each request loses its connection before it works.
    init(place: String, failing: Set<Kind> = [], drops: [Kind: Int] = [:]) {
        self.place = place
        dropsLeft = drops
        self.failing = failing
    }

    func data(for request: URLRequest) async throws -> (Data, URLResponse) {
        guard let url = request.url, let kind = Self.kind(url),
              let response = HTTPURLResponse(url: url, statusCode: failing.contains(kind) ? 500 : 200, httpVersion: nil, headerFields: nil)
        else { throw URLError(.badURL) }
        urls.append(url)
        if let left = dropsLeft[kind], left > 0 {
            dropsLeft[kind] = left - 1
            throw URLError(.networkConnectionLost)
        }
        let file = kind == .search ? "search_\(place)" : "\(place)_\(kind.rawValue)"
        return (failing.contains(kind) ? Data() : try Fixture.data(file), response)
    }

    static func kind(_ url: URL) -> Kind? {
        let query = url.query() ?? ""
        return switch url.host() {
        case "geocoding-api.open-meteo.com": .search
        case "marine-api.open-meteo.com": .sea
        case "api.open-meteo.com": query.contains("models=") ? .storm : query.contains("elevation=") ? .ski : .town
        default: nil
        }
    }
}
