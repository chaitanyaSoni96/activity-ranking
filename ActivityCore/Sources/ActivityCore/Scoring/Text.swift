import Foundation

/// Metric wording for reasons.
enum Text {
    static func whole(_ value: Double) -> String { Int(value.rounded()).formatted() }
    static func tenths(_ value: Double) -> String { value.formatted(.number.precision(.fractionLength(0...1))) }

    static func rain(_ mm: Double) -> String { mm < 0.1 ? "Dry" : "Rain \(tenths(mm)) mm" }
    static func high(_ celsius: Double) -> String { "High of \(whole(celsius))°C" }
    static func wind(_ kmh: Double) -> String { "Wind \(whole(kmh)) km/h" }
    static func gusts(_ kmh: Double) -> String { "Gusts to \(whole(kmh)) km/h" }
    static func sun(_ share: Double) -> String { share < 0.005 ? "No sun" : "Sunny \(whole(share * 100))% of daylight" }
    static func waves(_ metres: Double) -> String { "Waves \(tenths(metres)) m" }
    static func depth(_ metres: Double) -> String { "\(whole(metres * 100)) cm of snow" }
    static let storm = "Thunderstorms possible"
}
