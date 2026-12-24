import Testing
@testable import ActivityCore

struct SkiAreaFinderTests {
    @Test(arguments: [
        ("Chamonix", 45.92375, 6.86933), ("Mayrhofen", 47.16716, 11.86293), ("Kitzbühel", 47.44637, 12.39215), ("Saalbach", 47.39153, 12.63666),
        ("Zermatt", 46.02126, 7.74912), ("Whistler", 50.11632, -122.95736), ("Truckee", 39.32796, -120.18325), ("Aspen", 39.1911, -106.81754),
        ("Niseko", 42.808, 140.684), ("Åre", 63.39909, 13.082), ("Aviemore", 57.19533, -3.8257),
    ])
    func findsAnAreaForSkiTowns(name: String, latitude: Double, longitude: Double) throws {
        let area = try #require(SkiAreaFinder.bundled().area(latitude: latitude, longitude: longitude))
        #expect(area.top - area.base >= 100)
    }

    @Test(arguments: [("London", 51.5085, -0.1257), ("Madrid", 40.4168, -3.7038), ("Miami", 25.7617, -80.1918)])
    func findsNothingNearOtherCities(name: String, latitude: Double, longitude: Double) throws {
        #expect(try SkiAreaFinder.bundled().area(latitude: latitude, longitude: longitude) == nil)
    }

    @Test func prefersABigAreaOverATinyNearerOne() {
        let tiny = SkiArea(name: "Tiny", latitude: 47, longitude: 11.01, base: 500, top: 700, lifts: 1)
        let big = SkiArea(name: "Big", latitude: 47, longitude: 11.05, base: 600, top: 2400, lifts: 40)
        #expect(SkiAreaFinder(areas: [tiny, big]).area(latitude: 47, longitude: 11)?.name == "Big")
    }
}
