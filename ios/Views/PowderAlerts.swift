import SwiftUI
import UserNotifications

/// Local notifications for starred mountains. Nothing is sent to a server: the phone checks the
/// board it just downloaded and notifies itself, at most once per mountain per board day.
enum PowderAlerts {
    static let enabledKey = "powderAlertsEnabled"
    private static let sentKey = "powderAlertsSent"

    static var isEnabled: Bool { UserDefaults.standard.bool(forKey: enabledKey) }

    static func requestPermission() async -> Bool {
        (try? await UNUserNotificationCenter.current().requestAuthorization(options: [.alert, .sound])) ?? false
    }

    static func deliver(for board: Board, favorites: Set<String>, today: String) async {
        guard isEnabled else { return }
        var sent = Set(UserDefaults.standard.stringArray(forKey: sentKey) ?? []).filter { $0.hasPrefix(board.boardDate) }
        for alert in PowderAlert.compute(from: board.resorts, favorites: favorites, today: today) {
            let stamp = "\(board.boardDate) \(alert.resortID)"
            guard !sent.contains(stamp) else { continue }
            let content = UNMutableNotificationContent()
            content.title = alert.title
            content.body = alert.body
            content.sound = .default
            content.userInfo = ["route": "resort/\(alert.resortID)"]
            let request = UNNotificationRequest(identifier: stamp, content: content, trigger: nil)
            if (try? await UNUserNotificationCenter.current().add(request)) != nil { sent.insert(stamp) }
        }
        UserDefaults.standard.set(Array(sent), forKey: sentKey)
    }
}

/// The switch at the top of Favorites.
struct PowderAlertToggle: View {
    @AppStorage(PowderAlerts.enabledKey) private var enabled = false
    @State private var refused = false

    var body: some View {
        Section {
            Toggle(isOn: Binding(get: { enabled }, set: { wanted in
                guard wanted else { enabled = false; return }
                Task {
                    let allowed = await PowderAlerts.requestPermission()
                    enabled = allowed
                    refused = !allowed
                }
            })) {
                Label("Powder alerts", systemImage: "bell.badge")
            }
        } footer: {
            Text(refused
                 ? "Notifications are off for First Chair. Turn them on in Settings to get alerts."
                 : "For starred mountains: when one reports \(Int(PowderAlert.reportedInches))\u{2033} or more of new snow, or \(Int(PowderAlert.forecastInches))\u{2033} or more is in the 3-day forecast. Checked when the morning board arrives; iOS decides the exact time.")
        }
    }
}
