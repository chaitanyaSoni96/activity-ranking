import Testing
@testable import ActivityCore

struct SurfScoringTests {
    let perfect = SurfInputs(waveHeight: 1.5, wavePeriod: 11, wind: 8, windDirection: 90, stormy: false)

    private func score(_ change: (inout SurfInputs) -> Void) -> DayScore {
        var day = perfect
        change(&day)
        return SurfScoring.score(day)
    }

    @Test func cleanMidsizeSwellScores100() {
        #expect(abs(SurfScoring.score(perfect).value - 100) < 1e-9)
    }

    @Test(arguments: [0.0, 0.25, 5, 6])
    func flatAndDangerousSeasScoreZero(height: Double) {
        let result = score { $0.waveHeight = height; $0.wavePeriod = 14 }
        #expect(result.value == 0)
        #expect(result.reasons.first?.hasPrefix("Waves") == true)
    }

    @Test func dayCannotBeatItsWaveHeight() {
        #expect(abs(score { $0.waveHeight = 3 }.value - 50) < 1e-9)
    }

    @Test func shortPeriodIsCappedAsChop() {
        let chop = score { $0.wavePeriod = 5.4 }
        #expect(chop.value == 25)
        #expect(chop.reasons.first == "Short wind chop")
        #expect(score { $0.wavePeriod = 5.5 }.value > 70)
    }

    @Test func strongWindAndStormsLimitTheDay() {
        #expect(abs(score { $0.wind = 35 }.value - 55) < 1e-9)
        #expect(abs(score { $0.wind = 60 }.value - 10) < 1e-9)
        #expect(score { $0.stormy = true }.value == 30)
    }

    @Test func windDirectionIsNeverScored() {
        #expect(score { $0.windDirection = 270 } == score { $0.windDirection = nil })
    }
}
