import Testing
@testable import ActivityCore

struct SkiScoringTests {
    let perfect = SkiInputs(snowDepth: 0.7, maxTemperature: 0, freshSnow: 10, wind: 10, gust: 30, sunshineHours: 5)

    private func score(_ change: (inout SkiInputs) -> Void) -> DayScore {
        var day = perfect
        change(&day)
        return SkiScoring.score(day)
    }

    @Test func deepSnowAndCalmSunScores100() {
        #expect(abs(SkiScoring.score(perfect).value - 100) < 1e-9)
    }

    @Test func thinSnowLimitsTheDayGradually() {
        #expect(score { $0.snowDepth = 0 }.value == 0)
        #expect(score { $0.snowDepth = 0.05 }.value == 0)
        #expect(abs(score { $0.snowDepth = 0.10 }.value - 50) < 1e-9)
        #expect(score { $0.snowDepth = 0.15 }.value > 70)
        #expect(score { $0.snowDepth = 0.06 }.reasons.first == "Little natural snow; check the resort")
    }

    @Test func freshSnowCannotRescueBareGround() {
        #expect(score { $0.snowDepth = 0.02; $0.freshSnow = 15 }.value == 0)
    }

    @Test func gustsLimitTheDay() {
        #expect(score { $0.gust = 60 }.value > 99)
        #expect(abs(score { $0.gust = 72.5 }.value - 55) < 1e-9)
        #expect(abs(score { $0.gust = 100 }.value - 10) < 1e-9)
    }

    @Test func warmDaysLoseTemperaturePoints() {
        #expect(abs(score { $0.maxTemperature = 15 }.value - 80) < 1e-9)
    }

    @Test func bitterColdLosesTemperaturePoints() {
        #expect(abs(score { $0.maxTemperature = -10 }.value - 100) < 1e-9)
        #expect(abs(score { $0.maxTemperature = -20 }.value - 86) < 1e-9)
        #expect(abs(score { $0.maxTemperature = -30 }.value - 80) < 1e-9)
    }
}
