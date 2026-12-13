import re
from datetime import datetime
from . import text, grab

URL = "https://www.smuggs.com/conditions/winter-report/"

def parse(get):
    t = text(get(URL))
    out = {}
    out["trailsOpen"], out["trailsTotal"] = grab(r"(\d+) out of (\d+) open Trails Open", t, 1, 2)
    out["liftsOpen"], out["liftsTotal"] = grab(r"(\d+) out of (\d+) open Lifts Open", t, 1, 2)
    # "New Snowfall" on this page has no stated time window, so it is NOT mapped to 24h/48h.
    lo, hi = grab(r"Man-Made Snow Depth: ([\d.]+)(?: to ([\d.]+))? inches", t, 1, 2)
    out.update(baseDepthIn=lo, baseDepthMaxIn=hi)
    m = re.search(r"Snow Surfaces Primary: (.+?) Secondary:", t)
    if m: out["surface"] = m.group(1).strip()
    m = re.search(r"Report Last Updated: (\d{1,2}/\d{1,2}/\d{4} [\d:]+ [ap]m)", t)
    if m:
        d = datetime.strptime(m.group(1), "%m/%d/%Y %I:%M %p")
        out["sourceReportedAt"] = d.strftime("%B %-d, %Y %-I:%M %p")
        out["snowReportedOn"] = d.date()
    return out
