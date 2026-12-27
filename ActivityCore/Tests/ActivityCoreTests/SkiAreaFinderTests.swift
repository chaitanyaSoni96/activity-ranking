import Testing
@testable import ActivityCore

struct SkiAreaFinderTests {
    @Test(arguments: [
        ("Brévent/Flégère (Chamonix)", 45.92375, 6.86933), ("Mayrhofen Hippach", 47.16716, 11.86293), ("KitzSki", 47.44637, 12.39215), ("Skicircus Saalbach-Hinterglemm Leogang Fieberbrunn", 47.39153, 12.63666),
        ("Zermatt - Breuil-Cervinia, Breuil-Cervinia Ski Paradise", 46.02126, 7.74912), ("Whistler Blackcomb", 50.11632, -122.95736), ("Northstar at Tahoe Resort", 39.32796, -120.18325), ("Aspen Mountain", 39.1911, -106.81754),
        ("ニセコユナイテッド, Niseko United", 42.808, 140.684), ("Åre", 63.39909, 13.082), ("Cairngorm Mountain", 57.19533, -3.8257),
    ])
    func findsTheExpectedAreaForSkiTowns(expected: String, latitude: Double, longitude: Double) throws {
        let area = try #require(SkiAreaFinder.bundled().area(latitude: latitude, longitude: longitude))
        #expect(area.name == expected)
    }

    @Test(arguments: [("London", 51.5085, -0.1257), ("Madrid", 40.4168, -3.7038), ("Miami", 25.7617, -80.1918)])
    func findsNothingNearOtherCities(name: String, latitude: Double, longitude: Double) throws {
        #expect(try SkiAreaFinder.bundled().area(latitude: latitude, longitude: longitude) == nil)
    }

    // 0.01 degrees of latitude is 1.11 km.
    @Test(arguments: [(0.22, true), (0.23, false)])
    func looksNoFurtherThan25Km(degrees: Double, isFound: Bool) {
        let hill = SkiArea(name: "Hill", latitude: 47 + degrees, longitude: 11, base: 1000, top: 2000, lifts: 5)
        #expect((SkiAreaFinder(areas: [hill]).area(latitude: 47, longitude: 11) != nil) == isFound)
    }

    @Test func prefersABigAreaOverATinyNearerOne() {
        let tiny = SkiArea(name: "Tiny", latitude: 47, longitude: 11.01, base: 500, top: 700, lifts: 1)
        let big = SkiArea(name: "Big", latitude: 47, longitude: 11.05, base: 600, top: 2400, lifts: 40)
        #expect(SkiAreaFinder(areas: [tiny, big]).area(latitude: 47, longitude: 11)?.name == "Big")
    }
}
