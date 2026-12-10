# Baltic Signal Monitor — Public Site

This repo holds only the public landing page for Baltic Signal Monitor —
an independent, free early-warning channel tracking Baltic/Russia
security signals.

It's deliberately separate from the main project's repo, which stays
private (it contains the full source list and scoring logic). This repo
contains nothing but the static page and a small `status.json` data file
that the main project's health-check workflow updates automatically.

- `index.html` — the page itself
- `status.json` — live track-record data, overwritten automatically by
  the main project on every scan/health check (no need to edit by hand)
- `chart_data.json` — longer time series behind the homepage's charts
  (escalation intensity, rumor/disinfo tracking, GPS-jamming, AIS vessel
  count, military aircraft count, NASA FIRMS thermal hotspots, and the
  Signal Deviation Index — an average of the other four's own
  deviation-from-baseline percentages, shown both as a prominent widget
  near the top of the page and as a full chart further down; a
  measurement, never a prediction, and never affects the WARN/WATCH/QUIET
  result), same auto-update mechanism
- `feed.xml` — RSS feed of recent flagged items, same auto-update mechanism
- `map/index.html` — a live map (Leaflet.js + OpenStreetMap tiles)
  plotting recent AIS ship, military ADS-B aircraft, GPS-jamming, and NASA
  FIRMS thermal-hotspot positions the main project already collects every
  scan — see its own prominent on-page caveat for the honesty limits
  (self-declared/spoofable data, snapshot not continuous tracking, never
  an alert on its own)
- `map_data.json` — the position data behind `map/index.html`, same
  auto-update mechanism as `status.json`/`chart_data.json`, overwritten by
  the main project's `main.py` at the end of every scan (no need to edit
  by hand; absent until the first scan after this feature shipped runs)
- `data/baltic-cables.geojson` — a static reference layer for `map/`: real
  submarine cable routes and landing points in the Baltic region, trimmed
  from TeleGeography's Submarine Cable Map
  (https://www.submarinecablemap.com/, © TeleGeography, CC BY-NC-SA 3.0)
  and bundled here rather than fetched live from a third party on every
  page load. Static — not part of the auto-update pipeline; re-fetch and
  re-trim by hand (see the file's own `properties` block for the source
  API and exact filtering used) if it ever needs refreshing.

Served via GitHub Pages, pointed at `balticsignalmonitor.com`.

**2026-12-06 — lockdown banner.** `lockdown.js`, loaded on all 16 pages
(5 × index, funding, privacy, plus map), reads
`https://baltic-monitor-push.vercel.app/api/lockdown` on load and every
60 s. When the owner has sent `/lockdown` + `/confirm_lockdown` to the bot,
every page shows a red sticky banner in its own language: "THIS MONITOR MAY
BE COMPROMISED. Do not trust any alert, level or message from it until
further notice. Follow official government sources." It goes away within a
minute of `/unlock`, without a reload. Fail open: only `{"locked": true}`
shows it; a 503, bad JSON or an unreachable Vercel shows nothing, so a
Vercel outage cannot put a false "compromised" notice on the site. Tested
in Chromium with the endpoint mocked: locked (all 5 languages, funding,
map), unlocked, 503, garbage, aborted, and a live lift. `ru/` keeps the tag
through `tools/ru_index.py` and `ru_subpages.py` (regenerated, checked).
LV/LT/ET/RU banner wording is machine-drafted and needs a native read.
Limit, said plainly: an attacker who can push to this repo can delete the
script. The banner covers a compromise of the engine, the bot or the
channel, not of this repo; the tripwire alerts on pushes here.

**2026-12-10 — charts fail one at a time, and say why honestly.** An
outside review (Gemini, from the live URL) reported every chart showing
"Chart data temporarily unavailable". Checked in Chromium the same hour:
11 charts drawn, no HTTP or JS errors, so not reproducible; that list is
simply this page's fetch-failure branch, which Gemini's fetcher probably
hit. The review did expose a real weakness: the fetch's `.catch()` also
caught errors thrown while drawing, so one bad renderer or data point
blanked all ten charts. Now each renderer runs guarded and fails alone;
`filterPointsByRange` hands a malformed series on as `null`, so its chart
says "unavailable" rather than "Not enough history yet", which would claim
young data when it is broken. Tested in Chromium (EN/LV/RU) with injected
corruption: series not a list, null points, broken index points, null
headline points, fetch HTTP 500. Each hit only its own chart(s); the 500
still blanks all with "unavailable", as it should. `ru/` regenerated
(227/227 pairs).
