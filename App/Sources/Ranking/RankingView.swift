import ActivityCore
import SwiftUI

struct RankingView: View {
    @State private var model: RankingModel
    @State private var expanded: Set<Activity> = []

    init(place: Place, weather: any WeatherService) {
        _model = State(initialValue: RankingModel(place: place, weather: weather))
    }

    var body: some View {
        content
            .navigationTitle(model.place.name)
            .navigationBarTitleDisplayMode(.inline)
            .background(Color(.systemGroupedBackground))
            .task { if model.state == .loading { await model.load() } }
    }

    @ViewBuilder private var content: some View {
        switch model.state {
        case .loading:
            ProgressView("Checking the next 7 days")
                .frame(maxWidth: .infinity, maxHeight: .infinity)
        case .failed:
            LoadFailedView(message: "The forecast didn’t arrive.") { Task { await model.load() } }
        case let .loaded(ranking):
            ScrollView {
                VStack(alignment: .leading, spacing: 12) {
                    header(ranking)
                    ForEach(Array(ranking.activities.enumerated()), id: \.element.id) { index, activity in
                        ActivityCard(rank: index + 1, activity: activity, isExpanded: expanded.contains(activity.id)) { toggle(activity.id) }
                    }
                    Footer()
                }
                .padding()
            }
            .refreshable { await model.load() }
        }
    }

    private func header(_ ranking: WeekRanking) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            if !model.place.detail.isEmpty {
                Text(model.place.detail)
            }
            if let days = ranking.activities.first?.days, let first = days.first, let last = days.last {
                Text("\(first.day.formatted(.dateTime.weekday().day().month())) – \(last.day.formatted(.dateTime.weekday().day().month()))")
                    .foregroundStyle(.quietText)
            }
            if model.isShowingEarlierForecast {
                Label("Couldn’t refresh. Showing the earlier forecast.", systemImage: "arrow.clockwise")
            }
            if ranking.missing.contains(.storms) {
                Label("Storm forecast didn’t load, so storm warnings may be missing.", systemImage: "cloud.bolt")
            }
            if ranking.isCloseCall {
                Label("Close call: the top two are within 5 points", systemImage: "equal.circle")
                    .padding(.top, 2)
            }
            Text("Days 5–7 are less certain: scores are typically about 10 points off.")
                .font(.footnote)
                .foregroundStyle(.quietText)
        }
        .font(.subheadline)
    }

    private func toggle(_ activity: Activity) {
        withAnimation {
            if expanded.remove(activity) == nil { expanded.insert(activity) }
        }
    }
}

private struct Footer: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text("Scores are guidance, not safety advice. Check local conditions before you go.").foregroundStyle(Color.primary)
            Text("Weather data by [Open-Meteo.com](https://open-meteo.com) (CC BY 4.0), summarised into scores.")
            Text("Ski areas from [OpenSkiData](https://openskidata.org) / OpenSkiMap.org, © OpenStreetMap contributors (ODbL), Skimap.org, Who’s On First, © Mapterhorn.")
        }
        .font(.footnote)
        .foregroundStyle(.quietText)
        .padding(.top, 8)
    }
}
