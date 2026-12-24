import ActivityCore
import Foundation
import Testing
@testable import ActivityRanking

@MainActor
struct RankingModelTests {
    private let offline = Result<WeekWeather, URLError>.failure(URLError(.notConnectedToInternet))

    @Test func ranksTheLoadedWeek() async {
        let model = RankingModel(place: .newquay, weather: FakeWeather(weeks: [.success(.sample())]))
        #expect(model.state == .loading)
        await model.load()
        #expect(model.state == .loaded(WeekRanking(.sample())))
    }

    @Test func partialFailureStillRanksTheRest() async throws {
        let model = RankingModel(place: .newquay, weather: FakeWeather(weeks: [.success(.sample(surf: .failed))]))
        await model.load()
        guard case let .loaded(ranking) = model.state else { Issue.record("Not loaded"); return }
        #expect(ranking.activities.first?.activity == .outdoor)
        #expect(ranking.activities.first { $0.activity == .surfing }?.unavailable == .couldNotLoad)
    }

    @Test func failureThenRetry() async {
        let model = RankingModel(place: .newquay, weather: FakeWeather(weeks: [offline, .success(.sample())]))
        await model.load()
        #expect(model.state == .failed)
        await model.load()
        #expect(model.state == .loaded(WeekRanking(.sample())))
    }

    @Test func failedRefreshKeepsTheRanking() async {
        let model = RankingModel(place: .newquay, weather: FakeWeather(weeks: [.success(.sample()), offline]))
        await model.load()
        await model.load()
        #expect(model.state == .loaded(WeekRanking(.sample())))
    }

    @Test func refreshReplacesTheRanking() async {
        let model = RankingModel(place: .newquay, weather: FakeWeather(weeks: [.success(.sample()), .success(.sample(rain: 20))]))
        await model.load()
        await model.load()
        #expect(model.state == .loaded(WeekRanking(.sample(rain: 20))))
    }
}
