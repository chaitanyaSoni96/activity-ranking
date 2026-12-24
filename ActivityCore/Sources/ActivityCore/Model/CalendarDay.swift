import Foundation

/// A date on the place's own calendar, such as "2026-12-24". It has no time zone, so it can't shift.
public struct CalendarDay: Hashable, Comparable, Sendable {
    public let iso: String

    public init(_ iso: String) {
        self.iso = iso
    }

    public static func < (a: CalendarDay, b: CalendarDay) -> Bool { a.iso < b.iso }

    /// Midnight UTC on this date. Format it with a UTC time zone.
    public var utcDate: Date? {
        try? Date(iso, strategy: .iso8601.year().month().day())
    }
}
