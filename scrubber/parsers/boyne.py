"""Boyne Resorts (Loon, Sugarloaf, Sunday River, Pleasant Mountain). Each resort's mountain-report page
declares a resortCode, and Loon's page links its public printable report at
globalconditionsfeed.azurewebsites.net/<code>/printablereports. The report is dated, so an old one
is never shown as today's."""
import re
from datetime import datetime
from . import text, grab

def parse(get, code, expect_name):
    t = text(get(f"https://globalconditionsfeed.azurewebsites.net/{code}/printablereports")); out = {}
    if expect_name not in t[:200]: return out          # wrong resort or changed page: report nothing
    m = re.search(r"Updated At: (\d{1,2}/\d{1,2}/\d{4}) ([\d:]+ [AP]M)", t)
    if not m: return _printable(t)
    out["reportedOn"] = datetime.strptime(m.group(1), "%m/%d/%Y").date()
    out["sourceReportedAt"] = f"{m.group(1)} {m.group(2)}"
    out["trailsOpen"], out["trailsTotal"] = grab(r"(\d+) / (\d+) Trails", t, 1, 2)
    out["liftsOpen"], out["liftsTotal"] = grab(r"(\d+) / (\d+) Lifts", t, 1, 2)
    (out["newSnow24hIn"],) = grab(r'([\d.]+) " Snow 24 Hours', t, 1)
    lo, hi = grab(r'Snow 7 Days ([\d.]+)"(?:-([\d.]+)")? " Base Depth', t, 1, 2)
    if lo is not None: out.update(baseDepthIn=lo, baseDepthMaxIn=hi if hi != lo else None)
    s = re.search(r"Resort Mountain Report (.{3,80}?) Updated At:", t)
    if s: out["surface"] = s.group(1).strip()
    return out

def _printable(t):
    """Second layout (Sugarloaf, Sunday River). Its snowfall figure has no stated period and its base
    depth prints 0 as a placeholder, so neither is reported."""
    out = {}
    m = re.search(r"Snow Report for \w+, (\w+ \d{1,2} \d{4}) as of ([\d:]+(?: [AP]M)?)", t)
    if not m: return out
    out["reportedOn"] = datetime.strptime(m.group(1), "%B %d %Y").date()
    out["sourceReportedAt"] = f"{m.group(1)} {m.group(2)}"
    out["trailsOpen"], out["trailsTotal"] = grab(r"OPEN TRAILS (\d+)(?: TRAILS OF (\d+))?", t, 1, 2)
    out["liftsOpen"], out["liftsTotal"] = grab(r"OPEN LIFTS (\d+)(?: LIFTS OF (\d+))?", t, 1, 2)
    s = re.search(r"(?:Surface: |as of [\d:]+ )([A-Z][A-Za-z ,]{3,60}?) Open Trails", t, re.I)
    if s: out["surface"] = re.sub(r"\s+,", ",", s.group(1)).strip()
    return out
