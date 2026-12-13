import SwiftUI

struct ResortRow: View {
    let resort: Resort
    let isFavorite: Bool
    let today: String
    @Environment(\.dynamicTypeSize) private var typeSize

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(alignment: .firstTextBaseline) {
                VStack(alignment: .leading, spacing: 2) {
                    Text(resort.name).font(.headline)
                    Text("\(resort.town), \(resort.state)").font(.subheadline).foregroundStyle(.secondary)
                }
                Spacer(minLength: 8)
                if isFavorite {
                    Image(systemName: "star.fill").foregroundStyle(.yellow).accessibilityHidden(true)
                }
            }
            StatusBadge(status: resort.status)
            if resort.stale { StaleTag(updatedAt: resort.updatedAt) }

            if resort.status == .notReported {
                Text(resort.statusNote ?? "Conditions not reported.")
                    .font(.footnote).foregroundStyle(.secondary)
            } else {
                stats
            }
            if !resort.activeDiscounts(on: today).isEmpty {
                Label("Deal available", systemImage: "tag.fill").font(.caption.weight(.semibold)).foregroundStyle(.tint)
            }
        }
        .padding(.vertical, 4)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(resort.accessibilitySummary + (isFavorite ? ". Favorite" : ""))
    }

    @ViewBuilder private var stats: some View {
        let items: [(String, String)] = [
            ("Trails", resort.trailsText), ("Lifts", resort.liftsText),
            ("New 24h", Fmt.inches(resort.newSnow24hIn)), ("Ticket", resort.verifiedPrice.map(Fmt.dollars) ?? "unverified"),
        ]
        if typeSize.isAccessibilitySize {
            VStack(alignment: .leading, spacing: 6) {
                ForEach(items, id: \.0) { Stat(title: $0.0, value: $0.1) }
            }
        } else {
            HStack(alignment: .top, spacing: 8) {
                ForEach(items, id: \.0) { Stat(title: $0.0, value: $0.1) }
            }
        }
    }
}
