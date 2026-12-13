import SwiftUI

/// Status is always text plus a symbol; color is only reinforcement.
struct StatusBadge: View {
    let status: ResortStatus

    var body: some View {
        Label(status.label, systemImage: status.symbol)
            .font(.subheadline.weight(.semibold))
            .foregroundStyle(color)
    }

    private var color: Color {
        switch status {
        case .open: return Color("StatusOpen")
        case .closed: return Color("StatusClosed")
        case .notReported: return .secondary
        }
    }
}

/// Compact status for list rows: still words plus a symbol, on a soft tinted capsule.
struct StatusPill: View {
    let status: ResortStatus

    var body: some View {
        Label(status.label, systemImage: status.symbol)
            .font(.caption.weight(.bold))
            .padding(.horizontal, 9)
            .padding(.vertical, 5)
            .foregroundStyle(color)
            .background(color.opacity(0.14), in: Capsule())
    }

    private var color: Color {
        switch status {
        case .open: return Color("StatusOpen")
        case .closed: return Color("StatusClosed")
        case .notReported: return .secondary
        }
    }
}

struct StaleTag: View {
    let updatedAt: Date

    var body: some View {
        Label("Stale \u{00B7} last good data \(Fmt.dateTime(updatedAt))", systemImage: "clock.badge.exclamationmark")
            .font(.caption.weight(.semibold))
            .foregroundStyle(Color("StaleText"))
    }
}

struct Stat: View {
    let title: String
    let value: String

    var body: some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(title).font(.caption).foregroundStyle(.secondary)
            Text(value).font(.subheadline.weight(.medium))
                .foregroundStyle(value == Fmt.notReported || value == "unverified" ? .secondary : .primary)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}

struct FilterChip: View {
    let title: String
    let symbol: String?
    @Binding var isOn: Bool

    var body: some View {
        Button {
            isOn.toggle()
        } label: {
            HStack(spacing: 6) {
                if let symbol { Image(systemName: isOn ? "checkmark" : symbol) }
                Text(title)
            }
                .font(.subheadline.weight(.medium))
                .padding(.horizontal, 12)
                .padding(.vertical, 8)
                .background(isOn ? Color.accentColor : Color(.secondarySystemFill), in: Capsule())
                .foregroundStyle(isOn ? Color.white : Color.primary)
        }
        .buttonStyle(.plain)
        .accessibilityLabel(title)
        .accessibilityValue(isOn ? "On" : "Off")
        .accessibilityAddTraits(.isToggle)
    }
}
