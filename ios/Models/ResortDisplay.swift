import Foundation

enum Fmt {
    static let notReported = "not reported"

    static func inches(_ value: Double?) -> String {
        guard let value else { return notReported }
        let number = value == value.rounded() ? String(Int(value)) : String(value)
        return number + "\u{2033}"
    }

    static func count(_ open: Int?, of total: Int?) -> String {
        guard let open else { return notReported }
        guard let total else { return "\(open)" }
        return "\(open) / \(total)"
    }

    static func dollars(_ value: Double) -> String {
        value == value.rounded() ? "$\(Int(value))" : String(format: "$%.2f", value)
    }

    static func dateTime(_ date: Date) -> String {
        date.formatted(date: .abbreviated, time: .shortened)
    }

    /// "2026-12-12" -> "Sat, Dec 12". Falls back to the raw text if it can't be read.
    static func boardDay(_ ymd: String) -> String {
        let parse = DateFormatter()
        parse.calendar = Calendar(identifier: .gregorian)
        parse.locale = Locale(identifier: "en_US_POSIX")
        parse.timeZone = TimeZone(identifier: "America/New_York")
        parse.dateFormat = "yyyy-MM-dd"
        guard let date = parse.date(from: ymd) else { return ymd }
        let out = DateFormatter()
        out.timeZone = parse.timeZone
        out.setLocalizedDateFormatFromTemplate("EEEMMMd")
        return out.string(from: date)
    }

    /// "2026-12-12" -> ("Sat", "12").
    static func weekdayAndDay(_ ymd: String) -> (String, String) {
        let parse = DateFormatter()
        parse.calendar = Calendar(identifier: .gregorian)
        parse.locale = Locale(identifier: "en_US_POSIX")
        parse.timeZone = TimeZone(identifier: "America/New_York")
        parse.dateFormat = "yyyy-MM-dd"
        guard let date = parse.date(from: ymd) else { return (ymd, "") }
        let out = DateFormatter()
        out.timeZone = parse.timeZone
        out.dateFormat = "EEE"
        let weekday = out.string(from: date)
        out.dateFormat = "d"
        return (weekday, out.string(from: date))
    }

    static func degrees(_ value: Double?) -> String { value.map { "\(Int($0.rounded()))\u{00B0}" } ?? "\u{2013}" }

    /// Today's date in Eastern time as yyyy-MM-dd, matching the board's dates.
    static func todayEastern(_ now: Date = Date()) -> String {
        let f = DateFormatter()
        f.calendar = Calendar(identifier: .gregorian)
        f.locale = Locale(identifier: "en_US_POSIX")
        f.timeZone = TimeZone(identifier: "America/New_York")
        f.dateFormat = "yyyy-MM-dd"
        return f.string(from: now)
    }
}

extension ResortStatus {
    var label: String {
        switch self {
        case .open: return "Open"
        case .closed: return "Closed"
        case .notReported: return "Not reported"
        }
    }

    var symbol: String {
        switch self {
        case .open: return "checkmark.circle.fill"
        case .closed: return "xmark.circle.fill"
        case .notReported: return "questionmark.circle"
        }
    }
}

extension TicketPriceType {
    var label: String {
        switch self {
        case .window: return "window price"
        case .advanceOnline: return "advance online"
        case .dynamicFrom: return "dynamic, from"
        case .multiDay: return "multi-day rate"
        case .unverified: return "unverified"
        }
    }
}

extension Resort {
    var sourceLink: URL? { URL(string: sourceURL) }
    var buyTicketsLink: URL? { buyTicketsURL.flatMap(URL.init(string:)) }

    /// Every area links out: its own website, else the page its data comes from.
    var websiteLink: URL? { websiteURL.flatMap(URL.init(string:)) ?? sourceLink }
    var trailMapFile: URL? { trailMapFileURL.flatMap(URL.init(string:)) }
    var trailMapLink: URL? { trailMapURL.flatMap(URL.init(string:)) }
    var websiteIsListing: Bool { websiteKind == "listing" }

    /// "killington.com" for the link text.
    var websiteLabel: String {
        guard let host = websiteLink?.host else { return "Website" }
        return host.hasPrefix("www.") ? String(host.dropFirst(4)) : host
    }

    /// Where a deal sends you: its own page, else the ticket page, else the website.
    func dealLink(_ deal: Discount) -> URL? {
        deal.sourceURL.flatMap(URL.init(string:)) ?? buyTicketsLink ?? websiteLink
    }

    /// A price only counts when it was actually confirmed.
    var verifiedPrice: Double? { ticketPriceType == .unverified ? nil : ticketPriceUSD }

    var isMachineGroomed: Bool { (surface ?? "").localizedCaseInsensitiveContains("groom") }

    /// Share of trails open, when both numbers are reported.
    var terrainShare: Double? {
        guard let open = trailsOpen, let total = trailsTotal, total > 0 else { return nil }
        return Double(open) / Double(total)
    }

    func activeDiscounts(on today: String) -> [Discount] { discounts.filter { $0.isActive(on: today) } }

    var trailsText: String { Fmt.count(trailsOpen, of: trailsTotal) }
    var liftsText: String { Fmt.count(liftsOpen, of: liftsTotal) }

    var baseText: String {
        guard let low = baseDepthIn else { return Fmt.notReported }
        if let high = baseDepthMaxIn, high != low { return "\(Fmt.inches(low))\u{2013}\(Fmt.inches(high))" }
        return Fmt.inches(low)
    }

    /// Price with its type and the date it was checked. Never a bare dollar figure.
    var priceText: String {
        guard let price = verifiedPrice else { return "unverified" }
        let amount = ticketPriceType == .dynamicFrom ? "from \(Fmt.dollars(price))" : Fmt.dollars(price)
        let checked = ticketPriceCheckedDate.map { ", checked \($0)" } ?? ""
        return "\(amount) (\(ticketPriceType.label)\(checked))"
    }

    var accessibilitySummary: String {
        var parts = ["\(name), \(town), \(state)", status.label]
        if stale { parts.append("stale data from \(Fmt.dateTime(updatedAt))") }
        parts.append("trails open \(trailsText)")
        parts.append("lifts open \(liftsText)")
        parts.append("new snow 24 hours \(Fmt.inches(newSnow24hIn))")
        parts.append("adult ticket \(priceText)")
        return parts.joined(separator: ". ")
    }
}

extension ForecastDay {
    /// SF Symbol and plain words for the WMO weather code.
    var sky: (symbol: String, words: String) {
        switch weatherCode ?? -1 {
        case 0: return ("sun.max.fill", "Clear")
        case 1, 2: return ("cloud.sun.fill", "Partly cloudy")
        case 3: return ("cloud.fill", "Cloudy")
        case 45, 48: return ("cloud.fog.fill", "Fog")
        case 51...57: return ("cloud.drizzle.fill", "Drizzle")
        case 61...67: return ("cloud.rain.fill", "Rain")
        case 71...77, 85, 86: return ("cloud.snow.fill", "Snow")
        case 80...82: return ("cloud.heavyrain.fill", "Showers")
        case 95...99: return ("cloud.bolt.rain.fill", "Thunderstorms")
        default: return ("questionmark.circle", "Not reported")
        }
    }

    /// Forecast snow when there is any, else the chance of precipitation.
    var wetText: String {
        if let snow = snowIn, snow >= 0.1 { return String(format: "%.1f\u{2033} snow", snow) }
        if let chance = precipChancePct { return "\(Int(chance))%" }
        return "\u{2013}"
    }

    var spoken: String {
        let (weekday, day) = Fmt.weekdayAndDay(date)
        return "\(weekday) \(day): \(sky.words), high \(Fmt.degrees(highF)), low \(Fmt.degrees(lowF)), \(wetText)"
    }
}

extension Resort {
    /// Forecast days from today on; an old saved board never shows past days as upcoming.
    func upcomingForecast(from today: String) -> [ForecastDay] { (forecast ?? []).filter { $0.date >= today } }
}

/// A point on the map. Plain numbers so the board logic stays testable.
struct Coordinate: Equatable {
    var lat: Double
    var lon: Double
}

extension Resort {
    /// Forecast snowfall over the next `days` days, starting today. nil when there is no forecast.
    func snowComing(from today: String, days: Int = 3) -> Double? {
        let upcoming = upcomingForecast(from: today).prefix(days).compactMap(\.snowIn)
        return upcoming.isEmpty ? nil : (upcoming.reduce(0, +) * 10).rounded() / 10
    }

    /// Straight-line miles from `origin` to the area's town. nil when either is unknown.
    func miles(from origin: Coordinate?) -> Double? {
        guard let origin, let lat, let lon else { return nil }
        let rad = Double.pi / 180
        let dLat = (lat - origin.lat) * rad, dLon = (lon - origin.lon) * rad
        let a = sin(dLat / 2) * sin(dLat / 2) + cos(origin.lat * rad) * cos(lat * rad) * sin(dLon / 2) * sin(dLon / 2)
        return 3958.8 * 2 * atan2(sqrt(a), sqrt(1 - a))
    }
}
