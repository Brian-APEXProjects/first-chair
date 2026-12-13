"""Adult full-day ticket prices and published deals, read from each resort's own ticket page.

Rules (the honesty rule applied to money):
  * A price is used only if the page itself shows it is this season's (SEASON marker on the page).
  * Every price carries its type. "window" = the rate posted for buying in person / at the area.
  * Weekday, weekend and holiday rates are kept apart. Inside a holiday window a price is given
    only when the page's rates leave no doubt (flat rate, or weekend rate == holiday rate on a
    weekend). Otherwise the row stays "unverified" and links to the ticket page.
  * Any page that doesn't match its pattern raises, and the row stays "unverified".
Each entry returns {"rates": {"weekday","weekend","holiday"}, "type": ..., "deals": [...]}.
"""
import re
from datetime import date
from .parsers import text

SEASON = re.compile(r"\b(?:20)?26\s?[-/–]\s?(?:20)?27|October 1, 2026")
# Generic 2026-27 holiday windows (a superset of the dates the resorts publish).
HOLIDAYS = [(date(2026, 12, 19), date(2027, 1, 3)), (date(2027, 1, 16), date(2027, 1, 18)), (date(2027, 2, 13), date(2027, 2, 21))]

def _money(pattern, t):
    m = re.search(pattern, t, re.I)
    if not m: raise ValueError(f"price pattern not found: {pattern[:50]}")
    vals = [float(v) for v in m.groups()]
    if any(not 5 <= v <= 400 for v in vals): raise ValueError(f"implausible price {vals}")
    return vals if len(vals) > 1 else vals[0]

def _flat(p): return {"weekday": p, "weekend": p, "holiday": p}
def _d(v): return f"${int(v)}" if v == int(v) else f"${v:.2f}"

def bromley(t):
    online, window = _money(r"1-Day \$ ?(\d+) Window \$ ?(\d+)", t)
    return {"rates": _flat(window), "type": "window",
            "deals": [{"text": f"1-day ticket {_d(online)} online in advance ({_d(window)} at the window)"}]}

def magic(t):
    online, person = _money(r"Adult \(18-64\) \$(\d+) \$(\d+) All day", t)
    deals = [{"text": f"Adult all-day ticket {_d(online)} online ({_d(person)} in person)"}]
    m = re.search(r"Everyone is a Local Day \$(\d+) \$(\d+) Thursdays \(Non-Holiday", t)
    if m: deals.append({"text": f"Everyone is a Local Day: {_d(float(m.group(1)))} online, {_d(float(m.group(2)))} in person", "conditions": "Thursdays, non-holiday"})
    return {"rates": _flat(person), "type": "window", "deals": deals}

def saskadena(t):
    wd = _money(r"Weekdays \(Non-Peak Periods\)\* All Day Adult \(18-64\) \$(\d+)", t)
    we = _money(r"Weekends \(Non-Peak Periods\)\* All Day After 12:30pm Adult \(18-64\) \$(\d+)", t)
    ho = _money(r"Holidays & Peak Periods\* All Day After 12:30pm Adult \(18-64\) \$(\d+)", t)
    deals = []
    m = re.search(r"VT/NH Resident & Canadian Citizen \(Available at Ticket Window Only\) \$(\d+)", t)
    if m: deals.append({"text": f"Vermont and New Hampshire residents and Canadian citizens: {_d(float(m.group(1)))} all day", "conditions": "Non-peak weekdays, at the ticket window only"})
    return {"rates": {"weekday": wd, "weekend": we, "holiday": ho}, "type": "window", "deals": deals}

def maple(t):
    we = _money(r"WeekEND & Holiday Adult \(13\+\) All Day \$(\d+)", t)
    wd = _money(r"All Day - WeekDAY All Ages All Day \$(\d+)", t)
    return {"rates": {"weekday": wd, "weekend": we, "holiday": we}, "type": "window", "deals": []}

def skicny(t):
    p = _money(r"2 Hour 4 Hour 8 Hour \*Night Adult \(13-64\) X \$\d+ \$(\d+) \$\d+", t)
    return {"rates": _flat(p), "type": "window", "deals": []}

def peek(t):
    we_p, we_o = _money(r"Weekend / Holiday Rates.{0,200}?All Day \(8:30am.Close\) \$(\d+) \$(\d+)", t)
    wd_p, wd_o = _money(r"Weekday Rates.{0,200}?All Day \(9:30am.Close\) \$(\d+) \$(\d+)", t)
    return {"rates": {"weekday": wd_p, "weekend": we_p, "holiday": we_p}, "type": "window",
            "deals": [{"text": f"Buy online: {_d(wd_o)} weekdays, {_d(we_o)} weekends and holidays ({_d(wd_p)} and {_d(we_p)} in person)"}]}

def holiday_valley(t):
    we = _money(r"Weekend / Holiday All Day Adult - \$(\d+)", t)
    wd = _money(r"Weekday All Day \(non-holiday\) Adult - \$(\d+)", t)
    return {"rates": {"weekday": wd, "weekend": we, "holiday": we}, "type": "window", "deals": []}

def mad_river_glen(t):
    p = _money(r"Adult Jr \(6-18\)/Senior\(65\+\) Full Day \$(\d+)", t)
    deals = []
    m = re.search(r"Late Afternoon - 2 pm to Close \(Midweek, Non-Holiday\) \$(\d+)", t)
    if m: deals.append({"text": f"Late afternoon ticket, 2 pm to close: {_d(float(m.group(1)))}", "conditions": "Midweek, non-holiday"})
    return {"rates": _flat(p), "type": "window", "deals": deals}

def titus(t):
    deals = []
    for who, pat in (("College Fridays", r"College Fridays: all day lift ticket on Friday for \$(\d+)"),
                     ("Military Fridays", r"Military Fridays: all day lift tickets on Friday for active and retired personnel just \$(\d+)")):
        m = re.search(pat, t)
        if m: deals.append({"text": f"{who}: all-day ticket {_d(float(m.group(1)))}", "conditions": "Fridays with valid ID; not during holidays"})
    if not deals: raise ValueError("no deals found")
    return {"rates": None, "type": "unverified", "deals": deals}

REGISTRY = {
    "bromley-vt": bromley, "magic-vt": magic, "saskadena-six-vt": saskadena, "maple-ski-ridge-ny": maple,
    "song-mountain-ny": skicny, "labrador-ny": skicny, "peek-n-peak-ny": peek, "holiday-valley-ny": holiday_valley,
    "mad-river-glen-vt": mad_river_glen, "titus-ny": titus,
}

def price_for(rates, day):
    """The rate that applies on `day`, or None when the page's rates leave doubt."""
    if not rates: return None
    weekend = day.weekday() >= 5
    if any(a <= day <= b for a, b in HOLIDAYS):
        if len(set(rates.values())) == 1: return rates["holiday"]
        if weekend and rates["weekend"] == rates["holiday"]: return rates["holiday"]
        return None
    return rates["weekend"] if weekend else rates["weekday"]

def read(area_id, url, get, day):
    """-> (price or None, type, deals). Raises if the page can't be trusted today."""
    t = text(get(url))
    if not SEASON.search(t): raise ValueError("page does not show this season's dates")
    out = REGISTRY[area_id](t)
    price = price_for(out["rates"], day)
    deals = [{"conditions": None, "endDate": None, **d, "sourceURL": url} for d in out["deals"]]
    return price, (out["type"] if price is not None else "unverified"), deals
