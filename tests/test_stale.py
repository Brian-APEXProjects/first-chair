"""Stale, blocked and isolation behavior, using fake parsers (no network)."""
import json, pathlib, sys
from datetime import datetime, timezone
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from scrubber import run, fetch

AREA = lambda i, s="VT": {"id": i, "name": i, "town": "T", "state": s, "passAffiliation": None, "conditionsURL": "https://example.com/" + i,
                          "ticketsURL": None, "websiteURL": "https://example.com/", "websiteKind": "official", "trailMapURL": None, "trailMapFileURL": None, "passes": [], "evidence": ["https://example.com"], "proposed": "track"}
CAT = {"coverageNote": "test", "areas": [AREA("a-vt"), AREA("b-vt"), AREA("c-ny", "NY"), AREA("d-ma", "MA")]}
def boom(get): raise ValueError("site redesigned")
def blocked(get): raise fetch.Blocked("robots")
good = lambda get: {"trailsOpen": 5, "trailsTotal": 50, "liftsOpen": 2, "liftsTotal": 6}
day1 = datetime(2026, 12, 12, 11, 30, tzinfo=timezone.utc); day2 = datetime(2026, 12, 13, 11, 30, tzinfo=timezone.utc)

b1, _ = run.build(CAT, None, day1, {"a-vt": good, "b-vt": good, "c-ny": good}, get=None)
b2, rep = run.build(CAT, b1, day2, {"a-vt": good, "b-vt": boom, "c-ny": blocked}, get=None)
r = {x["id"]: x for x in b2["resorts"]}
assert r["a-vt"]["stale"] is False and r["a-vt"]["updatedAt"] == "2026-12-13T11:30:00Z"            # healthy row refreshes
assert r["b-vt"]["stale"] is True and r["b-vt"]["updatedAt"] == "2026-12-12T11:30:00Z"             # failed row kept, original timestamp
assert r["b-vt"]["trailsOpen"] == 5                                                                # ...and not blanked
assert r["c-ny"]["status"] == "notReported" and r["c-ny"]["trailsOpen"] is None                    # blocked source: no numbers, no evasion
assert r["d-ma"]["status"] == "notReported" and r["d-ma"]["ticketPriceType"] == "unverified" and r["d-ma"]["ticketPriceUSD"] is None
b0, _ = run.build(CAT, None, day2, {"a-vt": boom}, get=None)                                        # failure with no history
assert b0["resorts"][0]["status"] == "notReported" and b0["resorts"][0]["trailsOpen"] is None
# A server that turns one request away: the last good report stays up, flagged stale, for two days only.
def refused(get): raise fetch.Blocked("HTTP 403", refused=True)
b3, rep3 = run.build(CAT, b1, day2, {"a-vt": refused, "b-vt": good, "c-ny": good}, get=None)
r3 = {x["id"]: x for x in b3["resorts"]}
assert r3["a-vt"]["stale"] is True and r3["a-vt"]["trailsOpen"] == 5 and r3["a-vt"]["updatedAt"] == "2026-12-12T11:30:00Z"
day5 = datetime(2026, 12, 16, 11, 30, tzinfo=timezone.utc)
b4, _ = run.build(CAT, b1, day5, {"a-vt": refused}, get=None)
assert b4["resorts"][0]["status"] == "notReported" and b4["resorts"][0]["trailsOpen"] is None
# A run started by a code change keeps rows read earlier the same day and does not call the source again.
calls = []
def counted(get): calls.append(1); return {"trailsOpen": 9, "trailsTotal": 50}
later = datetime(2026, 12, 13, 15, 0, tzinfo=timezone.utc)
b5, rep5 = run.build(CAT, b2, later, {"a-vt": counted, "b-vt": counted, "c-ny": counted}, get=None, reuse_hours=12)
r5 = {x["id"]: x for x in b5["resorts"]}
assert r5["a-vt"]["trailsOpen"] == 5 and r5["a-vt"]["updatedAt"] == "2026-12-13T11:30:00Z"       # kept, not re-read
assert r5["b-vt"]["trailsOpen"] == 9 and r5["c-ny"]["trailsOpen"] == 9 and len(calls) == 2        # stale and unreported rows are re-read
b6, _ = run.build(CAT, b2, later, {"a-vt": counted}, get=None)                                    # the daily run always re-reads
assert b6["resorts"][0]["trailsOpen"] == 9
import jsonschema
schema = json.loads((pathlib.Path(__file__).resolve().parent.parent / "schema" / "board.schema.json").read_text())
for b in (b1, b2, b0): jsonschema.validate(b, schema)
print("stale / blocked / isolation tests passed")
