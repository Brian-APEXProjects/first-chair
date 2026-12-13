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
