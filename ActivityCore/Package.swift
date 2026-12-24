// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "ActivityCore",
    platforms: [.iOS(.v18), .macOS(.v15)],
    products: [.library(name: "ActivityCore", targets: ["ActivityCore"])],
    targets: [
        .target(name: "ActivityCore", resources: [.process("SkiAreas/Resources")]),
        .testTarget(name: "ActivityCoreTests", dependencies: ["ActivityCore"], resources: [.copy("Fixtures")]),
    ]
)
