import Foundation

/// Open-Meteo's column format: `{"time": [...], "field": [1.0, null, ...]}`.
struct WeatherTable: Decodable {
    let times: [String]
    private let columns: [String: [Double?]]

    private struct Key: CodingKey {
        let stringValue: String
        var intValue: Int? { nil }
        init(stringValue: String) { self.stringValue = stringValue }
        init?(intValue: Int) { nil }
    }

    init(from decoder: any Decoder) throws {
        let container = try decoder.container(keyedBy: Key.self)
        times = try container.decode([String].self, forKey: Key(stringValue: "time"))
        var columns: [String: [Double?]] = [:]
        for key in container.allKeys where key.stringValue != "time" {
            columns[key.stringValue] = try container.decode([Double?].self, forKey: key)
        }
        guard columns.values.allSatisfy({ [count = times.count] in $0.count == count }) else { throw APIError.unexpectedResponse }
        self.columns = columns
    }

    /// Known values by day. Open-Meteo uses one UTC offset for the whole response, so in a week when the
    /// clocks change, hours after the change are one off from local time.
    func byDay(_ field: String, daytimeOnly: Bool = true) -> [CalendarDay: [Double]] {
        var result: [CalendarDay: [Double]] = [:]
        for (time, value) in zip(times, columns[field] ?? []) {
            guard let value, !daytimeOnly || Self.isDaytime(time) else { continue }
            result[Self.day(time), default: []].append(value)
        }
        return result
    }

    /// How many 08:00-18:00 rows each day has, known or not.
    var daytimeHours: [CalendarDay: Int] {
        times.filter(Self.isDaytime).reduce(into: [:]) { $0[Self.day($1), default: 0] += 1 }
    }

    func value(_ field: String, at row: Int) -> Double? {
        columns[field]?[row]
    }

    /// For daily tables, where each row is a day.
    func daily(_ field: String) -> [CalendarDay: Double] {
        byDay(field, daytimeOnly: false).compactMapValues(\.first)
    }

    static func day(_ time: String) -> CalendarDay { CalendarDay(String(time.prefix(10))) }

    /// 08:00-18:00, both ends included.
    static func isDaytime(_ time: String) -> Bool {
        guard let hour = Int(time.dropFirst(11).prefix(2)) else { return false }
        return (8...18).contains(hour)
    }
}

struct ForecastResponse: Decodable {
    let hourly: WeatherTable
    let daily: WeatherTable?
}

struct SearchResponse: Decodable {
    struct Result: Decodable {
        let id: Int
        let name: String
        let latitude: Double
        let longitude: Double
        let country: String?
        let admin1: String?
        let admin2: String?
        let admin3: String?
        let feature_code: String?
    }

    /// Missing when nothing matched.
    let results: [Result]?

    /// Towns and cities only: the search also returns airports, islands and mountain ranges.
    var places: [Place] {
        let towns = (results ?? []).filter { $0.feature_code?.hasPrefix("PPL") ?? true }.prefix(10)
        let lookalikes = Dictionary(grouping: towns) { [$0.name, $0.admin1, $0.country] }
        return towns.map { town in
            let others = lookalikes[[town.name, town.admin1, town.country]] ?? []
            var district: String?
            if others.count > 1 {
                district = Set(others.map(\.admin2)).count == others.count ? town.admin2 : town.admin3 ?? town.admin2
            }
            return Place(id: town.id, name: town.name, district: district, region: town.admin1, country: town.country, latitude: town.latitude, longitude: town.longitude)
        }
    }
}
