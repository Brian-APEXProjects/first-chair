#!/usr/bin/env python3
"""Builds catalog/catalog.json and catalog/CATALOG.md from the reviewed rows below.

Row: (id, name, town, access, operating, conditionsURL, ticketsURL, pass, verified, evidence, notes, proposed)
Verification method (2026-12-13): current-season web-search results only; pages were NOT loaded.
"""
import json, pathlib
import urllib.parse

N = None
Y, U, NO = "yes", "unknown", "no"
T, D = "track", "drop"

VT = [
 ("killington-vt","Killington","Killington","public",Y,"https://killington.com/mountain-report","https://killington.com/lift-tickets","Ikon",True,"https://killington.com/press-releases/killington-resort-opens-november-17-kicking-off-winter-202627-in-new-england","Opened Nov 17, 2026.",T),
 ("pico-vt","Pico Mountain","Killington","public",Y,"https://picomountain.com/mountain-report","https://picomountain.com/lift-tickets","Ikon",True,"https://skivermont.com/opening-dates","Same owner as Killington. Historically closed some midweek days.",T),
 ("stowe-vt","Stowe","Stowe","public",Y,"https://www.stowe.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx",N,"Epic",True,"https://www.stowe.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx","Ticket-page URL not confirmed.",T),
 ("okemo-vt","Okemo","Ludlow","public",Y,"https://www.okemo.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx","https://www.okemo.com/plan-your-trip/lift-access/tickets.aspx","Epic",True,"https://www.okemo.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx",N,T),
 ("mount-snow-vt","Mount Snow","West Dover","public",Y,"https://www.mountsnow.com/the-mountain/mountain-conditions/weather-report.aspx","https://www.mountsnow.com/plan-your-trip/lift-access/tickets.aspx","Epic",True,"https://www.mountsnow.com/the-mountain/mountain-conditions/lift-and-terrain-status.aspx",N,T),
 ("stratton-vt","Stratton","Stratton","public",Y,"https://www.stratton.com/the-mountain/mountain-report","https://www.stratton.com/plan-your-trip/lift-tickets-season-pass","Ikon",True,"https://www.stratton.com/things-to-do/events/opening-day",N,T),
 ("sugarbush-vt","Sugarbush","Warren","public",Y,"https://www.sugarbush.com/mountain/conditions","https://www.sugarbush.com/plan-your-trip/lift-tickets","Ikon",True,"https://www.sugarbush.com/mountain/conditions","Lincoln Peak and Mt. Ellen tracked as one area.",T),
 ("jay-peak-vt","Jay Peak","Jay","public",Y,"https://digital.jaypeakresort.com/conditions/snow-report/","https://jaypeakresort.com/skiing-riding/tickets-passes/202627-lift-tickets","Indy",True,"https://www.onthesnow.com/news/indy-pass-buyers-guide/","Ticket URL is season-specific.",T),
 ("smugglers-notch-vt","Smugglers' Notch","Jeffersonville","public",Y,"https://www.smuggs.com/conditions/winter-report/","https://www.smuggs.com/tickets-passes/lift-tickets/","Indy",True,"https://www.wcax.com/2026/09/08/smugglers-notch-joins-indy-pass-ski-resorts/","Joined Indy Sept 2026. Opened Dec 4, 2026.",T),
 ("mad-river-glen-vt","Mad River Glen","Waitsfield","public",Y,"https://www.madriverglen.com/conditions/","https://www.madriverglen.com/lift-tickets/",N,True,"https://skivermont.com/opening-dates","Skiers only. Projected opening Dec 18.",T),
 ("bolton-valley-vt","Bolton Valley","Bolton","public",Y,"https://www.boltonvalley.com/winter/trail-maps-snow-reports/snow-reports/","https://www.boltonvalley.com/winter/tickets-passes/lift-tickets/","Indy",True,"https://skivermont.com/opening-dates","Live feed also at snow.boltonvalley.com.",T),
 ("burke-vt","Burke Mountain","East Burke","public",Y,"https://skiburke.com/the-mountain/weather-conditions","https://www.skiburke.com/tickets-passes/winter-day-tickets","Indy",True,"https://skiburke.com/the-mountain/weather-conditions","Same owner as Smugglers' Notch.",T),
 ("bromley-vt","Bromley","Peru","public",Y,"https://bromley.com/snow-report","https://bromley.com/lift-tickets",N,True,"https://bromley.com/snow-report","Not yet open as of Dec 9.",T),
 ("magic-vt","Magic Mountain","Londonderry","public",Y,"https://www.magicmtn.com/snow-report","https://www.magicmtn.com/lift-ticket-info","Indy",True,"https://skivermont.com/opening-dates","Opening date TBD. Not open every weekday.",T),
 ("middlebury-snowbowl-vt","Middlebury Snowbowl","Hancock","public",Y,"https://middleburysnowbowl.com/conditions/","https://middleburysnowbowl.com/lift-tickets/","Indy",True,"https://skivermont.com/opening-dates","No dedicated snow-report page found.",T),
 ("saskadena-six-vt","Saskadena Six","South Pomfret","public",Y,"https://saskadenasix.com/the-mountain/conditions","https://www.saskadenasix.com/winter/lift-tickets-passes","Indy",True,"https://skivermont.com/opening-dates","Formerly Suicide Six. Projected opening Dec 19.",T),
 ("cochrans-vt","Cochran's Ski Area","Richmond","public",Y,"https://cochranskiarea.com/schedule-2/","https://cochranskiarea.com/tickets-passes/tickets/",N,True,"https://skivermont.com/opening-dates","Nonprofit. No dedicated snow report.",T),
 ("northeast-slopes-vt","Northeast Slopes","East Corinth","public",Y,"https://northeastslopes.org/","https://northeastslopes.org/",N,True,"https://unofficialnetworks.com/2026/12/04/northeast-slopes-vermont-rope-tow-model-a-ford/","Volunteer nonprofit, natural snow, limited days.",T),
 ("lyndon-outing-club-vt","Lyndon Outing Club","Lyndonville","public",Y,"https://www.skilyndon.com/skiing-and-riding/conditions/","http://www.skilyndon.com/skiing-and-riding/tickets-and-passes/",N,True,"https://skivermont.com/opening-dates","Volunteer nonprofit. Homepage showed a spam title in one search result; check site before linking.",T),
 ("quechee-vt","Quechee Ski Area","Quechee","public",Y,"https://quecheeclub.com/web/pages/ski-conditions-weather-station","https://quecheeclub.com/season-passes-and-daily-rates",N,True,"https://skivermont.com/opening-dates","Club-owned, public day tickets. Projected opening Dec 26.",T),
 ("brattleboro-ski-hill-vt","Brattleboro Ski Hill (Living Memorial Park)","Brattleboro","public",Y,"https://brattleboro.gov/snow-sports",N,N,True,"https://skivermont.com/brattleboro-ski-hill","Volunteer T-bar, $5 tickets. Hill's own site not confirmed.",T),
 ("hermitage-club-vt","The Hermitage Club at Haystack","Wilmington","private",Y,"https://www.hermitageclub.com/mountain",N,N,True,"https://skivermont.com/opening-dates","Members only; no public tickets.",T),
 ("ascutney-outdoors-vt","Ascutney Outdoors","Brownsville","public",U,"https://www.ascutneyoutdoors.org/skiing/","https://www.ascutneyoutdoors.org/skiing/",N,False,"https://www.ascutneyoutdoors.org/skiing/","Nonprofit T-bar/rope tow, natural snow. No 2026-27 announcement found.",T),
 ("hardack-vt","Hard'Ack Recreation Area","St. Albans","public",U,"https://stalbansvt.myrec.com/info/activities/program_details.aspx?ProgramID=21613",N,N,False,"https://www.neverquitskiing.com/blog/a-look-back-at-the-2025-2026-ski-season","City rope tow, free. Ran Jan 2026; no 2026-27 announcement found.",T),
 ("bellows-falls-ski-tow-vt","Bellows Falls Ski Tow","Bellows Falls","public",U,"https://rockbf.org/recreation-1",N,N,False,"https://unofficialnetworks.com/2026/02/06/bellow-falls-ski-tow/","Town free rope tow. Ran winter 2026; no 2026-27 schedule found.",T),
 ("harrington-hill-vt","Harrington Hill (Strafford Lions rope tow)","South Strafford","public",U,N,N,N,False,"https://newenglandskihistory.com/Vermont/harringtonhill.php","Free volunteer tow. No official URL; newest evidence is years old.",T),
 ("twin-farms-vt","Twin Farms (inn guests only)","Barnard","private",U,"https://www.twinfarms.com/vermonts-winter-playground/",N,N,False,"https://www.twinfarms.com/vermonts-winter-playground/","Luxury inn's private hill; lift service not confirmed.",D),
]

MA = [
 ("wachusett-ma","Wachusett Mountain","Princeton","public",Y,"https://www.wachusett.com/the-mountain/your-visit/snow-report/","https://www.wachusett.com/tickets-passes/lift-tickets/daily-lift-tickets/",N,True,"https://www.boston.com/travel/skiing/2026/12/09/new-england-ski-guide-2027","Not yet open as of Dec 9-10.",T),
 ("jiminy-peak-ma","Jiminy Peak","Hancock","public",Y,"https://www.jiminypeak.com/","https://www.jiminypeak.com/skiing-riding/tickets-passes/lift-tickets/","Ikon (bonus mountain, 2 days)",True,"https://www.jiminypeak.com/skiing-riding/tickets-passes/jiminy-peak-ikon-pass-bonus-mountain/","Dedicated snow-report URL not confirmed.",T),
 ("berkshire-east-ma","Berkshire East","Charlemont","public",Y,"https://berkshireeast.com/winter/mountain-conditions","https://berkshireeast.com/winter/lift-tickets","Indy",True,"https://berkshireeast.com/winter/lift-tickets","Dynamic ticket pricing.",T),
 ("butternut-ma","Ski Butternut","Great Barrington","public",Y,"https://skibutternut.com/the-mountain/trails-conditions/condition-report","https://skibutternut.com/tickets-passes/lift-tickets","Ikon (bonus mountain, 2 days)",True,"https://skibutternut.com/tickets-passes/season-passes/ikon-pass-perks","0 trails open as of Dec 9.",T),
 ("bousquet-ma","Bousquet Mountain","Pittsfield","public",Y,"https://bousquetmountain.com/lift-trail-status/","https://bousquetmountain.com/lift-tickets/","Indy",True,"https://bousquetmountain.com/indy-pass/","Dedicated snow-report URL not confirmed.",T),
 ("nashoba-valley-ma","Nashoba Valley","Westford","public",Y,"https://skinashoba.com/snow_report/","https://skinashoba.com/product-category/tickets/ski-lift-tickets/",N,True,"https://www.boston.com/travel/skiing/2026/12/09/new-england-ski-guide-2027","Tickets sold by 2- and 4-hour session.",T),
 ("blue-hills-ma","Blue Hills Ski Area","Canton","public",Y,"https://bluehillsboston.com/know-before-you-go/","https://bluehillsboston.com/season-passes/",N,True,"https://unofficialnetworks.com/2026/08/25/blue-hills-2026-upgrades/","Exact conditions-page URL not confirmed.",T),
 ("ski-bradford-ma","Ski Bradford","Haverhill","public",Y,"https://skibradford.com/snow-report/","https://skibradford.com/lift-tickets/",N,True,"https://www.boston.com/travel/skiing/2026/12/09/new-england-ski-guide-2027","Projected opening Dec 19.",T),
 ("ski-ward-ma","Ski Ward","Shrewsbury","public",Y,"https://skiward.com/mountain-info/conditions/","https://skiward.com/tickets-rentals/lift-tickets/",N,True,"https://unofficialnetworks.com/2026/10/24/ski-ward-opening-2026/","Online tickets must be bought 24 hours ahead.",T),
 ("otis-ridge-ma","Otis Ridge","Otis","public",Y,"https://otisridge.com/conditions/",N,N,True,"https://otisridge.com/night-program/","Daily ticket page not found. Projected opening Dec 18.",T),
 ("mount-greylock-ski-club-ma","Mount Greylock Ski Club","Williamstown","private",U,N,N,N,False,"https://www.newenglandskihistory.com/Massachusetts/mtgreylockskiclub.php","Members-only rope tows, natural snow. No official site found.",T),
 ("easton-eaglebrook-ma","Easton Ski Area (Eaglebrook School)","Deerfield","private",U,N,N,N,False,"https://www.eaglebrook.org/about-us/history","School campus hill; no public access.",D),
]

NY = [
 ("whiteface-ny","Whiteface","Wilmington","public",Y,"https://www.whiteface.com/mountain/conditions","https://whiteface.com/tickets/lift-tickets/",N,True,"https://snowbrains.com/whiteface-gore-first-new-york-ski-areas-open-2026-27/","Opened Nov 28, 2026. Indy Allied: 25% discount only, not a pass partner.",T),
 ("gore-ny","Gore Mountain","North Creek","public",Y,"https://goremountain.com/","https://goremountain.com/tickets-passes/winter-lift-tickets/",N,True,"https://snowbrains.com/whiteface-gore-first-new-york-ski-areas-open-2026-27/","Includes North Creek Ski Bowl. Indy Allied discount only. Conditions-page URL not confirmed.",T),
 ("belleayre-ny","Belleayre","Highmount","public",Y,"https://www.belleayre.com/mountain/conditions-1/",N,N,True,"https://www.governor.ny.gov/news/governor-hochul-celebrates-start-new-yorks-ski-season-and-highlights-winter-tourism-across","Indy Allied discount only. Ticket URL not confirmed.",T),
 ("hunter-ny","Hunter Mountain","Hunter","public",Y,"https://www.huntermtn.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx",N,"Epic",True,"https://www.governor.ny.gov/news/governor-hochul-celebrates-start-new-yorks-ski-season-and-highlights-winter-tourism-across","Ticket URL not confirmed.",T),
 ("windham-ny","Windham Mountain Club","Windham","public",Y,"https://windhammountain.com/home",N,N,True,"https://www.stormskiing.com/p/ikon-pass-2025-26-ischgl-joins-jiminy","Off Ikon since 2025-26. Capacity-limited public tickets. Snow-report and ticket URLs not confirmed.",T),
 ("plattekill-ny","Plattekill","Roxbury","public",Y,"https://plattekill.com/trail-report",N,N,True,"https://plattekill.com/trail-report","Ticket URL not confirmed.",T),
 ("holiday-mountain-ny","Holiday Mountain","Monticello","public",Y,"https://skiholidaymtn.com/trail-conditions-map/",N,N,True,"https://www.iskiny.com/2026-27-ski-ny-passport-program-participating-ski-areas/","Conditions page not confirmed. Projected opening Dec 19.",T),
 ("catamount-ny","Catamount","Hillsdale","public",Y,"https://catamountski.com/winter/the-mountain/mountain-conditions","https://catamountski.com/winter/lift-tickets","Indy",True,"https://catamountski.com/the-resort/getting-here","Straddles the NY/MA line; address is Hillsdale, NY. Indy lists it under MA. Ticket URL also seen as /winter/tickets-passes/lift-tickets.",T),
 ("mount-peter-ny","Mount Peter","Warwick","public",Y,"https://mtpeter.com/rates-pricing/","https://shop.mtpeter.com/lifttickets",N,True,"https://shop.mtpeter.com/seasonpasses","Conditions-page URL not confirmed.",T),
 ("thunder-ridge-ny","Thunder Ridge","Patterson","public",Y,"https://thunderridgeski.com/the-mountain/hours-of-operation/",N,N,True,"https://thunderridgeski.com/plan-your-trip/season-passes/","Projected opening Dec 26.",T),
 ("victor-constant-ny","Victor Constant Ski Area","West Point","public",U,"https://westpoint.armymwr.com/programs/victor-constant-ski-area",N,N,False,"https://westpoint.armymwr.com/programs/victor-constant-ski-area","Army MWR hill, open to the public. No 2026-27 announcement found.",T),
 ("villa-roma-ny","Villa Roma","Callicoon","public",U,"https://villaroma.com/ski-snowboard",N,N,False,"https://villaroma.com/ski-snowboard","Hotel hill selling public day tickets. No 2026-27 confirmation.",T),
 ("rocking-horse-ranch-ny","Rocking Horse Ranch (guests only)","Highland","private",U,N,N,N,False,"https://skiresort.info/ski-resort/rocking-horse-ranch","Beginner slope for overnight guests; no public tickets.",D),
 ("polar-peak-ny","Polar Peak Ski Bowl","Ancram","private",U,N,N,N,False,"https://nyskiblog.com/?p=24779","Private family rope tow, not open to the public.",D),
 ("west-mountain-ny","West Mountain","Queensbury","public",Y,N,N,"Indy",True,"https://www.indyskipass.com/our-resorts/west-mountain","Official site URL not confirmed.",T),
 ("willard-ny","Willard Mountain","Greenwich","public",Y,"https://www.willardmountain.com/faq","https://www.willardmountain.com/season-special-passes",N,False,"https://www.iskiny.com/ski-ny-gold-pass/","Operation inferred from 2026-27 Gold Pass list only.",T),
 ("maple-ski-ridge-ny","Maple Ski Ridge","Rotterdam","public",Y,N,"https://www.mapleskiridge.com/season-passes","Indy",True,"https://www.onthesnow.com/news/indy-pass-buyers-guide/","Conditions page not confirmed.",T),
 ("ski-venture-ny","Ski Venture","Glenville","private",U,N,N,N,False,"https://www.nelsap.org/ny/venture.html","Member co-op rope tows. No current source or official site.",T),
 ("royal-mountain-ny","Royal Mountain","Caroga Lake","public",Y,"https://www.iskiny.com/mountains/royal-mt",N,N,True,"https://www.governor.ny.gov/news/governor-hochul-celebrates-start-new-yorks-ski-season-and-highlights-winter-tourism-across","Official site URL not confirmed; SKI NY page used.",T),
 ("oak-mountain-ny","Oak Mountain","Speculator","public",Y,N,N,N,True,"https://www.adktaste.com/blog/adirondack-ski-season-outlook","Official site URL not confirmed.",T),
 ("mccauley-ny","McCauley Mountain","Old Forge","public",Y,"https://mccauleyny.com/ski_report.html","https://mccauleyny.com/tickets.html",N,False,"https://www.iskiny.com/ski-ny-gold-pass/","Operation inferred from 2026-27 Gold Pass list only.",T),
 ("titus-ny","Titus Mountain","Malone","public",Y,"https://www.iskiny.com/mountains/titus-mt/","https://www.titusmountain.com/rates","Indy",True,"https://www.onthesnow.com/news/indy-pass-buyers-guide/","Official conditions page not confirmed.",T),
 ("mt-pisgah-ny","Mt. Pisgah","Saranac Lake","public",Y,"https://saranaclakeny.gov/mt-pisgah/","https://saranaclakeny.gov/mt-pisgah/",N,True,"https://saranaclakeny.gov/mt-pisgah/","Village-owned T-bar. Possible Indy listing not confirmed.",T),
 ("beartown-ny","Beartown Ski Area","West Chazy","public",Y,"https://www.beartownskiarea.com/",N,N,True,"https://www.beartownskiarea.com/","Nonprofit.",T),
 ("otis-mountain-ny","Otis Mountain","Elizabethtown","private",U,N,N,N,False,"https://www.lakechamplainregion.com/cycling/otis-mountain-ski-and-bike-trail","Private-land volunteer tow, reportedly not open to the public.",D),
 ("dynamite-hill-ny","Dynamite Hill","Chestertown","public",Y,"https://www.chesterwcny.gov/dynamite-hill",N,N,True,"https://www.adktaste.com/blog/adirondack-ski-season-outlook","Free town rope tow, natural snow, weekends.",T),
 ("schroon-lake-ny","Schroon Lake Ski Center","Schroon Lake","public",U,N,N,N,False,"https://www.adksports.com/2025-11-alpine-skiing-and-riding","Free town tow. Nothing found for 2026-27.",T),
 ("newcomb-ny","Newcomb Ski Slope","Newcomb","public",U,"https://newcombny.gov/newcomb-ski-slope",N,N,False,"https://newcombny.gov/newcomb-ski-slope","Free town hill. No 2026-27 confirmation.",T),
 ("indian-lake-ny","Indian Lake Ski Hill","Indian Lake","public",U,"https://www.iloveny.com/listing/indian-lake-ski-hill-%26-skating-park/125910/",N,N,False,"https://www.skibum.net/new-england/new-york-ski-areas/","Free town hill. 2026-27 status not confirmed; no official page found.",T),
 ("hickory-ny","Hickory Ski Center","Warrensburg","public",U,N,N,N,False,"https://snowbrains.com/hickory-ski-center-ny-will-not-operate-for-the-2025-26-season/","Did not operate 2025-26; no 2026-27 announcement. Likely not operating.",D),
 ("snow-ridge-ny","Snow Ridge","Turin","public",Y,"https://snowridge.com",N,"Indy",True,"https://indyskipass.com/our-resorts/snow-ridge","Ticket URL not confirmed.",T),
 ("woods-valley-ny","Woods Valley","Westernville","public",Y,"https://woodsvalleyskiarea.com/mountain-report/","https://woodsvalleyskiarea.com/?p=1152",N,False,"https://www.iskiny.com/ski-ny-gold-pass/","Operation inferred from Gold Pass list. Indy status not confirmed.",T),
 ("val-bialas-ny","Val Bialas Ski Center","Utica","public",Y,N,N,N,True,"https://www.wktv.com/news/entertainment/uticas-val-bialas-ski-hill-and-ice-rink-dates-hours-for-upcoming-season/article_00e5ac2e-5623-48f4-8dbf-d0c2afa7759d.html","City-owned. Targeting about Dec 16; chairlift work could delay. No conditions page found.",T),
 ("dry-hill-ny","Dry Hill","Watertown","public",Y,"https://www.skidryhill.com/winter/conditions","https://www.skidryhill.com/season-passes","Indy",True,"https://www.onthesnow.com/news/indy-pass-buyers-guide/","Conditions page not confirmed. Full Indy partner vs. Allied not confirmed.",T),
 ("greek-peak-ny","Greek Peak","Virgil","public",Y,"https://www.greekpeak.net/ski-ride/current-conditions",N,"Indy",True,"https://www.greekpeak.net/ski-ride/indy-pass/","Ticket URL not confirmed.",T),
 ("song-mountain-ny","Song Mountain","Tully","public",Y,N,"https://www.skicny.com/daily-lift-tickets",N,False,"https://www.skicny.com/daily-lift-tickets","Shares site and pass with Labrador. Official page still showed 2025-26.",T),
 ("labrador-ny","Labrador Mountain","Truxton","public",Y,N,"https://www.skicny.com/daily-lift-tickets",N,False,"https://www.skicny.com/daily-lift-tickets","Sister area to Song.",T),
 ("cazenovia-ski-club-ny","Cazenovia Ski Club","Cazenovia","private",Y,"https://skicaz.com/conditions-report/","https://skicaz.com/indy-pass/","Indy",True,"https://skicaz.com/indy-pass/","Members club; Indy holders admitted.",T),
 ("skaneateles-ski-club-ny","Skaneateles Ski Club","Skaneateles","private",Y,"https://www.indyskipass.com/our-resorts/skaneateles-ski-club",N,"Indy",True,"https://www.indyskipass.com/our-resorts/skaneateles-ski-club","Member-owned; official site URL not found.",T),
 ("camillus-ny","Camillus Ski Association","Camillus","private",U,N,N,N,False,"https://www.iskiny.com/mountains/","SKI NY member; no official site or current info found. 'Private' is an assumption.",T),
 ("bristol-ny","Bristol Mountain","Canandaigua","public",Y,"https://www.bristolmountain.com/operating-hours/",N,N,True,"https://www.bristolmountain.com/operating-hours/","Dedicated snow-report and ticket URLs not confirmed.",T),
 ("hunt-hollow-ny","Hunt Hollow Ski Club","Naples","private",Y,"https://hunthollow.clubhouseonline-e3.com/The_Mountain/Passes_Ticketing/IndyPass","https://hunthollow.clubhouseonline-e3.com/The_Mountain/Passes_Ticketing/IndyPass","Indy",True,"https://www.onthesnow.com/news/indy-pass-buyers-guide/","Private on weekends; limited public/pass access.",T),
 ("swain-ny","Swain","Swain","public",Y,"https://swain.com/lift-tickets","https://swain.com/lift-tickets","Indy",True,"https://swain.com/lift-tickets","Conditions page not confirmed.",T),
 ("brantling-ny","Brantling Ski Slopes","Sodus","public",U,N,N,N,False,"https://www.onthesnow.com/new-york/brantling-ski-slopes/ski-resort","Ran 2025-26. Only a third-party projected opening (Dec 19); official site not found.",T),
 ("powder-mills-ny","Powder Mills Park","Pittsford","public",Y,"https://swain.com/powder-mills/","https://swain.com/powder-mills/",N,True,"https://swain.com/powder-mills/","County rope tow run by Swain. Opens Jan 2, 2027, weekends.",T),
 ("northampton-park-ny","Northampton Park","Brockport","public",U,"https://swain.com/northampton","https://swain.com/northampton",N,False,"https://swain.com/northampton","County rope tow run by Swain. No 2026-27 dates posted.",T),
 ("holiday-valley-ny","Holiday Valley","Ellicottville","public",Y,"https://holidayvalley.com/lift-tickets","https://holidayvalley.com/lift-tickets",N,True,"https://www.governor.ny.gov/news/governor-hochul-celebrates-start-new-yorks-ski-season-and-highlights-winter-tourism-across","Snow-report URL not confirmed.",T),
 ("holimont-ny","HoliMont","Ellicottville","private",Y,"https://holimont.com/resources/snow-report/","https://holimont.com/explore/tickets-and-passes/",N,False,"https://holimont.com/faq/","Private club; public tickets non-holiday weekdays only.",T),
 ("kissing-bridge-ny","Kissing Bridge","Glenwood","public",Y,"https://kbski.com/on-the-slopes/slope-conditions",N,N,True,"https://kbski.com/on-the-slopes/slope-conditions","New ownership. Ticket URL not confirmed.",T),
 ("buffalo-ski-center-ny","Buffalo Ski Center","Colden","private",Y,"https://www.buffaloskicenter.com/trail-conditions/",N,"Indy",False,"https://www.onthesnow.com/news/indy-pass-buyers-guide/","Member-owned, sells public tickets. Conditions page not confirmed.",T),
 ("peek-n-peak-ny","Peek'n Peak","Clymer","public",Y,"https://www.pknpk.com/winter-adventures/winter-rates/","https://www.pknpk.com/winter-adventures/winter-rates/","Indy",True,"https://www.pknpk.com/winter-adventures/winter-rates/","Snow-report URL not confirmed.",T),
 ("emery-park-ny","Emery Park","South Wales","public",U,"https://www3.erie.gov/parks/winter-sports-activities",N,N,False,"https://www3.erie.gov/parks/emery-park","Free county hill, natural snow.",T),
 ("chestnut-ridge-ny","Chestnut Ridge Park","Orchard Park","public",U,"https://www3.erie.gov/parks/chestnut-ridge-winter-activities",N,N,False,"https://www3.erie.gov/parks/chestnut-ridge-winter-activities","Free county rope tow, natural snow.",T),
 ("cockaigne-ny","Cockaigne","Cherry Creek","public",U,N,N,N,False,"https://nyskiblog.com/directory/ny-ski-areas/western-ny/cockaigne/","Did not operate 2023-24 or 2025-26; no 2026-27 plan found.",D),
]

NH = [
 ('attitash-nh', 'Attitash', 'Bartlett', 'public', Y, 'https://www.attitash.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx', 'https://www.attitash.com/plan-your-trip/lift-access/tickets.aspx', 'Epic', True, 'https://www.attitash.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx', 'Site loaded and links confirmed 2026-12-13.', T),
 ('wildcat-nh', 'Wildcat', 'Jackson', 'public', Y, 'https://www.skiwildcat.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx', 'https://www.skiwildcat.com/plan-your-trip/lift-access/tickets.aspx', 'Epic', True, 'https://www.skiwildcat.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx', 'Site loaded and links confirmed 2026-12-13.', T),
 ('mount-sunapee-nh', 'Mount Sunapee', 'Newbury', 'public', Y, 'https://www.mountsunapee.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx', 'https://www.mountsunapee.com/plan-your-trip/lift-access/tickets.aspx', 'Epic', True, 'https://www.mountsunapee.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx', 'Site loaded and links confirmed 2026-12-13.', T),
 ('crotched-nh', 'Crotched Mountain', 'Bennington', 'public', Y, 'https://www.crotchedmtn.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx', 'https://www.crotchedmtn.com/plan-your-trip/lift-access/tickets.aspx', 'Epic', True, 'https://www.crotchedmtn.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx', 'Site loaded and links confirmed 2026-12-13.', T),
 ('black-mountain-nh', 'Black Mountain', 'Jackson', 'public', Y, 'https://www.blackmt.com/conditions', 'https://www.blackmt.com/tickets', N, True, 'https://www.blackmt.com/conditions', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('bretton-woods-nh', 'Bretton Woods', 'Bretton Woods', 'public', Y, 'https://www.brettonwoods.com/snow-trail-report/', 'https://store.brettonwoods.com/s/tickets', N, True, 'https://www.brettonwoods.com/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('cannon-nh', 'Cannon Mountain', 'Franconia', 'public', Y, 'https://www.cannonmt.com/mountain-report', 'https://www.cannonmt.com/tickets', N, True, 'https://www.cannonmt.com/mountain-report', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('cranmore-nh', 'Cranmore', 'North Conway', 'public', Y, 'https://cranmore.com/snow-report', 'https://cranmore.com/tickets', N, True, 'https://cranmore.com/snow-report', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('dartmouth-skiway-nh', 'Dartmouth Skiway', 'Lyme', 'public', Y, N, 'https://dartmouthskiway.com/tickets/', N, True, 'https://dartmouthskiway.com/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('gunstock-nh', 'Gunstock', 'Gilford', 'public', Y, 'https://www.gunstock.com/winter/snow-report/', 'https://www.gunstock.com/winter/tickets-passes/', N, True, 'https://www.gunstock.com/winter/snow-report/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('loon-nh', 'Loon Mountain', 'Lincoln', 'public', Y, 'https://www.loonmtn.com/mountain-report', 'https://www.loonmtn.com/lift-tickets', 'Ikon', True, 'https://www.loonmtn.com/mountain-report', 'Site loaded and links confirmed 2026-12-13.', T),
 ('mcintyre-nh', 'McIntyre Ski Area', 'Manchester', 'public', Y, 'https://www.mcintyreskiarea.com/hours-mountain-report/', 'https://www.mcintyreskiarea.com/hours-mountain-report/lift-tickets/', N, True, 'https://www.mcintyreskiarea.com/hours-mountain-report/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('pats-peak-nh', 'Pats Peak', 'Henniker', 'public', Y, 'https://www.patspeak.com/the-mountain/mountain-info/snow-report/', 'https://www.patspeak.com/plan-your-visit/tickets-passes/lift-ticket-rates/', N, True, 'https://www.patspeak.com/the-mountain/mountain-info/snow-report/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('ragged-nh', 'Ragged Mountain', 'Danbury', 'public', Y, 'https://www.raggedmountainresort.com/mountain-report-cams/', 'https://www.raggedmountainresort.com/all-tickets/', N, True, 'https://www.raggedmountainresort.com/mountain-report-cams/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('tenney-nh', 'Tenney Mountain', 'Plymouth', 'public', Y, 'https://skitenney.com/snow-report/', 'https://skitenney.com/tickets-passes/', N, True, 'https://skitenney.com/snow-report/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('waterville-valley-nh', 'Waterville Valley', 'Waterville Valley', 'public', Y, 'https://www.waterville.com/snow-report-maps', N, N, True, 'https://www.waterville.com/snow-report-maps', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('whaleback-nh', 'Whaleback', 'Enfield', 'public', Y, N, 'https://www.whaleback.com/lift-tickets', N, True, 'https://www.whaleback.com/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('abenaki-nh', 'Abenaki Ski Area', 'Wolfeboro', 'public', Y, N, 'https://www.wolfeboronh.us/251/Hours-Tickets-Passes', N, True, 'https://www.wolfeboronh.us/245/Abenaki-Ski-Area', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('mt-eustis-nh', 'Mt. Eustis Ski Hill', 'Littleton', 'public', Y, 'https://www.mteustis.org/snow-report', N, N, True, 'https://www.mteustis.org/snow-report', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
]

ME = [
 ('sugarloaf-me', 'Sugarloaf', 'Carrabassett Valley', 'public', Y, 'https://www.sugarloaf.com/mountain-report', N, 'Ikon', True, 'https://www.sugarloaf.com/mountain-report', 'Site loaded and links confirmed 2026-12-13.', T),
 ('sunday-river-me', 'Sunday River', 'Newry', 'public', Y, 'https://www.sundayriver.com/mountain-report', N, 'Ikon', True, 'https://www.sundayriver.com/mountain-report', 'Site loaded and links confirmed 2026-12-13.', T),
 ('saddleback-me', 'Saddleback', 'Rangeley', 'public', Y, 'https://www.saddlebackmaine.com/mountain-report/', 'https://www.saddlebackmaine.com/lift-tickets/', N, True, 'https://www.saddlebackmaine.com/mountain-report/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('pleasant-mountain-me', 'Pleasant Mountain', 'Bridgton', 'public', Y, 'https://www.pleasantmountain.com/mountain-report', 'https://www.pleasantmountain.com/tickets-and-ticket-packs/daily-lift-tickets', N, True, 'https://www.pleasantmountain.com/mountain-report', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('lost-valley-me', 'Lost Valley', 'Auburn', 'public', Y, 'https://www.lostvalleyski.com/trails-conditions/', 'https://www.lostvalleyski.com/lift_ticket_season_pass/', N, True, 'https://www.lostvalleyski.com/trails-conditions/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('camden-snow-bowl-me', 'Camden Snow Bowl', 'Camden', 'public', Y, 'https://camdensnowbowl.com/current-conditions/', 'https://camdensnowbowl.com/lift-ticket/', N, True, 'https://camdensnowbowl.com/current-conditions/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('mt-abram-me', 'Mt. Abram', 'Greenwood', 'public', Y, 'https://www.mtabram.com/winter/mountain-report/', 'https://www.mtabram.com/lift-tickets/', N, True, 'https://www.mtabram.com/winter/mountain-report/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('hermon-me', 'Hermon Mountain', 'Hermon', 'public', Y, N, N, N, True, 'https://skihermonmountain.com/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('black-mountain-me', 'Black Mountain of Maine', 'Rumford', 'public', Y, N, N, N, True, 'https://skiblackmountain.org/', 'Official address confirmed by redirect from the Ski Maine directory link 2026-12-13; pages not yet read.', T),
 ('big-moose-me', 'Big Moose Mountain', 'Greenville', 'public', Y, N, N, N, True, 'https://skibigmoose.com/', 'Official address confirmed by redirect from the Ski Maine directory link 2026-12-13; pages not yet read.', T),
]

CT = [
 ('mohawk-ct', 'Mohawk Mountain', 'Cornwall', 'public', Y, 'https://www.mohawkmtn.com/snow-report/', N, N, True, 'https://www.mohawkmtn.com/snow-report/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('ski-sundown-ct', 'Ski Sundown', 'New Hartford', 'public', Y, 'https://skisundown.com/the-mountain/mountain-information/conditions-report/', 'https://skisundown.com/the-mountain/tickets-season-passes/lift-tickets/', N, True, 'https://skisundown.com/the-mountain/mountain-information/conditions-report/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
 ('mount-southington-ct', 'Mount Southington', 'Plantsville', 'public', Y, 'https://mountsouthington.com/trails-and-conditions', 'https://mountsouthington.com/tickets/tickets-and-rentals', N, True, 'https://mountsouthington.com/trails-and-conditions', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
]

RI = [
 ('yawgoo-valley-ri', 'Yawgoo Valley', 'Exeter', 'public', Y, N, 'https://yawgoo.com/winter/tickets-rentals/', N, True, 'https://yawgoo.com/', 'Site loaded and links confirmed 2026-12-13. Pass affiliation not yet checked.', T),
]

EXCLUDED = [
 ("Bear Creek / Plymouth Notch", "VT", "Has not operated since 2017-18"),
 ("Blandford", "MA", "Permanently closed in 2020"),
 ("Four Seasons (Fayetteville)", "NY", "Permanently closed Nov 2025"),
 ("Toggenburg", "NY", "Closed since 2021; reopening planned for 2027-28, re-add next season"),
 ("Big Tupper", "NY", "Not operating; no reopening plan"),
 ("Tuxedo Ridge", "NY", "Has not operated since 2014-15"),
 ("Sawkill Family Ski Center", "NY", "Listed as permanently closed"),
 ("North Creek Ski Bowl", "NY", "Part of Gore, not a separate area"),
]

keys = ["id","name","town","access","operating","conditionsURL","ticketsURL","passAffiliation","verified","evidence","notes","proposed"]
areas = []
for state, rows in (("VT", VT), ("MA", MA), ("NY", NY), ("NH", NH), ("ME", ME), ("CT", CT), ("RI", RI)):
    for r in rows:
        a = dict(zip(keys, r)); a["state"] = state; a["evidence"] = [a["evidence"]]
        areas.append(a)
assert len({a["id"] for a in areas}) == len(areas)

# Website for every area. Default: the home page of the area's own conditions/tickets domain.
# WEBSITE holds the exceptions: (url, kind). "official" = the operator's own site or page, loaded
# and confirmed 2026-12-13. "listing" = no working official site found; best third-party page.
KEEP_PAGE = ("brattleboro.gov", "stalbansvt.myrec.com", "rockbf.org", "saranaclakeny.gov", "www.chesterwcny.gov",
             "www.wolfeboronh.us", "newcombny.gov", "westpoint.armymwr.com", "www3.erie.gov", "quecheeclub.com", "villaroma.com")
WEBSITE = {
 "sugarloaf-me": ("https://www.sugarloaf.com/", "official"),
 "hermon-me": ("https://skihermonmountain.com/", "official"),
 "black-mountain-me": ("https://skiblackmountain.org/", "official"),
 "big-moose-me": ("https://skibigmoose.com/", "official"),
 "jay-peak-vt": ("https://jaypeakresort.com/", "official"),
 "kissing-bridge-ny": ("https://www.kissingbridge.com/", "official"),
 "titus-ny": ("https://www.titusmountain.com/", "official"),
 "powder-mills-ny": ("https://swain.com/powder-mills/", "official"),
 "northampton-park-ny": ("https://swain.com/northampton", "official"),
 "west-mountain-ny": ("https://westmountain.com/", "official"),
 "oak-mountain-ny": ("https://oakmountainski.com/", "official"),
 "brantling-ny": ("https://www.brantling.com/", "official"),
 "skaneateles-ski-club-ny": ("https://www.skiskan.com/", "official"),
 "maple-ski-ridge-ny": ("https://www.mapleskiridge.com/", "official"),
 "ski-venture-ny": ("https://www.skiventure.org/", "official"),
 "val-bialas-ny": ("https://www.cityofutica.com/departments/parks-and-recreation/parks-open-spaces/city-parks/", "official"),
 "royal-mountain-ny": ("https://www.iskiny.com/mountains/royal-mt/", "listing"),
 "camillus-ny": ("https://www.iskiny.com/mountains/camillus-ski-association/", "listing"),
 "indian-lake-ny": ("https://www.iloveny.com/listing/indian-lake-ski-hill-%26-skating-park/125910/", "listing"),
}
# Passes and memberships. Each link was found on the resort's own site (2026-12-13), except the
# multi-resort pass home pages. (name, url) pairs; an area with nothing found gets an empty list.
SEASON_PASS = {
 "berkshire-east-ma": "https://berkshireeast.com/winter/season-passes", "blue-hills-ma": "https://bluehillsboston.com/season-passes/",
 "bolton-valley-vt": "https://www.boltonvalley.com/winter/tickets-passes/season-passes/", "bousquet-ma": "https://bousquetmountain.com/season-passes/",
 "bromley-vt": "https://bromley.com/season-passes", "burke-vt": "https://skiburke.com/tickets-passes/winter-season-pass",
 "butternut-ma": "https://skibutternut.com/tickets-passes/season-passes", "cochrans-vt": "https://cochranskiarea.com/fsp/",
 "dry-hill-ny": "https://www.skidryhill.com/winter/season-passes", "greek-peak-ny": "https://www.greekpeak.net/ski-ride/season-pass-details-perks/",
 "holiday-mountain-ny": "https://skiholidaymtn.com/season-passes/", "holiday-valley-ny": "https://holidayvalley.com/season-passes/",
 "jiminy-peak-ma": "https://www.jiminypeak.com/skiing-riding/tickets-passes/season-passes/", "killington-vt": "https://killington.com/winter-passes",
 "mad-river-glen-vt": "https://www.madriverglen.com/season_passes/", "magic-vt": "https://www.magicmtn.com/season-pass-info",
 "middlebury-snowbowl-vt": "https://middleburysnowbowl.com/season-passes/", "mount-peter-ny": "https://mtpeter.com/season-pass/",
 "nashoba-valley-ma": "https://skinashoba.com/season-passes/", "otis-ridge-ma": "https://otisridge.com/season-passes/",
 "peek-n-peak-ny": "https://www.pknpk.com/season-passes/", "pico-vt": "https://picomountain.com/winter-passes",
 "plattekill-ny": "https://plattekill.com/passes/", "quechee-vt": "https://quecheeclub.com/season-passes-and-daily-rates",
 "saskadena-six-vt": "https://shop.saskadenasix.com/en/catalogue/category/1000-season-passes_2/", "ski-ward-ma": "https://skiward.com/tickets-rentals/season-passes/",
 "smugglers-notch-vt": "https://www.smuggs.com/tickets-passes/season-passes/", "snow-ridge-ny": "https://snowridge.com/season-passes/",
 "sugarbush-vt": "https://www.sugarbush.com/plan-your-trip/season-passes", "swain-ny": "https://swain.com/season-passes/",
 "thunder-ridge-ny": "https://thunderridgeski.com/plan-your-trip/season-passes/", "wachusett-ma": "https://www.wachusett.com/tickets-passes/season-passes/season-passes/",
 "willard-ny": "https://www.willardmountain.com/season-special-passes", "woods-valley-ny": "https://woodsvalleyskiarea.com/season-pass/",
 "song-mountain-ny": "https://www.skicny.com/season-passes-winter/", "labrador-ny": "https://www.skicny.com/season-passes-winter/",
 "titus-ny": "https://www.titusmountain.com/seasonpasses", "maple-ski-ridge-ny": "https://www.mapleskiridge.com/tickets-passes",
 "lyndon-outing-club-vt": "https://www.skilyndon.com/skiing-and-riding/tickets-and-passes/",
}
MEMBERSHIP = {
 "buffalo-ski-center-ny": "https://www.buffaloskicenter.com/bsc-membership/", "cazenovia-ski-club-ny": "https://skicaz.com/membership/",
 "hermitage-club-vt": "https://www.hermitageclub.com/membership", "windham-ny": "https://www.windhammountainclub.com/membership/",
 "pico-vt": "https://picomountain.com/membership-and-daily-rates",
}
EPIC = ("stowe-vt", "okemo-vt", "mount-snow-vt", "hunter-ny")   # the resort's own Epic pass pages
EPIC_SITE = {"stowe-vt": "https://www.stowe.com", "okemo-vt": "https://www.okemo.com", "mount-snow-vt": "https://www.mountsnow.com", "hunter-ny": "https://www.huntermtn.com"}
INDY_PAGE = {  # the resort's own "how Indy works here" page, where it has one
 "berkshire-east-ma": "https://berkshireeast.com/winter/indy-pass", "bolton-valley-vt": "https://www.boltonvalley.com/winter/tickets-passes/indy-pass/",
 "bousquet-ma": "https://bousquetmountain.com/indy-pass/", "burke-vt": "https://skiburke.com/the-mountain/indy-pass",
 "cazenovia-ski-club-ny": "https://skicaz.com/indy-pass/", "greek-peak-ny": "https://www.greekpeak.net/ski-ride/indy-pass/",
 "saskadena-six-vt": "https://saskadenasix.com/indy-pass", "smugglers-notch-vt": "https://www.smuggs.com/tickets-passes/indy-pass/",
 "snow-ridge-ny": "https://snowridge.com/indy-pass/", "swain-ny": "https://swain.com/indy-pass/", "maple-ski-ridge-ny": "https://www.mapleskiridge.com/indy",
 "titus-ny": "https://www.titusmountain.com/general-6",
}
MULTI_HOME = {"Epic": "https://www.epicpass.com/", "Ikon": "https://www.ikonpass.com/", "Indy": "https://www.indyskipass.com/"}
for a in areas:
    i, out = a["id"], []
    if i in SEASON_PASS: out.append(("Season pass", SEASON_PASS[i]))
    if i in MEMBERSHIP: out.append(("Membership", MEMBERSHIP[i]))
    if i in EPIC:
        for label, page in (("Epic Pass", "epic-pass"), ("Epic Local Pass", "epic-local-pass"), ("Northeast Value Pass", "northeast-value-pass"), ("Northeast Midweek Pass", "northeast-midweek-pass")):
            out.append((label, f"{EPIC_SITE[i]}/plan-your-trip/lift-access/passes/{page}.aspx"))
    brand = (a["passAffiliation"] or "").split(" ")[0]
    if brand == "Indy" and i in INDY_PAGE: out.append(("Indy Pass at this mountain", INDY_PAGE[i]))
    if brand in MULTI_HOME and i not in EPIC: out.append((f"{brand} Pass", MULTI_HOME[brand]))
    a["passes"] = [{"name": n, "url": u} for n, u in out]

# The resort's own trail map page or file, taken from links on its own site (2026-12-13).
# The app opens this page; it never copies the map. None = no map link found on the site yet.
TRAIL_MAP = {
 "dartmouth-skiway-nh": "https://dartmouthskiway.com/mountain-2/",
 "black-mountain-me": "https://skiblackmountain.org/mountain-report",
 "waterville-valley-nh": "https://www.waterville.com/snow-report-maps",
 "ragged-nh": "https://www.raggedmountainresort.com/mountain-report-cams/#trails",
 "big-moose-me": "https://skibigmoose.com/trail-map",
 "abenaki-nh": "https://www.wolfeboronh.us/ImageRepository/Document?documentID=1017",
 "attitash-nh": "https://www.attitash.com/the-mountain/about-the-mountain/trail-map.aspx",
 "black-mountain-nh": "https://www.blackmt.com/trail-map",
 "bretton-woods-nh": "https://www.brettonwoods.com/plan-visit/maps/",
 "camden-snow-bowl-me": "https://camdensnowbowl.com/ski-trail-map/",
 "cranmore-nh": "https://cranmore.com/trail-map",
 "crotched-nh": "https://www.crotchedmtn.com/the-mountain/about-the-mountain/trail-maps.aspx",
 "gunstock-nh": "https://www.gunstock.com/discover/resort-maps/",
 "loon-nh": "https://www.loonmtn.com/mountain-maps",
 "mcintyre-nh": "https://www.mcintyreskiarea.com/hours-mountain-report/trail-map/",
 "mohawk-ct": "https://www.mohawkmtn.com/trail-map/",
 "mount-sunapee-nh": "https://www.mountsunapee.com/the-mountain/about-the-mountain/trail-maps.aspx",
 "mt-abram-me": "https://www.mtabram.com/winter/trail-map/",
 "pats-peak-nh": "https://www.patspeak.com/the-mountain/mountain-info/trail-map/",
 "pleasant-mountain-me": "https://www.pleasantmountain.com/trail-map",
 "saddleback-me": "https://www.saddlebackmaine.com/trail-maps/",
 "ski-sundown-ct": "https://skisundown.com/plan-your-trip/trail-map-statistics/",
 "sugarloaf-me": "https://www.sugarloaf.com/mountain-info#mountainmaps",
 "sunday-river-me": "https://www.sundayriver.com/resort-maps",
 "tenney-nh": "https://skitenney.com/trail-map/",
 "whaleback-nh": "https://www.whaleback.com/trail-map",
 "wildcat-nh": "https://www.skiwildcat.com/the-mountain/about-the-mountain/trail-map.aspx",
 "yawgoo-valley-ri": "https://yawgoo.com/winter/about/",
 "berkshire-east-ma": "https://berkshireeast.com/plan/trail-maps",
 "bolton-valley-vt": "https://www.boltonvalley.com/winter/trail-maps-snow-reports/trail-maps/",
 "bousquet-ma": "https://bousquetmountain.com/wp-content/uploads/2025/10/Trail-Map-1.pdf",
 "bristol-ny": "https://www.bristolmountain.com/trail-map/",
 "bromley-vt": "https://bromley.com/trail-map",
 "buffalo-ski-center-ny": "https://www.buffaloskicenter.com/trail-map/",
 "butternut-ma": "https://skibutternut.com/the-mountain/trails-conditions/trail-map-videos",
 "cazenovia-ski-club-ny": "https://skicaz.com/trail-map/",
 "greek-peak-ny": "https://www.greekpeak.net/wp-content/uploads/2026/10/GPwintertrailmap26-27_full.png",
 "hunter-ny": "https://www.huntermtn.com/the-mountain/about-the-mountain/trail-map.aspx",
 "jay-peak-vt": "https://jaypeakresort.com/skiing-riding/snow-report-maps/trail-map",
 "killington-vt": "https://killington.com/winter-trail-map",
 "lyndon-outing-club-vt": "https://www.skilyndon.com/skiing-and-riding/trail-map/",
 "mad-river-glen-vt": "https://www.madriverglen.com/trail-maps/",
 "magic-vt": "https://www.magicmtn.com/trail-map",
 "middlebury-snowbowl-vt": "https://middleburysnowbowl.com/trail-map/",
 "mount-peter-ny": "https://mtpeter.com/trail-map/",
 "mount-snow-vt": "https://www.mountsnow.com/the-mountain/about-the-mountain/trail-maps.aspx",
 "nashoba-valley-ma": "https://skinashoba.com/trail-map/",
 "northeast-slopes-vt": "https://northeastslopes.org/wp-content/uploads/2018/01/Northeast-Slopes-Trail-Map.pdf",
 "okemo-vt": "https://www.okemo.com/the-mountain/about-the-mountain/trail-maps.aspx",
 "otis-ridge-ma": "https://otisridge.com/trailmap/",
 "pico-vt": "https://picomountain.com/winter-trail-map",
 "plattekill-ny": "https://plattekill.com/wp-content/uploads/2024/11/plattekill_trailmap_2025-LARGE-1-scaled.jpg",
 "saskadena-six-vt": "https://saskadenasix.com/sites/default/files/2025-11/S6%20Trail%20Map%202025-26.pdf",
 "ski-bradford-ma": "https://skibradford.com/trail-map/",
 "smugglers-notch-vt": "https://www.smuggs.com/conditions-stats/trail-map/",
 "snow-ridge-ny": "https://snowridge.com/trail-mapstats/",
 "stowe-vt": "https://www.stowe.com/the-mountain/about-the-mountain/trail-maps.aspx",
 "swain-ny": "https://swain.com/trail-map/",
 "thunder-ridge-ny": "https://thunderridgeski.com/the-mountain/trail-map/",
 "wachusett-ma": "https://www.wachusett.com/the-mountain/about-wachusett/trail-map/",
 "woods-valley-ny": "https://woodsvalleyskiarea.com/trail-map/",
 "song-mountain-ny": "https://www.skicny.com/song/trail-map/",
 "labrador-ny": "https://www.skicny.com/labrador/trail-map/",
 "titus-ny": "https://www.titusmountain.com/trail-map",
}
# The map file itself (image or PDF), as linked from the resort's own trail map page on 2026-12-13.
# The app loads it from the resort's server and shows it in its own zoomable viewer; nothing is
# copied into this repo. Areas with only an interactive map page keep TRAIL_MAP and no file.
TRAIL_MAP_FILE = {
 "dartmouth-skiway-nh": "https://dartmouthskiway.com/files/2022/12/DSW_22-23-Final-Map.png",
 "black-mountain-me": "https://images.squarespace-cdn.com/content/v1/6239f187acd93328188c9223/f763df67-6493-4ae6-939c-17106f1bc7c9/AlpineMapNew.png?format=1500w",
 "waterville-valley-nh": "https://www.waterville.com/s/Alpine-Trail-Map-With-Night-Ski_Brochure-Front_2526-sgba.jpg",
 "ragged-nh": "https://www.raggedmountainresort.com/wp-content/uploads/2023/07/20-21-Ragged-Mtn-Trail-Map.jpg",
 "gunstock-nh": "https://www.gunstock.com/upload/photos/alpine_map-blank-2027.jpg",
 "tenney-nh": "https://skitenney.com/wp-content/uploads/2024/12/Screenshot-2024-12-16-at-9.51.19%20AM.png",
 "attitash-nh": "https://www.attitash.com/-/aemasset/sitecore/attitash/maps/winter-2025-2026/20251226_AT_winter-trail_map_001.pdf",
 "black-mountain-nh": "https://static.wixstatic.com/media/ff21a4_e8bb95ca1f6d4fb0964a440c96819a38~mv2.jpg",
 "bretton-woods-nh": "https://www.brettonwoods.com/content/uploads/2026/11/BW_AlpineTrailMap_2026-27-JustMap.pdf",
 "camden-snow-bowl-me": "https://camdensnowbowl.com/wp-content/uploads/2025/06/Camden-Trail-Map-8x10-2025_3.pdf",
 "cranmore-nh": "https://cranmore.com/assets/images/Winter/2627_Cranmore_TrailMapGuide_digital2-1.png",
 "loon-nh": "https://cdn.sanity.io/files/k8yfdmw9/loon/f7600a6bb741283b28fcb04a7e1f065111f17fe6.pdf",
 "mcintyre-nh": "https://www.mcintyreskiarea.com/wp-content/uploads/2026/12/mcintyre_trail_map2027_web.webp",
 "mohawk-ct": "https://www.mohawkmtn.com/wp-content/uploads/2025/12/MohawkMtn-SkiMap_FIN-copy-Recovered-scaled.jpg",
 "mt-abram-me": "https://www.mtabram.com/wp-content/uploads/2025/12/trail-map-winter-digital-resize-scaled-1.webp",
 "pats-peak-nh": "https://www.patspeak.com/wp-content/uploads/2026/02/Pats-Peak-Trail-Map.jpg",
 "pleasant-mountain-me": "https://cdn.sanity.io/files/k8yfdmw9/pleasant-mountain/d4f973b5816a3a2329cc00cc1f3d33c6375473a1.jpg",
 "saddleback-me": "https://www.saddlebackmaine.com/wp-content/uploads/2026/12/SDLBK_TrailMap_2027_v4_compressed.pdf",
 "ski-sundown-ct": "https://skisundown.com/wp-content/uploads/2024/05/TrailMap-Graphic-2024-6x12-1.pdf",
 "sugarloaf-me": "https://cdn.sanity.io/files/k8yfdmw9/sugarloaf/8ad2db78d3f78824464f9a42c6afb133aba85c31.pdf",
 "sunday-river-me": "https://cdn.sanity.io/files/k8yfdmw9/sunday-river/78ea8affe8a94b5bcd3257e17f6f17db4adca4eb.pdf",
 "whaleback-nh": "https://images.squarespace-cdn.com/content/v1/651486c2cf0e630db2238cfb/8af5774c-e126-4a01-977d-6b7cb90c1852/Updated%2BTrail%2BMap%2B2022.jpeg",
 "wildcat-nh": "https://www.skiwildcat.com/-/aemasset/sitecore/wildcat/maps/winter-2025-2026/20251226_WC_winter-trail_map_001.pdf",
 "yawgoo-valley-ri": "https://yawgoo.com/wp-content/uploads/2025/12/Trail-Map-2025large-size-820.jpg",
 "killington-vt": "https://killington.com/client_media/files/mountain_maps/KillingtonWinterTrailMap2627.pdf",
 "pico-vt": "https://picomountain.com/client_media/files/mountain_maps/PicoWinterTrailMap2627.pdf",
 "stowe-vt": "https://www.stowe.com/-/aemasset/digital-experience-assets-library/regional-east-resorts/stowe/mountain-operations/winter-2026-2027/20261116_ST_WinterTrailMap-2page_001.pdf",
 "mount-snow-vt": "https://www.mountsnow.com/-/aemasset/sitecore/mount-snow/maps/winter-2025-2026/20251103_SO_winter-trail_map_001.pdf",
 "hunter-ny": "https://www.huntermtn.com/-/aemasset/sitecore/hunter/maps/winter-2025-2026/20251122_HU_winter-trail_map_001.pdf",
 "smugglers-notch-vt": "https://www.smuggs.com/wp-content/uploads/2024/05/trail-map.jpg",
 "mad-river-glen-vt": "https://www.madriverglen.com/wp-content/uploads/2025/06/2025-Mad-River-Glen-Trail-Map-2048x2038.png",
 "bolton-valley-vt": "https://www.boltonvalley.com/wp-content/uploads/2024/12/BV-trail-map-for-web-24-25.jpg",
 "bromley-vt": "https://admin.bromley.com/publicFiles/documents/Bromley_TrailMap_2026_WEBSITE.pdf",
 "magic-vt": "https://www.magicmtn.com/quality_auto/Magic_Trail%20Map_2026_site.jpg",
 "middlebury-snowbowl-vt": "https://middleburysnowbowl.com/wp-content/uploads/2025/04/SB_MAP_FINAL-6edd3b4c0594abce.pdf",
 "saskadena-six-vt": "https://saskadenasix.com/sites/default/files/2025-11/S6%20Trail%20Map%202025-26.pdf",
 "northeast-slopes-vt": "https://northeastslopes.org/wp-content/uploads/2018/01/Northeast-Slopes-Trail-Map.pdf",
 "lyndon-outing-club-vt": "https://www.skilyndon.com/wp-content/uploads/2020/03/trailmap01.jpg",
 "wachusett-ma": "https://www.wachusett.com/wp-content/uploads/2025/11/Trailmap2025_1296x1256px.jpg",
 "berkshire-east-ma": "https://berkshireeast.com/images/2026%20updated%20map.pdf",
 "butternut-ma": "https://skibutternut.com/uploads/images/Trails-Conditions/2025-butternut-trail-map-final-web-2.webp",
 "bousquet-ma": "https://bousquetmountain.com/wp-content/uploads/2025/10/Trail-Map-1.pdf",
 "nashoba-valley-ma": "https://skinashoba.com/wp-content/uploads/2020/12/Nashoba-Trail-Map-2015.jpg",
 "ski-bradford-ma": "https://skibradford.com/wp-content/uploads/2024/10/skimap.jpg",
 "otis-ridge-ma": "https://otisridge.com/or5/wp-content/uploads/2026/10/map-web.jpg",
 "plattekill-ny": "https://plattekill.com/wp-content/uploads/2024/11/plattekill_trailmap_2025-LARGE-1-scaled.jpg",
 "mount-peter-ny": "https://mtpeter.com/wp-content/uploads/2026/12/mtpeter_trailmap_2027_web-scaled.jpg",
 "thunder-ridge-ny": "https://thunderridgeski.com/wp-content/uploads/2026/11/thunder_ridge_kids_map_2027_web.jpg",
 "titus-ny": "https://www.titusmountain.com/quality_auto/Titus%20Mountain%20Trail%20Map%20(NEW).jpg",
 "snow-ridge-ny": "https://snowridge.com/wp/wp-content/uploads/2023/01/Trail-Map_MapOnly_101022.jpg",
 "greek-peak-ny": "https://www.greekpeak.net/wp-content/uploads/2026/10/GPwintertrailmap26-27_full.png",
 "song-mountain-ny": "https://www.skicny.com/wp-content/uploads/2016/11/songmtmaplg.jpg",
 "labrador-ny": "https://www.skicny.com/wp-content/uploads/2023/06/TrailMap_Labrador_Web-2048x1571.jpg",
 "cazenovia-ski-club-ny": "https://skicaz.com/wp-content/uploads/2025/01/scott_trail-map.png",
 "bristol-ny": "https://www.bristolmountain.com/wp-content/uploads/2024/12/Bristol-Mountain-Trail-Map-Web-Version-24-25.jpg",
 "swain-ny": "https://swain.com/wp-content/uploads/2025/01/Swain-Trail-Map-2019web.jpg",
 "buffalo-ski-center-ny": "https://www.buffaloskicenter.com/wp-content/uploads/2019/11/BSC-map-111319.jpg",
}
assert set(TRAIL_MAP_FILE) <= set(TRAIL_MAP)
for a in areas: a["trailMapFileURL"] = TRAIL_MAP_FILE.get(a["id"])
assert set(TRAIL_MAP) <= {a["id"] for a in areas}
for a in areas:
    a["trailMapURL"] = TRAIL_MAP.get(a["id"])
for a in areas:
    if a["id"] in WEBSITE:
        a["websiteURL"], a["websiteKind"] = WEBSITE[a["id"]]
        continue
    own = a["conditionsURL"] or a["ticketsURL"]
    if own:
        u = urllib.parse.urlsplit(own)
        a["websiteURL"] = own if u.netloc in KEEP_PAGE else f"{u.scheme}://{u.netloc}/"
        a["websiteKind"] = "official"
    else:
        a["websiteURL"], a["websiteKind"] = a["evidence"][0], "listing"

# Ticket pages found as links on each area's own home page on 2026-12-13, for areas whose row
# above had none. Only fills a blank; never replaces a link already in a row.
TICKETS = {
 "stowe-vt": "https://www.stowe.com/plan-your-trip/lift-access/tickets.aspx",
 "hunter-ny": "https://www.huntermtn.com/plan-your-trip/lift-access/tickets.aspx",
 "otis-ridge-ma": "https://otisridge.com/lift-tickets/",
 "plattekill-ny": "https://plattekill.com/tickets/",
 "holiday-mountain-ny": "https://skiholidaymtn.com/ski-snowboard-lift-tickets/",
 "thunder-ridge-ny": "https://thunderridgeski.com/plan-your-trip/lift-tickets/",
 "oak-mountain-ny": "https://oakmountainski.com/the-mountain/tickets/rates",
 "snow-ridge-ny": "https://snowridge.com/lift-tickets/",
 "greek-peak-ny": "https://www.greekpeak.net/lift-tickets/",
 "bristol-ny": "https://www.bristolmountain.com/lift-tickets/",
 "kissing-bridge-ny": "https://www.kissingbridge.com/visit/tickets-passes",
 "buffalo-ski-center-ny": "https://www.buffaloskicenter.com/passes-tickets/",
 "hermon-me": "https://skihermonmountain.com/rates/",
 "black-mountain-me": "https://skiblackmountain.org/tickets-passes-2026",
}
assert set(TICKETS) <= {a["id"] for a in areas}
for a in areas:
    if not a["ticketsURL"]: a["ticketsURL"] = TICKETS.get(a["id"])
tracked = [a for a in areas if a["proposed"] == "track"]
ver = sum(a["verified"] for a in tracked)
note = (f"{len(tracked)} areas tracked; catalog checked 2026-12-13 from search results; "
        f"{len(tracked)-ver} could not be confirmed as operating this season")
root = pathlib.Path(__file__).resolve().parent.parent / "catalog"
root.mkdir(exist_ok=True)
(root / "catalog.json").write_text(json.dumps(
    {"catalogVerifiedDate": "2026-12-13", "coverageNote": note, "areas": areas}, indent=2) + "\n")

def link(u, label): return f"[{label}]({u})" if u else "not found"
md = ["# Resort catalog: the Northeast (VT, MA, NY, NH, ME, CT, RI), 2026-27", "", f"**Coverage:** {note}.", "",
      "Checked from current-season search results; pages were not loaded. \"Confirmed\" = a 2026-27 source shows the area operating or planning to.", ""]
for state in ("VT", "MA", "NY", "NH", "ME", "CT", "RI"):
    rows = [a for a in areas if a["state"] == state]
    md += [f"## {state} ({len(rows)})", "", "| Area | Town | Access | Confirmed | Pass | Conditions | Tickets | Website | Proposed | Notes |", "|---|---|---|---|---|---|---|---|---|---|"]
    for a in rows:
        md.append(f"| {a['name']} | {a['town']} | {a['access']} | {'yes' if a['verified'] else 'no'} | {a['passAffiliation'] or 'none'} | "
                  f"{link(a['conditionsURL'],'page')} | {link(a['ticketsURL'],'page')} | {link(a['websiteURL'], a['websiteKind'])} | {a['proposed']} | {a['notes'] or ''} |")
    md.append("")
md += ["## Left out", "", "| Area | State | Why |", "|---|---|---|"] + [f"| {n} | {s} | {w} |" for n, s, w in EXCLUDED] + [""]
(root / "CATALOG.md").write_text("\n".join(md))

for s in ("VT", "MA", "NY", "NH", "ME", "CT", "RI"):
    rs = [a for a in areas if a["state"] == s]
    print(s, len(rs), "track", sum(a["proposed"]=="track" for a in rs), "confirmed", sum(a["verified"] and a["proposed"]=="track" for a in rs))
print(note)
print("no conditionsURL (tracked):", sum(a["conditionsURL"] is None for a in tracked), "| no ticketsURL:", sum(a["ticketsURL"] is None for a in tracked))
