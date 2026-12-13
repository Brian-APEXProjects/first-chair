import WidgetKit
import SwiftUI

struct BoardEntry: TimelineEntry {
    struct Line: Identifiable {
        let id: String
        let title: String
        let status: ResortStatus?
        let detail: String
    }

    let date: Date
    let heading: String
    let lines: [Line]
    let boardDate: String?

    static func make(board: Board?, favorites: Set<String>, now: Date = Date()) -> BoardEntry {
        guard let board else {
            return BoardEntry(date: now, heading: "First Chair", lines: [], boardDate: nil)
        }
        let starred = board.resorts.filter { favorites.contains($0.id) }
        if !starred.isEmpty {
            let lines = starred.map { r in
                Line(id: r.id, title: r.name, status: r.status,
                     detail: r.status == .notReported ? "" : "Trails \(r.trailsText) \u{00B7} New \(Fmt.inches(r.newSnow24hIn))")
            }
            return BoardEntry(date: now, heading: "Favorites", lines: lines, boardDate: board.boardDate)
        }
        let lines = TopPick.compute(from: board.resorts).map { pick in
            Line(id: pick.id, title: pick.resort?.name ?? "None today", status: nil,
                 detail: pick.resort == nil ? pick.title : "\(pick.title): \(pick.detail)")
        }
        return BoardEntry(date: now, heading: "Top picks", lines: lines, boardDate: board.boardDate)
    }
}

struct BoardProvider: TimelineProvider {
    func placeholder(in context: Context) -> BoardEntry { .make(board: nil, favorites: []) }

    func getSnapshot(in context: Context, completion: @escaping (BoardEntry) -> Void) {
        completion(.make(board: BoardCache.load(), favorites: Favorites.load()))
    }

    func getTimeline(in context: Context, completion: @escaping (Timeline<BoardEntry>) -> Void) {
        let entry = BoardEntry.make(board: BoardCache.load(), favorites: Favorites.load())
        completion(Timeline(entries: [entry], policy: .after(Date().addingTimeInterval(3600))))
    }
}

struct BoardWidgetView: View {
    let entry: BoardEntry
    @Environment(\.widgetFamily) private var family

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack {
                Text(entry.heading).font(.caption.weight(.bold)).foregroundStyle(.secondary)
                Spacer()
                if let date = entry.boardDate { Text(date).font(.caption2).foregroundStyle(.secondary) }
            }
            if entry.lines.isEmpty {
                Text("Open First Chair to load today's board.").font(.footnote)
            }
            ForEach(entry.lines.prefix(family == .systemSmall ? 2 : 3)) { line in
                VStack(alignment: .leading, spacing: 1) {
                    HStack(spacing: 4) {
                        Text(line.title).font(.subheadline.weight(.semibold)).lineLimit(1)
                        if let status = line.status {
                            Text(status.label).font(.caption.weight(.semibold))
                                .foregroundStyle(status == .open ? Color("StatusOpen") : .secondary)
                        }
                    }
                    if !line.detail.isEmpty {
                        Text(line.detail).font(.caption).foregroundStyle(.secondary).lineLimit(family == .systemSmall ? 2 : 1)
                    }
                }
            }
            Spacer(minLength: 0)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .containerBackground(.fill.tertiary, for: .widget)
        .widgetURL(URL(string: "firstchair://board"))
    }
}

@main
struct FirstChairWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "FirstChairBoard", provider: BoardProvider()) { entry in
            BoardWidgetView(entry: entry)
        }
        .configurationDisplayName("First Chair")
        .description("Your favorite resorts, or today's top picks.")
        .supportedFamilies([.systemSmall, .systemMedium])
    }
}
