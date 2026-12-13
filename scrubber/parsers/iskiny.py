"""Ski Areas of New York (I SKI NY) regional snow reports: what each member area sends the
association. Used only for areas with no readable report of their own, including the state-run
mountains whose own sites do not allow automated reading. The reports carry no date, and the row
says so."""
import html, re
from . import num

BASE = "https://www.iskiny.com/mountains/snow-reports/"

def parse(get, region, name):
    url = f"{BASE}{region}/"
    page = get(url)
    m = re.search(r"<h4[^>]*>\s*" + re.escape(html.escape(name, quote=False)) + r"\s*</h4>(.*?)(?=<h4[^>]*e-heading-base|\Z)", page, re.S)
    if not m: return {}
    block = m.group(1)
    status = re.search(r'sany-events__content">\s*(Open|Closed)\s*<', block)
    items = {html.unescape(k).strip(): html.unescape(v).strip() for k, v in re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", block, re.S)}
    if not status or "Trails Open" not in items: return {}
    out = {"sourceURL": url}
    if status.group(1) == "Closed":
        out.update(declaredStatus="closed", statusNote="Listed as closed in the Ski Areas of New York report (not dated).")
        return out
    out["trailsOpen"] = num(items["Trails Open"]) if items["Trails Open"].isdigit() else None
    day = items.get("Lifts Open: Day", "")
    out["liftsOpen"] = num(day) if day.isdigit() else None
    snow = re.fullmatch(r'([\d.]+)"', items.get("New Snow Last 24 Hours", ""))
    if snow: out["newSnow24hIn"] = num(snow.group(1))
    base = re.fullmatch(r'([\d.]+)"(?: to ([\d.]+)")?', items.get("Base Depth", ""))
    if base:
        out["baseDepthIn"] = num(base.group(1))
        if base.group(2): out["baseDepthMaxIn"] = num(base.group(2))
    surface = items.get("Surface Conditions", "-")
    if surface not in ("", "-"): out["surface"] = surface
    out["statusNote"] = "As the mountain reported to Ski Areas of New York. That report is not dated."
    return out
