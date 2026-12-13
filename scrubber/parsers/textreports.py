"""Smaller areas whose snow report is plain text on the page. Each returns reportedOn when the page
prints a report date, so run.py can refuse to show an old report as today's conditions."""
import re
from datetime import datetime, date, timedelta
from . import text, grab

def _range(pattern, t, out):
    lo, hi = grab(pattern, t, 1, 2)
    if lo is not None: out.update(baseDepthIn=lo, baseDepthMaxIn=hi if hi != lo else None)

def burke(get):
    t = text(get("https://skiburke.com/the-mountain/weather-conditions")); out = {}
    out["newSnow24hIn"], out["newSnow48hIn"] = grab(r'([\d.]+)" 1 Day ([\d.]+)" 2 Days', t, 1, 2)
    out["liftsOpen"], out["liftsTotal"] = grab(r"(\d+)/(\d+) Lifts", t, 1, 2)
    out["trailsOpen"], out["trailsTotal"] = grab(r"(\d+)/(\d+) Trails", t, 1, 2)
    _range(r'([\d.]+)(?:-([\d.]+))?" Base Depth', t, out)
    m = re.search(r"(?!N/A)([A-Z][A-Za-z ]+?) Snow Surface", t)
    if m and "N/A" not in t[max(0, m.start() - 5):m.end()]: out["surface"] = m.group(1).strip()
    m = re.search(r"Snow Report Updated \w+, (\w+)\.? (\d{1,2}), (\d{4})", t)
    if m:
        out["reportedOn"] = datetime.strptime(f"{m.group(1)[:3]} {m.group(2)} {m.group(3)}", "%b %d %Y").date()
        out["sourceReportedAt"] = out["reportedOn"].strftime("%B %-d, %Y")
    return out

def windham(get):
    t = text(get("https://windhammountain.com/home")); out = {}
    out["trailsOpen"], out["trailsTotal"] = grab(r"Trails Open (\d+)/(\d+)", t, 1, 2)
    out["liftsOpen"], out["liftsTotal"] = grab(r"Lifts Open (\d+)/(\d+)", t, 1, 2)
    _range(r'Base Depth ([\d.]+)(?:\s*-\s*([\d.]+))?"', t, out)
    m = re.search(r"Primary Surface (.+?) Secondary Surface", t)
    if m: out["surface"] = m.group(1).strip()
    m = re.search(r"(\w+ \d{1,2}, \d{4}) - ([\d:]+ [AP]M) \w+ \d+°F Trails Open", t)
    if m:
        out["reportedOn"] = datetime.strptime(m.group(1), "%B %d, %Y").date()
        out["sourceReportedAt"] = f"{m.group(1)} {m.group(2)}"
    return out

def peek_n_peak(get):
    t = text(get("https://www.pknpk.com/winter-adventures/winter-rates/")); out = {}
    out["newSnow24hIn"], out["newSnow48hIn"] = grab(r"Snowfall 24 Hr ([\d.]+) IN\. 48 Hr ([\d.]+) IN\.", t, 1, 2)
    out["liftsOpen"], out["liftsTotal"] = grab(r"(\d+) / (\d+) Open Lifts", t, 1, 2)
    out["trailsOpen"], out["trailsTotal"] = grab(r"(\d+) / (\d+) Open Trails", t, 1, 2)
    _range(r"Base Depth ([\d.]+)(?:\s*-\s*([\d.]+))? IN\.", t, out)
    return out

def nashoba(get):
    t = text(get("https://skinashoba.com/snow_report/")); out = {}
    if re.search(r"Open Terrain CLOSED FOR SEASON", t, re.I):
        out["trailsOpen"] = 0
        out["sourceReportedAt"] = "Page reads: closed for the season"
    return out

def bradford(get):
    t = text(get("https://skibradford.com/snow-report/")); out = {}
    out["trailsOpen"], = grab(r"Total Trails Open (\d+)", t, 1)
    out["liftsOpen"], = grab(r"Total Lifts Open (\d+)", t, 1)
    _range(r'Base ([\d.]+)"(?: - ([\d.]+)")?', t, out)
    m = re.search(r"Surface Condition (.+?) Base", t)
    if m: out["surface"] = m.group(1).strip()
    m = re.search(r"Snow Report Date (\d{4}-\d{2}-\d{2})", t)
    if m:
        out["reportedOn"] = date.fromisoformat(m.group(1))
        out["sourceReportedAt"] = out["reportedOn"].strftime("%B %-d, %Y")
    return out

def ski_ward(get):
    t = text(get("https://skiward.com/mountain-info/conditions/")); out = {}
    out["trailsOpen"], out["trailsTotal"] = grab(r"Open Terrain : (\d+) of (\d+) trails", t, 1, 2)
    out["liftsOpen"], out["liftsTotal"] = grab(r"Lifts Open : (\d+)/(\d+)", t, 1, 2)
    _range(r'Average Base Depth : ([\d.]+)"(?: [-–] ([\d.]+)")?', t, out)
    m = re.search(r"Primary surface: (.+?) Average Base", t)
    if m: out["surface"] = m.group(1).strip()
    m = re.search(r"Day of Report : (\d{1,2} \w+ \d{4})", t)
    if m:
        out["reportedOn"] = datetime.strptime(m.group(1), "%d %B %Y").date()
        out["sourceReportedAt"] = out["reportedOn"].strftime("%B %-d, %Y")
    return out

def butternut(get):
    t = text(get("https://skibutternut.com/the-mountain/trails-conditions/condition-report")); out = {}
    out["trailsOpen"], out["liftsOpen"] = grab(r"Trails: (\d+) Lifts: (\d+)", t, 1, 2)
    _range(r'Base Depth: ([\d.]+)(?:\s*-\s*([\d.]+))?', t, out)
    return out

def plattekill(get):
    t = text(get("https://plattekill.com/trail-report")); out = {}
    out["trailsOpen"], out["liftsOpen"] = grab(r"(\d+) Trails (\d+) Lifts", t, 1, 2)
    out["newSnow24hIn"], = grab(r'([\d.]+)" LAST 24 HOURS', t, 1)
    m = re.search(r"Report for: (\d{1,2}/\d{1,2}/\d{4})", t)
    if m:
        out["reportedOn"] = datetime.strptime(m.group(1), "%m/%d/%Y").date()
        out["sourceReportedAt"] = out["reportedOn"].strftime("%B %-d, %Y")
    return out

def thunder_ridge(get):
    t = text(get("https://thunderridgeski.com/the-mountain/hours-of-operation/")); out = {}
    out["trailsOpen"], out["liftsOpen"] = grab(r"Open Trails (\d+) Open Lifts (\d+)", t, 1, 2)
    return out

def saskadena_six(get):
    t = text(get("https://saskadenasix.com/the-mountain/conditions")); out = {}
    m = re.search(r"Trail Map Lifts (.+?) Trails ", t)
    if m:
        lifts = re.findall(r"\b(Open|Closed)\b", m.group(1))
        if lifts: out.update(liftsOpen=lifts.count("Open"), liftsTotal=len(lifts))
    trails = re.findall(r"(?:Easy|Intermediate|Advanced|Expert) [^:]{2,40}? (Open|Closed)\b", t)
    if trails: out.update(trailsOpen=trails.count("Open"), trailsTotal=len(trails))
    return out

def bolton(get):
    t = text(get("https://snow.boltonvalley.com/snow-report/snow/snow-report/")); out = {}
    out["newSnow24hIn"], out["newSnow48hIn"] = grab(r'Snow Fall ([\d.]+) " Last 24 Hours ([\d.]+) " Last 48 Hours', t, 1, 2)
    out["liftsOpen"], out["trailsOpen"] = grab(r"Conditions (\d+) Lifts Open (\d+) Trails Open", t, 1, 2)
    _range(r'Trails Open ([\d.]+)(?: - ([\d.]+))? " Base Depth', t, out)
    m = re.search(r'Base Depth (.+?) Primary Surface', t)
    if m: out["surface"] = m.group(1).strip()
    m = re.search(r"Snow Report Updated (\d{1,2}/\d{1,2}/\d{4}) (\d{1,2}:\d{2}[ap]m)", t)
    if m:
        d = datetime.strptime(f"{m.group(1)} {m.group(2)}", "%m/%d/%Y %I:%M%p")
        out["reportedOn"] = d.date(); out["sourceReportedAt"] = d.strftime("%B %-d, %Y %-I:%M %p")
    return out

def jiminy(get):
    import json
    d = json.loads(get("https://api.jiminypeak.com/api/SnowReport")); r = d.get("Report") or {}; out = {}
    is_open = lambda x: bool((x.get("Status") or {}).get("OpenDay") or (x.get("Status") or {}).get("OpenNight"))
    lifts = [l for l in d.get("Lifts") or [] if l.get("Active", True)]
    trails = [x for x in d.get("Trails") or [] if x.get("Active", True)]
    if lifts: out.update(liftsOpen=sum(map(is_open, lifts)), liftsTotal=len(lifts))
    if trails: out.update(trailsOpen=sum(map(is_open, trails)), trailsTotal=len(trails))
    if r.get("NewSnowTimeFrame") == 24: out["newSnow24hIn"] = r.get("NewSnow")
    if r.get("DepthMax"): out.update(baseDepthIn=r.get("DepthMin"), baseDepthMaxIn=r["DepthMax"] if r["DepthMax"] != r.get("DepthMin") else None)
    if r.get("PrimarySurface") and r["PrimarySurface"] != "Closed": out["surface"] = r["PrimarySurface"]
    if r.get("UpdatedOn"):
        u = datetime.fromisoformat(r["UpdatedOn"][:19])
        out["reportedOn"] = u.date(); out["sourceReportedAt"] = u.strftime("%B %-d, %Y %-I:%M %p")
    return out

def _skicny(name):
    def parse(get):
        t = text(get("https://www.skicny.com/")); out = {}
        m = re.search(name + r" Ski Report Date effective: (\w+ \d{1,2}, \d{4}).*?Trails Open (\d+) Lifts open day / night (\d+) / (\d+)", t)
        if m:
            out["reportedOn"] = datetime.strptime(m.group(1), "%b %d, %Y").date()
            out["sourceReportedAt"] = out["reportedOn"].strftime("%B %-d, %Y")
            out["trailsOpen"] = int(m.group(2)); out["liftsOpen"] = max(int(m.group(3)), int(m.group(4)))
        return out
    return parse
labrador, song = _skicny("Labrador"), _skicny("Song")


def _stated(t, pattern, note):
    """A resort saying in plain words that it has not opened yet. Only the quoted words are reported."""
    return {"declaredStatus": "closed", "statusNote": note} if re.search(pattern, t, re.I) else {}

def _this_season(month_day, fmt="%B %d"):
    """A date printed without a year: take the occurrence closest to today, never the future by much."""
    today = date.today()
    for y in (today.year, today.year - 1):
        d = datetime.strptime(f"{month_day} {y}", fmt + " %Y").date()
        if d <= today + timedelta(days=2): return d

def otis_ridge(get):
    t = text(get("https://otisridge.com/conditions/")); out = {}
    m = re.search(r"Mountain Status: (Opening Soon|Closed|Open)\b", t)
    d = re.search(r"applies to \w+, (\w+ \d{1,2})\.", t)
    if not (m and d): return out
    out["reportedOn"] = _this_season(d.group(1)); out["sourceReportedAt"] = d.group(1)
    out["declaredStatus"] = "open" if m.group(1) == "Open" else "closed"
    out["statusNote"] = f"Resort says: {m.group(1)}."
    return out

def berkshire_east(get):
    return _stated(text(get("https://berkshireeast.com/winter/mountain-conditions")),
                   r"Berkshire East is closed\. Stay tuned for an opening day", "Resort says: closed, opening day not announced.")

def snow_ridge(get):
    return _stated(text(get("https://snowridge.com")), r"Opening day to be announced", "Resort says: opening day to be announced.")

def northeast_slopes(get):
    return _stated(text(get("https://northeastslopes.org/")), r"Opening day TBD", "Resort says: opening day TBD.")

def holimont(get):
    t = text(get("https://holimont.com/resources/snow-report/")); out = {}
    m = re.search(r"\w+, (\w+ \d{1,2})(?:st|nd|rd|th), (\d{4}) . .{0,60}?Total Slopes Open: (\d+)", t)
    if not m: return out
    out["reportedOn"] = datetime.strptime(f"{m.group(1)} {m.group(2)}", "%B %d %Y").date()
    out["sourceReportedAt"] = f"{m.group(1)}, {m.group(2)}"
    out["trailsOpen"] = int(m.group(3))
    _range(r'Average Base Depth: ([\d.]+)"(?:-([\d.]+)")?', t, out)
    return out

def _marks(segment, open_mark, closed_mark):
    o, c = segment.count(open_mark), segment.count(closed_mark)
    return (o, o + c) if o + c else (None, None)

def greek_peak(get):
    t = text(get("https://www.greekpeak.net/ski-ride/current-conditions")); out = {}
    m = re.search(r"Conditions Updated: \w+, (\d{1,2}/\d{1,2}) ([\d:]+[ap]m)", t)
    if not m: return out
    out["reportedOn"] = _this_season(m.group(1), "%m/%d"); out["sourceReportedAt"] = f"{m.group(1)} {m.group(2)}"
    lifts = re.search(r"Times are Opening \(Day\) and Closing \(Night\)\.(.*?)What does the WEATHER", t)
    trails = re.search(r"Trails Updated:.*?(🟢 [^🟢]*?[❌✅].*?)Surface Conditions Legend", t)
    if lifts: out["liftsOpen"], out["liftsTotal"] = _marks(lifts.group(1), "✅", "❌")
    if trails: out["trailsOpen"], out["trailsTotal"] = _marks(trails.group(1), "✅", "❌")
    return out

def bristol(get):
    t = text(get("https://www.bristolmountain.com/operating-hours/")); out = {}
    m = re.search(r"Last Updated: (\w+ \d{1,2}, \d{4}) @ ([\d:]+ [ap]m)", t)
    if not m: return out
    out["reportedOn"] = datetime.strptime(m.group(1), "%b %d, %Y").date(); out["sourceReportedAt"] = f"{m.group(1)} {m.group(2)}"
    lifts = re.search(r"Lift Status Notes (.*?) Alpine Trails", t)
    trails = re.search(r"Alpine Trails (.*?) On-Snow Experiences", t)
    if lifts: out["liftsOpen"], out["liftsTotal"] = _marks(lifts.group(1), " OPEN", " CLOSED")
    if trails: out["trailsOpen"], out["trailsTotal"] = _marks(trails.group(1), " OPEN", " CLOSED")
    return out

def mount_peter(get):
    """Trail table only. The lift table also runs lifts for tubing-only days, which would read as
    'open for skiing' when no trail is, so lift counts are left unreported."""
    t = text(get("https://mtpeter.com/snow-report/")); out = {}
    m = re.search(r"TRAIL NAME AVAILABILITY DIFFICULTY.*?NOTES (.*?) Lifts Planned to Open", t)
    if m:
        rows = re.findall(r"\b(Open|Closed) (?:Easiest|More difficult|Most difficult)", m.group(1))
        if rows: out.update(trailsOpen=rows.count("Open"), trailsTotal=len(rows))
    return out
