"""Ski Vermont's conditions page: what each member mountain sends the state association, each
with the time it was pulled. Used for Vermont areas with no readable report of their own,
including ones whose own sites do not allow automated reading."""
import html, re
from datetime import datetime
from . import num

URL = "https://skivermont.com/conditions"

def parse(get, name):
    page = get(URL)
    alpine = page.split("<h2>Cross Country</h2>")[0]
    for card in alpine.split('<div class="card">')[1:]:
        m = re.search(r'<div class="name"><a[^>]*>([^<]+)</a>', card)
        if m and html.unescape(m.group(1)).strip() == name: break
    else:
        return {}
    out = {"sourceURL": URL}
    items = {re.sub(r"\s+", " ", label).strip(): re.sub(r"<[^>]+>", "", value).strip()
             for value, label in re.findall(r"<span>(.*?)</span>([^<]+)", card, re.S)}
    if "Trails" not in items and "Lifts" not in items:
        said = re.search(r"(Opening Soon[^<]*|Plan to Open[^<]*|Closed[^<]*)", card)
        if not said: return {}
        out.update(declaredStatus="closed", statusNote=f"Ski Vermont lists it as: {said.group(1).strip()}.")
        return out
    pulled = re.search(r'<div class="pull_date">(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})', card)
    if not pulled: return {}          # no time on the report: not shown as current
    out["reportedOn"] = datetime.strptime(pulled.group(1), "%Y-%m-%d").date()
    out["sourceReportedAt"] = f"{pulled.group(1)} {pulled.group(2)} (Ski Vermont)"
    for key, label in (("trails", "Trails"), ("lifts", "Lifts")):
        pair = re.fullmatch(r"(\d+) / (\d+)", items.get(label, ""))
        if pair: out[key + "Open"], out[key + "Total"] = num(pair.group(1)), num(pair.group(2))
    snow = re.fullmatch(r"([\d.]+)\"?", items.get("Last 24hr Snowfall", ""))
    if snow: out["newSnow24hIn"] = num(snow.group(1))
    out["statusNote"] = "As the mountain reported to Ski Vermont."
    return out
