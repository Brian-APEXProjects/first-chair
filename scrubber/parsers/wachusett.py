import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from . import text, grab

URL = "https://www.wachusett.com/the-mountain/your-visit/snow-report/"

def parse(get):
    t = text(get(URL))
    out = {}
    out["liftsOpen"], lt = grab(r"(\d+) OF (\d+) Lifts? Open", t, 1, 2)
    out["trailsOpen"], tt = grab(r"(\d+) OF (\d+) Trails? Open", t, 1, 2)
    out["liftsTotal"], out["trailsTotal"] = lt or None, tt or None     # the page prints "0 OF 0" pre-season; 0 is not a real total
    lo, hi = grab(r'([\d.]+)-([\d.]+)" Base Depth', t, 1, 2)
    if hi: out.update(baseDepthIn=lo, baseDepthMaxIn=hi if hi != lo else None)
    m = re.search(r"PRIMARY: (.+?) SECONDARY", t)
    if m: out["surface"] = m.group(1).strip()
    m = re.search(r"LAST UPDATED: (\w+, [\d:]+ [AP]M)", t)
    if m:
        out["sourceReportedAt"] = m.group(1)
        # Only a weekday is printed; resolve it to the most recent such day (today included).
        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        wd = m.group(1).split(",")[0].lower()
        if wd in days:
            today = datetime.now(ZoneInfo("America/New_York")).date()
            out["reportedOn"] = today - timedelta(days=(today.weekday() - days.index(wd)) % 7)
    return out
