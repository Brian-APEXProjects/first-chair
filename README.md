# First Chair — daily ski-conditions board (VT / MA / NY)

- `catalog/` — the resort catalog (`catalog.json`, readable `CATALOG.md`); rebuilt by `tools/build_catalog.py`
- `schema/` — JSON Schemas for the board and the catalog
- `scrubber/` — daily scrubber; one parser module per source in `scrubber/parsers/`
- `public/` — the published board (`board.json`) and the per-resort run report
- `.github/workflows/scrub.yml` — runs the scrubber every morning and publishes `board.json` to the `board` branch

Run once: `python -m scrubber.run` · Tests: `python tests/test_stale.py`

Source conduct: robots.txt is honored, each host gets spaced single requests, and a source that
refuses automated access is shown as "not reported" with a link — never worked around.

## Run the iPhone app from a Mac

1. Install Xcode from the Mac App Store and open it once so it finishes setting up.
2. On github.com open this repository, click **Code → Download ZIP**, and unzip it.
3. Open `ios/FirstChair.xcodeproj` (double-click).
4. In Xcode: **Settings → Accounts → +** and sign in with your Apple ID.
5. Click the blue **FirstChair** project icon at the top of the left sidebar, then the **Signing & Capabilities** tab.
   For the **FirstChair** target and again for **FirstChairWidget**, set **Team** to your name (Personal Team).
6. To try it on the Mac: pick any iPhone simulator in the bar at the top and press the Play button.
7. To put it on your iPhone: plug the phone in, pick it in that same bar, press Play. The first time, on the phone,
   turn on **Settings → Privacy & Security → Developer Mode**, then trust your Apple ID under
   **Settings → General → VPN & Device Management**.

With a free Apple ID the app stops opening after 7 days; press Play again to renew it.
TestFlight (no cable, no 7-day limit) needs the paid Apple Developer Program.
