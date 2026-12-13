import Foundation

enum AppConfig {
    static let boardURL = URL(string: "https://raw.githubusercontent.com/Brian-APEXProjects/first-chair/board/board.json")!
    static let appGroup = "group.io.github.brian-apexprojects.firstchair"
    static let refreshTaskID = "io.github.brian-apexprojects.firstchair.refresh"
}

/// The last good board, kept in the App Group container so the widget reads the same file.
enum BoardCache {
    static var fileURL: URL {
        let fm = FileManager.default
        let dir = fm.containerURL(forSecurityApplicationGroupIdentifier: AppConfig.appGroup)
            ?? fm.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
        try? fm.createDirectory(at: dir, withIntermediateDirectories: true)
        return dir.appendingPathComponent("board.json")
    }

    static func load() -> Board? {
        guard let data = try? Data(contentsOf: fileURL) else { return nil }
        return try? Board.decode(data)
    }

    static func save(_ data: Data) {
        try? data.write(to: fileURL, options: .atomic)
    }
}

enum BoardService {
    enum Failure: Error { case badResponse }

    /// Fetches and validates the board. The cache is only replaced by a board that decodes.
    static func fetch() async throws -> Board {
        var request = URLRequest(url: AppConfig.boardURL)
        request.cachePolicy = .reloadIgnoringLocalCacheData
        request.timeoutInterval = 20
        let (data, response) = try await URLSession.shared.data(for: request)
        guard (response as? HTTPURLResponse)?.statusCode == 200 else { throw Failure.badResponse }
        let board = try Board.decode(data)
        BoardCache.save(data)
        return board
    }
}

/// Starred resorts, stored on device and shared with the widget.
enum Favorites {
    private static let key = "favoriteResortIDs"
    private static var defaults: UserDefaults { UserDefaults(suiteName: AppConfig.appGroup) ?? .standard }

    static func load() -> Set<String> { Set(defaults.stringArray(forKey: key) ?? []) }
    static func save(_ ids: Set<String>) { defaults.set(ids.sorted(), forKey: key) }
}
