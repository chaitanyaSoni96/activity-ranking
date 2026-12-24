import ActivityCore
import Foundation

struct AppDependencies {
    let weather: any WeatherService

    static func current() -> AppDependencies {
        #if DEBUG
        if let recorded = RecordedResponses(environment: ProcessInfo.processInfo.environment) {
            return AppDependencies(http: recorded)
        }
        #endif
        return AppDependencies(http: URLSessionClient())
    }

    private init(http: any HTTPClient) {
        // The list ships inside the app, so failing to read it is a build mistake, not something a user can hit.
        guard let skiAreas = try? SkiAreaFinder.bundled() else { preconditionFailure("The bundled ski-area list is missing or unreadable") }
        weather = OpenMeteoClient(http: http, skiAreas: skiAreas)
    }
}

#if DEBUG
/// Replays the core's recorded responses, so UI tests run the real decoding and scoring without a network.
/// Set `RECORDED_RESPONSES` to the Fixtures folder and `RECORDED_PLACE` to a name such as "newquay".
private struct RecordedResponses: HTTPClient {
    private let folder: URL
    private let place: String

    init?(environment: [String: String]) {
        guard let path = environment["RECORDED_RESPONSES"], let place = environment["RECORDED_PLACE"] else { return nil }
        folder = URL(filePath: path)
        self.place = place
    }

    func data(for request: URLRequest) async throws -> (Data, URLResponse) {
        guard let url = request.url, let response = HTTPURLResponse(url: url, statusCode: 200, httpVersion: nil, headerFields: nil) else { throw URLError(.badURL) }
        let query = url.query() ?? ""
        let file = switch url.host() ?? "" {
        case "geocoding-api.open-meteo.com": "search_\(place)"
        case "marine-api.open-meteo.com": "\(place)_sea"
        default: query.contains("models=") ? "\(place)_storm" : query.contains("elevation=") ? "\(place)_ski" : "\(place)_town"
        }
        return (try Data(contentsOf: folder.appending(path: "\(file).json")), response)
    }
}
#endif
