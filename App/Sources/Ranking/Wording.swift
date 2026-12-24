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
        case .great: .green
        case .good: .teal
        case .fair: .orange
        case .poor: .gray
        }
    }
}

extension RankedActivity.Unavailable {
    var message: String {
        switch self {
        case .noSea: "Not available here: no sea nearby"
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
