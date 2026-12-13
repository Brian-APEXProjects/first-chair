import SwiftUI
import PDFKit

/// The resort's own trail map, shown inside the app: full screen, pinch to zoom.
/// The file is loaded from the resort's server and kept on the phone so it opens offline next time.
struct TrailMapView: View {
    let title: String
    let file: URL
    @Environment(\.dismiss) private var dismiss
    @State private var data: Data?
    @State private var failed = false

    var body: some View {
        NavigationStack {
            Group {
                if let data {
                    MapDocumentView(data: data).ignoresSafeArea(edges: .bottom)
                } else if failed {
                    ContentUnavailableView("Couldn't load the map", systemImage: "wifi.slash",
                                           description: Text("Check your connection and try again."))
                } else {
                    ProgressView("Loading trail map\u{2026}")
                }
            }
            .navigationTitle("\(title) trail map")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) { Button("Done") { dismiss() } }
                ToolbarItem(placement: .topBarTrailing) { ShareLink(item: file) { Label("Share", systemImage: "square.and.arrow.up") } }
            }
        }
        .task { await load() }
        .onAppear {
            OrientationLock.set(.allButUpsideDown)
            // Screenshot hook: -mapLandscape YES turns the map sideways, as rotating the phone would.
            if UserDefaults.standard.bool(forKey: "mapLandscape") {
                Task { @MainActor in
                    try? await Task.sleep(for: .seconds(2))      // after the map is fully on screen
                    OrientationLock.set(.allButUpsideDown)
                    for case let scene as UIWindowScene in UIApplication.shared.connectedScenes {
                        scene.requestGeometryUpdate(.iOS(interfaceOrientations: .landscapeRight)) { error in
                            print("mapLandscape hook: \(error.localizedDescription)")
                        }
                    }
                }
            }
        }
        .onDisappear { OrientationLock.set(.portrait) }
    }

    private func load() async {
        let saved = TrailMapCache.location(for: file)
        do {
            var request = URLRequest(url: file)
            request.timeoutInterval = 30
            let (fresh, response) = try await URLSession.shared.data(for: request)
            guard (response as? HTTPURLResponse)?.statusCode == 200, MapDocumentView.canShow(fresh) else { throw URLError(.badServerResponse) }
            try? fresh.write(to: saved, options: .atomic)
            data = fresh
        } catch {
            if let old = try? Data(contentsOf: saved) { data = old } else { failed = true }
        }
    }
}

enum TrailMapCache {
    static func location(for url: URL) -> URL {
        let folder = FileManager.default.urls(for: .cachesDirectory, in: .userDomainMask)[0].appendingPathComponent("TrailMaps", isDirectory: true)
        try? FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        let name = url.absoluteString.unicodeScalars.map { CharacterSet.alphanumerics.contains($0) ? String($0) : "_" }.joined()
        return folder.appendingPathComponent(String(name.suffix(120)))
    }
}

/// PDFKit shows both PDFs and images (an image becomes a one-page document), with zoom and pan built in.
struct MapDocumentView: UIViewRepresentable {
    let data: Data

    static func document(_ data: Data) -> PDFDocument? {
        if let pdf = PDFDocument(data: data) { return pdf }
        guard let image = UIImage(data: data), let page = PDFPage(image: image) else { return nil }
        let document = PDFDocument()
        document.insert(page, at: 0)
        return document
    }

    static func canShow(_ data: Data) -> Bool { document(data) != nil }

    func makeUIView(context: Context) -> PDFView {
        let view = FittingPDFView()
        view.displayMode = .singlePageContinuous
        view.backgroundColor = .systemBackground
        view.document = Self.document(data)
        return view
    }

    func updateUIView(_ view: PDFView, context: Context) {}
}

/// Starts with the whole map visible, then lets you zoom in a long way. When the phone turns,
/// the whole map is fitted to the new shape; a map the skier has zoomed into keeps its zoom.
final class FittingPDFView: PDFView {
    private var fittedSize: CGSize = .zero

    override func layoutSubviews() {
        super.layoutSubviews()
        guard bounds.size != fittedSize, bounds.width > 0, let page = document?.page(at: 0) else { return }
        let size = page.bounds(for: .mediaBox).size
        guard size.width > 0, size.height > 0 else { return }
        let wasFitted = fittedSize == .zero || scaleFactor <= minScaleFactor * 1.02
        let fit = min((bounds.width - safeAreaInsets.left - safeAreaInsets.right) / size.width,
                      (bounds.height - safeAreaInsets.top - safeAreaInsets.bottom) / size.height)
        fittedSize = bounds.size
        minScaleFactor = fit
        maxScaleFactor = max(fit * 12, 4)
        if wasFitted || scaleFactor < fit { scaleFactor = fit }
    }
}

extension String: @retroactive Identifiable { public var id: String { self } }
