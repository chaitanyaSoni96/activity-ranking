import Foundation
import Testing
@testable import ActivityCore

struct OpenMeteoClientTests {
    private func client(_ http: FakeHTTP) throws -> OpenMeteoClient {
        OpenMeteoClient(http: http, skiAreas: try .bundled())
    }

    @Test func searchReadsPlacesAndMissingRegions() async throws {
        let newquay = try await client(FakeHTTP(place: "newquay")).search("Newquay")
        #expect(newquay.first?.name == "Newquay")
        #expect(newquay.first?.detail == "England, United Kingdom")
        let singapore = try await client(FakeHTTP(place: "singapore")).search("Singapore")
        #expect(singapore.first?.region == nil)
        #expect(singapore.first?.detail == "Singapore")
    }

    @Test func searchWithNoMatchesIsEmpty() async throws {
        #expect(try await client(FakeHTTP(place: "none")).search("zzzzqqq").isEmpty)
    }

    @Test func inlandTownHasNoSurfOrSkiing() async throws {
        let http = FakeHTTP(place: "london")
        let week = try await client(http).week(for: Fixture.place("london"))
        #expect(week.days.count == 7)
        #expect(week.surf == .noSea)
        #expect(week.ski == .noneNearby)
        #expect(await http.urls.count == 3)
    }

    @Test func skiTownAsksForTheSkiAreasTopHeight() async throws {
        let http = FakeHTTP(place: "mayrhofen")
        let week = try await client(http).week(for: Fixture.place("mayrhofen"))
        guard case let .area(area) = week.ski else { Issue.record("No ski area"); return }
        #expect(area.name == "Mayrhofen Hippach")
        #expect(week.days.allSatisfy { $0.ski != nil })
        let query = try #require(await http.urls.first { FakeHTTP.kind($0) == .ski }?.query())
        #expect(query.contains("elevation=2468"))
        #expect(query.contains("timezone=auto"))
    }

    @Test func oneFailedRequestOnlyAffectsItsActivity() async throws {
        let sea = try await client(FakeHTTP(place: "newquay", failing: [.sea])).week(for: Fixture.place("newquay"))
        #expect(sea.surf == .failed)
        #expect(sea.days.allSatisfy { $0.outdoor != nil })

        let ski = try await client(FakeHTTP(place: "mayrhofen", failing: [.ski])).week(for: Fixture.place("mayrhofen"))
        #expect(ski.ski == .failed)

        let storm = try await client(FakeHTTP(place: "chicago", failing: [.storm])).week(for: Fixture.place("chicago"))
        #expect(storm.days.allSatisfy { $0.outdoor != nil })
    }

    @Test func oneDroppedConnectionIsRetried() async throws {
        let http = FakeHTTP(place: "mayrhofen", drops: [.ski: 1, .town: 1])
        let week = try await client(http).week(for: Fixture.place("mayrhofen"))
        #expect(week.days.allSatisfy { $0.ski != nil && $0.outdoor != nil })
        #expect(await http.urls.count == 6)
    }

    @Test func retriesOnlyOnce() async throws {
        let http = FakeHTTP(place: "newquay", drops: [.search: 2])
        await #expect(throws: URLError.self) { try await client(http).search("Newquay") }
        #expect(await http.urls.count == 2)
    }

    @Test func failedTownForecastFailsTheWeek() async throws {
        await #expect(throws: APIError.badStatus(500)) {
            try await client(FakeHTTP(place: "london", failing: [.town])).week(for: Fixture.place("london"))
        }
    }
}
