import re
from . import text, grab

URL = "https://digital.jaypeakresort.com/conditions/snow-report/"

def parse(get):
    t = text(get(URL))
    out = {}
    # 24-hour snowfall may be a range ("0" - 1""); report the low end, never the optimistic one.
    out["newSnow24hIn"], = grab(r'Last 24 Hours ([\d.]+) "', t, 1)
    out["newSnow48hIn"], = grab(r'Last 48 Hours ([\d.]+) "', t, 1)
    m = re.search(r'Base Depth ([\d.]+)(?: - ([\d.]+))? "', t)
    if m:
        out["baseDepthIn"], out["baseDepthMaxIn"] = grab(r'Base Depth ([\d.]+)(?: - ([\d.]+))? "', t, 1, 2)
    out["trailsOpen"], out["trailsTotal"] = grab(r"Open Trails (\d+) / (\d+)", t, 1, 2)
    out["liftsOpen"], out["liftsTotal"] = grab(r"Open Lifts (\d+) / (\d+)", t, 1, 2)
    m = re.search(r"Primary Surface (.+?) Secondary Surface", t)
    if m: out["surface"] = m.group(1).strip()
    return out
