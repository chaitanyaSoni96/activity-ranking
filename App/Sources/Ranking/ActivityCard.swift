import ActivityCore
import SwiftUI

struct ActivityCard: View {
    let rank: Int
    let activity: RankedActivity
    let isExpanded: Bool
    let toggle: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            if let score = activity.weekScore {
                Button(action: toggle) { summary(score) }
                    .buttonStyle(.plain)
                    .accessibilityLabel(spokenSummary(score))
                    .accessibilityValue(isExpanded ? "Expanded" : "Collapsed")
                    .accessibilityHint("Shows or hides each day")
                    .accessibilityIdentifier("card-\(activity.activity)")
                DayStrip(days: activity.days)
                if isExpanded {
                    ForEach(Array(activity.days.enumerated()), id: \.element.id) { index, day in
                        Divider()
                        DayRow(day: day, isLessCertain: DayStrip.isLessCertain(index))
                    }
                }
                notes
            } else {
                VStack(alignment: .leading, spacing: 4) {
                    Label(activity.activity.title, systemImage: activity.activity.symbol).font(.headline)
                    Text((activity.unavailable ?? .noData).message).font(.subheadline)
                }
                .foregroundStyle(.quietText)
                .accessibilityElement(children: .combine)
                .accessibilityIdentifier("card-\(activity.activity)")
            }
        }
        .padding()
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(Color(.secondarySystemGroupedBackground), in: .rect(cornerRadius: 16))
    }

    private func summary(_ score: Double) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            // Side by side when it fits, stacked at large text sizes.
            ViewThatFits(in: .horizontal) {
                HStack(alignment: .firstTextBaseline) {
                    title.lineLimit(1)
                    Spacer(minLength: 12)
                    ScoreText(score: score)
                    chevron
                }
                VStack(alignment: .leading, spacing: 4) {
                    title
                    HStack {
                        ScoreText(score: score)
                        Spacer()
                        chevron
                    }
                }
            }
            if let best = activity.bestDay, let bestScore = best.score {
                VStack(alignment: .leading, spacing: 2) {
                    Text("Best on \(best.day.formatted(.dateTime.weekday(.wide)))")
                    Text(bestScore.reasons.joined(separator: " · ")).foregroundStyle(.quietText)
                }
                .font(.subheadline)
            }
        }
        .contentShape(.rect)
    }

    private var title: some View {
        Label("\(rank). \(activity.activity.title)", systemImage: activity.activity.symbol).font(.headline)
    }

    private var chevron: some View {
        Image(systemName: "chevron.down")
            .font(.footnote.weight(.semibold))
            .foregroundStyle(.quietText)
            .rotationEffect(.degrees(isExpanded ? 180 : 0))
    }

    @ViewBuilder private var notes: some View {
        switch activity.activity {
        case .skiing:
            if let area = activity.skiArea {
                note("At \(area.name.isEmpty ? "the nearest ski area" : area.name), top \(Int(area.top).formatted()) m")
            }
        case .surfing:
            if let wind = activity.bestDay?.windFrom {
                note("Wind from the \(wind.name) on the best day. Wind direction and shelter aren’t scored.")
            } else {
                note("Wind direction and shelter aren’t scored.")
            }
        case .outdoor, .indoor:
            EmptyView()
        }
    }

    private func note(_ text: String) -> some View {
        Text(text).font(.footnote).foregroundStyle(.quietText)
    }

    private func spokenSummary(_ score: Double) -> String {
        var parts = ["Number \(rank), \(activity.activity.title)", "\(score.shown) out of 100, \(ScoreLabel(score).title)"]
        if let best = activity.bestDay, let bestScore = best.score {
            parts.append("Best day \(best.day.formatted(.dateTime.weekday(.wide))), \(bestScore.reasons.joined(separator: ", "))")
        }
        return parts.joined(separator: ". ")
    }
}

/// The number always comes with its word, so colour never carries the meaning alone.
struct ScoreText: View {
    let score: Double

    var body: some View {
        HStack(spacing: 6) {
            Circle().fill(ScoreLabel(score).color).frame(width: 10, height: 10)
            Text("\(score.shown)").bold().monospacedDigit()
            Text(ScoreLabel(score).title)
        }
        .fixedSize()
    }
}

/// Seven bars, one per day. Taller is better; later, less certain days are lighter.
struct DayStrip: View {
    let days: [RankedActivity.Day]
    @ScaledMetric(relativeTo: .caption) private var height = 36

    static func isLessCertain(_ index: Int) -> Bool { index >= 4 }

    var body: some View {
        HStack(alignment: .bottom, spacing: 6) {
            ForEach(Array(days.enumerated()), id: \.element.id) { index, day in
                VStack(spacing: 4) {
                    ZStack(alignment: .bottom) {
                        RoundedRectangle(cornerRadius: 4).fill(Color(.tertiarySystemFill))
                        if let score = day.score {
                            // The outline keeps the lighter bars easy to see.
                            RoundedRectangle(cornerRadius: 4)
                                .fill(ScoreLabel(score.value).color.opacity(Self.isLessCertain(index) ? 0.35 : 1))
                                .strokeBorder(ScoreLabel(score.value).color)
                                .frame(height: max(3, height * score.value / 100))
                        }
                    }
                    .frame(height: height)
                    Text(day.day.formatted(.dateTime.weekday(.narrow)))
                        .font(.caption2)
                        .foregroundStyle(.quietText)
                        .lineLimit(1)
                        .minimumScaleFactor(0.5)
                }
                .accessibilityElement(children: .ignore)
                .accessibilityLabel(day.spoken(isLessCertain: Self.isLessCertain(index)))
            }
        }
    }
}

private struct DayRow: View {
    let day: RankedActivity.Day
    let isLessCertain: Bool

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            ViewThatFits(in: .horizontal) {
                HStack {
                    date
                    Spacer(minLength: 12)
                    score
                }
                VStack(alignment: .leading, spacing: 4) {
                    date
                    score
                }
            }
            if let reasons = day.score?.reasons, !reasons.isEmpty {
                Text(reasons.joined(separator: " · ")).foregroundStyle(.quietText)
            }
            if let wind = day.windFrom {
                Text("Wind from the \(wind.name)").foregroundStyle(.quietText)
            }
        }
        .font(.subheadline)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(([day.spoken(isLessCertain: isLessCertain)] + (day.score?.reasons ?? []) + (day.windFrom.map { ["Wind from the \($0.name)"] } ?? [])).joined(separator: ", "))
    }

    private var date: some View {
        Text(day.day.formatted(.dateTime.weekday(.wide).day())).fontWeight(.medium)
    }

    @ViewBuilder private var score: some View {
        if let score = day.score {
            ScoreText(score: score.value)
        } else {
            Text("No data").foregroundStyle(.quietText)
        }
    }
}

private extension RankedActivity.Day {
    /// "Friday, 82, Great, less certain"
    func spoken(isLessCertain: Bool) -> String {
        let name = day.formatted(.dateTime.weekday(.wide))
        guard let score else { return "\(name), no data" }
        return "\(name), \(score.value.shown), \(ScoreLabel(score.value).title)\(isLessCertain ? ", less certain" : "")"
    }
}
