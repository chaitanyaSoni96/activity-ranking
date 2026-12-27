import ActivityCore
import Observation

@MainActor @Observable
final class RankingModel {
    enum State: Equatable {
        case loading, loaded(WeekRanking), failed
    }

    let place: Place
    private(set) var state = State.loading
    /// The last refresh failed, so the ranking on screen is an earlier one.
    private(set) var isShowingEarlierForecast = false

    private let weather: any WeatherService

    init(place: Place, weather: any WeatherService) {
        self.place = place
        self.weather = weather
    }

    /// Keeps the current ranking on screen while refreshing, and if the refresh brings back less than it already shows.
    func load() async {
        if state == .failed { state = .loading }
        do {
            let ranking = WeekRanking(try await weather.week(for: place))
            if case let .loaded(earlier) = state, !ranking.missing.isSubset(of: earlier.missing) {
                isShowingEarlierForecast = true
            } else {
                state = .loaded(ranking)
                isShowingEarlierForecast = false
            }
        } catch {
            guard !Task.isCancelled else { return }
            if case .loaded = state { isShowingEarlierForecast = true } else { state = .failed }
        }
    }
}
