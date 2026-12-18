# Lumosea

>  **Name lore:** Lumosea was built as *TwinCores* — one core per AI to query and interact with through an integrated desktop widget. (GLM 5.3
> agent + GPT 6). I decided against the two as I primarily used one and its slot is now for my Brave browser. The rest developed organically while building with the initial goal in mind being to eliminate clutter and have my go to tools within reach.  No icons all over the screen just the essentials, go to agent, diagnostic gauges, music player, browser, time, date, weather in form of widgets and a few other little features. 
> is single-core (rip twin) with GLM 5.3 being my current go to. *TwinCores* survives only as the internal folder/repo name. 
> (kept for Rainmeter config-path stability — same reason `Watershed/` persists).

<p align="center">
  <img src="Design/brand/repo-banner.png" alt="Lumosea" width="100%">
  <br>
  <img src="Design/brand/repo-desktop.gif" alt="Lumosea live desktop — Spotify canvas, orbs, gauges, agenda, waveform" width="100%">
</p>

**A Rainmeter desktop suite built around one idea:** **a sea of light for your desktop**.
The scene flows across your screen — dusk forest (source) → wave crest (transition) → deep water (depth). Work lives at the source, everything ambient lives downstream, and one light level — **LUMEN = LOAD** — drives the glow of the entire system: idle is a candle, load is a bonfire.

## The world

| Zone | Meaning |
|---|---|
| Forest (source) | Your primary program — the AI workspace at the source of the light |
| Crest (transition) | The wave — a 128-band realtime audio waveform, low frequencies at the source, high in the deep |
| Deep (depth) | Browser, Spotify, weather, comms — everything ambient |

Built and run on a single 3440×1440 display; the zone skeleton (`variables.inc`) adapts to other layouts (the forest/deep split rides your screen's midpoint).

**Themes:** hot-switchable at a click — the worker mascot on the Primary card cycles palettes (backup, icon re-tint, rollback — all automatic). Pine Mist · Night, Neon Abyss, Glacial Drift and Obsidian Ember ship in the set.

## The widgets (sources live under `Watershed/` — folder name kept for Rainmeter config-path stability)

| Widget | What it does |
|---|---|
| **Primary** | AI-workspace launcher + LUMEN load ring, CPU/RAM/NET stats, uptime, disk, mascot (click = cycle theme) |
| **Secondary** | Your browser as the twin card — same geometry, same pulse |
| **Clock** | Time, date and live weather (Open-Meteo, no API key) — the seconds readout glows with LUMEN = LOAD |
| **Art** | Spotify: album art, transport, progress — and when the track has one, the **Canvas video plays right in the widget** (see pipeline below) |
| **Agenda** | Sapline: one horizontal strand — done events dim to the left, next event brightest, NOW marker slides forward. Click-and-type inline; supports dates (`10/27`, `+3`, `tomorrow`, times) |
| **Weather** | Standalone Open-Meteo card: current temp + condition, today's high/low, 3-day forecast row — right-click to change location |
| **System** | Three realtime dial gauges: CPU / RAM / DISK |
| **Core-Ember / Core-Glem** | Edge orbs (legacy twin-core slots, names kept for config-path stability): live NETWORK state + speeds / VPN tunnel state |
| **Live** | Ambient layer: fireflies in the forest, flow streaks at the crest, plankton in the deep, one traveling pulse — all driven by system load |
| **Wave** | 128-band realtime audio waveform across the full desktop |
| **Load** | Hidden hub: smooths CPU/RAM into the LUMEN level and broadcasts it to every skin every second |
| **Comms** | Mail / drive / folder rows + quick-launch links |

## Setup

1. **Requirements:** [Rainmeter](https://www.rainmeter.net) 4.5+, plugins **WebNowPlaying (Redux)**, **WebView2** (NSTechBytes), **RunCommand**, **AudioLevel**; fonts Rajdhani + Chakra Petch. Optional: [Spicetify](https://spicetify.app) for Canvas videos.
2. **Copy `@Resources/machine.example.inc` → `@Resources/machine.inc`** and edit it: your Python path (`pythonw.exe`), your program launch paths (primary workspace, browser, Spotify, VPN), and your weather location (lat/lon/label — right-clicking the Clock or Weather card opens this file). Without `machine.inc` the suite still renders, but launch buttons, the theme switcher and the weather location won't be configured.
3. Load the skins from `Watershed\`, drag them home. Positions persist in `Rainmeter.ini`.

## Spotify Canvas pipeline (`@Resources/Canvas`, `@Resources/Scripts/canvas-bridge.*`)

```
Spicetify extension (canvas-bridge.js)          Rainmeter
  resolves track canvas ──POST──▶ canvas-bridge.py ──▶ canvas-state.json
  (metadata or protobuf                          (127.0.0.1:8795)     │
   canvaz-cache/v0/canvases)                          │               ▼
                              stage.html (WebView2 in the Art widget) ◀── CanvasWatch.lua
```

- The extension resolves the canvas via track metadata or a hand-rolled protobuf request to `spclient /canvaz-cache/v0/canvases`, and pushes the playable URL to the local bridge.
- The Art widget's WebView2 stage polls the bridge, crossfades videos, click = play/pause.
- No canvas for a track (many have none)? The big album cover shows instead — that's correct behavior.
- Requires: `canvas-bridge.js` in Spicetify's Extensions + `spicetify config extensions canvas-bridge.js && spicetify apply`.

### Two upstream gotchas (the repo carries patches for both)

- **WebNowPlaying v3 ships debug-built DLLs** → error 126 on machines without Visual Studio ([upstream issue #40](https://github.com/keifufu/WebNowPlaying-Rainmeter/issues/40)). `Tools/wnp-release-patch.py` rewrites the import table to release-CRT equivalents and can be re-run on any future debug-built release.
- **`webnowplaying.js` waits forever on `Spicetify.Platform.LibraryAPI`**, which current Spotify clients no longer expose — the extension silently never connects. The repo ships a patched copy at `@Resources/Scripts/webnowplaying.js`; copy it into Spicetify's `Extensions` folder (details in `PROJECT-BOOKMARK.md` fact 48).

## Theming

Palettes live in `@Resources/Themes/palettes.json` — adding a theme is one JSON entry; the mascot click-cycle picks it up automatically. `theme-switch.py` backs up, verifies and rolls back on failure; `tint-icons.py` re-tints every icon per palette. Will roll some more themes out soon. 

## Repo layout

```
Watershed/            the suite (one skin per folder — this Rainmeter build
                      enforces one active skin per config)
Comms/                communications widget (mail / drive / quick links)
@Resources/           shared theme, scripts, icons, canvas pipeline
Design/               final desktop plates + brand assets
PROJECT-BOOKMARK.md   project state & hard-won technical facts — start here
```

## Notes

- Runtime state (agenda CSV, canvas logs) lives in `@Resources/Data/` and is **not** tracked.
- Machine-local values (launch paths, python, weather location) live in `@Resources/machine.inc` — gitignored, never committed.
- `@Resources/Scripts/tint-icons.py` re-tints all icon assets after a palette switch — run it if you change the theme.
- Design/engineering notes live in [PROJECT-BOOKMARK.md](PROJECT-BOOKMARK.md).
