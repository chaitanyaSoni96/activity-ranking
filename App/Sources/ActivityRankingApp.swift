import SwiftUI

@main
struct ActivityRankingApp: App {
    private let dependencies = AppDependencies.current()

    var body: some Scene {
        WindowGroup {
            SearchView(weather: dependencies.weather)
        }
    }
}
