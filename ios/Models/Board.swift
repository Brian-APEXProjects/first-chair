import Foundation

/// One daily board. Mirrors schema/board.schema.json. `nil` always means "not reported".
struct Board: Codable, Equatable {
    var schemaVersion: Int?
    var boardDate: String
    var generatedAt: Date
    var coverageNote: String
    var resorts: [Resort]

    static func decode(_ data: Data) throws -> Board {
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        return try decoder.decode(Board.self, from: data)
    }
}

enum ResortStatus: String, Codable {
    case open, closed, notReported

    init(from decoder: Decoder) throws {
        let raw = try decoder.singleValueContainer().decode(String.self)
        self = ResortStatus(rawValue: raw) ?? .notReported
    }
}

enum TicketPriceType: String, Codable {
    case window, advanceOnline, dynamicFrom, multiDay, unverified

    init(from decoder: Decoder) throws {
        let raw = try decoder.singleValueContainer().decode(String.self)
        self = TicketPriceType(rawValue: raw) ?? .unverified
    }
}

/// A deal. The board may send a plain string or an object with conditions and an end date.
struct Discount: Codable, Hashable {
    var text: String
    var conditions: String?
    var endDate: String?
    var sourceURL: String?

    private enum CodingKeys: String, CodingKey { case text, conditions, endDate, sourceURL }

    init(text: String, conditions: String? = nil, endDate: String? = nil, sourceURL: String? = nil) {
        self.text = text; self.conditions = conditions; self.endDate = endDate; self.sourceURL = sourceURL
    }

    init(from decoder: Decoder) throws {
        if let single = try? decoder.singleValueContainer(), let plain = try? single.decode(String.self) {
            self.init(text: plain)
            return
        }
        let c = try decoder.container(keyedBy: CodingKeys.self)
        self.init(text: try c.decode(String.self, forKey: .text),
                  conditions: try c.decodeIfPresent(String.self, forKey: .conditions),
                  endDate: try c.decodeIfPresent(String.self, forKey: .endDate),
                  sourceURL: try c.decodeIfPresent(String.self, forKey: .sourceURL))
    }

    /// Dates are yyyy-MM-dd, so string comparison is date comparison.
    func isActive(on today: String) -> Bool {
        guard let endDate else { return true }
        return endDate >= today
    }
}

struct Resort: Codable, Identifiable, Hashable {
    var id: String
    var name: String
    var town: String
    var state: String
    var status: ResortStatus
    var trailsOpen: Int?
    var trailsTotal: Int?
    var liftsOpen: Int?
    var liftsTotal: Int?
    var newSnow24hIn: Double?
    var newSnow48hIn: Double?
    var baseDepthIn: Double?
    var baseDepthMaxIn: Double?
    var surface: String?
    var ticketPriceUSD: Double?
    var ticketPriceType: TicketPriceType
    var ticketPriceCheckedDate: String?
    var discounts: [Discount]
    var passAffiliation: String?
    var sourceURL: String
    var buyTicketsURL: String?
    var updatedAt: Date
    var stale: Bool
    var sourceReportedAt: String?
    var statusNote: String?
    /// The area's own website (or, when it has none, the best listing page). Optional so older saved boards still load.
    var websiteURL: String?
    /// "official" or "listing".
    var websiteKind: String?
    /// The resort's own trail map page or file, when its site has one.
    var trailMapURL: String?
    /// Season passes, memberships and multi-resort passes, each with its link.
    var passes: [PassLink]?
    /// 10-day outlook for the area's town. A forecast, never a report.
    var forecast: [ForecastDay]?
    /// The map image or PDF itself, for the in-app viewer.
    var trailMapFileURL: String?
    /// The area's town, for distance sorting. Town-level, not the summit.
    var lat: Double?
    var lon: Double?
}

struct ForecastDay: Codable, Hashable {
    var date: String
    var weatherCode: Int?
    var highF: Double?
    var lowF: Double?
    var snowIn: Double?
    var precipChancePct: Double?
    var windMph: Double?
}

struct PassLink: Codable, Hashable {
    var name: String
    var url: String
    var link: URL? { URL(string: url) }
}
