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

def ragged(t):
    o1, w1, o2, w2, o3, w3 = _money(r"Mon-Thurs Online Mon-Thurs Window Fri-Sun Online Fri-Sun Window Holiday Online Holiday Window Adult \(13-64\)\* \$(\d+) \$(\d+) \$(\d+) \$(\d+) \$(\d+) \$(\d+)", t)
    # Friday is priced with the weekend here, so a Monday-to-Friday "weekday" rate would be wrong on Fridays.
    return {"rates": {"weekday": None, "weekend": w2, "holiday": w3, "mon_thu": w1, "friday": w2}, "type": "window",
            "deals": [{"text": f"Buy online: {_d(o1)} Monday to Thursday, {_d(o2)} Friday to Sunday, {_d(o3)} holidays ({_d(w1)}, {_d(w2)} and {_d(w3)} at the window)"}]}

def saddleback(t):
    p = _money(r"Day-Of Walk-Up Pricing Category Age Range 1 Day 2 Days 3 Days 4 Days 5 Days Adult 19.64 \$(\d+)", t)
    return {"rates": _flat(p), "type": "window", "deals": []}

def oak(t):
    if "Tickets must be purchased online in advance" not in t: raise ValueError("online-only note missing")
    p = _money(r"LIFTS FULL DAY 4 HOURS Beg Hill Adult \(13-64\) \$(\d+)", t)
    return {"rates": _flat(p), "type": "advanceOnline", "deals": []}

def gunstock(t):
    wd, we = _money(r"Season Midweek Weekend/Holiday Adult \(30-59\) \$(\d+) \$(\d+)", t)
    if "booking online in advance" not in t: raise ValueError("online note missing")
    return {"rates": {"weekday": wd, "weekend": we, "holiday": we}, "type": "advanceOnline", "deals": []}

def kissing_bridge(t):
    we, wd = _money(r"Adult . Ages 13-59 Unlimited Season Pass \$\d+ Full Day Lift Ticket Weekend \$(\d+) Full Day Lift Ticket Weekday \$(\d+)", t)
    if "purchase through SnowCloud" not in t: raise ValueError("online note missing")
    return {"rates": {"weekday": wd, "weekend": we, "holiday": None}, "type": "advanceOnline", "deals": []}

def jiminy(t):
    we = _money(r"Weekend/Holiday Rates Adult \(19-64\) \$\d+ 4-Hour Ticket \$(\d+) All Day Ticket", t)
    wd = _money(r"Mid-Week/Non-Holiday Rates Adult \(19-64\) \$\d+ 4-Hour Ticket \$(\d+) All Day Ticket", t)
    return {"rates": {"weekday": wd, "weekend": we, "holiday": we}, "type": "advanceOnline", "deals": []}

def ski_sundown(t):
    we = _money(r"Weekends & Holidays\* Peak Lift Tickets Buy Now! 2026-2027 8-Hour / Start Anytime 4-Hour / Start Anytime Night / 6-10PM Adult \(ages 15 - 69\) \$(\d+)", t)
    wd = _money(r"Non-holiday Weekdays Off-Peak Lift Tickets Buy Now! 2026-2027 8-Hour / Start Anytime 4-Hour / Start Anytime Night / 6-10PM Adult \(ages 15 - 69\) \$(\d+)", t)
    return {"rates": {"weekday": wd, "weekend": we, "holiday": we}, "type": "advanceOnline", "deals": []}

def thunder_ridge(t):
    wd = _money(r"Monday-Friday, Non-Holiday \(10:00AM-5:00PM\) Adult \(Age 13\+\) \$(\d+)\.00", t)
    we = _money(r"Saturday-Sunday & Holiday Periods Full Day \(9:00AM-5:00PM\) Half Day \(1:00PM-5:00PM\) Adult \(Age 13\+\) \$(\d+)\.00", t)
    return {"rates": {"weekday": wd, "weekend": we, "holiday": we}, "type": "advanceOnline", "deals": []}

def holimont(t):
    if "Tickets can be redeemed and purchased at any ticket window" not in t: raise ValueError("window note missing")
    wd = _money(r"Saturdays and Sundays are Members and Guests Only\. Weekday Adult \$(\d+)", t)
    # Open to the public Monday to Friday only, and not on the holidays the page lists.
    return {"rates": {"weekday": wd, "weekend": None, "holiday": None}, "type": "window", "deals": []}

def pats_peak(t):
    we = _money(r"All Lifts Weekend/Holiday .{0,160}?Buy Online 4p-Close Night Buy Online Adult \(18-64\) \$(\d+)", t)
    return {"rates": {"weekday": None, "weekend": we, "holiday": we}, "type": "advanceOnline", "deals": []}

def cannon(t):
    off = _money(r"Off-Peak Prices \$(\d+) Starting Adult", t)
    peak = _money(r"Peak Prices \$(\d+) Starting Adult", t)
    # Peak days are a list of dates on the page, so only the plain midweek rate is given here.
    return {"rates": {"weekday": off, "weekend": None, "holiday": None}, "type": "dynamicFrom",
            "deals": [{"text": f"Save $20 buying online; off-peak days start at {_d(off)}, peak days at {_d(peak)}"}]}

def black_mountain_me(t):
    p = _money(r"Thursday \$(\d+) Sponsored by L\.L\.Bean", t)
    f = _money(r"Friday \$(\d+) Sponsored by L\.L\.Bean", t)
    if p != f: raise ValueError("Thursday and Friday rates differ")
    return {"rates": None, "type": "unverified", "deals": [{"text": f"Thursdays and Fridays: {_d(p)} alpine ticket, sponsored by L.L.Bean", "conditions": "Thursdays and Fridays"}]}

def smugglers(t):
    """Posted full-day rates by date. The season dates and holidays are checked against the page,
    so a change there stops the reader instead of pricing the wrong days."""
    for must in ("Regular Season : December 18, 2026 \u2013 March 28, 2027", "Early/Late Season : Opening \u2013 December 17, 2026",
                 "Peak Periods : Friday-Sunday, December 18, 2026 \u2013 March 28, 2027 & Holidays December 26, 2026 \u2013 January 3, 2027, January 18, 2027 & February 13 \u2013 21, 2027"):
        if must not in t: raise ValueError("season dates on the page have changed")
    early, regular, peak = _money(r"Regular Season Monday-Thursday Peak Fri\.-Sun\. & Holiday Adult \(19-64\) \$(\d+) \$(\d+) \$(\d+)", t)
    holidays = [(date(2026, 12, 26), date(2027, 1, 3)), (date(2027, 1, 18), date(2027, 1, 18)), (date(2027, 2, 13), date(2027, 2, 21))]
    def by_date(day):
        if day <= date(2026, 12, 17): return early
        if day > date(2027, 3, 28): return None          # late season depends on the closing date
        if day.weekday() >= 4 or any(a <= day <= b for a, b in holidays): return peak
        return regular
    return {"rates": {"by_date": by_date}, "type": "window", "deals": []}

REGISTRY = {
    "bromley-vt": bromley, "magic-vt": magic, "saskadena-six-vt": saskadena, "maple-ski-ridge-ny": maple,
    "song-mountain-ny": skicny, "labrador-ny": skicny, "peek-n-peak-ny": peek, "holiday-valley-ny": holiday_valley,
    "mad-river-glen-vt": mad_river_glen, "titus-ny": titus,
    "ragged-nh": ragged, "saddleback-me": saddleback, "oak-mountain-ny": oak, "gunstock-nh": gunstock, "kissing-bridge-ny": kissing_bridge,
    "jiminy-peak-ma": jiminy, "ski-sundown-ct": ski_sundown, "thunder-ridge-ny": thunder_ridge, "holimont-ny": holimont,
    "pats-peak-nh": pats_peak, "smugglers-notch-vt": smugglers, "cannon-nh": cannon, "black-mountain-me": black_mountain_me,
}

def price_for(rates, day):
    """The rate that applies on `day`, or None when the page's rates leave doubt."""
    if not rates: return None
    if "by_date" in rates: return rates["by_date"](day)     # the page gives its own calendar
    weekend = day.weekday() >= 5
    if "mon_thu" in rates:      # areas that price Friday with the weekend
        rates = {**rates, "weekday": rates["friday"] if day.weekday() == 4 else rates["mon_thu"]}
    if any(a <= day <= b for a, b in HOLIDAYS):
        if len({rates[k] for k in ("weekday", "weekend", "holiday")}) == 1: return rates["holiday"]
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
