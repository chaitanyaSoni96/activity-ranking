/// Maps a measurement to 0-100: linear between points, flat beyond the ends.
struct Band: Sendable {
    private let points: [(x: Double, y: Double)]

    init(_ points: (Double, Double)...) {
        precondition(points.count >= 2 && zip(points, points.dropFirst()).allSatisfy { $0.0 < $1.0 }, "Band points must be in ascending order")
        self.points = points.map { (x: $0.0, y: $0.1) }
    }

    func callAsFunction(_ x: Double) -> Double {
        guard let upper = points.firstIndex(where: { x <= $0.x }) else { return points[points.count - 1].y }
        guard upper > 0 else { return points[0].y }
        let (a, b) = (points[upper - 1], points[upper])
        return a.y + (b.y - a.y) * (x - a.x) / (b.x - a.x)
    }
}
