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
import jsonschema
schema = json.loads((pathlib.Path(__file__).resolve().parent.parent / "schema" / "board.schema.json").read_text())
for b in (b1, b2, b0): jsonschema.validate(b, schema)
print("stale / blocked / isolation tests passed")
