import SwiftUI

struct BoardView: View {
    @EnvironmentObject private var model: BoardViewModel
    @State private var path: [String] = []
    static let dealsRoute = "#deals"

    var body: some View {
        NavigationStack(path: $path) {
            List {
                if let board = model.board {
                    Section {
                        header(board)
                        TopPicksStrip(picks: model.topPicks)
                    }
                    Section {
                        filters
                        NavigationLink(value: Self.dealsRoute) {
                            Label("Ways to pay less (\(model.deals.count))", systemImage: "tag")
                        }
                    }
                    Section("\(model.visibleResorts.count) of \(board.resorts.count) areas") {
                        if model.visibleResorts.isEmpty {
                            Text("No areas match these filters.").foregroundStyle(.secondary)
                        }
                        ForEach(model.visibleResorts) { resort in
                            NavigationLink(value: resort.id) {
                                ResortRow(resort: resort, isFavorite: model.isFavorite(resort.id), today: model.today)
                            }
                            .swipeActions(edge: .leading) {
                                Button {
                                    model.toggleFavorite(resort.id)
                                } label: {
                                    Label(model.isFavorite(resort.id) ? "Unstar" : "Star", systemImage: "star")
                                }
                                .tint(.yellow)
                            }
                        }
                    }
                    Section {
                        Text("Conditions are gathered from each resort's own published report and linked on every row. First Chair does not do its own reporting. \(board.coverageNote).")
                            .font(.footnote).foregroundStyle(.secondary)
                    }
                } else if model.isRefreshing {
                    ProgressView("Loading today's board\u{2026}")
                } else {
                    ContentUnavailableView("No board yet", systemImage: "wifi.slash",
                                           description: Text("Connect to the internet and pull down to refresh."))
                }
            }
            .listStyle(.insetGrouped)
            .listSectionSpacing(.compact)
            .navigationTitle("First Chair")
            .navigationDestination(for: String.self) { route in
                if route == Self.dealsRoute { DealsView() } else { ResortDetailView(resortID: route) }
            }
            // firstchair://board (widget), firstchair://resort/<id>, firstchair://deals
            .onAppear {
                // Screenshot runs pass "-route resort/<id>" or "-route deals" at launch.
                if let route = UserDefaults.standard.string(forKey: "route") {
                    path = route == "deals" ? [Self.dealsRoute] : [String(route.dropFirst("resort/".count))]
                }
            }
            .onOpenURL { url in
                switch url.host {
                case "resort": path = url.pathComponents.dropFirst().first.map { [$0] } ?? []
                case "deals": path = [Self.dealsRoute]
                default: path = []
                }
            }
            .searchable(text: $model.query.search, prompt: "Resort or town")
            .refreshable { await model.refresh() }
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Menu {
                        Picker("Sort by", selection: $model.query.sort) {
                            ForEach(BoardQuery.Sort.allCases) { Text($0.rawValue).tag($0) }
                        }
                    } label: {
                        Label("Sort", systemImage: "arrow.up.arrow.down")
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button {
                        Task { await model.refresh() }
                    } label: {
                        if model.isRefreshing { ProgressView() } else { Label("Refresh", systemImage: "arrow.clockwise") }
                    }
                    .disabled(model.isRefreshing)
                }
            }
        }
    }

    private func header(_ board: Board) -> some View {
        let open = board.resorts.filter { $0.status == .open }.count
        return VStack(alignment: .leading, spacing: 2) {
            Text("\(Fmt.boardDay(board.boardDate)) \u{00B7} \(open) of \(board.resorts.count) open").font(.headline)
            Text("Updated \(Fmt.dateTime(board.generatedAt))").font(.footnote).foregroundStyle(.secondary)
            if model.showingSavedBoard {
                Label("Couldn't refresh. Showing the saved board from \(Fmt.dateTime(board.generatedAt)).", systemImage: "wifi.slash")
                    .font(.footnote.weight(.semibold)).foregroundStyle(Color("StaleText"))
            }
        }
        .accessibilityElement(children: .combine)
    }

    private var filters: some View {
        VStack(alignment: .leading, spacing: 12) {
            Picker("State", selection: $model.query.state) {
                ForEach(BoardQuery.StateFilter.allCases) { Text($0.rawValue).tag($0) }
            }
            .pickerStyle(.segmented)
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 8) {
                    FilterChip(title: "Open only", symbol: "checkmark.circle", isOn: $model.query.openOnly)
                    FilterChip(title: "Favorites", symbol: "star", isOn: $model.query.favoritesOnly)
                    FilterChip(title: "Has a deal", symbol: "tag", isOn: $model.query.hasDeal)
                    FilterChip(title: "Machine-groomed", symbol: "snowflake", isOn: $model.query.machineGroomed)
                }
            }
        }
        .padding(.vertical, 4)
    }
}

struct TopPicksStrip: View {
    let picks: [TopPick]
    @Environment(\.dynamicTypeSize) private var typeSize

    var body: some View {
        if typeSize.isAccessibilitySize {
            // Side-scrolling cards can't hold very large text; stack the picks as full-width rows instead.
            ForEach(picks) { pick in
                if let resort = pick.resort {
                    NavigationLink(value: resort.id) { line(pick) }
                } else {
                    line(pick)
                }
            }
        } else {
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(alignment: .top, spacing: 8) {
                    ForEach(picks) { pick in
                        if let resort = pick.resort {
                            NavigationLink(value: resort.id) { card(pick) }.buttonStyle(.plain)
                        } else {
                            card(pick)
                        }
                    }
                }
                .fixedSize(horizontal: false, vertical: true)
                .padding(.vertical, 4)
            }
            .listRowInsets(EdgeInsets(top: 6, leading: 16, bottom: 6, trailing: 0))
        }
    }

    private func line(_ pick: TopPick) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(pick.title).font(.caption.weight(.semibold)).foregroundStyle(.secondary)
            Text(pick.resort?.name ?? "None today").font(.headline)
            Text(pick.detail).font(.footnote).foregroundStyle(.secondary)
        }
        .accessibilityElement(children: .combine)
    }

    private func card(_ pick: TopPick) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Label(pick.title, systemImage: pick.symbol).font(.caption.weight(.semibold)).foregroundStyle(.secondary)
            Text(pick.resort?.name ?? "None today").font(.subheadline.weight(.semibold))
            Text(pick.detail).font(.footnote).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true)
        }
        .padding(10)
        .frame(width: 180, alignment: .leading)
        .frame(maxHeight: .infinity, alignment: .topLeading)
        .background(Color(.tertiarySystemFill), in: RoundedRectangle(cornerRadius: 10))
        .accessibilityElement(children: .combine)
    }
}
