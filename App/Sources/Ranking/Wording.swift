import ActivityCore
import SwiftUI

extension Activity {
    var title: String {
        switch self {
        case .skiing: "Skiing"
        case .surfing: "Surfing"
        case .outdoor: "Outdoor sightseeing"
        case .indoor: "Indoor sightseeing"
        }
    }

    var symbol: String {
        switch self {
        case .skiing: "figure.skiing.downhill"
        case .surfing: "figure.surfing"
        case .outdoor: "binoculars"
        case .indoor: "building.columns"
        }
    }
}

extension ScoreLabel {
    var title: String {
        switch self {
        case .great: "Great"
        case .good: "Good"
        case .fair: "Fair"
        case .poor: "Poor"
        }
    }

    var color: Color {
        switch self {
        case .great: Color(light: 0x18803A, dark: .systemGreen)
        case .good: Color(light: 0x007A87, dark: .systemTeal)
        case .fair: Color(light: 0xB85C00, dark: .systemOrange)
        case .poor: Color(light: 0x6E6E73, dark: .systemGray)
        }
    }
}

/// Apple's own colours are faint on white, so light mode uses darker ones.
private extension Color {
    init(light: Int, dark: UIColor) {
        self.init(uiColor: UIColor { traits in
            guard traits.userInterfaceStyle != .dark else { return dark }
            return UIColor(red: CGFloat(light >> 16 & 0xFF) / 255, green: CGFloat(light >> 8 & 0xFF) / 255, blue: CGFloat(light & 0xFF) / 255, alpha: 1)
        })
    }
}

extension ShapeStyle where Self == Color {
    /// For supporting text. The system's secondary colour is hard to read at footnote size in light mode.
    static var quietText: Color { Color(light: 0x5A5A60, dark: .secondaryLabel) }
}

extension RankedActivity.Unavailable {
    var message: String {
        switch self {
        case .noSea: "No surf here"
        case .noSkiArea: "No ski area within 25 km"
        case .couldNotLoad: "Couldn’t load. Pull down to try again."
        case .noData: "No forecast data for this place"
        }
    }
}

extension CompassPoint {
    var name: String {
        switch self {
        case .north: "north"
        case .northEast: "north-east"
        case .east: "east"
        case .southEast: "south-east"
        case .south: "south"
        case .southWest: "south-west"
        case .west: "west"
        case .northWest: "north-west"
        }
    }
}

extension CalendarDay {
    /// Always formatted in UTC, because the date is already the place's own.
    func formatted(_ style: Date.FormatStyle) -> String {
        var style = style
        style.timeZone = .gmt
        return utcDate?.formatted(style) ?? iso
    }
}
