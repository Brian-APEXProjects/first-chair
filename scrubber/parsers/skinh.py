"""Ski New Hampshire's conditions page: what each member area sends the state association, each
with its own "Last Updated" time. Used for New Hampshire areas with no readable report of their own."""
import html, re
from datetime import datetime
from . import num

URL = "https://www.skinh.com/conditions"

def parse(get, name):
    page = get(URL)
    for section in page.split('<section class="list-item">')[1:]:
        m = re.search(r'<h3 class="list-heading-primary">\s*<a[^>]*>([^<]+)</a>', section)
        if m and html.unescape(m.group(1)).strip() == name: break
    else:
        return {}
    data = section[section.find('<div class="data">'):]
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", data)))
    stamp = re.search(r"Last Updated: (\d{2}\.\d{2}\.\d{4}) ([\d:]+[ap]m)", t)
    if not stamp: return {}           # no time on the report: not shown as current
    out = {"sourceURL": URL, "reportedOn": datetime.strptime(stamp.group(1), "%m.%d.%Y").date(),
           "sourceReportedAt": f"{stamp.group(1)} {stamp.group(2)} (Ski NH)"}
    terrain = re.search(r"Open Terrain: (\d+) of (\d+) Trails (\d+) of (\d+) Lifts", t)
    if not terrain:
        said = re.search(r"(Opening Soon[^<]*?|Plan to Open [\d/]+|Closed[^<]*?) Last Updated", t)
        if not said: return {}
        out.update(declaredStatus="closed", statusNote=f"Ski NH lists it as: {said.group(1).strip()}.")
        return out
    out["trailsOpen"], out["trailsTotal"], out["liftsOpen"], out["liftsTotal"] = (num(terrain.group(i)) for i in (1, 2, 3, 4))
    if out["trailsOpen"] or out["liftsOpen"]:
        snow = re.search(r'New Snow: ([\d.]+)"', t)
        if snow: out["newSnow24hIn"] = num(snow.group(1))
        base = re.search(r'Base: ([\d.]+)(?:[–-]([\d.]+))?"', t)
        if base:
            out["baseDepthIn"] = num(base.group(1))
            if base.group(2): out["baseDepthMaxIn"] = num(base.group(2))
        surface = re.search(r"Conditions: (.+?) Last Updated", t)
        if surface: out["surface"] = surface.group(1).strip()
    out["statusNote"] = "As the mountain reported to Ski NH."
    return out
