public enum ScoreLabel: Sendable {
    case poor, fair, good, great

    /// Uses the rounded number the user sees, so 74.5 shows as 75 and reads "Great".
    public init(_ score: Double) {
        switch score.shown {
        case 75...: self = .great
        case 50...: self = .good
        case 25...: self = .fair
        default: self = .poor
        }
    }
}

public extension Double {
    /// The whole number shown for a score. Number formatting rounds halves differently, so always display this.
    var shown: Int { Int(rounded()) }
}
