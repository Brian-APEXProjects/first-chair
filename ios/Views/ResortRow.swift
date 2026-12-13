import SwiftUI

struct ResortRow: View {
    let resort: Resort
    let isFavorite: Bool
    let today: String
    var miles: Double? = nil
    var heldPass: String? = nil
    @Environment(\.dynamicTypeSize) private var typeSize

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            VStack(alignment: .leading, spacing: 8) {
                header
                if resort.stale { StaleTag(updatedAt: resort.updatedAt) }
                if resort.status == .notReported {
                    Text(resort.statusNote ?? "Conditions not reported.")
                        .font(.footnote).foregroundStyle(.secondary)
                } else {
                    if let share = resort.terrainShare {
                        ProgressView(value: share).tint(Color("StatusOpen")).accessibilityHidden(true)
                    }
                    stats
                }
                if let heldPass {
                    Label("On your \(heldPass)", systemImage: "checkmark.seal.fill").font(.caption.weight(.semibold)).foregroundStyle(Color("StatusOpen"))
                }
                if !resort.activeDiscounts(on: today).isEmpty {
                    Label("Deal available", systemImage: "tag.fill").font(.caption.weight(.semibold)).foregroundStyle(.tint)
                }
            }
            .accessibilityElement(children: .ignore)
            .accessibilityLabel(resort.accessibilitySummary + (isFavorite ? ". Favorite" : "") + (heldPass.map { ". On your \($0)" } ?? ""))

            WebsiteLink(resort: resort)
        }
        .padding(.vertical, 6)
    }

    @ViewBuilder private var header: some View {
        if typeSize.isAccessibilitySize {
            VStack(alignment: .leading, spacing: 4) {
                title
                StatusPill(status: resort.status)
            }
        } else {
            HStack(alignment: .top) {
                title
                Spacer(minLength: 8)
                StatusPill(status: resort.status)
            }
        }
    }

    private var title: some View {
        VStack(alignment: .leading, spacing: 2) {
            HStack(spacing: 6) {
                Text(resort.name).font(.headline)
                if isFavorite { Image(systemName: "star.fill").font(.caption).foregroundStyle(.yellow) }
            }
            Text(placeLine).font(.subheadline).foregroundStyle(.secondary)
            if let coming = resort.snowComing(from: today), coming >= 1 {
                Label("\(Fmt.inches(coming)) in the 3-day forecast", systemImage: "cloud.snow.fill")
                    .font(.caption.weight(.semibold)).foregroundStyle(.indigo)
            }
        }
    }

    /// "Stowe, VT" or, once the skier's location is known, "Stowe, VT · 42 mi".
    private var placeLine: String {
        guard let miles else { return "\(resort.town), \(resort.state)" }
        return "\(resort.town), \(resort.state) \u{00B7} \(Int(miles.rounded())) mi"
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

/// The tappable link out to the mountain's own website. Works inside a tappable list row.
struct WebsiteLink: View {
    let resort: Resort

    var body: some View {
        if let link = resort.websiteLink {
            Link(destination: link) {
                Label(resort.websiteLabel, systemImage: "arrow.up.right.square")
                    .font(.footnote.weight(.semibold))
            }
            .buttonStyle(.borderless)
            .accessibilityLabel(resort.websiteIsListing ? "Open the listing page for \(resort.name)" : "Open the \(resort.name) website")
        }
    }
}
