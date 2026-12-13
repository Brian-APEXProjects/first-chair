import XCTest
@testable import FirstChair

final class BoardTests: XCTestCase {
    static let json = """
    {"schemaVersion":1,"boardDate":"2026-12-12","generatedAt":"2026-12-12T11:30:00Z","coverageNote":"test","resorts":[
      {"id":"a-vt","name":"Alpha","town":"T","state":"VT","status":"open","trailsOpen":20,"trailsTotal":100,"liftsOpen":5,"liftsTotal":10,
       "newSnow24hIn":3,"newSnow48hIn":5.5,"baseDepthIn":12,"baseDepthMaxIn":24,"surface":"Machine Groomed","ticketPriceUSD":129,
       "ticketPriceType":"advanceOnline","ticketPriceCheckedDate":"2026-12-12",
       "discounts":["Midweek deal",{"text":"Old deal","endDate":"2026-12-01"},{"text":"Live deal","conditions":"Weekdays","endDate":"2026-12-31"}],
       "passAffiliation":"Ikon","sourceURL":"https://example.com/a","buyTicketsURL":"https://example.com/t","updatedAt":"2026-12-12T11:25:00Z","stale":false,
       "sourceReportedAt":"December 12","statusNote":null},
      {"id":"b-ma","name":"Bravo","town":"Springfield","state":"MA","status":"open","trailsOpen":5,"trailsTotal":10,"liftsOpen":1,"liftsTotal":2,
       "newSnow24hIn":null,"newSnow48hIn":null,"baseDepthIn":null,"baseDepthMaxIn":null,"surface":null,"ticketPriceUSD":null,
       "ticketPriceType":"unverified","ticketPriceCheckedDate":null,"discounts":[],"passAffiliation":null,
       "sourceURL":"https://example.com/b","buyTicketsURL":null,"updatedAt":"2026-12-11T11:25:00Z","stale":true},
      {"id":"c-ny","name":"Charlie","town":"T","state":"NY","status":"somethingNew","trailsOpen":null,"trailsTotal":null,"liftsOpen":null,"liftsTotal":null,
       "newSnow24hIn":null,"newSnow48hIn":null,"baseDepthIn":null,"baseDepthMaxIn":null,"surface":null,"ticketPriceUSD":null,
       "ticketPriceType":"unverified","ticketPriceCheckedDate":null,"discounts":[],"passAffiliation":null,
       "sourceURL":"https://example.com/c","buyTicketsURL":null,"updatedAt":"2026-12-12T11:25:00Z","stale":false,"statusNote":"No automated source yet."},
      {"id":"d-ny","name":"Delta","town":"T","state":"NY","status":"closed","trailsOpen":0,"trailsTotal":30,"liftsOpen":0,"liftsTotal":4,
       "newSnow24hIn":0,"newSnow48hIn":0,"baseDepthIn":null,"baseDepthMaxIn":null,"surface":null,"ticketPriceUSD":49,
       "ticketPriceType":"window","ticketPriceCheckedDate":"2026-12-12","discounts":[],"passAffiliation":null,
       "sourceURL":"https://example.com/d","buyTicketsURL":null,"updatedAt":"2026-12-12T11:25:00Z","stale":false}
    ]}
    """

    var board: Board!
    let today = "2026-12-12"

    override func setUpWithError() throws {
        board = try Board.decode(Data(Self.json.utf8))
    }

    func testMissingValuesAreNotReportedNeverZero() {
        let bravo = board.resorts[1]
        XCTAssertNil(bravo.newSnow24hIn)
        XCTAssertEqual(Fmt.inches(bravo.newSnow24hIn), "not reported")
        XCTAssertEqual(bravo.baseText, "not reported")
        XCTAssertEqual(bravo.priceText, "unverified")
        XCTAssertEqual(board.resorts[2].status, .notReported, "unknown status falls back to not reported")
        XCTAssertEqual(board.resorts[2].trailsText, "not reported")
    }

    func testPriceShowsTypeAndDateChecked() {
        XCTAssertEqual(board.resorts[0].priceText, "$129 (advance online, checked 2026-12-12)")
    }

    func testDiscountsDecodeBothShapesAndExpire() {
        let active = board.resorts[0].activeDiscounts(on: today).map(\.text)
        XCTAssertEqual(active, ["Midweek deal", "Live deal"])
    }

    func testStaleRowKeepsItsOriginalTimestamp() {
        let bravo = board.resorts[1]
        XCTAssertTrue(bravo.stale)
        XCTAssertLessThan(bravo.updatedAt, board.generatedAt)
        XCTAssertTrue(bravo.accessibilitySummary.contains("stale"))
    }

    func testSortsPutUnreportedLast() {
        var q = BoardQuery()
        q.sort = .price
        XCTAssertEqual(q.apply(to: board.resorts, favorites: [], today: today).map(\.id), ["d-ny", "a-vt", "b-ma", "c-ny"])
        q.sort = .newSnow
        XCTAssertEqual(q.apply(to: board.resorts, favorites: [], today: today).map(\.id), ["a-vt", "d-ny", "b-ma", "c-ny"])
        q.sort = .trailsOpen
        XCTAssertEqual(q.apply(to: board.resorts, favorites: [], today: today).map(\.id), ["a-vt", "b-ma", "d-ny", "c-ny"])
    }

    func testFiltersCombine() {
        var q = BoardQuery()
        q.state = .ny
        XCTAssertEqual(q.apply(to: board.resorts, favorites: [], today: today).count, 2)
        q.openOnly = true
        XCTAssertTrue(q.apply(to: board.resorts, favorites: [], today: today).isEmpty)
        q = BoardQuery(); q.search = "spring"
        XCTAssertEqual(q.apply(to: board.resorts, favorites: [], today: today).map(\.id), ["b-ma"])
        q = BoardQuery(); q.favoritesOnly = true
        XCTAssertEqual(q.apply(to: board.resorts, favorites: ["d-ny"], today: today).map(\.id), ["d-ny"])
        q = BoardQuery(); q.hasDeal = true; q.machineGroomed = true; q.openOnly = true; q.state = .vt
        XCTAssertEqual(q.apply(to: board.resorts, favorites: [], today: today).map(\.id), ["a-vt"])
    }

    func testTopPicksSkipStaleAndClosed() {
        let picks = TopPick.compute(from: board.resorts)
        XCTAssertEqual(picks.map { $0.resort?.id }, ["a-vt", "a-vt", nil, "a-vt"])
    }

    func testTopPicksSayNoneWhenEverythingIsClosed() {
        let closed = board.resorts.filter { $0.status != .open }
        let picks = TopPick.compute(from: closed)
        XCTAssertEqual(picks.count, 4)
        XCTAssertTrue(picks.allSatisfy { $0.resort == nil && !$0.detail.isEmpty })
    }

    func testEveryRowAndEveryDealHasALink() {
        for resort in board.resorts {
            XCTAssertNotNil(resort.websiteLink, resort.id)
            for deal in resort.discounts { XCTAssertNotNil(resort.dealLink(deal), resort.id) }
        }
        var resort = board.resorts[0]
        resort.websiteURL = "https://www.example-mountain.com/"
        XCTAssertEqual(resort.websiteLabel, "example-mountain.com")
        XCTAssertEqual(resort.dealLink(Discount(text: "x", sourceURL: "https://deal.example/")), URL(string: "https://deal.example/"))
    }

    func testNearestAndSnowForecastSorts() {
        var resorts = board.resorts
        resorts[0].lat = 44.47; resorts[0].lon = -72.69          // Stowe
        resorts[1].lat = 42.10; resorts[1].lon = -72.59          // Springfield
        resorts[1].forecast = [ForecastDay(date: "2026-12-11", snowIn: 9), ForecastDay(date: "2026-12-12", snowIn: 2), ForecastDay(date: "2026-12-13", snowIn: 1.5)]
        let burlington = Coordinate(lat: 44.48, lon: -73.21)
        XCTAssertEqual(resorts[0].miles(from: burlington) ?? 0, 25.6, accuracy: 1.0)
        XCTAssertNil(resorts[2].miles(from: burlington))
        var q = BoardQuery(); q.sort = .nearest
        XCTAssertEqual(q.apply(to: resorts, favorites: [], today: today, origin: burlington).prefix(2).map(\.id), ["a-vt", "b-ma"])
        XCTAssertEqual(resorts[1].snowComing(from: today), 3.5)   // yesterday's snow is not "coming"
        XCTAssertNil(resorts[0].snowComing(from: today))
        q.sort = .snowComing
        XCTAssertEqual(q.apply(to: resorts, favorites: [], today: today).first?.id, "b-ma")
        XCTAssertEqual(TopPick.compute(from: resorts, today: today)[2].resort?.id, "b-ma")
    }

    func testPowderAlertsOnlyForStarredAndOnlyAboveTheLine() {
        var resorts = board.resorts
        resorts[0].newSnow24hIn = 7                                   // reported, fresh
        resorts[1].newSnow24hIn = 9                                   // stale row: its report must not alert
        resorts[3].forecast = [ForecastDay(date: "2026-12-12", snowIn: 4), ForecastDay(date: "2026-12-13", snowIn: 3)]
        XCTAssertTrue(PowderAlert.compute(from: resorts, favorites: [], today: today).isEmpty)
        let alerts = PowderAlert.compute(from: resorts, favorites: ["a-vt", "b-ma", "c-ny", "d-ny"], today: today)
        XCTAssertEqual(alerts.map(\.resortID), ["a-vt", "d-ny"])
        XCTAssertTrue(alerts[0].body.contains("reports"))
        XCTAssertTrue(alerts[1].body.contains("forecast"))
        resorts[0].newSnow24hIn = 3
        XCTAssertEqual(PowderAlert.compute(from: resorts, favorites: ["a-vt"], today: today), [])
    }

    func testTomorrowsCallWeighsTerrainForecastPassAndDistance() {
        var resorts = board.resorts
        XCTAssertEqual(TomorrowCall.compute(from: resorts, today: today)?.resortID, "a-vt")   // the only fresh, open mountain
        resorts[3].status = .open; resorts[3].trailsOpen = 25
        resorts[3].forecast = [ForecastDay(date: "2026-12-13", weatherCode: 63, snowIn: 0, windMph: 35)]
        resorts[3].passes = [PassLink(name: "Indy Pass at this mountain", url: "https://example.com/indy")]
        XCTAssertEqual(resorts[3].heldPass(in: ["Indy Pass"]), "Indy Pass")
        XCTAssertNil(resorts[3].heldPass(in: ["Ikon Pass"]))
        // More trails and on the skier's pass, but rain and wind tomorrow keep it from winning.
        XCTAssertEqual(TomorrowCall.compute(from: resorts, today: today, passes: ["Indy Pass"])?.resortID, "a-vt")
        resorts[3].forecast = [ForecastDay(date: "2026-12-13", weatherCode: 71, snowIn: 4)]
        let call = TomorrowCall.compute(from: resorts, today: today, passes: ["Indy Pass"])
        XCTAssertEqual(call?.resortID, "d-ny")
        XCTAssertTrue(call?.reasons.contains("On your Indy Pass") ?? false)
        XCTAssertTrue(call?.reasons.contains { $0.contains("tomorrow's forecast") } ?? false)
        XCTAssertEqual(call?.cautions, [])
        // A distance limit drops mountains outside it, and ones with no known location.
        resorts[0].lat = 44.47; resorts[0].lon = -72.69
        resorts[3].lat = 42.10; resorts[3].lon = -72.59
        let burlington = Coordinate(lat: 44.48, lon: -73.21)
        XCTAssertEqual(TomorrowCall.compute(from: resorts, today: today, origin: burlington, maxMiles: 100, passes: ["Indy Pass"])?.resortID, "a-vt")
        // Stale, closed and unreported mountains can never be the call.
        resorts[0].status = .closed; resorts[3].status = .closed
        XCTAssertNil(TomorrowCall.compute(from: resorts, today: today))
        var q = BoardQuery(); q.onMyPasses = true
        XCTAssertEqual(q.apply(to: resorts, favorites: [], today: today, passes: ["Indy Pass"]).map(\.id), ["d-ny"])
    }

    func testEasternDateFormat() {
        XCTAssertEqual(Fmt.todayEastern(Date(timeIntervalSince1970: 1_797_075_000)).count, 10)
    }
}
