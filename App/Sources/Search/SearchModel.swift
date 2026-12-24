import ActivityCore
import Observation

@MainActor @Observable
final class SearchModel {
    enum State: Equatable {
        case idle, loading, loaded([Place]), noMatches(String), failed
    }

    var query = ""
    private(set) var state = State.idle

    /// The name the current results are for.
    private var loadedName: String?
    private let weather: any WeatherService
    private let pause: @Sendable () async throws -> Void

    init(weather: any WeatherService, pause: @escaping @Sendable () async throws -> Void = { try await Task.sleep(for: .milliseconds(300)) }) {
        self.weather = weather
        self.pause = pause
    }

    /// Runs once per change to `query`. The caller cancels the previous run, which drops both its pause and its request.
    func search() async {
        let name = query.trimmingCharacters(in: .whitespaces)
        guard name.count >= 2 else {
            state = .idle
            loadedName = nil
            return
        }
        // SwiftUI runs this again when the user comes back from a ranking; the results are still good.
        guard name != loadedName else { return }
        loadedName = nil
        do {
            try await pause()
            state = .loading
            let places = try await weather.search(name)
            try Task.checkCancellation()
            state = places.isEmpty ? .noMatches(name) : .loaded(places)
            loadedName = name
        } catch {
            // A newer search has taken over and owns the state now.
            guard !Task.isCancelled else { return }
            state = .failed
        }
    }
}
