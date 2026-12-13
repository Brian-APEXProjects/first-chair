import Foundation

/// The multi-resort passes a skier says they hold. Kept on the phone only.
enum MyPasses {
    static let key = "myPasses"
    /// The pass names the board carries. A mountain counts only when its own pass list names one.
    static let all = ["Epic Pass", "Epic Local Pass", "Northeast Value Pass", "Northeast Midweek Pass", "Ikon Pass", "Indy Pass"]

    static func load(_ defaults: UserDefaults = .standard) -> Set<String> {
        // Screenshot and test hook: -myPassesArg "Ikon Pass,Indy Pass"
        if let raw = defaults.string(forKey: "myPassesArg") { return Set(raw.split(separator: ",").map(String.init)) }
        return Set(defaults.stringArray(forKey: key) ?? [])
    }

    static func save(_ passes: Set<String>, _ defaults: UserDefaults = .standard) {
        defaults.set(passes.sorted(), forKey: key)
    }
}

extension Resort {
    /// The first of the skier's passes that this mountain lists. It means the pass is honored
    /// here; it says nothing about how many days, blackout dates or reservations.
    func heldPass(in held: Set<String>) -> String? {
        guard !held.isEmpty else { return nil }
        for pass in passes ?? [] {
            let name = pass.name == "Indy Pass at this mountain" ? "Indy Pass" : pass.name
            if held.contains(name) { return name }
        }
        return nil
    }
}
