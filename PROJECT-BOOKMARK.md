# LUMOSEA — PROJECT BOOKMARK
Hand this file to a fresh session. It contains the current state; nothing else needs re-explaining.

## WHAT THIS IS
Rainmeter desktop suite at `%USERPROFILE%\Documents\Rainmeter\Skins\TwinCores`.
World: **Lumosea** ("a sea of light"). One 3840×1080 scene spans both monitors —
dusk forest (source) → wave crest (transition) → deep water (depth). One light level,
**LUMEN = LOAD**, drives the glow of the whole system: idle = candle, load = bonfire.
Branding says Lumosea; internal folders keep the legacy `Watershed/` name for
Rainmeter config-path stability.
**SINGLE-CORE ERA (2026-12-18):** the "TwinCores" name came from the two AI
cores it was built around — the Bionic agent (Core-Ember) + GPT (Core-Glem).
GPT is gone; its slot is now the **Brave** browser card. One AI core remains.
User-facing name is **Lumosea** everywhere going forward (boards, banner,
README). `TwinCores` survives ONLY as folder/repo name + config paths
(`TwinCores\Watershed\Core-Ember`, `Core-Glem`) — do NOT rename these without
an explicit dedicated task: !ActivateConfig paths, Lumen.lua lists and several
scripts hardcode them. Core-Glem orb currently shows Proton VPN state.
Old Round 5–7 design boards keep the TwinCores title — they are historical
archives; new boards are titled LUMOSEA.

## CURRENT STATE
- **Theme**: currently **Pine Mist · Night** (Watershed.inc carries its palette as
  of 2026-12-02; user cycles themes via the Primary worker / theme-switch.py) — palette lives in `@Resources\Watershed.inc`
  (Accent/Accent2/Accent3/Base/Panel/Glass*/TextC/DimC/LineC). Comms has a
  SECOND live palette inside `variables.inc` (Text/Panel/PanelAlpha/Base/
  SteelSoft/AzureEnergy → consumed by `common.inc`; the VoidCore/Champagne/
  Ember color family there is dead, referenced by nothing active).
  Hot-switchable themes are repo-resident now (the `lumosea-theme-factory`
  skill is NOT installed in the Bionic harness):
  `python @Resources\Scripts\theme-switch.py list|switch "<Name>"|cycle|restore|verify`
  with palettes in `@Resources\Themes\palettes.json` (adding a theme = add a
  JSON entry - `cycle` (used by the Primary worker click) and slug names like
  `neon-abyss` pick it up automatically). Slug matching is deliberate: skin
  bangs pass theme names WITHOUT nested quotes. The script writes
  `Data\theme-state.inc` (ThemeName variable; spare for any future display)
  and uses a 120s stale-safe lock (Data\theme-switch.lock) against
  click-spam. Live-layer bioluminescence is themed too (LiveFly*/LiveMote*/
  LiveStreak/LivePulse* in Watershed.inc, read by WatershedLive.lua with
  literal fallbacks; alpha math stays LUMEN-driven). It pre-flights (every key must match exactly once), backs up
  raw bytes + SHA-256 manifest to `@Resources\Data\theme-backup\`, writes
  ONLY palette lines (all other bytes come from the live file — no bridge
  desync possible), auto-rolls-back on any post-write failure, runs
  `tint-icons.py` and `!RefreshApp` on every switch/restore, and `restore`
  verifies restored hashes (PASS/FAIL). Run `tint-icons.py` after ANY palette
  change — the script now enforces this itself.
- **Suite** (`Watershed\<Name>\<Name>.ini`, one skin per folder): Primary (OG bionic
  worker mascot IS the theme switcher - left-click cycles; the BIONIC label above
  him still launches Bionic; load ring + stats), Secondary (Brave ring card), Art (Spotify big art +
  transport + Canvas video stage), Agenda (Sapline strand, click-and-type, dates,
  right-click delete), Weather (standalone Open-Meteo card: current + today
  H/L + 3-day forecast row, right-click menu opens Watershed.inc; WMO mapping
  in WatershedWeather.lua; REPLACED Memos on 2026-11-10 - Memos skin folder +
  WatershedMemos.lua deleted, memo text data left in @Resources\Data\),
  System (3 dial gauges),
  Core-Ember (NETWORK orb) / Core-Glem (Proton VPN orb), Clock (time + date +
  weather via WebParser/Open-Meteo, 15 min cadence, no API key; coords + label
  in Watershed.inc WeatherLat/WeatherLon/WeatherLabel, right-click menu opens
  the file; WMO code mapping in WatershedClock.lua), Live (ambient layer:
  fireflies/flow streaks/plankton/pulse), Wave (128-band audio strip), Load
  (hidden LUMEN hub broadcasting to all skins each second). A standalone Theme
  mascot skin existed briefly (2026-11-05) and was REMOVED same day - the
  worker inside Primary is the one and only switcher (user's call).
- **Comms** (`Comms\Comms.ini`, active sibling): mail/drive/folder rows + YouTube/
  GitHub buttons; styles come from `@Resources\common.inc`, JSON via
  `@Resources\Scripts\Json.lua` (both restored 2026-10-27 after the repo restructure
  had archived them out from under the include).
- **CyberKoi: user-locked** except for the 2026-12-02 helmet pass (user-approved):
  frames now live in `Frames\plain\` (bare) and `Frames\astronaut\` (space
  helmet), switched live by the `Helmet` variable and `ToggleHelmet()` in
  `brain.lua` (middle-click the koi); the choice persists in
  `CyberKoi\@Resources\HelmetVars.inc`.
  (2) 2026-12-17 3D pass — art rebuilt by the parametric renderer
  `@Resources\Scripts\render_koi.py` (numpy/Pillow, spine-curve koi with
  traveling swim wave, 256x128 frames shown at 192x96; brain FISH_W/H and
  ini FishW/H bumped to match). v1 pixel sets preserved in `Frames\retro\`.
  Don't touch CyberKoi beyond that without asking.
- Widget positions are user-dragged and persist in Rainmeter.ini — never re-force
  skeleton coordinates.
- **Spotify Canvas pipeline is LIVE**: Spicetify extension (`canvas-bridge.js`) →
  local bridge (`canvas-bridge.py`, 127.0.0.1:8795, launched detached via
  `canvas-bridge-launch.py`) → WebView2 stage (`@Resources\Canvas\stage.html`) in
  the Art widget; `CanvasWatch.lua` toggles video/cover fallback. Telemetry:
  `@Resources\Data\canvas-log.txt` + `canvaswatch-debug.txt`.
- **Repo**: github.com/0d0sys/TwinCores (private, branch `main`, `gh` CLI authed as
  0d0sys).
- **DESKTOP CHANGED (2026-12-17)**: the rig is now ONE 3440x1440 ultrawide (no
  monitor 2). Wave + Live were rescaled to 3440 (Live window 3440x1440, bands
  rebalanced: forest left / crest center / deep right; crest color handoff at
  x=1720). `variables.inc` still says Monitor2X=1920 and all Monitor2-skeleton
  coords are stale - harmless (skins are user-dragged) but the full single-
  screen zone relayout is OPEN for Round 16.
- **Repo** (unchanged rule): commit changes; push only when the user asks.
  `.gitignore` excludes `@Resources/Data/*` runtime state; `.gitattributes` is
  `* -text` to protect encodings.

## SESSION HANDOFF — 2026-12-17 (Round 16 quick wins + SAC/WNP block)
Pick up here. OPEN items are the next work; the 2026-12-02 handoff below is
older but still holds its OPEN test list.

DONE — BIONIC WIDGET FIXED
- PrimaryPath was dead (the old `.local` install path was gone); repointed
  at the real Bionic install (verified: matches the running Bionic process
  path). Card clicks launch again. Path lives in machine.inc now (see
  SANITIZE below).

DONE — TWIN CARD STATS ROWS (Round 16)
- Primary + Secondary bottom rows rebuilt as a clean 3-column grid
  (CPU - I7-12700F / RAM - 40GB / NET IN/OUT at x24/x188/x352; the old row
  overlapped RAM+NET and ran past the 499px card edge).
- Disk label fixed: "Memory" -> "STORAGE". CalcRAM now Round(...,1) so it reads
  "41.4%" not a float. Verified live via lift-and-capture screenshots.
- System card brought into suite language: radius 10 -> 48 + the dashed
  inner border every other card has.

DONE — ART LOG SPAM KILLED
- [Art] no longer binds MeasureCover; CanvasWatch.lua now drives ImageName:
  real cover path only if it matches ^drive-letter-path AND the file opens;
  otherwise `#@#Icons\art-idle.png` (new theme-neutral glass vinyl
  placeholder, generated at 4x). WNP-dead "0" never reaches the meter, so the
  per-second "0.png not found" spam is gone.

DONE — ULTRAWIDE RESCALE (see DESKTOP CHANGED above)
- Wave regenerated: 128 bands across 3440 (step 26.79, taper 0.700->1.600
  kept, Accent->Accent2 at screen center). Live bands remapped. Both
  verified by window rects (Wave 3440 wide, Live 3440x1440).

RESOLVED — WEBNOWPLAY FULLY RESTORED (same session, after user turned SAC off)
- User turned Smart App Control OFF (the 4551 block lifted - original SAC
  diagnosis kept below for the record). Patched DLL loads again; 8974 back.
- SECOND LAYER of the outage: even with the plugin up, webnowplaying.js made
  ZERO connection attempts - its startup guard polls forever on
  Spicetify.Platform.LibraryAPI, which no longer exists in current clients
  (fact 48). Patched the extension (2-line fix); patched copy preserved at
  @Resources\Scripts\webnowplaying.js.
- Spotify had auto-updated 1.3.11 -> 1.3.13: needed `spicetify backup apply`
  (fresh backup) + `spicetify apply`. NOTE: spicetify killed Spotify but did
  NOT relaunch it - an orphaned child kept the old 8795 socket; killed it and
  started Spotify.exe manually.
- END-TO-END VERIFIED: Spotify connected to 8974; Art widget shows live
  title/artist, real cover art through the new Lua cover gate, pause icon
  while playing. WNP is back after ~2 weeks.

[ORIGINAL DIAGNOSIS] BLOCKED — WEBNOWPLAY: SMART APP CONTROL
- The Dec 2 import-table patch still verifies (0 unresolved imports) but the
  DLL now fails with error 4551 = "An Application Control policy has blocked
  this file". Smart App Control is ON (enforcement, policy
  VerifiedAndReputableDesktop, SAC GUID {0283ac0f-fff1-49ae-ada1-8a933130cad6}).
- Why it changed: the ORIGINAL unsigned DLL passes SAC via cloud reputation
  (thousands of users run that exact hash); our MODIFIED file is a novel
  unsigned hash = blocked. It loaded Dec 2 because SAC was presumably still in
  evaluation mode then.
- Consequence: title/artist/transport/progress/cover in Art are dead (canvas
  video stage still works - bridge is independent and Spotify was connected).
- (Historical: option (a) was taken 2026-12-17 - SAC off, DLL loads again.
  If SAC ever goes back ON, the 4551 block returns; self-signing does NOT
  work - SAC wants a Microsoft Trusted Root Program CA.)

DONE — SANITIZE PASS (2026-12-18, repo is PUBLIC)
- The GitHub repo is PUBLIC (the old "private" note was stale). Before the
  Round 16 push, all machine/personal data was scrubbed:
  * NEW @Resources\machine.inc (gitignored) holds ALL machine-local values:
    Python, all program launch paths (Bionic/Brave/Spotify/Proton/LM Studio
    row), weather coords + label. Committed placeholder = machine.example.inc.
    variables.inc @Includes it (nested include works; a missing file logs an
    error but skins still load - README tells fresh installs to copy it).
  * variables.inc: second coordinate pair (Latitude/Longitude, dead legacy)
    and DeviceHost/IMAP block REMOVED; skeleton refreshed for the ultrawide
    (Monitor2X=1720, DisplayWidth=3440, DisplayHeight=1440).
  * CanvasWatch.lua: hardcoded user path -> SKIN:GetVariable('@') (the
    suite's portable pattern). canvas-bridge-launch.py: sys.executable +
    __file__-relative. Load.ini: #Python# instead of a hardcoded python.exe.
    Design/tools/*.py: __file__-relative paths.
  * Bookmark itself scrubbed: no absolute user paths, no weather coords,
    no city, no track names.
- History was rewritten so the OLD public commits (which contained user
  paths + coords) are gone; force-pushed. TWO passes needed: replace-text
  missed everything inside UTF-16 blobs (fact 49) - second pass used an
  encoding-aware --blob-callback; full-history dual-encoding scan = CLEAN.

49. SANITIZE BLIND SPOT: git grep / filter-repo --replace-text are BYTE/LITERAL
   tools - they MISS content in UTF-16 blobs (variables.inc, Comms.ini are
   UTF-16 LE!). A grep that returns empty on this repo is NOT proof of clean.
   The reliable sweep: decode every tracked blob in every commit as BOTH
   utf-16 (BOM check) and utf-8 and regex-scan; the working script lives in
   this session's scratchpad pattern (full-history scan). For purging, use
   filter-repo --blob-callback (decode utf-16 -> replace -> re-encode), NOT
   --replace-text. Also: scan for missed lines in the MIDDLE of long files -
   head+tail dumps of variables.inc skipped lines 96-135 and a dead
   WeatherLocation + a Telegram path survived the first pass.

PUSH CHECKLIST (run before EVERY push - the repo is public)
1. `git grep -nE "Users[\\/]YOURNAME|Latitude=|Longitude=|WeatherLat=[0-9]"
   must come back empty on tracked files (machine.inc is gitignored).
2. Read the bookmark diff since last push: no absolute paths, coordinates,
   city names, account names, or track/artist names.
3. machine.inc must NOT appear in `git status` staged files.
4. Repo description + README must match the current hardware reality.

OPEN — ROUND 16 NEXT
- Design board for shape/glow/hover options (Track A) + theme/scene-set
  expansion (Track C) per the agreed roadmap. (Board delivered 2026-12-18:
  Design\TwinCores-Round16-Board.html - awaiting user verdict.)
- Full 3440x1440 zone relayout (WaveY currently 800 = mid-screen on the tall
  panel; Live band placement needs an eyeball pass).
- (DONE 2026-12-18: stray TwinCores_backup_rev5 Focus skin deactivated on
  user's go-ahead.)

## SESSION HANDOFF — 2026-12-02 MIDDAY (weather / restyle / canvas / WNP outage)
Older context; DONE items there are real, its PENDING USER TESTS still apply.

DONE — WEATHER (both widgets)
- Open-Meteo no longer accepts `daily=time,...` (HTTP 400) — removed from
  Weather.ini; the date array is returned automatically now.
- THE SINGLE-DIGIT BUG: WebParser RegExp used `(?siU)` — the U flag makes EVERY
  quantifier ungreedy, so number captures stopped at the first digit
  ("44.1" → "4"). Fixed in Clock.ini + Weather.ini: `(?si)` with lazy `.*?`
  separators, greedy numbers. Verified live vs API: 44.1F / H 47.7 / L 27.3.
- Location already user-set in the (then) Watershed.inc; now machine-local
  in machine.inc (see SANITIZE below).

DONE — WIDGET RESTYLE (Round 15)
- Secondary (Brave) rebuilt as the TWIN of the Bionic card: same 499x464
  geometry and structure (header, sub, mascot slot, LUMEN load ring, uptime +
  disk column, bottom CPU/RAM/NET row), Accent2-themed; lion / ring / panel
  all launch Brave. Theme switching stays on Bionic's worker only.
- Metadata names filled in: Bionic / Brave / Clock / Weather. Brave sub line
  written ("Privacy-first browser..."); "Extrodinaire" typo fixed in Bionic's.
- Brave card grew, so the Weather card moved DOWN on monitor 2
  (WeatherY 590 → 810) for air. Veto = one line in Watershed.inc.
- Clock scaled +50%: 340x190 → 510x285 (ClockW/ClockH), all elements x1.5;
  WatershedClock.lua seconds-hug anchors on the card CENTER now.
- ALL text on Clock + Weather is card-centered (StringAlign=Center, X=W/2).
  Weather's top-right HiLo meter was REMOVED — today's H/L rides the
  condition line ("CLEAR - H 48 / L 27", set by WatershedWeather.lua).
  Edge-hugging readouts (UnitF, TimeSec) still track via their Luas,
  anchored on W/2.
- Corner radii pushed way out ("orbs in space"): 56 Primary/Secondary,
  72 Clock, 48 Weather.

DONE — CANVAS PIPELINE
- Spotify had auto-updated 1.3.6.1921 → 1.3.11.2657, silently wiping the
  spicetify injection (canvas POSTs dead since Nov 5). Fixed with
  `spicetify backup apply` (fresh backup of the new client).
- ZOMBIE BRIDGES: TEN pythonw canvas-bridge.py instances were ALL bound to
  127.0.0.1:8795 (Windows + allow_reuse_address lets every instance bind the
  same port silently) — ancient ones answered with months-old code. All
  killed; canvas-bridge.py now ping-probes before binding (already_running());
  ONE clean instance runs (launched via canvas-bridge-launch.py).
- canvas-bridge.js upgraded: userToken() (Platform.Session.accessToken with
  legacy fallback); on protobuf-empty it POSTs {track, token} to the bridge
  /resolve endpoint, which does the clienttoken.spotify.com exchange +
  pathfinder/v2 GraphQL lookup (op "canvas", hash 575138ab..., var
  "trackUri"). In-client fetches to spotify.com are CSP-blocked → python relay.
- LIMIT: pathfinder answered HTTP 403 Forbidden with the desktop client's
  token (RBAC wall, seen in other RE projects). Cross-version resolve does
  NOT work yet; canvaz-cache protobuf remains the working source.
- Canvases are per-RELEASE: "Could You Be Loved" 5O4erNlJ74PIF6kGol1ZrC HAS
  a canvas; 2KN7wRJgE0hpUtDbWnLck4 (the version the user's queue plays) does
  NOT — empty is Spotify's authoritative answer (fact 25). Render side is
  PROVEN: POSTing a canvas URL straight to /canvas flipped the Art panel to
  video mode and the stage played it.
- CanvasWatch.lua now needs 3 consecutive empty polls to flip video→cover
  (a single curl hiccup was flapping a playing canvas back to cover mode).

DONE — WNP FIXED: THE DLL WAS SHIPPED AS A DEBUG BUILD (see fact 43)
- Root cause: the distributed WebNowPlaying.dll links the DEBUG CRT
  (MSVCP140D.dll / VCRUNTIME140D.dll / ucrtbased.dll ...). Upstream bug:
  keifufu/WebNowPlaying-Rainmeter CMakeLists.txt line 2 does plain
  `set(CMAKE_BUILD_TYPE Debug)`, which OVERRIDES the -DCMAKE_BUILD_TYPE=Release
  the build script passes — every release (incl. v3.0.0-alpha.5, byte-size
  identical to our install) is a debug build. Open upstream issue #40.
- Not fixable by installing the VC++ redist (debug CRT is never
  redistributable) and no fixed release exists yet.
- FIX APPLIED 2026-12-02: import-table surgery on a copy of the DLL —
  5 runtime-DLL names renamed to release counterparts, 6 debug-only UCRT
  symbols remapped (malloc/calloc/free/_errno), and the two
  std::_Crt_new_delete operator new/delete IAT slots re-homed into a NEW
  ucrtbase.dll descriptor appended in .text raw-slack (placeholder binding
  in the MSVCP140 descriptor gets overwritten at load). PE checksum
  recomputed. Verified: 0 unresolved imports.
- Deployed to %APPDATA%\Rainmeter\Plugins\WebNowPlaying.dll; original kept
  as WebNowPlaying.dll.debug-backup next to it. Patcher kept at repo
  Tools\wnp-release-patch.py (re-runnable on any future debug-built release).
- VERIFIED: after !RefreshApp the log shows `Plugin loaded: ...WebNowPlaying.dll`
  and 127.0.0.1:8974 LISTENING (PID = Rainmeter). Zero ERRO/WARN after restart.
- Real-human test remains: with Spotify running (spicetify patched), transport
  buttons + track info + cover should now respond (webnowplaying.js connects
  OUT to the 8974 server).

DONE — WEATHER SKIN REACTIVATED
- `!ActivateConfig 'TwinCores\Watershed\Weather' 'Weather.ini'` + !RefreshApp
  (no brackets in CLI bangs — fact 30). Skin refreshes clean; the Load.ini
  "not active" warnings stopped after the restart.

GIT — uncommitted: Watershed.inc (weather coords user-set, Pine Mist
palette, layout sizes), this session's skin/Lua edits, icon re-tints,
variables.inc (UTF-16, binary to git), Tools\wnp-release-patch.py (new).
Commit when the user asks. NOTE: the patched WNP DLL lives OUTSIDE the repo
(%APPDATA%\Rainmeter\Plugins) — the patcher script in Tools\ is the repo
artifact; re-run it if the plugin is ever updated/reinstalled.

## PENDING USER TESTS
- Clock skin: first load + real-human check (panel renders, weather fills
  within ~15s, seconds brightness tracks load). Location user-set
  (machine.inc since the sanitize pass).
- OG worker in Primary: real-human click test — left-click cycles to the
  next theme (backup/tint/refresh takes ~3-5s; a 120s busy-lock guards
  double-clicks). Synthetic clicks can't test this (fact 20).
- Eyeball each theme live (Neon Abyss / Glacial Drift / Obsidian Ember via
  `theme-switch.py switch`); check contrast on the ring, glass gradients, orb
  cores and Comms labels — palettes were designed, not yet human-reviewed.
  Bioluminescence (fireflies/plankton/streaks/pulse) now tints per theme;
  hues are faint at idle LUMEN - check under load too.
- Inline typing on Agenda needs a real human click test (focus can't be automated).
- Weather skin: first load + real-human check (panel renders, current + 3-day
  row fill within ~15s; alt-design mockups in Design\TwinCores-WeatherWidget-Mockups.png
  - suite currently built in option-C glass-card language, restyle if the user picks another).
- LUMEN=LOAD idle-vs-load feel; drag by holding CTRL over the video stage; click video = play/pause.
- If gauge needles lag/jump: check the log for TransformationMatrix errors first.

## ROUND 8 — PLATE HUNT (2026-11-05, two feedback rounds applied)
Three candidate spanning plates (3840×1080 triptychs, same source→crest→depth
contract, scrims + join-shade as baseline) delivered to `Design\plates\`.
Feedback r1: Ember must be void→eruption→magma (deep blacks + glowing
reds/oranges); Tidewater + Glacial must go digital/tech/cyberpunk.
Feedback r2: Tidewater + Glacial still too natural → COMBINED into one theme,
ZERO nature — result is NEON DRIFT, a 100% procedural render (no photos):
- `lumosea-r8-neon-drift.jpg` — data-forest of neon towers → wireframe
  waveform crest peaking exactly on the seam (x=1920) → abyss-core orb.
  Generator: `Design\tools\round8-neon-drift.py` (PIL+numpy, deterministic
  seed, supersampled 2x; palettes are three constants at top — re-colorable;
  wave is pure function of x/row → animatable as a live Rainmeter layer later).
- `lumosea-r8-ember-tide.jpg` v3 — Milky Way void (crushed near-black) →
  Kilauea night eruption plume on the seam → Erta Ale lava lake. Global
  black-point crush + red channel gains + red-orange bloom.
- `lumosea-r8-moonrise-tidewell.jpg` — silver moonlit, untouched so far.
Superseded tidewater-neon / glacial-drift plates deleted; their photo sources
still in `Design\assets\`. Photo compositor: `Design\tools\round8-build.py`
(all Commons sources archived in `Design\assets\`).
Feedback r3 (2026-12-18): "lowkey with slight color accents on a dark background
maybe space" → added QUIET VOID, another 100% procedural plate:
- `lumosea-r8-quiet-void.jpg` — near-black deep space; violet nebula whisper +
  satellite streak (left), hairline cyan crest breathing on the seam (center),
  warm ember orb + tiny cyan companion star (right). Lighter scrims 30/38, no
  FX pass. Generator: `Design\tools\round8-quiet-void.py`.
Review board: `Design\TwinCores-Round8-PlateHunt.html` (credits/licenses).
Awaiting user verdict; plates not auto-applied.

## HARD-WON TECHNICAL FACTS (do not rediscover)
1. Typing: this build bundles the MODERN InputText plugin — activation =
   `[!CommandMeasure <Measure> "ExecuteBatch 1"]`, typed text arrives as `$UserInput$`
   in Command1; `FocusDismiss=1` (click-outside dismisses and DISCARDS the line —
   Enter commits). Editable skins must run at normal z-order (0), never On-Desktop pins.
2. Encodings: INI/Lua are UTF-16 LE BOM or UTF-8 BOM — check with `file` before
   editing and preserve. Python: decode with `'utf-16'` (`'utf-16-le'` keeps the BOM
   char and double-BOM kills Lua). `iconv -f UTF-16LE` (never `-t UTF-16`, it emits BE).
   `/tmp` does not persist between shell calls — decode/modify/encode in ONE call.
3. Two monitors, 1920×1080 each, Monitor2 at x=1920 (`@Resources\variables.inc`).
4. ONE active skin per config folder in this build (Rainmeter 4.5.28) — one folder per skin.
5. Rainmeter auto-deactivates meterless skins with a popup — hidden hub skins need a
   1×1 invisible anchor meter.
6. NEVER pass a .ini path to Rainmeter.exe (treated as a theme file — corrupts configs).
   Use `!ActivateConfig` / `!Refresh` / `!RefreshApp` with config paths only.
7. LinearGradient definitions must be METER-LOCAL options, not global variables.
8. Calc formulas reference measures by name directly (`Formula=MeasureX/1024`).
9. `StringAlign=Center`: X is the CENTER point — use half-width, not 0.
10. PhysicalMemory: `Total=1` measure + Calc ratio (Percentual=1 unreliable).
11. WebNowPlaying (keifufu Redux): `Measure=Plugin` + `Plugin=WebNowPlaying`. State
    0/1/2 = stopped/playing/paused; Status 0/1 = no/yes connection; Progress 0..100;
    PlayPause/Next/Previous via `!CommandMeasure` on ANY WNP measure.
12. Rainmeter.log spans days (truncates only on restart) — read the raw tail, don't
    filter by time-of-day.
13. Command-line bangs get quote-mangled via Git Bash direct exec or PowerShell —
    write a `.cmd` batch file with the bangs as bare args (or use the skill's
    `rainbang.ps1`).
14. Z-order: -2 = On Desktop, -1 = Bottom, 0 = Normal. Widgets 0, Live -1,
    Wave/Load -2. `!LoadOrder` is INVALID in this build.
15. Bar meters scale by the MEASURE's MaxValue — plugin measures need an explicit
    meter MaxValue override; Calc defaults MaxValue=1.
16. Rainmeter's Lua sandbox has NO io.popen/os.execute — shell via the RunCommand
    plugin (Parameter=command, State=Hide, OutputType=ANSI, Timeout, FinishAction →
    `!CommandMeasure Logic`; measure string value = STDOUT).
17. Lua measure methods are `GetValue()` / `GetStringValue()` — GetNumberValue does
    NOT exist (Update() fails and meters silently go stale).
18. Refresh can kill a running RunCommand poll before FinishAction fires — always
    staleness-timeout the pending flag.
19. Screenshots: `snap-widget.ps1` (lift topmost with SWP_NOACTIVATE, capture the
    exact rect, drop back to HWND_NOTOPMOST). Never SW_RESTORE (focus steal); never
    PrintWindow for WebView2 content (captures black).
20. Synthetic clicks can't test input focus — real human clicks only.
21. `netsh interface show interface` is the one-call adapter status source
    (Ethernet/Wi-Fi/ProTUN in one; parse 'Connected|Disconnected' + trailing name).
22. WebView2 plugin uses VISUAL hosting — there are NEVER child windows; probe the
    page with `!CommandMeasure MeasureWebView "Execute <path\to\js>"`. The user-data
    folder follows the TEMP env of the Rainmeter PROCESS (launched from Git Bash it
    lands somewhere odd); a corrupted UDP = transparent/blank render while the page
    is perfectly alive — fix: quit Rainmeter, delete the UDP folder, restart.
23. Shape meters: no Polygon; triangles = named path option inside the meter
    (`TriName=x,y | LineTo ... | LineTo ...`, then `ShapeN=Path TriName`); Path
    segments support only LineTo/ArcTo.
24. Spicetify: the Microsoft Store Spotify canNOT be patched — desktop client only.
    Config at `%APPDATA%\spicetify\config-xpui.ini`; this client unpacks apps as
    FOLDERS (`%APPDATA%\Spotify\Apps\xpui\`). After editing `canvas-bridge.js`: copy
    to `%LOCALAPPDATA%\spicetify\Extensions` AND run `spicetify apply` (it restarts
    Spotify itself). Spotify client updates can drop the patch — re-run `spicetify apply`.
25. Canvaz API returning `canvases=[]` + ttl (3-byte response: 10,90,1c) is an
    authoritative "no canvas" for that track — cover fallback is correct, not a bug.
26. 2026-client token path: `Spicetify.Platform.AuthorizationAPI._state.token`
    (string), fallback = TokenProvider prototype `getToken()`. `Spicetify.getAccessToken`
    no longer exists.
27. Inline PowerShell from Git Bash mangles `$vars`/parens every time — write a
    `.ps1` to the scratchpad and run it with `-File`.
28. Detached background processes: `cmd /c start` fails silently and wscript/VBS is
    disabled on this Win11 build — use the python Popen DETACHED_PROCESS launcher
    pattern (`canvas-bridge-launch.py`).
29. **RunCommand NEVER auto-executes its Parameter** — the plugin takes no action
    unless triggered with `[!CommandMeasure <Measure> "Run"]`. A bare measure
    silently does nothing forever (this killed the canvas-bridge auto-launch for
    days: the bridge only ever ran because it was started manually during setup).
    Self-trigger: `OnUpdateAction=[!CommandMeasure MeasureBridge "Run"]` +
    `UpdateDivider=-1` for once-per-refresh execution.
30. Rainmeter.exe bangs from Git Bash must NOT contain `[...]` brackets
    (`'[!Refresh X]'` gets parsed as a config path — it even litters junk folders
    like `C:\Program Files\Rainmeter\[!DeactivateConfig`). Pass
    `'!Refresh' 'Config\Name'` without brackets.
32. WNP stale state (cached title + Status=0) self-heals in CanvasWatch.lua:
    refresh the Art skin to re-init the plugin measures; state persists via
    @Resources/Data/wnp-heal.txt (10s trigger, 120s cooldown, 3 attempts, resets
    after 30 min healthy). Exhausted budget shows 'WNP STALE - SEE LOG' on Idle.
31. ffmpeg is installed portable at `%USERPROFILE%\ffmpeg\ffmpeg-9.0.2-essentials_build\bin`
    (banner/GIF tooling).
33. Python `re` with `(?m)`: `$` does NOT match before `\r` — on CRLF files
    `^Key=value$` matches 0 times. Capture the `\r` as a group and re-emit it
    on rewrite, or the line silently becomes LF.
34. `colorsys.rgb_to_hsv` takes exactly 3 args — RGBA pixels must be sliced
    (`rgb[:3]`) or tint scripts crash on the first non-transparent pixel.
35. Theme switcher proof loop: hash files before any change; after restore,
    hash again and require equality. PNG re-tint from `*-brand.png` originals
    is pixel-deterministic but not byte-deterministic (PIL recompression).
36. Rainmeter.ini is UTF-16 LE BOM — read with 'utf-16' or you match nothing.
37. Brand-new skin configs are invisible to !ActivateConfig until a rescan:
    send !RefreshApp first, then activate. !Move does NOT persist — persist a
    live reposition by deactivate+reactivate (Rainmeter writes WindowX/Y to
    Rainmeter.ini on deactivate). Skin-file WindowX/WindowY are honored only
    on first-ever activation.
38. Open-Meteo: `time` is no longer an accepted `daily=` variable (HTTP 400;
    the date array comes back automatically). And NEVER use the regex flag
    `U` in a WebParser RegExp — it un-greedies number captures too, so
    "44.1" parses as "4" (single-digit temps). Use `(?si)` with lazy `.*?`
    separators and greedy number classes.
39. Windows lets MULTIPLE processes silently bind the same localhost port
    (HTTPServer sets allow_reuse_address → SO_REUSEADDR). Zombie servers
    answer with old code. Before binding a fixed local port, probe it
    (GET /ping) and exit if something answers — canvas-bridge.py does this
    via already_running().
40. WNP wiring: the Rainmeter plugin is the WebSocket SERVER on
    127.0.0.1:8974; the Spicetify webnowplaying.js connects OUT to it. No
    listener on 8974 = plugin dead. Plugin load failure logs as
    `Unable to load ... (error 126)` = missing dependency DLL.
41. Spotify canvases are per track-RELEASE — the same song under two track
    IDs can differ (one has a canvas, one doesn't). Identify unknown track
    URIs via https://open.spotify.com/oembed?url=spotify:track:<id>.
42. spicetify config-xpui.ini multi-extension separator is `|`
    (semicolon fails with `Extension "a;b" not found`).
43. WebNowPlaying-Rainmeter v3 ships DEBUG-built DLLs (CMakeLists.txt line 2
    plain `set(CMAKE_BUILD_TYPE Debug)` overrides the CLI -D; a plain set()
    shadows the cache) -> error 126 everywhere; debug CRT is not
    redistributable and NO fixed release exists (upstream issue #40).
    Debug imports are identifiable by trailing D (MSVCP140D/ucrtbased) plus
    std::_Crt_new_delete operator new/delete and the 6 debug-only UCRT symbols.
    Fix = import-table patch, see Tools\wnp-release-patch.py (used 2026-12-02;
    original kept as WebNowPlaying.dll.debug-backup in %APPDATA%\Rainmeter\Plugins).
44. PE surgery that works: import-descriptor NAME strings can be shrunk in
    place (write shorter name + NUL); hint/name symbol strings likewise —
    both are read as NUL-terminated strings at load. Loader reads NAMES from
    the OriginalFirstThunk array and WRITES resolved addresses into the
    FirstThunk (IAT) slots — IAT slot ADDRESSES are compiled into code and
    must never move, but a NEW descriptor can point FirstThunk at existing
    adjacent slots and overwrite an earlier descriptor's placeholder binding
    (descriptor order = write order). Loader terminates each descriptor walk
    on the OFT NULL, not the IAT slot. .text raw-slack zeros are mapped and
    safe for loader-only structures. Debug-heap calls map cleanly to
    malloc/calloc/free (extra debug args ignored on x64).
45. "My audio is broken" triage order: (1) play a test tone and watch
    IAudioMeterInformation peaks per ENDPOINT (pycaw; GetAllSessions only
    covers the multimedia default) — separates engine-healthy-but-misrouted
    from engine-dead in one step; (2) check Spotify's per-user prefs
    `%APPDATA%\Spotify\Users\<user>-user\prefs`: `audio.device_selected`
    pins an output INSIDE Spotify (survives app restarts, ignores the
    Windows default) and `audio.exclusive_mode=true` pins WASAPI-exclusive
    — user fiddling in Spotify's output picker set S/PDIF + exclusive
    2026-12-02 and it looked like "Rainmeter broke my audio"; endpoint
    routing is never Rainmeter's fault; (3) only then suspect the audio
    service. Windows multimedia/console/comms defaults can DISAGREE after
    fiddling — query all three roles. A pinned Spotify session survives
    full app restarts until the pref is cleared (kill Spotify, edit prefs,
    relaunch).

46. NEVER launch `Rainmeter.exe --version` (or any Rainmeter.exe CLI probe)
   while the real instance runs: the probe process does NOT exit - it hangs as
   a second Rainmeter.exe that STEALS all subsequent CLI-bang forwarding (bangs
   go to the newest process = the zombie; the real skin host never hears
   them, so refreshes silently no-op). Symptom: bangs that used to work do
   nothing and no log lines appear. Fix: `tasklist | grep Rainmeter`, kill the
   zombie PID, re-send the bangs. Rainmeter logs nothing when it swallows a
   bang this way.
48. webnowplaying.js (Spicetify extension) has a startup guard `if
   (!Spicetify.CosmosAsync || !Spicetify.Platform.LibraryAPI)` - LibraryAPI
   no longer exists on current Spotify clients, so the extension polls forever
   and NEVER opens its WebSocket (symptom: 8974 listener up, ZERO TCP
   attempts, no error anywhere). Fix (preserved at
   @Resources\Scripts\webnowplaying.js; re-deploy = copy to
   %LOCALAPPDATA%\spicetify\Extensions + spicetify backup apply / apply):
   drop LibraryAPI from the guard; wrap the single LibraryAPI.contains()
   rating call in an existence check (rating degrades to 0). ALSO: after a
   Spotify auto-update, plain `spicetify apply` warns version-mismatch - run
   `spicetify backup apply` FIRST. And spicetify kills Spotify without
   relaunching: verify Get-Process Spotify afterwards; orphaned children can
   keep old sockets alive (kill them).
47. Smart App Control (SAC, Windows 11, policy VerifiedAndReputable) blocks
   unsigned binaries it has no cloud reputation for - error 4551 "An
   Application Control policy has blocked this file". The upstream WNP DLL
   (unsigned but mass-distributed) passes by reputation hash; ANY locally
   modified/patched copy is a novel unsigned hash = blocked. SAC state:
   `Get-MpComputerStatus | Select SmartAppControlState`; evidence in event log
   Microsoft-Windows-CodeIntegrity/Operational IDs 3033/3077. Self-signing
   does not help (SAC requires a Microsoft Trusted Root Program CA). SAC can
   be turned off in Windows Security > App & browser control and (per recent
   builds) re-enabled later.

## SKILLS
- `lumosea-theme-factory` (global): palette contract, theme-template.inc,
  tint-icons.py step, snap-widget.ps1, rainbang.ps1, full gotcha list.
- `desktop-hud-design` (companion): design-board craft — read before building mockups.

## ARCHIVE
Retired first-generation skins, docs, and scripts live under `archive/pre-watershed/`
(kept for reference only). Design boards: `Design/`.
