import Foundation
import Testing
@testable import ActivityCore

/// The Swift scores must match `scripts/reference_score.py`, which was written separately from the same rules.
struct CrossCheckTests {
    struct Expected: Decodable {
        let days: [String]
        let scores: [String: [Double?]]
        let week: [String: Double?]
        let ranking: [String]
    }

    @Test(arguments: ["newquay", "mayrhofen", "london", "chicago"])
    func matchesThePythonReference(name: String) async throws {
        let expected = try #require(JSONDecoder().decode([String: Expected].self, from: Fixture.data("expected"))[name])
        let client = OpenMeteoClient(http: FakeHTTP(place: name), skiAreas: try .bundled())
        let ranking = try await WeekRanking(client.week(for: Fixture.place(name)))

        #expect(ranking.activities.map { "\($0.activity)" } == expected.ranking)
        for activity in ranking.activities {
            let key = "\(activity.activity)"
            #expect(activity.days.map(\.day.iso) == expected.days)
            let scores = try #require(expected.scores[key])
            for (day, score) in zip(activity.days, scores) {
                #expect(isClose(day.score?.value, score), "\(name) \(key) \(day.day.iso)")
            }
            #expect(isClose(activity.weekScore, expected.week[key] ?? nil), "\(name) \(key) week")
        }
    }

    private func isClose(_ a: Double?, _ b: Double?) -> Bool {
        switch (a, b) {
        case (nil, nil): true
        case let (a?, b?): abs(a - b) < 0.01
        default: false
        }
    }
}
