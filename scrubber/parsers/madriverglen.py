import re
from . import text, grab

URL = "https://www.madriverglen.com/conditions/"

def parse(get):
    t = text(get(URL))
    out = {}
    out["trailsOpen"], = grab(r"Trails Open Today: (\d+)", t, 1)
    out["liftsOpen"], = grab(r"Lifts Open Today: (\d+)", t, 1)
    out["newSnow24hIn"], = grab(r'New Snow: ([\d.]+)"', t, 1)   # the site's "new snow" is its overnight/24-hour figure
    m = re.search(r"Primary: (.+?) Current Summit Temp", t)
    if m: out["surface"] = m.group(1).strip()
    return out
