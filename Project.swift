import ProjectDescription

let bundleId = "dev.activityranking.app"
let destinations: Destinations = [.iPhone]
let deployment: DeploymentTargets = .iOS("18.0")

let project = Project(
    name: "ActivityRanking",
    packages: [.local(path: "ActivityCore")],
    settings: .settings(base: ["SWIFT_VERSION": "6.0", "SWIFT_STRICT_CONCURRENCY": "complete"]),
    targets: [
        .target(
            name: "ActivityRanking",
            destinations: destinations,
            product: .app,
            bundleId: bundleId,
            deploymentTargets: deployment,
            infoPlist: .extendingDefault(with: [
                "CFBundleDisplayName": "Activity Ranking",
                "UILaunchScreen": [:],
                "ITSAppUsesNonExemptEncryption": false,
            ]),
            sources: ["App/Sources/**"],
            dependencies: [.package(product: "ActivityCore")]
        ),
        .target(
            name: "ActivityRankingTests",
            destinations: destinations,
            product: .unitTests,
            bundleId: "\(bundleId).tests",
            deploymentTargets: deployment,
            sources: ["App/Tests/**"],
            dependencies: [.target(name: "ActivityRanking")]
        ),
        .target(
            name: "ActivityRankingUITests",
            destinations: destinations,
            product: .uiTests,
            bundleId: "\(bundleId).uitests",
            deploymentTargets: deployment,
            sources: ["App/UITests/**"],
            dependencies: [.target(name: "ActivityRanking")]
        ),
    ],
    schemes: [
        .scheme(
            name: "ActivityRanking",
            buildAction: .buildAction(targets: ["ActivityRanking"]),
            testAction: .targets(["ActivityRankingTests", "ActivityRankingUITests"]),
            runAction: .runAction(executable: "ActivityRanking")
        ),
    ]
)
