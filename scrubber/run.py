#!/usr/bin/env python3
"""Daily scrub: catalog + per-source parsers -> public/board.json (+ run-report.json).

  python -m scrubber.run                      live run
  python -m scrubber.run --previous URL|PATH  previous board, used for stale carry-over
"""
import argparse, json, pathlib, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
from . import fetch, prices, forecast
from .parsers import REGISTRY

ROOT = pathlib.Path(__file__).resolve().parent.parent
NUMERIC = ["trailsOpen", "trailsTotal", "liftsOpen", "liftsTotal", "newSnow24hIn", "newSnow48hIn", "baseDepthIn", "baseDepthMaxIn"]
HOST_DELAY_S = 2
STALE_AFTER_REFUSAL_DAYS = 2

def iso(dt): return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def blank_row(area, now, note):
    return {
        "id": area["id"], "name": area["name"], "town": area["town"], "state": area["state"],
        "status": "notReported", **{k: None for k in NUMERIC}, "surface": None,
        "ticketPriceUSD": None, "ticketPriceType": "unverified", "ticketPriceCheckedDate": None,
        "discounts": [], "passAffiliation": area["passAffiliation"],
        "sourceURL": area["conditionsURL"] or area["ticketsURL"] or area["evidence"][0],
        "buyTicketsURL": area["ticketsURL"], "updatedAt": iso(now), "stale": False,
        "sourceReportedAt": None, "statusNote": note,
    }

def derive_status(row):
    t, l = row["trailsOpen"], row["liftsOpen"]
    if (t or 0) > 0 or (l or 0) > 0: return "open"
    if t == 0 or l == 0: return "closed"
    return "notReported"

def scrub_area(area, previous, now, board_date, parsers, get):
    parser = parsers.get(area["id"])
    if parser is None:
        return blank_row(area, now, "No automated source yet; check the resort's page."), "noParser"
    try:
        data = parser(get)
    except fetch.Blocked as e:
        # Source forbids or refuses automated access. Not evaded: no retry, no other route in.
        # If the server only turned this one request away and the last good report is recent,
        # that report stays up with its own timestamp, flagged stale. A published rule against
        # us, or nothing recent to show, is "not reported" with a link out.
        if getattr(e, "refused", False) and previous and previous["status"] != "notReported" \
                and now - datetime.fromisoformat(previous["updatedAt"].replace("Z", "+00:00")) <= timedelta(days=STALE_AFTER_REFUSAL_DAYS):
            return {**previous, "stale": True}, f"refused this run, carried over stale: {e}"
        return blank_row(area, now, "Source does not allow automated access; check the resort's page."), f"blocked: {e}"
    except Exception as e:
        if previous:            # keep yesterday's row, untouched timestamp, flagged stale
            return {**previous, "stale": True}, f"failed, carried over stale: {type(e).__name__}: {e}"
        return blank_row(area, now, "Source could not be read today."), f"failed, no previous row: {type(e).__name__}: {e}"
    row = blank_row(area, now, None)
    snow_day = data.pop("snowReportedOn", None)
    report_day = data.pop("reportedOn", None)
    if report_day and (board_date - report_day).days > 1:
        # The source's whole report is old (often last season's, left up). Showing its numbers as
        # today's would be carrying data forward, so the row is "not reported" with the reason.
        row = blank_row(area, now, f"Source's latest report is dated {report_day.strftime('%b %-d, %Y')}; not shown as current.")
        row["sourceReportedAt"] = data.get("sourceReportedAt")
        return row, f"source report dated {report_day.isoformat()}, treated as not reported"
    row.update({k: v for k, v in data.items() if k in row})
    if snow_day and (board_date - snow_day).days > 1:
        # The source's own report is older than yesterday: its snowfall figures are not "new snow" today.
        row["newSnow24hIn"] = row["newSnow48hIn"] = None
        row["statusNote"] = "Source's snow report is dated; snowfall not shown."
    declared = data.get("declaredStatus")
    if declared in ("open", "closed"):
        # The source says in words whether it is operating (e.g. "Opening day to be announced").
        row["status"] = declared
        row["statusNote"] = data.get("statusNote") or row["statusNote"]
        return row, "ok"
    if all(row[k] is None for k in NUMERIC):
        if previous: return {**previous, "stale": True}, "parser found nothing (page changed?), carried over stale"
        row["statusNote"] = "Source page could not be read today."
        return row, "parser found nothing (page changed?)"
    row["status"] = derive_status(row)
    return row, "ok"

def add_price(row, area, board_date, price_parsers, get):
    """Fresh price and deals from the resort's ticket page, or "unverified". Never carried forward."""
    row.update(ticketPriceUSD=None, ticketPriceType="unverified", ticketPriceCheckedDate=None, discounts=[])
    if area["id"] not in price_parsers or not area["ticketsURL"]: return "noParser"
    try:
        price, kind, deals = prices.read(area["id"], area["ticketsURL"], get, board_date)
    except fetch.Blocked as e:
        return f"blocked: {e}"
    except Exception as e:
        return f"failed: {type(e).__name__}: {e}"
    row["discounts"] = deals
    if price is None: return "ok, deals only" if deals else "ok, no clear rate for this date"
    row.update(ticketPriceUSD=price, ticketPriceType=kind, ticketPriceCheckedDate=board_date.isoformat())
    return "ok"

def reusable(previous, now, board_date, hours):
    """A row read successfully earlier the same day, recent enough that asking the resort again
    would be a second fetch for the same answer."""
    if not previous or not hours or previous["stale"] or previous["status"] == "notReported": return False
    read_at = datetime.fromisoformat(previous["updatedAt"].replace("Z", "+00:00"))
    return now - read_at <= timedelta(hours=hours) and read_at.astimezone(ZoneInfo("America/New_York")).date() == board_date

def build(catalog, previous_board, now, parsers=REGISTRY, get=None, price_parsers=None, reuse_hours=0):
    price_parsers = prices.REGISTRY if price_parsers is None else price_parsers
    board_date = now.astimezone(ZoneInfo("America/New_York")).date()
    prev = {r["id"]: r for r in (previous_board or {}).get("resorts", [])}
    last_hit = {}
    pages = {}
    def polite_get(url):
        if url in pages: return pages[url]      # two areas sharing one page: still one fetch
        pages[url] = _polite_get(url)
        return pages[url]
    def _polite_get(url):
        host = urllib.parse.urlsplit(url).netloc
        wait = HOST_DELAY_S - (time.time() - last_hit.get(host, 0))
        if wait > 0: time.sleep(wait)            # never burst a single host
        try: return fetch.fetch(url)
        finally: last_hit[host] = time.time()
    rows, report = [], []
    for area in catalog["areas"]:
        if area["proposed"] != "track": continue
        if reusable(prev.get(area["id"]), now, board_date, reuse_hours):
            # Already read today (this run was started by a code change, not the daily schedule).
            row, outcome, price_outcome = dict(prev[area["id"]]), "ok, read earlier today", "kept from earlier today"
            if row["ticketPriceType"] == "unverified" and not row["discounts"] and area["id"] in price_parsers:
                # No price was read earlier (for instance, its reader is new): the ticket page gets its one read now.
                price_outcome = add_price(row, area, board_date, price_parsers, get or polite_get)
        else:
            row, outcome = scrub_area(area, prev.get(area["id"]), now, board_date, parsers, get or polite_get)
            row = dict(row)
            price_outcome = add_price(row, area, board_date, price_parsers, get or polite_get)
        # Website comes from the catalog every run, including on carried-over rows.
        row = {**row, "websiteURL": area["websiteURL"], "websiteKind": area["websiteKind"], "trailMapURL": area["trailMapURL"], "trailMapFileURL": area["trailMapFileURL"], "passes": area["passes"]}
        # No deal goes out without a link: its own page, else the ticket page, else the website.
        fallback = area["ticketsURL"] or area["websiteURL"]
        row["discounts"] = [{"conditions": None, "endDate": None, **d, "sourceURL": d.get("sourceURL") or fallback}
                            for d in ({"text": d} if isinstance(d, str) else d for d in row["discounts"])]
        rows.append(row); report.append({"id": area["id"], "outcome": outcome, "price": price_outcome, "status": row["status"], "stale": row["stale"]})
    # One request for every town's 10-day outlook. If it fails, rows carry no forecast.
    try:
        towns = json.loads((ROOT / "catalog" / "towns.json").read_text())
        outlook = forecast.fetch_all(towns, get or polite_get)
        forecast_outcome = "ok"
    except Exception as e:
        outlook, forecast_outcome = {}, f"failed: {type(e).__name__}: {str(e)[:120]}"
    try: coords = json.loads((ROOT / "catalog" / "towns.json").read_text())
    except Exception: coords = {}
    for row in rows:
        key = f'{row["town"]}, {row["state"]}'
        row["forecast"] = outlook.get(key)
        # Town coordinates, for "nearest to me" in the app. Straight-line, town-level.
        row["lat"], row["lon"] = (coords.get(key) or {}).get("lat"), (coords.get(key) or {}).get("lon")
    report.append({"id": "_forecast", "outcome": forecast_outcome, "price": "noParser", "status": "n/a", "stale": False})
    board = {"schemaVersion": 1, "boardDate": board_date.isoformat(), "generatedAt": iso(now),
             "coverageNote": catalog["coverageNote"], "resorts": rows}
    return board, report

def load_previous(src):
    if not src: return None
    try:
        if src.startswith("http"):
            with urllib.request.urlopen(urllib.request.Request(src, headers={"User-Agent": fetch.USER_AGENT}), timeout=20) as r:
                return json.load(r)
        return json.loads(pathlib.Path(src).read_text())
    except Exception as e:
        print(f"no previous board ({e})", file=sys.stderr); return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--previous", default=str(ROOT / "public" / "board.json"))
    ap.add_argument("--out", default=str(ROOT / "public"))
    ap.add_argument("--reuse-hours", type=float, default=0, help="keep rows read successfully within this many hours instead of fetching again")
    a = ap.parse_args()
    catalog = json.loads((ROOT / "catalog" / "catalog.json").read_text())
    board, report = build(catalog, load_previous(a.previous), datetime.now(timezone.utc), reuse_hours=a.reuse_hours)
    try:
        import jsonschema
        jsonschema.validate(board, json.loads((ROOT / "schema" / "board.schema.json").read_text()))
    except ImportError:
        pass
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / "board.json").write_text(json.dumps(board, indent=2) + "\n")
    (out / "run-report.json").write_text(json.dumps(report, indent=2) + "\n")
    n = lambda s: sum(r["status"] == s for r in board["resorts"])
    print(f"{len(board['resorts'])} areas: {n('open')} open, {n('closed')} closed, {n('notReported')} not reported, "
          f"{sum(r['stale'] for r in board['resorts'])} stale")

if __name__ == "__main__":
    main()
