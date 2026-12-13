# First Chair — daily ski-conditions board (VT / MA / NY)

- `catalog/` — the resort catalog (`catalog.json`, readable `CATALOG.md`); rebuilt by `tools/build_catalog.py`
- `schema/` — JSON Schemas for the board and the catalog
- `scrubber/` — daily scrubber; one parser module per source in `scrubber/parsers/`
- `public/` — the published board (`board.json`) and the per-resort run report
- `.github/workflows/scrub.yml` — runs the scrubber every morning and publishes `board.json` to the `board` branch

Run once: `python -m scrubber.run` · Tests: `python tests/test_stale.py`

Source conduct: robots.txt is honored, each host gets spaced single requests, and a source that
refuses automated access is shown as "not reported" with a link — never worked around.
