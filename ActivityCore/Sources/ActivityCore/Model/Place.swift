/// A town or city from the place search.
public struct Place: Identifiable, Hashable, Sendable {
    public let id: Int
    public let name: String
    /// Set only when another result has the same name, region and country.
    public let district: String?
    public let region: String?
    public let country: String?
    public let latitude: Double
    public let longitude: Double

    public init(id: Int, name: String, district: String? = nil, region: String?, country: String?, latitude: Double, longitude: Double) {
        self.id = id
        self.name = name
        self.district = district
        self.region = region
        self.country = country
        self.latitude = latitude
        self.longitude = longitude
    }

    /// "Cornwall, United Kingdom". Tells apart places that share a name.
    public var detail: String {
        [district, region, country].compactMap { $0 }.filter { !$0.isEmpty }.joined(separator: ", ")
    }
}
