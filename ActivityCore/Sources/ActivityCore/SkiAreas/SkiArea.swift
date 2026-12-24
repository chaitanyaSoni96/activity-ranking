import Foundation

public struct SkiArea: Equatable, Sendable {
    public let name: String
    public let latitude: Double
    public let longitude: Double
    /// Metres.
    public let base: Double
    public let top: Double
    public let lifts: Int

    public init(name: String, latitude: Double, longitude: Double, base: Double, top: Double, lifts: Int) {
        self.name = name
        self.latitude = latitude
        self.longitude = longitude
        self.base = base
        self.top = top
        self.lifts = lifts
    }
}

extension SkiArea: Decodable {
    /// Rows are `[name, latitude, longitude, base, top, lifts]` to keep the bundled file small.
    public init(from decoder: any Decoder) throws {
        var row = try decoder.unkeyedContainer()
        name = try row.decode(String.self)
        latitude = try row.decode(Double.self)
        longitude = try row.decode(Double.self)
        base = try row.decode(Double.self)
        top = try row.decode(Double.self)
        lifts = try row.decode(Int.self)
    }
}

/// Finds the ski area a town most likely serves.
public struct SkiAreaFinder: Sendable {
    private static let radiusKm = 25.0
    private let areas: [SkiArea]

    public init(areas: [SkiArea]) {
        self.areas = areas
    }

    /// The bundled OpenSkiData extract.
    public static func bundled() throws -> SkiAreaFinder {
        guard let url = Bundle.module.url(forResource: "ski_areas", withExtension: "json") else { throw CocoaError(.fileNoSuchFile) }
        return SkiAreaFinder(areas: try JSONDecoder().decode([SkiArea].self, from: Data(contentsOf: url)))
    }

    /// Prefers big areas, and near ones more strongly.
    public func area(latitude: Double, longitude: Double) -> SkiArea? {
        areas
            .map { (area: $0, km: Self.distanceKm(latitude, longitude, $0.latitude, $0.longitude)) }
            .filter { $0.km <= Self.radiusKm }
            .max { Self.pull($0) < Self.pull($1) }?
            .area
    }

    private static func pull(_ candidate: (area: SkiArea, km: Double)) -> Double {
        Double(candidate.area.lifts) / pow(candidate.km + 5, 2)
    }

    private static func distanceKm(_ lat1: Double, _ lon1: Double, _ lat2: Double, _ lon2: Double) -> Double {
        let radians = Double.pi / 180
        let a = pow(sin((lat2 - lat1) * radians / 2), 2) + cos(lat1 * radians) * cos(lat2 * radians) * pow(sin((lon2 - lon1) * radians / 2), 2)
        return 12_742 * asin(sqrt(a))
    }
}
