import Testing
@testable import ActivityCore

struct OutdoorScoringTests {
    let perfect = OutdoorInputs(rain: 0, maxTemperature: 24, sunShare: 0.8, wind: 10, gust: 20, stormy: false)

    private func score(_ change: (inout OutdoorInputs) -> Void) -> DayScore {
        var day = perfect
        change(&day)
        return OutdoorScoring.score(day)
    }

    @Test func perfectDayScores100() {
        #expect(abs(OutdoorScoring.score(perfect).value - 100) < 1e-9)
    }

    @Test func coldDryDecemberDayIsNotGreat() {
        let result = score { $0.maxTemperature = 5; $0.sunShare = 6 / 8.3; $0.wind = 12 }
        #expect(abs(result.value - 74.2) < 0.05)
        #expect(ScoreLabel(result.value) == .good)
        #expect(result.reasons.first == "High of 5°C")
    }

    @Test func gustsLimitTheWholeDay() {
        #expect(score { $0.gust = 50 }.value > 99)
        #expect(abs(score { $0.gust = 65 }.value - 55) < 1e-9)
        #expect(abs(score { $0.gust = 95 }.value - 10) < 1e-9)
        #expect(score { $0.gust = 72 }.reasons.first == "Gusts to 72 km/h")
    }

    @Test func stormLimitsTheDayTo50() {
        let result = score { $0.stormy = true }
        #expect(result.value == 50)
        #expect(result.reasons.first == "Thunderstorms possible")
    }

    @Test func lowestLimitWins() {
        #expect(abs(score { $0.stormy = true; $0.gust = 80 }.value - 10) < 1e-9)
    }

    @Test func limitNeverRaisesAScore() {
        let washout = score { $0.rain = 20; $0.maxTemperature = 0; $0.sunShare = 0 }
        let stormyWashout = score { $0.rain = 20; $0.maxTemperature = 0; $0.sunShare = 0; $0.stormy = true }
        #expect(stormyWashout.value == washout.value)
        #expect(washout.reasons.first == "Rain 20 mm")
    }

    @Test func indoorIsTheReverseWithAFloor() {
        #expect(abs(IndoorScoring.score(outdoor: OutdoorScoring.score(perfect)).value - 40) < 1e-9)
        let gale = IndoorScoring.score(outdoor: score { $0.gust = 90 })
        #expect(abs(gale.value - 94) < 1e-9)
        #expect(gale.reasons.first == "Outside: Gusts to 90 km/h")
        let wetGale = IndoorScoring.score(outdoor: score { $0.gust = 90; $0.rain = 20 })
        #expect(wetGale.reasons == ["Outside: Gusts to 90 km/h", "Rain 20 mm"])
    }
}
