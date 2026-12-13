import SwiftUI
import BackgroundTasks
import WidgetKit

/// The app stays upright everywhere except the trail map, which turns with the phone.
enum OrientationLock {
    static var mask: UIInterfaceOrientationMask = .portrait

    @MainActor static func set(_ new: UIInterfaceOrientationMask) {
        mask = new
        for case let scene as UIWindowScene in UIApplication.shared.connectedScenes {
            // Tell every screen in the stack, including the one presented on top, that the rule changed.
            var controller = scene.keyWindow?.rootViewController
            while let current = controller {
                current.setNeedsUpdateOfSupportedInterfaceOrientations()
                controller = current.presentedViewController
            }
            // Leaving the map while sideways: turn the rest of the app upright again.
            if new == .portrait { scene.requestGeometryUpdate(.iOS(interfaceOrientations: .portrait)) }
        }
    }
}

final class AppDelegate: NSObject, UIApplicationDelegate {
    func application(_ application: UIApplication, supportedInterfaceOrientationsFor window: UIWindow?) -> UIInterfaceOrientationMask {
        OrientationLock.mask
    }
}

@main
struct FirstChairApp: App {
    @UIApplicationDelegateAdaptor(AppDelegate.self) private var appDelegate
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
