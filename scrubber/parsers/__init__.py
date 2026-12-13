"""One module per source family. A parser takes a get(url) function and returns a dict of
whatever fields it could read; anything it leaves out is reported as null ("not reported").
Each parser is run in isolation by run.py, so one site's redesign only breaks its own row."""
import html, re

def text(page):
    """Visible text of an HTML page, whitespace-collapsed."""
    page = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", page, flags=re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page))).replace("″", '"').replace("”", '"')

def num(s):
    if s is None or str(s).strip() == "": return None
    v = float(s)
    return int(v) if v == int(v) else v

def grab(pattern, s, *groups, flags=re.I):
    """Return the numbered groups as numbers, or Nones if the pattern is absent."""
    m = re.search(pattern, s, flags)
    return tuple(num(m.group(g)) for g in groups) if m else tuple(None for _ in groups)

from . import boyne, newengland as ne, vail, killington, jay, bromley, madriverglen, wachusett, smuggs, textreports as tr

REGISTRY = {
    "stowe-vt":      lambda get: vail.parse(get, "https://www.stowe.com", "terrain-and-lift-status.aspx"),
    "okemo-vt":      lambda get: vail.parse(get, "https://www.okemo.com", "lift-and-terrain-status.aspx"),
    "mount-snow-vt": lambda get: vail.parse(get, "https://www.mountsnow.com", "lift-and-terrain-status.aspx", snow_page="weather-report.aspx"),
    "hunter-ny":     lambda get: vail.parse(get, "https://www.huntermtn.com", "lift-and-terrain-status.aspx"),
    "killington-vt": lambda get: killington.parse(get, "https://killington.com/mountain-report"),
    "pico-vt":       lambda get: killington.parse(get, "https://picomountain.com/mountain-report"),
    "jay-peak-vt":   jay.parse,
    "bromley-vt":    bromley.parse,
    "mad-river-glen-vt": madriverglen.parse,
    "wachusett-ma":  wachusett.parse,
    "smugglers-notch-vt": smuggs.parse,
    "burke-vt": tr.burke, "windham-ny": tr.windham, "peek-n-peak-ny": tr.peek_n_peak, "nashoba-valley-ma": tr.nashoba,
    "thunder-ridge-ny": tr.thunder_ridge, "saskadena-six-vt": tr.saskadena_six,
    "bolton-valley-vt": tr.bolton, "jiminy-peak-ma": tr.jiminy, "labrador-ny": tr.labrador, "song-mountain-ny": tr.song,
    "ski-bradford-ma": tr.bradford, "ski-ward-ma": tr.ski_ward, "butternut-ma": tr.butternut, "plattekill-ny": tr.plattekill,
    "otis-ridge-ma": tr.otis_ridge, "berkshire-east-ma": tr.berkshire_east, "snow-ridge-ny": tr.snow_ridge,
    "northeast-slopes-vt": tr.northeast_slopes, "holimont-ny": tr.holimont,
    "greek-peak-ny": tr.greek_peak, "bristol-ny": tr.bristol,
    "mount-peter-ny": tr.mount_peter,
    "kissing-bridge-ny": tr.kissing_bridge, "catamount-ny": tr.catamount, "mt-pisgah-ny": tr.mt_pisgah,
    "emery-park-ny": tr.erie_park("Emery Park"), "chestnut-ridge-ny": tr.erie_park("Chestnut Ridge"),
    "buffalo-ski-center-ny": tr.buffalo_ski_center, "holiday-mountain-ny": tr.holiday_mountain, "bousquet-ma": tr.bousquet,
    "attitash-nh":      lambda get: vail.parse(get, "https://www.attitash.com", "lift-and-terrain-status.aspx"),
    "wildcat-nh":       lambda get: vail.parse(get, "https://www.skiwildcat.com", "lift-and-terrain-status.aspx"),
    "mount-sunapee-nh": lambda get: vail.parse(get, "https://www.mountsunapee.com", "lift-and-terrain-status.aspx"),
    "crotched-nh":      lambda get: vail.parse(get, "https://www.crotchedmtn.com", "lift-and-terrain-status.aspx"),
    "loon-nh":         lambda get: boyne.parse(get, "lm", "Loon Mountain"),
    "sugarloaf-me":    lambda get: boyne.parse(get, "sl", "Sugarloaf"),
    "sunday-river-me": lambda get: boyne.parse(get, "sr", "Sunday River"),
    "cranmore-nh": ne.cranmore, "tenney-nh": ne.tenney, "mohawk-ct": ne.mohawk, "mount-southington-ct": ne.mount_southington,
    "mcintyre-nh": ne.mcintyre, "gunstock-nh": ne.gunstock, "pats-peak-nh": ne.pats_peak, "mt-abram-me": ne.mt_abram,
    "yawgoo-valley-ri": ne.yawgoo, "camden-snow-bowl-me": ne.camden,
    "cannon-nh": ne.cannon, "black-mountain-nh": ne.black_mountain_nh, "mt-eustis-nh": ne.mt_eustis, "lost-valley-me": ne.lost_valley,
    "bretton-woods-nh": ne.bretton_woods, "ragged-nh": ne.ragged, "saddleback-me": ne.saddleback, "ski-sundown-ct": ne.ski_sundown,
}

# New York areas with no readable report of their own: what they send Ski Areas of New York.
from . import iskiny
_SANY = {'adirondacks-region': {'gore-ny': 'Gore Mt.', 'whiteface-ny': 'Whiteface Mt.', 'maple-ski-ridge-ny': 'Maple Ski Ridge', 'mccauley-ny': 'McCauley Mt.', 'oak-mountain-ny': 'Oak Mountain', 'royal-mountain-ny': 'Royal Mt.', 'titus-ny': 'Titus Mt.', 'west-mountain-ny': 'West Mountain', 'willard-ny': 'Willard Mt.'}, 'catskills-region': {'belleayre-ny': 'Belleayre Mt.'}, 'central-ny-region': {'camillus-ny': 'Camillus Ski Association', 'cazenovia-ski-club-ny': 'Cazenovia Ski Club', 'dry-hill-ny': 'Dry Hill Ski Area', 'skaneateles-ski-club-ny': 'Skaneateles Ski Club', 'woods-valley-ny': 'Woods Valley'}, 'western-ny-region': {'hunt-hollow-ny': 'Hunt Hollow Ski Club', 'northampton-park-ny': 'Northampton Park', 'powder-mills-ny': 'Powder Mills Park', 'swain-ny': 'Swain Resort', 'holiday-valley-ny': 'Holiday Valley Resort'}}
for _region, _areas in _SANY.items():
    for _id, _name in _areas.items():
        assert _id not in REGISTRY, _id
        REGISTRY[_id] = (lambda region, name: lambda get: iskiny.parse(get, region, name))(_region, _name)

# Vermont areas with no readable report of their own: what they send Ski Vermont.
from . import skivermont
for _id, _name in {"stratton-vt": "Stratton", "sugarbush-vt": "Sugarbush", "smugglers-notch-vt": "Smugglers\u2019 Notch Resort",
                   "magic-vt": "Magic Mountain", "middlebury-snowbowl-vt": "Middlebury Snowbowl", "quechee-vt": "Quechee"}.items():
    REGISTRY[_id] = (lambda name: lambda get: skivermont.parse(get, name))(_name)

# New Hampshire areas with no readable report of their own (Mount Sunapee and Crotched publish an
# empty terrain feed on their own sites): what they send Ski NH.
from . import skinh
for _id, _name in {"waterville-valley-nh": "Waterville Valley Resort", "whaleback-nh": "Whaleback Mountain", "dartmouth-skiway-nh": "Dartmouth Skiway",
                   "mount-sunapee-nh": "Mount Sunapee", "crotched-nh": "Crotched Mountain"}.items():
    REGISTRY[_id] = (lambda name: lambda get: skinh.parse(get, name))(_name)

# Areas whose own page has nothing current to read right now (not open yet, or last season's
# report still up): fall back to what they sent their state association.
def _or_association(own, association):
    from datetime import date, timedelta
    def read(get):
        try: data = own(get)
        except Exception: data = {}
        dated = data.get("reportedOn")
        current = not dated or dated >= date.today() - timedelta(days=1)
        useful = data.get("declaredStatus") or any(data.get(k) is not None for k in ("trailsOpen", "liftsOpen"))
        return data if (useful and current) else (association(get) or data)
    return read

for _id, _name in {"bromley-vt": "Bromley Mountain Resort"}.items():
    REGISTRY[_id] = _or_association(REGISTRY[_id], (lambda name: lambda get: skivermont.parse(get, name))(_name))
for _id, (_region, _name) in {"plattekill-ny": ("catskills-region", "Plattekill Mountain"), "greek-peak-ny": ("central-ny-region", "Greek Peak Mountain Resort"),
                              "song-mountain-ny": ("central-ny-region", "Song Mountain"), "labrador-ny": ("central-ny-region", "Labrador Mountain"),
                              "bristol-ny": ("western-ny-region", "Bristol Mountain"), "holimont-ny": ("western-ny-region", "Holimont"),
                              "buffalo-ski-center-ny": ("western-ny-region", "Buffalo Ski Center")}.items():
    REGISTRY[_id] = _or_association(REGISTRY[_id], (lambda region, name: lambda get: iskiny.parse(get, region, name))(_region, _name))
