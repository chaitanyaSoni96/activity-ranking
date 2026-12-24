/// Where the wind comes from, to the nearest eighth.
public enum CompassPoint: Int, CaseIterable, Sendable {
    case north, northEast, east, southEast, south, southWest, west, northWest

    public init(degrees: Double) {
        let eighth = Int((degrees / 45).rounded()) % 8
        self = Self.allCases[(eighth + 8) % 8]
    }
}
