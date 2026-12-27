import ActivityCore
import SwiftUI

struct SearchView: View {
    private let weather: any WeatherService
    @State private var model: SearchModel
    @State private var retries = 0

    init(weather: any WeatherService) {
        self.weather = weather
        _model = State(initialValue: SearchModel(weather: weather))
    }

    var body: some View {
        NavigationStack {
            content
                .navigationTitle("Activity Ranking")
                .navigationDestination(for: Place.self) { RankingView(place: $0, weather: weather) }
                .searchable(text: $model.query, placement: .navigationBarDrawer(displayMode: .always), prompt: "City or town")
                .autocorrectionDisabled()
                .task(id: SearchTrigger(query: model.query, retries: retries)) { await model.search() }
        }
    }

    @ViewBuilder private var content: some View {
        switch model.state {
        case .idle:
            ContentUnavailableView(
                "Where are you going?", systemImage: "map",
                description: Text("Search for a city or town to see how the next 7 days suit skiing, surfing and sightseeing.")
            )
        case .loading:
            ProgressView("Searching")
                .frame(maxWidth: .infinity, maxHeight: .infinity)
        case let .loaded(places):
            List(places) { place in
                NavigationLink(value: place) {
                    VStack(alignment: .leading) {
                        Text(place.name).font(.headline)
                        if !place.detail.isEmpty {
                            Text(place.detail).font(.subheadline).foregroundStyle(.quietText)
                        }
                    }
                }
            }
            .listStyle(.plain)
        case let .noMatches(name):
            ContentUnavailableView("No places match “\(name)”", systemImage: "magnifyingglass", description: Text("Check the spelling, or try a larger town nearby."))
        case .failed:
            LoadFailedView(message: "The search didn’t go through.") { retries += 1 }
        }
    }
}

private struct SearchTrigger: Equatable {
    let query: String
    let retries: Int
}
