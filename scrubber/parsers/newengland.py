"""NH, ME, CT and RI areas whose own site prints lift and trail counts or a plain opening statement.
Snowfall is only reported while the area is operating: off-season pages print a placeholder 0."""
import re
from . import text, grab
from .textreports import _stated, _range

def _counts(get, url, trails, lifts, snow=None, base=None):
    t = text(get(url)); out = {}
    out["trailsOpen"], out["trailsTotal"] = grab(trails, t, 1, 2)
    out["liftsOpen"], out["liftsTotal"] = grab(lifts, t, 1, 2)
    if out["liftsOpen"] or out["trailsOpen"]:
        if snow: (out["newSnow24hIn"],) = grab(snow, t, 1)
        if base: _range(base, t, out)
    return out

cranmore = lambda get: _counts(get, "https://cranmore.com/", r"(\d+)/(\d+) Open Trails", r"(\d+)/(\d+) Open Lifts", snow=r'([\d.]+)" Snowfall')
tenney = lambda get: _counts(get, "https://skitenney.com/", r"(\d+)/(\d+) TRAILS", r"(\d+)/(\d+) LIFTS", base=r'([\d.]+)"(?:-([\d.]+)")? BASE SNOW')
mohawk = lambda get: _counts(get, "https://www.mohawkmtn.com/", r"(\d+) Trails Open \(of (\d+)\)", r"(\d+) Lifts Open \(of (\d+)\)")
mount_southington = lambda get: _counts(get, "https://www.mountsouthington.com/", r"Trails Open: (\d+)/(\d+)", r"Lifts Open: (\d+)/(\d+)")
mcintyre = lambda get: _counts(get, "https://www.mcintyreskiarea.com/", r"(\d+) of (\d+) trails", r"(\d+) of (\d+) lifts")

def gunstock(get):
    t = text(get("https://www.gunstock.com/")); out = {}
    (out["liftsOpen"],) = grab(r"Lifts Open (\d+)", t, 1)
    (out["trailsOpen"],) = grab(r"Trails Open (\d+)", t, 1)
    if out["liftsOpen"] or out["trailsOpen"]: (out["newSnow24hIn"],) = grab(r'New Snow ([\d.]+)"', t, 1)
    return out

def pats_peak(get):
    t = text(get("https://www.patspeak.com/")); out = {}
    out["trailsOpen"], out["liftsOpen"] = grab(r"\b(\d+) TRAILS (\d+) LIFTS\b", t, 1, 2, flags=0)
    return out

mt_abram = lambda get: _stated(text(get("https://www.mtabram.com/")), r"OPENING DAY COMING SOON", "Resort says: opening day coming soon.")
yawgoo = lambda get: _stated(text(get("https://yawgoo.com/")), r"OPERATIONS REPORT - OPENING DAY TBD", "Resort says: opening day TBD.")

def camden(get):
    m = re.search(r"Projected Opening Day: (\d{1,2}/\d{1,2}/\d{2})", text(get("https://camdensnowbowl.com/")))
    return {"declaredStatus": "closed", "statusNote": f"Resort says: projected opening day {m.group(1)}."} if m else {}

from datetime import datetime
from .textreports import _this_season

def cannon(get):
    t = text(get("https://www.cannonmt.com/mountain-report")); out = {}
    m = re.search(r"Last Updated: \w+ (\w{3})\w* (\d{1,2}) at ([\d:]+ [ap])\.m\.", t)
    if not m: return out
    out["reportedOn"] = _this_season(f"{m.group(1)} {m.group(2)}", "%b %d")
    out["sourceReportedAt"] = f"{m.group(1)} {m.group(2)} {m.group(3)}m"
    out["trailsOpen"], out["liftsOpen"] = grab(r"(\d+) OPEN TRAILS (\d+) OPEN LIFTS", t, 1, 2)
    s = re.search(r"PRIMARY SURFACE (.+?) SECONDARY SURFACE", t)
    if s: out["surface"] = s.group(1).strip()
    return out

def black_mountain_nh(get):
    t = text(get("https://www.blackmt.com/conditions")); out = {}
    (out["trailsOpen"],) = grab(r"(\d+) TRAILS OPEN", t, 1)
    out["liftsOpen"], out["liftsTotal"] = grab(r"(\d+)/(\d+) LIFTS OPEN", t, 1, 2)
    if out["liftsOpen"] or out["trailsOpen"]:
        _range(r'([\d.]+)(?:-([\d.]+))?" BASE', t, out)
        (out["newSnow24hIn"],) = grab(r'([\d.]+)" NEW 24HR', t, 1)
        s = re.search(r"Conditions: (.+?) Open:", t)
        if s: out["surface"] = s.group(1).strip()
    return out

def mt_eustis(get):
    t = text(get("https://www.mteustis.org/snow-report")); out = {}
    m = re.search(r"\w+ (\w+ \d{1,2}, \d{4}) Mt\. Eustis", t)
    if not m: return out
    out["reportedOn"] = datetime.strptime(m.group(1), "%B %d, %Y").date(); out["sourceReportedAt"] = m.group(1)
    out["liftsOpen"], out["liftsTotal"] = grab(r"(\d+)/(\d+) Lifts", t, 1, 2)
    out["trailsOpen"], out["trailsTotal"] = grab(r"(\d+)/(\d+) Trails", t, 1, 2)
    return out

lost_valley = lambda get: _stated(text(get("https://www.lostvalleyski.com/trails-conditions/")), r"Ski Area Not yet open", "Resort says: not yet open.")
