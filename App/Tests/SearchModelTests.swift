import ActivityCore
import Foundation
import Testing
@testable import ActivityRanking

@MainActor
struct SearchModelTests {
    private func model(_ weather: FakeWeather, query: String) -> SearchModel {
        let model = SearchModel(weather: weather, pause: {})
        model.query = query
        return model
    }

    @Test(arguments: ["", "N", "  N  "])
    func shortQueriesDoNotSearch(query: String) async {
        let weather = FakeWeather()
        let model = model(weather, query: query)
        await model.search()
        #expect(model.state == .idle)
        #expect(await weather.searches.isEmpty)
    }

    @Test func showsMatchesForTheTrimmedName() async {
        let weather = FakeWeather(places: .success([.newquay]))
        let model = model(weather, query: " Newquay ")
        await model.search()
        #expect(model.state == .loaded([.newquay]))
        #expect(await weather.searches == ["Newquay"])
    }

    @Test func noMatchesNamesTheQuery() async {
        let model = model(FakeWeather(), query: "zzzz")
        await model.search()
        #expect(model.state == .noMatches("zzzz"))
    }

    @Test func failureCanBeRetried() async {
        let weather = FakeWeather(places: .failure(URLError(.notConnectedToInternet)))
        let model = model(weather, query: "Newquay")
        await model.search()
        #expect(model.state == .failed)
        await weather.setPlaces(.success([.newquay]))
        await model.search()
        #expect(model.state == .loaded([.newquay]))
    }

    @Test func comingBackToTheSameResultsDoesNotSearchAgain() async {
        let weather = FakeWeather(places: .success([.newquay]))
        let model = model(weather, query: "Newquay")
        await model.search()
        await model.search()
        #expect(model.state == .loaded([.newquay]))
        #expect(await weather.searches == ["Newquay"])
    }

    @Test func resultsThatArriveAfterCancellationAreDropped() async {
        let model = model(FakeWeather(places: .success([.newquay]), isCancelledMidway: true), query: "Newquay")
        await Task { await model.search() }.value
        #expect(model.state == .loading)
    }

    @Test func typingAgainDuringThePauseSkipsTheOldSearch() async {
        let weather = FakeWeather(places: .success([.newquay]))
        let model = SearchModel(weather: weather, pause: { try await Task.sleep(for: .seconds(60)) })
        model.query = "New"
        let first = Task { await model.search() }
        await Task.yield()
        first.cancel()
        await first.value
        #expect(model.state == .idle)
        #expect(await weather.searches.isEmpty)
    }
}
