import Testing
@testable import ActivityCore

struct WeekRankingTests {
    private let day = OutdoorInputs(rain: 0, maxTemperature: 24, sunShare: 0.8, wind: 10, gust: 20, stormy: false)
    private let swell = SurfInputs(waveHeight: 1.5, wavePeriod: 11, wind: 8, windDirection: 315, stormy: false)

    private func week(outdoor: [OutdoorInputs?], surf: [SurfInputs?] = [], surfSource: WeekWeather.SurfSource = .noSea) -> WeekRanking {
        WeekRanking(WeekWeather(
            days: outdoor.enumerated().map { index, inputs in
                DayWeather(day: CalendarDay("2026-12-2\(index)"), outdoor: inputs, surf: index < surf.count ? surf[index] : nil, ski: nil)
            },
            ski: .noneNearby, surf: surfSource
        ))
    }

    private func gusty(_ gust: Double) -> OutdoorInputs {
        var copy = day
        copy.gust = gust
        return copy
    }

    private func find(_ activity: Activity, in ranking: WeekRanking) throws -> RankedActivity {
        try #require(ranking.activities.first { $0.activity == activity })
    }

    @Test func outdoorUsesBestThreeDaysAndIndoorUsesAll() throws {
        let ranking = week(outdoor: [day, day, day, gusty(90), gusty(90), gusty(90), gusty(90)])
        let outdoor = try #require(find(.outdoor, in: ranking).weekScore)
        let indoor = try #require(find(.indoor, in: ranking).weekScore)
        let everyDay: Double = (3 * 40 + 4 * 94) / 7
        #expect(abs(outdoor - 100) < 1e-9)
        #expect(abs(indoor - everyDay) < 1e-9)
    }

    @Test func missingDaysAreSkippedNotCountedAsZero() throws {
        let outdoor = try find(.outdoor, in: week(outdoor: [nil, day, nil]))
        let score = try #require(outdoor.weekScore)
        #expect(abs(score - 100) < 1e-9)
        #expect(outdoor.days.map { $0.score == nil } == [true, false, true])
    }

    @Test func unavailableActivitiesGoLastWithAReason() throws {
        let ranking = week(outdoor: [day])
        #expect(ranking.activities.map(\.activity) == [.outdoor, .indoor, .skiing, .surfing])
        #expect(try find(.skiing, in: ranking).unavailable == .noSkiArea)
        #expect(try find(.surfing, in: ranking).unavailable == .noSea)
        #expect(try find(.surfing, in: week(outdoor: [day], surfSource: .failed)).unavailable == .couldNotLoad)
    }

    @Test func namesTheForecastsThatDidNotLoad() {
        let days = [DayWeather(day: CalendarDay("2026-12-20"), outdoor: day, surf: nil, ski: nil)]
        #expect(WeekRanking(WeekWeather(days: days, ski: .noneNearby, surf: .noSea)).missing.isEmpty)
        #expect(WeekRanking(WeekWeather(days: days, ski: .failed, surf: .failed, hasStormForecast: false)).missing == [.ski, .sea, .storms])
    }

    @Test func noDataAtAllLeavesNothingRanked() {
        let ranking = week(outdoor: [nil, nil])
        #expect(ranking.activities.allSatisfy { $0.weekScore == nil && $0.unavailable != nil })
        #expect(!ranking.isCloseCall)
    }

    @Test func exactTiesFollowTheFixedOrder() {
        let ranking = week(outdoor: [gusty(80)], surf: [SurfInputs(waveHeight: 1.5, wavePeriod: 11, wind: 60, windDirection: nil, stormy: false)], surfSource: .available)
        #expect(ranking.activities.map(\.activity) == [.indoor, .surfing, .outdoor, .skiing])
    }

    // Surf scores 100 here; a gust of 50 + n/3 limits outdoor to 100 - n.
    @Test(arguments: [(4.99, true), (5.01, false)])
    func closeCallNeedsAGapOfFiveOrLess(gap: Double, expected: Bool) {
        let ranking = week(outdoor: [gusty(50 + gap / 3)], surf: [swell], surfSource: .available)
        #expect(ranking.isCloseCall == expected)
    }

    @Test func bestDayIsTheEarliestOfATie() throws {
        let outdoor = try find(.outdoor, in: week(outdoor: [gusty(70), day, day]))
        #expect(outdoor.bestDay?.day == CalendarDay("2026-12-21"))
    }

    @Test func surfDaysCarryTheWindDirection() throws {
        let surf = try find(.surfing, in: week(outdoor: [day], surf: [swell], surfSource: .available))
        #expect(surf.days.first?.windFrom == .northWest)
    }

    @Test(arguments: [(0.0, CompassPoint.north), (22, .north), (23, .northEast), (180, .south), (338, .north), (360, .north)])
    func compassRoundsToTheNearestEighth(degrees: Double, expected: CompassPoint) {
        #expect(CompassPoint(degrees: degrees) == expected)
    }
}
