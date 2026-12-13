import SwiftUI

struct BoardView: View {
    @EnvironmentObject private var model: BoardViewModel
    @Binding var path: [String]
    @StateObject private var location = LocationProvider()

    var body: some View {
        List {
            if let board = model.board {
                // While searching, the results come straight to the top.
                if model.query.search.isEmpty {
                    Section {
                        Hero(board: board)
                            .listRowInsets(EdgeInsets())
                        updated(board)
                    }
                    Section { TopPicksGrid(picks: model.topPicks) { path.append($0) } }
                }
                Section { filters }
                if model.query.sort == .nearest && model.origin == nil {
                    Section {
                        Label(location.denied ? "Location is off for First Chair. Turn it on in Settings to sort by distance."
                                              : "Finding where you are\u{2026}", systemImage: "location")
                            .font(.footnote).foregroundStyle(.secondary)
                    }
                }
                Section("\(model.visibleResorts.count) of \(board.resorts.count) areas") {
                    if model.visibleResorts.isEmpty {
                        Text("No areas match these filters.").foregroundStyle(.secondary)
                    }
                    ForEach(model.visibleResorts) { resort in
                        NavigationLink(value: resort.id) {
                            ResortRow(resort: resort, isFavorite: model.isFavorite(resort.id), today: model.today, miles: resort.miles(from: model.origin))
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
                    Text("Conditions are gathered from each resort's own published report. Every row links to the mountain's website. First Chair does not do its own reporting. \(board.coverageNote).")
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
        .navigationBarTitleDisplayMode(.inline)
        .searchable(text: $model.query.search, prompt: "Search mountain or town")
        .refreshable { await model.refresh() }
        .onChange(of: model.query.sort) { _, sort in if sort == .nearest && model.origin == nil { location.request() } }
        .onChange(of: location.coordinate) { _, point in model.origin = point }
        .task {
            // Screenshot and test hook: -origin "44.47,-72.69"
            if let raw = UserDefaults.standard.string(forKey: "origin") {
                let parts = raw.split(separator: ",").compactMap { Double($0) }
                if parts.count == 2 { model.origin = Coordinate(lat: parts[0], lon: parts[1]); model.query.sort = .nearest }
            }
        }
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

    private func updated(_ board: Board) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            Text("Updated \(Fmt.dateTime(board.generatedAt)). Counts are as each mountain last reported them.")
                .font(.footnote).foregroundStyle(.secondary)
            if model.showingSavedBoard {
                Label("Couldn't refresh. Showing the saved board.", systemImage: "wifi.slash")
                    .font(.footnote.weight(.semibold)).foregroundStyle(Color("StaleText"))
            }
        }
    }

    private var filters: some View {
        VStack(alignment: .leading, spacing: 10) {
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 8) {
                    ForEach(BoardQuery.StateFilter.allCases) { state in
                        FilterChip(title: state.longName, symbol: nil, isOn: Binding(
                            get: { model.query.state == state },
                            set: { _ in model.query.state = state }))
                    }
                }
            }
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

/// Header painting (made for this app in Muse) with the board title over it.
struct Hero: View {
    let board: Board

    var body: some View {
        let open = board.resorts.filter { $0.status == .open }.count
        ZStack(alignment: .bottomLeading) {
            Color.clear
                .overlay { Image("Hero").resizable().scaledToFill() }
                .clipped()
                .accessibilityHidden(true)
            LinearGradient(colors: [.clear, .black.opacity(0.70)], startPoint: UnitPoint(x: 0.5, y: 0.45), endPoint: .bottom)
            VStack(alignment: .leading, spacing: 2) {
                Text("Northeast ski board").font(.title2.weight(.heavy))
                Text("\(Fmt.boardDay(board.boardDate)) \u{00B7} \(open) of \(board.resorts.count) areas reporting open").font(.subheadline.weight(.medium))
            }
            .foregroundStyle(.white)
            .padding(16)
        }
        .frame(minHeight: 230)
        .accessibilityElement(children: .combine)
    }
}

/// The four picks, all visible at once: two by two, or stacked at very large text sizes.
struct TopPicksGrid: View {
    let picks: [TopPick]
    let open: (String) -> Void
    @Environment(\.dynamicTypeSize) private var typeSize

    var body: some View {
        let columns = Array(repeating: GridItem(.flexible(), spacing: 8, alignment: .top), count: typeSize.isAccessibilitySize ? 1 : 2)
        LazyVGrid(columns: columns, spacing: 8) {
            ForEach(Array(picks.enumerated()), id: \.element.id) { index, pick in
                if let resort = pick.resort {
                    Button { open(resort.id) } label: { tile(pick, index) }
                        .buttonStyle(.plain)
                        .accessibilityHint("Opens \(resort.name)")
                } else {
                    tile(pick, index)
                }
            }
        }
        .listRowInsets(EdgeInsets(top: 8, leading: 8, bottom: 8, trailing: 8))
        .listRowBackground(Color.clear)
    }

    private static let symbols = ["figure.skiing.downhill", "snowflake", "cloud.snow.fill", "dollarsign.circle.fill"]
    private static let tints: [Color] = [.blue, .cyan, .indigo, .orange]

    private func tile(_ pick: TopPick, _ index: Int) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack(spacing: 6) {
                Image(systemName: Self.symbols[index % Self.symbols.count])
                    .font(.caption.weight(.bold))
                    .foregroundStyle(Self.tints[index % Self.tints.count])
                    .accessibilityHidden(true)
                Text(pick.title.uppercased()).font(.caption2.weight(.bold)).foregroundStyle(.secondary)
            }
            Text(pick.resort == nil ? (pick.id == "storm" ? "None in sight" : "None reported") : pick.detail)
                .font(.headline).foregroundStyle(pick.resort == nil ? .secondary : .primary)
                .fixedSize(horizontal: false, vertical: true)
            if let resort = pick.resort {
                Text("\(resort.name) \u{00B7} \(resort.state)").font(.subheadline.weight(.medium)).foregroundStyle(.tint)
            } else {
                Text(pick.detail).font(.caption).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true)
            }
        }
        .padding(12)
        .frame(maxWidth: .infinity, minHeight: 92, alignment: .topLeading)
        .background(Color(.secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 14))
        .accessibilityElement(children: .combine)
    }
}
