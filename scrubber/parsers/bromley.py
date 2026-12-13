import json, re
from datetime import datetime

URL = "https://bromley.com/snow-report"

def parse(get):
    m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', get(URL), re.S)
    e = json.loads(m.group(1))["props"]["pageProps"]["data"]["entry"]
    out = {}
    lifts, trails = e.get("lifts") or [], e.get("trails") or []
    if lifts: out.update(liftsOpen=sum(l.get("status") == "open" for l in lifts), liftsTotal=len(lifts))
    if trails: out.update(trailsOpen=sum(t.get("status") == "open" for t in trails), trailsTotal=len(trails))
    base = (e.get("baseDepth") or [{}])[0]
    out.update(baseDepthIn=base.get("min"), baseDepthMaxIn=base.get("max") if base.get("max") != base.get("min") else None)
    for s in e.get("recentSnowfall") or []:
        if s.get("duration") == "24-hr": out["newSnow24hIn"] = s.get("min")
        if s.get("duration") == "48-hr": out["newSnow48hIn"] = s.get("min")
    out["surface"] = ((e.get("snowSurface") or [{}])[0].get("primary") or None)
    if e.get("dateUpdated"):
        d = datetime.fromisoformat(e["dateUpdated"])
        out["sourceReportedAt"] = d.strftime("%B %-d, %Y %-I:%M %p")
        out["snowReportedOn"] = d.date()
    return out
