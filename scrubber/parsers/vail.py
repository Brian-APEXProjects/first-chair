"""Vail Resorts sites (Stowe, Okemo, Mount Snow, Hunter): data is embedded as JSON in the page."""
import json, re
from datetime import datetime
from . import num

BASE = "/the-mountain/mountain-conditions/"

def _json(page, var):
    m = re.search(r"FR\." + var + r"\s*=\s*(\{.*?\});\s*\n", page, re.S)
    return json.loads(m.group(1)) if m else None

def parse(get, root, terrain_page, snow_page="snow-and-weather-report.aspx"):
    out = {}
    snow = _json(get(root + BASE + snow_page), "snowReportData")
    if snow:
        inches = lambda k: num((snow.get(k) or {}).get("Inches"))
        # These sites print a 0" base when none has been entered; that is "not reported", not a measurement.
        out.update(newSnow24hIn=inches("TwentyFourHourSnowfall"), newSnow48hIn=inches("FortyEightHourSnowfall"),
                   baseDepthIn=inches("BaseDepth") or None, surface=snow.get("OverallSnowConditions") or None,
                   sourceReportedAt=(snow.get("LastUpdatedText") or "").replace("Updated ", "") or None)
        m = re.search(r"Updated (\w+ \d{1,2}, \d{4})", snow.get("LastUpdatedText") or "")
        if m: out["snowReportedOn"] = datetime.strptime(m.group(1), "%B %d, %Y").date()
    feed = _json(get(root + BASE + terrain_page), "TerrainStatusFeed")
    if feed and feed.get("IsSuccessful", True):
        lifts = feed.get("Lifts") or []
        trails = [t for g in feed.get("GroomingAreas") or [] for t in g.get("Trails") or []]
        if lifts:
            # Status codes as used by the site's own page script: 1 = open, 3 = scheduled to open today.
            out.update(liftsOpen=sum(l.get("Status") in (1, 3) for l in lifts), liftsTotal=len(lifts))
        if trails:
            out.update(trailsOpen=sum(bool(t.get("IsOpen")) for t in trails), trailsTotal=len(trails))
    return out
