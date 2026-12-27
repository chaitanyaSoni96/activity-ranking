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

    @Test func searchKeepsOnlyTowns() async throws {
        // The recording also has the country, its island, an airport, a road and a park.
        let singapore = try await client(FakeHTTP(place: "singapore")).search("Singapore")
        #expect(singapore.map(\.detail) == ["Singapore", "Limpopo, South Africa", "Singapore"])
        let newquay = try await client(FakeHTTP(place: "newquay")).search("Newquay")
        #expect(newquay.map(\.name) == ["Newquay"])
    }

    @Test func townsThatWouldLookTheSameShowTheirDistrict() async throws {
        let places = try await client(FakeHTTP(place: "munster")).search("Münster")
        #expect(places.count == 10)
        #expect(Set(places.map { $0.name + $0.detail }).count == 10)
        #expect(places.map(\.detail).contains("Haut-Rhin, Grand Est, France"))
        #expect(places.first?.detail == "North Rhine-Westphalia, Germany")
    }

    @Test func townsInTheSameDistrictShowTheNextLevelDown() throws {
        func row(_ id: Int, _ admin3: String) -> String {
            #"{"id": \#(id), "name": "Münster", "latitude": 50, "longitude": 8, "country": "Germany", "admin1": "Hesse", "admin2": "Darmstadt", "admin3": "\#(admin3)", "feature_code": "PPL"}"#
        }
        let json = #"{"results": [\#(row(1, "Wetteraukreis")), \#(row(2, "Darmstadt-Dieburg"))]}"#
        let places = try JSONDecoder().decode(SearchResponse.self, from: Data(json.utf8)).places
        #expect(places.map(\.detail) == ["Wetteraukreis, Hesse, Germany", "Darmstadt-Dieburg, Hesse, Germany"])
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
        #expect(!storm.hasStormForecast)
        #expect(sea.hasStormForecast)
    }

    @Test func oneDroppedConnectionIsRetried() async throws {
        let http = FakeHTTP(place: "mayrhofen", drops: [.ski: 1, .town: 1])
        let week = try await client(http).week(for: Fixture.place("mayrhofen"))
        #expect(week.days.allSatisfy { $0.ski != nil && $0.outdoor != nil })
        #expect(await http.urls.count == 6)
    }

    @Test func oneServerErrorIsRetried() async throws {
        let http = FakeHTTP(place: "newquay", serverErrors: [.search: 1])
        #expect(try await client(http).search("Newquay").count == 1)
        #expect(await http.urls.count == 2)
    }

    @Test func beingOfflineIsNotRetried() async throws {
        let http = FakeHTTP(place: "newquay", drops: [.search: 1], dropCode: .notConnectedToInternet)
        await #expect(throws: URLError.self) { try await client(http).search("Newquay") }
        #expect(await http.urls.count == 1)
    }

    @Test func asksForSevenDaysAndWaitsSixSeconds() async throws {
        let http = FakeHTTP(place: "mayrhofen")
        _ = try await client(http).week(for: Fixture.place("mayrhofen"))
        #expect(await http.urls.allSatisfy { $0.query()?.contains("forecast_days=7") == true })
        #expect(await http.timeouts == [6, 6, 6, 6])
    }

    @Test func aCancelledWeekIsNotPassedOffAsAPartialOne() async throws {
        let client = try client(FakeHTTP(place: "newquay"))
        let task = Task {
            withUnsafeCurrentTask { $0?.cancel() }
            return try await client.week(for: Fixture.place("newquay"))
        }
        await #expect(throws: CancellationError.self) { try await task.value }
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
