import SwiftUI
import SafariServices

struct ResortDetailView: View {
    let resortID: String
    @EnvironmentObject private var model: BoardViewModel
    @State private var webSheet: URL?
    @State private var showMap = false

    var body: some View {
        if let resort = model.resort(id: resortID) {
            ScrollViewReader { proxy in
            List {
                Section {
                    VStack(alignment: .leading, spacing: 4) {
                        Text(resort.name).font(.title2.weight(.heavy))
                        Text("\(resort.town), \(resort.state)").font(.subheadline.weight(.medium))
                    }
                    .foregroundStyle(.white)
                    .frame(maxWidth: .infinity, minHeight: 130, alignment: .bottomLeading)
                    .padding(16)
                    .background {
                        ZStack {
                            Image("Hero").resizable().scaledToFill()
                            LinearGradient(colors: [.black.opacity(0.10), .black.opacity(0.70)], startPoint: .top, endPoint: .bottom)
                        }
                    }
                    .clipped()
                    .listRowInsets(EdgeInsets())
                    .accessibilityElement(children: .combine)
                    .accessibilityAddTraits(.isHeader)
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
                let outlook = resort.upcomingForecast(from: model.today)
                if !outlook.isEmpty {
                    Section {
                        ForecastStrip(days: outlook).id("forecast")
                            .listRowInsets(EdgeInsets(top: 10, leading: 0, bottom: 10, trailing: 0))
                    } header: {
                        Text("\(outlook.count)-day outlook")
                    } footer: {
                        Text("Forecast for \(resort.town), not the summit, from Open-Meteo. It is a forecast, not the resort's report.")
                    }
                }
                if resort.trailMapFile != nil || resort.trailMapLink != nil {
                    Section {
                        Button {
                            if resort.trailMapFile != nil { showMap = true } else { webSheet = resort.trailMapLink }
                        } label: {
                            Label("Trail map", systemImage: "map.fill").font(.headline)
                                .frame(maxWidth: .infinity)
                        }
                        .buttonStyle(.borderedProminent)
                        .listRowInsets(EdgeInsets())
                        .listRowBackground(Color.clear)
                    } footer: {
                        Text(resort.trailMapFile != nil ? "Opens the resort's full map here in the app. Pinch to zoom." : "This mountain only publishes an interactive map, so it opens from the resort's site.")
                    }
                }
                Section("Adult lift ticket") {
                    row("Price", resort.priceText)
                    row("Pass", resort.passAffiliation ?? "none")
                    if let held = resort.heldPass(in: model.myPasses) {
                        VStack(alignment: .leading, spacing: 2) {
                            Label("On your \(held)", systemImage: "checkmark.seal.fill").font(.subheadline.weight(.semibold)).foregroundStyle(Color("StatusOpen"))
                            Text("Days, blackout dates and reservations depend on your pass. Check it before you drive.")
                                .font(.footnote).foregroundStyle(.secondary)
                        }
                    }
                }
                if let passes = resort.passes, !passes.isEmpty {
                    Section {
                        ForEach(passes, id: \.self) { pass in
                            if let link = pass.link {
                                Link(destination: link) { Label(pass.name, systemImage: "person.text.rectangle") }
                            }
                        }
                    } header: {
                        Text("Passes and memberships")
                    } footer: {
                        Text("Links go to the resort's or the pass's own page. Prices and terms are theirs.")
                    }
                }
                Section("Deals") {
                    let deals = resort.activeDiscounts(on: model.today)
                    if deals.isEmpty { Text("none found").foregroundStyle(.secondary) }
                    ForEach(deals, id: \.self) { deal in
                        VStack(alignment: .leading, spacing: 2) {
                            Text(deal.text)
                            if let conditions = deal.conditions { Text(conditions).font(.footnote).foregroundStyle(.secondary) }
                            if let link = resort.dealLink(deal) {
                                Button { webSheet = link } label: { Label("Get this deal", systemImage: "ticket") }
                                    .font(.footnote.weight(.semibold)).buttonStyle(.borderless)
                            }
                        }
                    }
                }
                Section("Links") {
                    if let link = resort.websiteLink {
                        Link(destination: link) {
                            Label(resort.websiteIsListing ? "Listing page: \(resort.websiteLabel)" : "Visit \(resort.websiteLabel)", systemImage: "globe")
                        }
                    }
                    if let link = resort.sourceLink, link != resort.websiteLink {
                        Link(destination: link) { Label("Today's conditions page", systemImage: "snowflake") }
                    }
                    if let link = resort.buyTicketsLink {
                        // Opens the resort's own checkout in a sheet, so buying never leaves the app.
                        Button { webSheet = link } label: { Label("Buy lift tickets", systemImage: "ticket") }
                            .accessibilityHint("Opens the resort's own ticket page")
                    }
                }
                Section("Source") {
                    if let link = resort.sourceLink {
                        Link(destination: link) { Label("Where these numbers came from", systemImage: "safari") }
                    }
                    if let reported = resort.sourceReportedAt { row("Resort's report", reported) }
                    row("Checked", Fmt.dateTime(resort.updatedAt))
                }
            }
            .task {
                // Screenshot runs pass "-scrollTo forecast" to bring that section into view.
                if UserDefaults.standard.string(forKey: "scrollTo") == "forecast" {
                    try? await Task.sleep(for: .seconds(1))
                    proxy.scrollTo("forecast", anchor: .center)
                }
            }
            }
            .sheet(item: $webSheet) { SafariView(url: $0).ignoresSafeArea() }
            .fullScreenCover(isPresented: $showMap) {
                if let file = resort.trailMapFile { TrailMapView(title: resort.name, file: file) }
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
            Section("Deals found today") {
                if model.deals.isEmpty {
                    Text("None confirmed today. A deal shows up here only when it's on a current resort page, and it always links to that page.")
                        .font(.footnote).foregroundStyle(.secondary)
                }
                ForEach(Array(model.deals.enumerated()), id: \.offset) { _, item in
                    VStack(alignment: .leading, spacing: 4) {
                        NavigationLink(value: item.resort.id) { Text(item.resort.name).font(.headline) }
                        Text(item.discount.text)
                        if let conditions = item.discount.conditions {
                            Text(conditions).font(.footnote).foregroundStyle(.secondary)
                        }
                        if let end = item.discount.endDate { Text("Ends \(end)").font(.footnote).foregroundStyle(.secondary) }
                        if let link = item.resort.dealLink(item.discount) {
                            Link(destination: link) { Label("See this deal", systemImage: "arrow.up.right.square") }
                                .font(.footnote.weight(.semibold)).buttonStyle(.borderless)
                        }
                    }
                    .padding(.vertical, 2)
                }
            }
            ForEach(model.passGroups, id: \.pass) { group in
                Section {
                    ForEach(group.resorts) { resort in
                        VStack(alignment: .leading, spacing: 4) {
                            NavigationLink(value: resort.id) {
                                VStack(alignment: .leading, spacing: 2) {
                                    Text(resort.name).font(.headline)
                                    Text("\(resort.town), \(resort.state)").font(.subheadline).foregroundStyle(.secondary)
                                }
                            }
                            let passes = (resort.passes ?? []).filter { $0.link != nil }
                            ForEach(passes, id: \.self) { pass in
                                Link(destination: pass.link!) { Label(pass.name, systemImage: "arrow.up.right.square") }
                                    .font(.footnote.weight(.semibold)).buttonStyle(.borderless)
                            }
                            if passes.isEmpty, let link = resort.buyTicketsLink ?? resort.websiteLink {
                                Link(destination: link) { Label(resort.websiteLabel, systemImage: "arrow.up.right.square") }
                                    .font(.footnote.weight(.semibold)).buttonStyle(.borderless)
                            }
                        }
                        .padding(.vertical, 2)
                    }
                } header: {
                    Text("On the \(group.pass) pass")
                } footer: {
                    Text("Pass lists change. Confirm on the resort's page before you go.")
                }
            }
        }
        .navigationTitle("Ways to pay less")
        .refreshable { await model.refresh() }
    }
}

/// Day cards you swipe through; a plain list at the largest text sizes.
struct ForecastStrip: View {
    let days: [ForecastDay]
    @Environment(\.dynamicTypeSize) private var typeSize

    var body: some View {
        if typeSize.isAccessibilitySize {
            VStack(alignment: .leading, spacing: 10) {
                ForEach(days, id: \.self) { day in
                    Label(day.spoken, systemImage: day.sky.symbol).font(.subheadline)
                }
            }
            .padding(.horizontal, 16)
        } else {
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 8) {
                    ForEach(days, id: \.self) { day in
                        let parts = Fmt.weekdayAndDay(day.date)
                        VStack(spacing: 6) {
                            Text(parts.0).font(.caption.weight(.bold))
                            Text(parts.1).font(.caption2).foregroundStyle(.secondary)
                            Image(systemName: day.sky.symbol).symbolRenderingMode(.multicolor).font(.title2).frame(height: 30)
                            Text(Fmt.degrees(day.highF)).font(.subheadline.weight(.semibold))
                            Text(Fmt.degrees(day.lowF)).font(.subheadline).foregroundStyle(.secondary)
                            Text(day.wetText).font(.caption2.weight(.medium))
                                .foregroundStyle((day.snowIn ?? 0) >= 0.1 ? Color.accentColor : Color.secondary)
                                .lineLimit(1).minimumScaleFactor(0.8)
                        }
                        .frame(width: 66)
                        .padding(.vertical, 10)
                        .background(Color(.tertiarySystemFill), in: RoundedRectangle(cornerRadius: 12))
                        .accessibilityElement(children: .ignore)
                        .accessibilityLabel(day.spoken)
                    }
                }
                .padding(.horizontal, 16)
            }
        }
    }
}

extension URL: @retroactive Identifiable { public var id: String { absoluteString } }

/// The resort's own page, shown inside the app. Used for trail maps: the map stays the resort's.
struct SafariView: UIViewControllerRepresentable {
    let url: URL
    func makeUIViewController(context: Context) -> SFSafariViewController { SFSafariViewController(url: url) }
    func updateUIViewController(_ controller: SFSafariViewController, context: Context) {}
}
