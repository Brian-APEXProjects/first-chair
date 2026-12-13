import SwiftUI

struct ResortDetailView: View {
    let resortID: String
    @EnvironmentObject private var model: BoardViewModel

    var body: some View {
        if let resort = model.resort(id: resortID) {
            List {
                Section {
                    StatusBadge(status: resort.status)
                    if resort.stale { StaleTag(updatedAt: resort.updatedAt) }
                    if let note = resort.statusNote { Text(note).font(.footnote).foregroundStyle(.secondary) }
                }
                Section("Today") {
                    row("Trails open", resort.trailsText)
                    row("Lifts open", resort.liftsText)
                    row("New snow, 24 hours", Fmt.inches(resort.newSnow24hIn))
                    row("New snow, 48 hours", Fmt.inches(resort.newSnow48hIn))
                    row("Base depth", resort.baseText)
                    row("Surface", resort.surface ?? Fmt.notReported)
                }
                Section("Adult lift ticket") {
                    row("Price", resort.priceText)
                    row("Pass", resort.passAffiliation ?? "none")
                    if let link = resort.buyTicketsLink {
                        Link(destination: link) { Label("Check today's price and buy", systemImage: "ticket") }
                    }
                }
                Section("Deals") {
                    let deals = resort.activeDiscounts(on: model.today)
                    if deals.isEmpty { Text("none found").foregroundStyle(.secondary) }
                    ForEach(deals, id: \.self) { deal in
                        VStack(alignment: .leading, spacing: 2) {
                            Text(deal.text)
                            if let conditions = deal.conditions { Text(conditions).font(.footnote).foregroundStyle(.secondary) }
                        }
                    }
                }
                Section("Source") {
                    if let link = resort.sourceLink {
                        Link(destination: link) { Label("Open the resort's page", systemImage: "safari") }
                    }
                    if let reported = resort.sourceReportedAt { row("Resort's report", reported) }
                    row("Checked", Fmt.dateTime(resort.updatedAt))
                }
            }
            .navigationTitle(resort.name)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button {
                        model.toggleFavorite(resort.id)
                    } label: {
                        Label(model.isFavorite(resort.id) ? "Remove favorite" : "Add favorite",
                              systemImage: model.isFavorite(resort.id) ? "star.fill" : "star")
                    }
                }
            }
        } else {
            ContentUnavailableView("Area not on today's board", systemImage: "questionmark.circle")
        }
    }

    private func row(_ title: String, _ value: String) -> some View {
        LabeledContent(title) {
            Text(value).multilineTextAlignment(.trailing)
                .foregroundStyle(value == Fmt.notReported || value == "unverified" || value == "none" ? .secondary : .primary)
        }
    }
}

struct DealsView: View {
    @EnvironmentObject private var model: BoardViewModel

    var body: some View {
        List {
            if model.deals.isEmpty {
                ContentUnavailableView("No verified deals today", systemImage: "tag.slash",
                                       description: Text("Deals appear here only when confirmed from a current resort source."))
            }
            ForEach(Array(model.deals.enumerated()), id: \.offset) { _, item in
                VStack(alignment: .leading, spacing: 4) {
                    NavigationLink(value: item.resort.id) { Text(item.resort.name).font(.headline) }
                    Text(item.discount.text)
                    if let conditions = item.discount.conditions {
                        Text(conditions).font(.footnote).foregroundStyle(.secondary)
                    }
                    if let end = item.discount.endDate { Text("Ends \(end)").font(.footnote).foregroundStyle(.secondary) }
                    if let link = URL(string: item.discount.sourceURL ?? item.resort.buyTicketsURL ?? item.resort.sourceURL) {
                        Link("Source", destination: link).font(.footnote)
                    }
                }
            }
        }
        .navigationTitle("Ways to pay less")
    }
}
