import SwiftUI
import WidgetKit

@MainActor
final class BoardViewModel: ObservableObject {
    @Published var board: Board? = BoardCache.load()
    @Published var favorites: Set<String> = Favorites.load()
    @Published var query = BoardQuery()
    @Published var isRefreshing = false
    /// True when the last refresh failed and the screen is showing the saved board.
    @Published var showingSavedBoard = false
    /// Where the skier is, once they have asked for "Nearest to me" and allowed it.
    @Published var origin: Coordinate?
    /// Multi-resort passes the skier holds. Stored on the phone only.
    @Published var myPasses: Set<String> = MyPasses.load()
    /// How far the skier will go for "Tomorrow's call", in straight-line miles. 0 = any distance.
    @Published var callMiles: Int = UserDefaults.standard.integer(forKey: "callMiles") {
        didSet { UserDefaults.standard.set(callMiles, forKey: "callMiles") }
    }

    var today: String { Fmt.todayEastern() }

    var visibleResorts: [Resort] {
        query.apply(to: board?.resorts ?? [], favorites: favorites, today: today, origin: origin, passes: myPasses)
    }

    var topPicks: [TopPick] { TopPick.compute(from: board?.resorts ?? [], today: today) }

    var tomorrowCall: TomorrowCall? {
        TomorrowCall.compute(from: board?.resorts ?? [], today: today, origin: origin,
                             maxMiles: callMiles > 0 ? Double(callMiles) : nil, passes: myPasses)
    }

    func togglePass(_ name: String) {
        if myPasses.contains(name) { myPasses.remove(name) } else { myPasses.insert(name) }
        MyPasses.save(myPasses)
        if myPasses.isEmpty { query.onMyPasses = false }
    }

    var deals: [(resort: Resort, discount: Discount)] {
        (board?.resorts ?? []).flatMap { resort in
            resort.activeDiscounts(on: today).map { (resort, $0) }
        }
    }

    /// Areas on a multi-resort pass, grouped by pass name.
    var passGroups: [(pass: String, resorts: [Resort])] {
        let grouped = Dictionary(grouping: (board?.resorts ?? []).filter { $0.passAffiliation != nil }) { $0.passAffiliation ?? "" }
        return grouped.keys.sorted().map { ($0, grouped[$0] ?? []) }
    }

    func resort(id: String) -> Resort? { board?.resorts.first { $0.id == id } }

    func refresh() async {
        guard !isRefreshing else { return }
        isRefreshing = true
        defer { isRefreshing = false }
        do {
            board = try await BoardService.fetch()
            showingSavedBoard = false
            WidgetCenter.shared.reloadAllTimelines()
            if let board { await PowderAlerts.deliver(for: board, favorites: favorites, today: today) }
        } catch {
            showingSavedBoard = true
        }
    }

    func isFavorite(_ id: String) -> Bool { favorites.contains(id) }

    func toggleFavorite(_ id: String) {
        if favorites.contains(id) { favorites.remove(id) } else { favorites.insert(id) }
        Favorites.save(favorites)
        WidgetCenter.shared.reloadAllTimelines()
    }

    func reloadFavorites() { favorites = Favorites.load() }
}
