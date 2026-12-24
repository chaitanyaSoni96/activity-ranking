import Testing
@testable import ActivityCore

struct BandTests {
    let band = Band((0, 100), (10, 50), (20, 0))

    @Test(arguments: [(-5.0, 100.0), (0, 100), (5, 75), (10, 50), (15, 25), (20, 0), (99, 0)])
    func interpolatesAndClamps(x: Double, expected: Double) {
        #expect(band(x) == expected)
    }

    @Test(arguments: [(75.0, ScoreLabel.great), (74.5, .great), (74.4, .good), (50, .good), (49.4, .fair), (25, .fair), (24.4, .poor), (0, .poor)])
    func labelsUseTheRoundedScore(score: Double, expected: ScoreLabel) {
        #expect(ScoreLabel(score) == expected)
    }
}
