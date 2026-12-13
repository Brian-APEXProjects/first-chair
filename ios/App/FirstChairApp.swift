import SwiftUI
import BackgroundTasks
import WidgetKit

@main
struct FirstChairApp: App {
    @StateObject private var model = BoardViewModel()
    @Environment(\.scenePhase) private var scenePhase

    var body: some Scene {
        WindowGroup {
            RootView()
                .environmentObject(model)
                .task { await model.refresh() }
        }
        .onChange(of: scenePhase) { _, phase in
            if phase == .background { BackgroundRefresh.schedule() }
            if phase == .active { model.reloadFavorites() }
        }
        .backgroundTask(.appRefresh(AppConfig.refreshTaskID)) {
            await BackgroundRefresh.run()
        }
    }
}

/// Asks iOS to wake the app shortly after the 6:30 a.m. Eastern scrub. iOS picks the exact moment.
enum BackgroundRefresh {
    static func schedule(after now: Date = Date()) {
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = TimeZone(identifier: "America/New_York") ?? .current
        let request = BGAppRefreshTaskRequest(identifier: AppConfig.refreshTaskID)
        request.earliestBeginDate = calendar.nextDate(after: now, matching: DateComponents(hour: 7, minute: 0), matchingPolicy: .nextTime)
        try? BGTaskScheduler.shared.submit(request)
    }

    static func run() async {
        schedule()
        if let board = try? await BoardService.fetch() {
            WidgetCenter.shared.reloadAllTimelines()
            await PowderAlerts.deliver(for: board, favorites: Favorites.load(), today: Fmt.todayEastern())
        }
    }
}
