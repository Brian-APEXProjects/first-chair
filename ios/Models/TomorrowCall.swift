import Foundation

/// One suggestion for tomorrow, built only from what mountains reported today and tomorrow's
/// forecast. A mountain that is closed, stale or not reporting can never be the call.
struct TomorrowCall: Equatable {
    let resortID: String
    let resortName: String
    let state: String
    /// Why this mountain, in plain words. Reported facts and forecast are labeled as such.
    let reasons: [String]
    /// Things in tomorrow's forecast that could spoil the day.
    let cautions: [String]

    static func compute(from resorts: [Resort], today: String, origin: Coordinate? = nil,
                        maxMiles: Double? = nil, passes: Set<String> = []) -> TomorrowCall? {
        let tomorrow = Fmt.dayAfter(today)
        let open = resorts.filter { resort in
            guard resort.status == .open, !resort.stale else { return false }
            guard let origin, let maxMiles else { return true }
            guard let miles = resort.miles(from: origin) else { return false }
            return miles <= maxMiles
        }
        let mostTrails = Double(open.compactMap(\.trailsOpen).max() ?? 0)

        func forecast(_ resort: Resort) -> ForecastDay? { tomorrow.flatMap { day in resort.forecast?.first { $0.date == day } } }
        func rain(_ day: ForecastDay?) -> Bool {
            guard let code = day?.weatherCode else { return false }
            return (51...67).contains(code) || (80...82).contains(code)
        }
        func score(_ resort: Resort) -> Double {
            let day = forecast(resort)
            var total = mostTrails > 0 ? 40 * Double(resort.trailsOpen ?? 0) / mostTrails : 0
            total += 20 * min(resort.newSnow24hIn ?? 0, 10) / 10
            total += 15 * min(day?.snowIn ?? 0, 8) / 8
            if rain(day) { total -= 20 }
            if (day?.windMph ?? 0) >= 30 { total -= 8 }
            if resort.heldPass(in: passes) != nil { total += 15 }
            else if let price = resort.verifiedPrice { total += 10 * (1 - min(price, 150) / 150) }
            if let miles = resort.miles(from: origin) { total -= 20 * min(miles, 300) / 300 }
            return total
        }

        let ranked = open.map { ($0, score($0)) }.sorted { a, b in a.1 != b.1 ? a.1 > b.1 : a.0.name < b.0.name }
        guard let pick = ranked.first?.0 else { return nil }
        let day = forecast(pick)

        var reasons: [String] = []
        if pick.trailsOpen != nil { reasons.append("\(pick.trailsText.replacingOccurrences(of: " / ", with: " of ")) trails open, as reported today") }
        if let fresh = pick.newSnow24hIn, fresh > 0 { reasons.append("\(Fmt.inches(fresh)) new in the last 24 hours, as reported") }
        if let coming = day?.snowIn, coming >= 1 { reasons.append("\(Fmt.inches((coming * 10).rounded() / 10)) of snow in tomorrow's forecast") }
        if let pass = pick.heldPass(in: passes) { reasons.append("On your \(pass)") }
        else if let price = pick.verifiedPrice { reasons.append("\(Fmt.dollars(price)) \(pick.ticketPriceType.label)") }
        if let miles = pick.miles(from: origin) { reasons.append("\(Int(miles.rounded())) miles away, straight line") }

        var cautions: [String] = []
        if rain(day) { cautions.append("Rain is in tomorrow's forecast") }
        if let wind = day?.windMph, wind >= 30 { cautions.append("Wind near \(Int(wind.rounded())) mph in tomorrow's forecast; lifts may go on hold") }
        return TomorrowCall(resortID: pick.id, resortName: pick.name, state: pick.state, reasons: reasons, cautions: cautions)
    }
}

extension Fmt {
    /// "2026-12-12" -> "2026-12-13". nil if the text is not a date.
    static func dayAfter(_ ymd: String) -> String? {
        let format = DateFormatter()
        format.calendar = Calendar(identifier: .gregorian)
        format.locale = Locale(identifier: "en_US_POSIX")
        format.timeZone = TimeZone(identifier: "UTC")
        format.dateFormat = "yyyy-MM-dd"
        guard let date = format.date(from: ymd) else { return nil }
        return format.string(from: date.addingTimeInterval(86_400))
    }
}
