/// Declared in tie-break order.
public enum Activity: Int, CaseIterable, Identifiable, Sendable {
    case skiing, surfing, outdoor, indoor

    public var id: Self { self }
}

public struct DayScore: Equatable, Sendable {
    /// 0-100, unrounded.
    public let value: Double
    /// Up to two, most important first.
    public let reasons: [String]
}
