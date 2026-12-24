import ActivityCore
import Observation

@MainActor @Observable
final class RankingModel {
    enum State: Equatable {
        case loading, loaded(WeekRanking), failed
    }

    let place: Place
    private(set) var state = State.loading

    private let weather: any WeatherService

    init(place: Place, weather: any WeatherService) {
        self.place = place
        self.weather = weather
    }

    /// Keeps the current ranking on screen while refreshing, and if the refresh fails.
    func load() async {
        if state == .failed { state = .loading }
        do {
            state = .loaded(WeekRanking(try await weather.week(for: place)))
        } catch {
            guard !Task.isCancelled, state == .loading else { return }
            state = .failed
        }
    }
}
