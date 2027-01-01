# First Chair — current build

Snapshot of the build at commit `9fef99c`, with live board numbers from January 1, 2027.
Written so a design tool or a new collaborator can pick up the whole product from one file.

## 1. What it is

First Chair is a native iPhone app: one daily board of ski conditions for every lift-served
area in the Northeast (VT, NH, ME, MA, NY, CT, RI). It answers three questions a skier asks
the night before: where is it good, what will it cost me, and is it worth the drive.

- **Audience:** Northeast skiers and riders, day-trippers first.
- **Coverage:** 119 areas tracked. NY 49, VT 26, NH 19, MA 11, ME 10, CT 3, RI 1.
- **Position:** the national apps cover 2,000 resorts thin. We cover one region deep, down to
  the town rope tow, and we show ticket prices and deals next to conditions.
- **Platform:** iPhone, iOS 18, SwiftUI. Portrait everywhere except the trail map, which turns
  with the phone. Light and dark mode.

## 2. The rules the design can't break

These are product rules, not preferences.

1. **Never show a number we didn't read today.** A missing value reads "not reported." It never
   reads 0 and is never estimated.
2. **A price we couldn't confirm reads "unverified"** with a link to the resort's ticket page.
   Unverified prices sort last.
3. **Every price carries its type** (window, advance online, starting-from, multi-day) and the
   date we checked it.
4. **Every row links to its source** and shows when that mountain's numbers were last read.
5. **Old numbers are labeled old.** A carried-over row keeps its original time and wears a
   "stale" tag in amber.
6. **A forecast is always called a forecast,** never mixed with the resort's report.
7. **Trail maps belong to the resorts.** The app loads each one from the resort's own server.
8. American spelling throughout.

## 3. App structure

Three tabs, each its own navigation stack.

| Tab | Icon (SF Symbol) | Purpose |
|---|---|---|
| Today | `mountain.2.fill` | The full board |
| Deals | `tag.fill` | "Ways to pay less": confirmed deals, then mountains grouped by pass |
| Favorites | `star.fill` | Starred mountains, plus the powder alerts switch |

Pushed screens: Resort detail, Trail map. Sheets: My passes, in-app web checkout.
Home Screen widget: small and medium.

## 4. Screens

### 4.1 Today (the board)

A grouped list, top to bottom:

1. **Hero.** Mountain photo with a gradient. Title "Northeast ski board." Subtitle
   "{weekday, date} · {n} of 119 areas reporting open."
2. **Freshness line.** "Updated {date, time}. Counts are as each mountain last reported them."
   If offline: "Couldn't refresh. Showing the saved board." with `wifi.slash`.
3. **Tomorrow's call card.** Label "TOMORROW'S CALL" with `scope`. One mountain name in heavy
   type, then plain-language reasons (terrain open, new snow, snow in tomorrow's forecast, on
   your pass, price, miles away) and cautions (rain, wind). A menu sets how far you'll drive:
   Any distance, 50, 100, 150 or 250 miles. Footnote: "Our pick from today's reports and
   tomorrow's forecast. Conditions change overnight, so check the mountain before you drive."
4. **Top picks grid.** Four tiles: most trails open, most new snow, most snow coming, best
   price. Each shows the value and "{Mountain} · {State}" in the tint color.
5. **Filters.** One horizontally scrolling row of chips: the seven states, then Open only,
   Favorites, On my passes, Has a deal, Machine-groomed.
6. **The list.** Section header "{shown} of 119 areas." One row per mountain (see 4.2). Swipe
   right to star. Empty state: "No areas match these filters."
7. **Footer.** Where the data comes from and that First Chair is not affiliated with any resort.

Toolbar: Sort menu (`arrow.up.arrow.down`) with Trails open, New snow, Snow in the forecast,
Nearest to me, Ticket price, plus "My passes." Refresh button. Search field: "Search mountain
or town." Pull to refresh.

### 4.2 Mountain row

- Name (headline), star if favorited, status badge on the right: Open (green), Closed (red),
  Not reported (gray).
- Place line: "{Town}, {State}" and miles away when location is on.
- Trails open as "{open} of {total}" with a thin progress bar.
- Stats when reported: new snow 24h, base depth, surface.
- Price with its type, or "unverified."
- Marks: "On your {Pass}" in indigo with `checkmark.seal`, "Deal available" with `tag`,
  amber "stale" tag.

### 4.3 Resort detail

1. Header photo with the mountain name (heavy) and "{Town}, {State}", status pill, star button.
2. **Today.** Trails, lifts, new snow 24h and 48h, base depth, surface. Any note about the
   source ("As the mountain reported to Ski Vermont").
3. **10-day outlook.** A horizontal strip: day, weather symbol, high, low, snow or rain
   amount. Footnote: "Forecast for {town}, not the summit, from Open-Meteo. It is a forecast,
   not the resort's report."
4. **Trail map** button (`map.fill`), when the mountain publishes one.
5. **Adult lift ticket.** Price, type, date checked. "On your {Pass}" when it applies, with
   "Days, blackout dates and reservations depend on your pass. Check it before you drive."
6. **Passes and memberships.** Links to the season pass and any multi-resort pass.
7. **Deals.** Each with conditions, end date and a "Get this deal" button. Empty: "none found."
8. **Links.** Website, today's conditions page, "Buy lift tickets."
9. **Source.** "Where these numbers came from" and the time last read.

"Buy lift tickets" and "Get this deal" open the resort's own checkout in a sheet inside the
app. The skier pays the resort; we don't handle money.

### 4.4 Trail map

Full-screen viewer for the resort's map image or PDF. Pinch to zoom, pan, share button.
Rotates to landscape with the phone and refits. Returns to portrait on close.
Error state: "Check your connection and try again."

### 4.5 Deals ("Ways to pay less")

- **Deals found today.** Mountain, deal text, conditions, "Ends {date}", "See this deal."
  Empty: "None confirmed today. A deal shows up here only when it's on a current resort page,
  and it always links to it."
- **On the {Pass} pass.** Mountains grouped under Epic, Ikon, Indy and the rest. Footnote:
  "Pass lists change. Confirm on the resort's page before you go."

### 4.6 Favorites

Starred mountains in the same row layout. Powder alerts toggle (`bell.badge`). Empty state:
"Star a resort from its page, or swipe right on it in Today."

### 4.7 My passes (sheet)

A checklist: Epic Pass, Epic Local Pass, Northeast Value Pass, Northeast Midweek Pass, Ikon
Pass, Indy Pass. Checked passes mark mountains on the board and count toward Tomorrow's call.

### 4.8 Widget

Small shows two lines, medium shows three. Heading "Favorites" when you have any, otherwise
"Top picks." Each line: mountain, status, one detail. Empty: "Open First Chair to load today's
board."

## 5. Features and how they decide

- **Tomorrow's call.** Looks only at mountains that are open and not stale. Score: share of
  trails open (40), new snow up to 10" (20), tomorrow's forecast snow up to 8" (15), on one of
  your passes or a good price (15), minus rain tomorrow (20), wind 30 mph or more (8) and
  distance. Shows its reasons in words.
- **Powder alerts.** For starred mountains only. Fires when the resort reports 4" or more in
  24 hours, or when the forecast shows 6" or more over three days. A forecast alert says so.
- **Nearest to me.** Distance to the mountain's town. Location is optional.
- **Offline.** The last board is saved on the phone and shown with its real timestamp.
- **Background refresh.** The app fetches the new board each morning.

## 6. Visual language today

System-native and quiet. It's clean, and it's the part with the most room to grow.

- **Type:** San Francisco, system text styles. Heavy weight for the hero and mountain titles,
  semibold for labels, secondary gray for supporting text.
- **Icons:** SF Symbols only.
- **Layout:** grouped inset lists, compact section spacing, rounded cards for the call and the
  top picks, capsule chips for filters.
- **Imagery:** one mountain hero photo, reused on the detail header. App icon in the same family.

| Color | Light | Dark | Used for |
|---|---|---|---|
| Accent | `#0A5FB4` | `#5AA9FF` | Tint, links, active chips, tile values |
| Status open | `#1B7F3B` | `#4CD27A` | Open badge |
| Status closed | `#B3261E` | `#FF8A80` | Closed badge |
| Stale | `#9A5B00` | `#FFB84D` | Stale tag |
| Pass | system indigo | system indigo | "On your pass" |

## 7. Data behind it

A scrubber runs every morning, reads each mountain's own conditions page once, and publishes
one file, `board.json`. The app downloads that file. No account, no login, no server of ours
beyond that file.

Each mountain carries:

| Field | Meaning |
|---|---|
| name, town, state, lat/lon | Identity and the town's location |
| status | open, closed, notReported |
| trailsOpen / trailsTotal, liftsOpen / liftsTotal | Counts as reported |
| newSnow24hIn, newSnow48hIn, baseDepthIn, baseDepthMaxIn, surface | Snow report |
| ticketPriceUSD, ticketPriceType, ticketPriceCheckedDate | Adult day ticket |
| discounts | Deal text, conditions, end date, link |
| passAffiliation, passes | Multi-resort pass and pass links |
| forecast | 10 days: high, low, snow, chance of precipitation, wind |
| trailMapURL, trailMapFileURL | The resort's map page and the map itself |
| websiteURL, buyTicketsURL, sourceURL | Links |
| updatedAt, stale, sourceReportedAt, statusNote | Freshness and honesty notes |

Any of the numbers can be empty. The design has to look right with a row that's full and a
row that's nearly blank.

Sources: each resort's own report first. Where a resort blocks automated reading, we use what
it reported to its state association (Ski Vermont, Ski NH, Ski Areas of New York) and say so.
Weather comes from Open-Meteo.

## 8. Where the live board stands (January 1, 2027)

| Measure | Count |
|---|---|
| Areas tracked | 119 |
| Reporting open | 52 |
| Closed | 32 |
| Not reported | 35 |
| Rows carried over and marked stale | 20 |
| With a 10-day outlook | 119 |
| With a ticket link | 89 |
| With a trail map in the viewer | 57 |
| On a multi-resort pass | 39 |
| With a deal today | 9 |
| With a confirmed price today | 7 |

## 9. Known gaps

- **20 stale rows.** Their source pages changed layout and the readers found nothing; 12 of
  them are the Ski Areas of New York pages, stale since December 15. The app labels them stale.
- **Prices are thin.** Seven confirmed today, down from 19 in mid-December.
- **35 not reported.** Mostly town rope tows and small clubs with no conditions page, plus a
  few whose report is days old.
- **No trail map** for 55 areas, mostly the small hills.
- **Not yet tried on a real phone.** Tests and simulator screenshots pass. Rotation, location,
  notifications and the widget still need a run on a device.
- **Not in the App Store.** That needs an Apple Developer account.
- **No paid tier yet.** The plan is a free board with paid extras inside the app.

## 10. Where a design pass would help most

1. A look of its own. Right now it reads as a well-made system app, not a brand.
2. The Tomorrow's call card. It's the feature nobody else has and it deserves the best
   real estate and the most character.
3. The mountain row. It carries up to nine facts and has to stay readable at a glance, full or
   nearly empty.
4. "Not reported," "unverified" and "stale" states that look deliberate instead of broken.
5. The hero and photography: one image now, room for state or season variations.
6. The widget and an eventual Lock Screen version.
7. Onboarding: pick your passes, set your drive distance, star your home mountains.
