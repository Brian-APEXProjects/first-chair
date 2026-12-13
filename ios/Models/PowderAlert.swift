import Foundation

/// Decides which starred mountains deserve a powder alert. Pure logic, shared with tests.
/// A reported number triggers on the resort's own snow report; a forecast number is always
/// worded as a forecast.
struct PowderAlert: Equatable {
    static let reportedInches = 4.0
    static let forecastInches = 6.0

    var resortID: String
    var title: String
    var body: String

    static func compute(from resorts: [Resort], favorites: Set<String>, today: String) -> [PowderAlert] {
        resorts.filter { favorites.contains($0.id) }.compactMap { resort in
            if !resort.stale, let fresh = resort.newSnow24hIn, fresh >= reportedInches {
                return PowderAlert(resortID: resort.id, title: "\(Fmt.inches(fresh)) new at \(resort.name)",
                                   body: "\(resort.name) reports \(Fmt.inches(fresh)) of new snow in the last 24 hours.")
            }
            if let coming = resort.snowComing(from: today), coming >= forecastInches {
                return PowderAlert(resortID: resort.id, title: "Snow coming to \(resort.name)",
                                   body: "The forecast for \(resort.town) shows about \(Fmt.inches(coming)) over the next 3 days. A forecast, not a report.")
            }
            return nil
        }
    }
}
