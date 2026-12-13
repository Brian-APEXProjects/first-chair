"""Killington and Pico share one site template."""
import re
from datetime import datetime
from . import text, grab

def parse(get, url):
    t = text(get(url))
    out = {}
    lo, lt = grab(r"Scheduled Lifts (\d+)\s*/\s*(\d+)", t, 1, 2)
    to, tt = grab(r"Open Trails (\d+)\s*/\s*(\d+)", t, 1, 2)
    out.update(liftsOpen=lo, liftsTotal=lt, trailsOpen=to, trailsTotal=tt)
    m = re.search(r'Snow Report Updated (\w+ \d{1,2}, \d{4} [\d:]+ [AP]M) 24 Hour ([\d.]+)" 48 Hour ([\d.]+)"', t)
    if m:
        out["sourceReportedAt"] = m.group(1)
        out["snowReportedOn"] = datetime.strptime(m.group(1), "%B %d, %Y %I:%M %p").date()
        out["newSnow24hIn"], out["newSnow48hIn"] = grab(r'24 Hour ([\d.]+)" 48 Hour ([\d.]+)"', t, 1, 2)
    return out
