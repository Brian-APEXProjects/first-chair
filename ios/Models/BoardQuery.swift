import Foundation

/// Filter, search, sort and toggles for the board. Pure logic, shared with tests.
struct BoardQuery: Equatable {
    enum StateFilter: String, CaseIterable, Identifiable {
        case all = "All", vt = "VT", nh = "NH", me = "ME", ma = "MA", ny = "NY", ct = "CT", ri = "RI"
        var id: String { rawValue }
        var longName: String {
            switch self {
            case .all: return "All states"
            case .vt: return "Vermont"
            case .ma: return "Massachusetts"
            case .ny: return "New York"
            case .nh: return "New Hampshire"
            case .me: return "Maine"
            case .ct: return "Connecticut"
            case .ri: return "Rhode Island"
            }
        }
    }

    enum Sort: String, CaseIterable, Identifiable {
        case trailsOpen = "Trails open", newSnow = "New snow", snowComing = "Snow in the forecast", nearest = "Nearest to me", price = "Ticket price"
        var id: String { rawValue }
    }

    var state: StateFilter = .all
    var search = ""
    var sort: Sort = .trailsOpen
    var openOnly = false
    var favoritesOnly = false
    var hasDeal = false
    var machineGroomed = false
    var onMyPasses = false

    func apply(to resorts: [Resort], favorites: Set<String>, today: String, origin: Coordinate? = nil, passes: Set<String> = []) -> [Resort] {
        let needle = search.trimmingCharacters(in: .whitespacesAndNewlines)
        return resorts
            .filter { state == .all || $0.state == state.rawValue }
            .filter { needle.isEmpty || $0.name.localizedCaseInsensitiveContains(needle) || $0.town.localizedCaseInsensitiveContains(needle) }
            .filter { !openOnly || $0.status == .open }
            .filter { !favoritesOnly || favorites.contains($0.id) }
            .filter { !hasDeal || !$0.activeDiscounts(on: today).isEmpty }
            .filter { !machineGroomed || $0.isMachineGroomed }
            .filter { !onMyPasses || $0.heldPass(in: passes) != nil }
            .sorted { a, b in
                let decided: Bool?
                switch sort {
                case .trailsOpen: decided = Self.order(a.trailsOpen, b.trailsOpen, ascending: false)
                case .newSnow: decided = Self.order(a.newSnow24hIn, b.newSnow24hIn, ascending: false)
                case .snowComing: decided = Self.order(a.snowComing(from: today), b.snowComing(from: today), ascending: false)
                case .nearest: decided = Self.order(a.miles(from: origin), b.miles(from: origin), ascending: true)
                case .price: decided = Self.order(a.verifiedPrice, b.verifiedPrice, ascending: true)
                }
                return decided ?? (a.name.localizedCaseInsensitiveCompare(b.name) == .orderedAscending)
            }
    }

    /// Reported values first; anything not reported sorts last, never as zero.
    private static func order<T: Comparable>(_ a: T?, _ b: T?, ascending: Bool) -> Bool? {
        switch (a, b) {
        case let (x?, y?): return x == y ? nil : (ascending ? x < y : x > y)
        case (_?, nil): return true
        case (nil, _?): return false
        case (nil, nil): return nil
        }
    }
}

struct TopPick: Identifiable {
    let id: String
    let title: String
    let symbol: String
    let resort: Resort?
    let detail: String

    static func compute(from resorts: [Resort], today: String = Fmt.todayEastern()) -> [TopPick] {
        let open = resorts.filter { $0.status == .open && !$0.stale }
        let trails = open.filter { ($0.trailsOpen ?? 0) > 0 }.max { ($0.trailsOpen ?? 0) < ($1.trailsOpen ?? 0) }
        // A forecast, so it counts every mountain, open or not.
        let storm = resorts.filter { ($0.snowComing(from: today) ?? 0) >= 1 }.max { ($0.snowComing(from: today) ?? 0) < ($1.snowComing(from: today) ?? 0) }
        let snow = open.filter { ($0.newSnow24hIn ?? 0) > 0 }.max { ($0.newSnow24hIn ?? 0) < ($1.newSnow24hIn ?? 0) }
        // A price is worth showing unless the mountain is known to be closed.
        let cheapest = resorts.filter { $0.status != .closed && !$0.stale && $0.verifiedPrice != nil }.min { ($0.verifiedPrice ?? 0) < ($1.verifiedPrice ?? 0) }
        return [
            TopPick(id: "trails", title: "Most trails open", symbol: "figure.skiing.downhill", resort: trails,
                    detail: trails.map { "\($0.trailsText.replacingOccurrences(of: " / ", with: " of ")) trails" } ?? "No open resort is reporting trails today"),
            TopPick(id: "snow", title: "Most new snow (24h)", symbol: "snowflake", resort: snow,
                    detail: snow.map { "\(Fmt.inches($0.newSnow24hIn)) in 24h" } ?? "No new snow reported in the last 24 hours"),
            TopPick(id: "storm", title: "Most snow coming (3 days)", symbol: "cloud.snow.fill", resort: storm,
                    detail: storm.map { "\(Fmt.inches($0.snowComing(from: today))) forecast" } ?? "No snow in the 3-day forecast"),
            TopPick(id: "price", title: "Cheapest ticket found", symbol: "ticket.fill", resort: cheapest,
                    detail: cheapest.map { Fmt.dollars($0.verifiedPrice ?? 0) + " " + $0.ticketPriceType.label } ?? "No verified ticket prices today"),
        ]
    }
}
