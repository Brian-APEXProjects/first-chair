import SwiftUI

/// Today / Deals / Favorites.
struct RootView: View {
    @EnvironmentObject private var model: BoardViewModel
    @State private var tab = Tab.today
    @State private var todayPath: [String] = []
    @State private var mapResortID: String?

    enum Tab: Hashable { case today, deals, favorites }

    var body: some View {
        TabView(selection: $tab) {
            NavigationStack(path: $todayPath) {
                BoardView(path: $todayPath)
                    .navigationDestination(for: String.self) { ResortDetailView(resortID: $0) }
            }
            .tabItem { Label("Today", systemImage: "mountain.2.fill") }
            .tag(Tab.today)

            NavigationStack {
                DealsView()
                    .navigationDestination(for: String.self) { ResortDetailView(resortID: $0) }
            }
            .tabItem { Label("Deals", systemImage: "tag.fill") }
            .badge(model.deals.count)
            .tag(Tab.deals)

            NavigationStack {
                FavoritesView()
                    .navigationDestination(for: String.self) { ResortDetailView(resortID: $0) }
            }
            .tabItem { Label("Favorites", systemImage: "star.fill") }
            .tag(Tab.favorites)
        }
        .fullScreenCover(item: $mapResortID) { id in
            if let resort = model.resort(id: id), let file = resort.trailMapFile { TrailMapView(title: resort.name, file: file) }
        }
        .onAppear {
            // Screenshot runs pass "-route resort/<id>", "-route deals" or "-route favorites" at launch.
            if let route = UserDefaults.standard.string(forKey: "route") { open(route) }
        }
        // firstchair://board (widget), firstchair://resort/<id>, firstchair://deals
        .onOpenURL { url in
            open(([url.host ?? ""] + url.pathComponents.dropFirst()).joined(separator: "/"))
        }
    }

    private func open(_ route: String) {
        if route.hasPrefix("resort/") {
            tab = .today
            todayPath = [String(route.dropFirst("resort/".count))]
        } else if route.hasPrefix("map/") {      // screenshot route: a mountain's map, opened in the viewer
            tab = .today
            todayPath = []
            mapResortID = String(route.dropFirst("map/".count))
        } else if route.hasPrefix("search/") {
            tab = .today
            todayPath = []
            model.query.search = String(route.dropFirst("search/".count))
        } else if route == "deals" {
            tab = .deals
        } else if route == "favorites" {
            tab = .favorites
        } else {
            tab = .today
            todayPath = []
        }
    }
}

struct FavoritesView: View {
    @EnvironmentObject private var model: BoardViewModel

    var body: some View {
        let starred = (model.board?.resorts ?? []).filter { model.isFavorite($0.id) }
        List {
            PowderAlertToggle()
            if starred.isEmpty {
                ContentUnavailableView("No favorites yet", systemImage: "star",
                                       description: Text("Star a resort from its page, or swipe right on it in Today. Favorites also drive the Home Screen widget."))
            }
            ForEach(starred) { resort in
                NavigationLink(value: resort.id) {
                    ResortRow(resort: resort, isFavorite: true, today: model.today)
                }
            }
        }
        .navigationTitle("Favorites")
        .refreshable { await model.refresh() }
    }
}
