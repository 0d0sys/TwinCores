; ============================================================
; WATERSHED THEME - Pine Mist Night (locked Round 7 -> build)
; World: The Watershed - forest source | wave crest | deep
; Skeleton zones are per-monitor percentages of 1920x1080.
; All values pure ASCII on purpose (encoding-safe).
; ============================================================

[Variables]
; --- Palette: PINE MIST - NIGHT (locked winner) ---
Accent=255,138,101
Accent2=205,74,58
Accent3=212,175,108
Base=13,11,10
Panel=32,26,23
TextC=238,228,220
DimC=164,148,138
LineC=76,60,52

GlassTop=48,38,33
GlassBottom=24,19,16
GlassAlpha=184

; --- Live layer bioluminescence (theme-tinted; read by WatershedLive.lua) ---
; Fireflies = forest source, plankton = deep, streaks = the crest current,
; pulse = the traveling seed. Alpha math stays LUMEN-driven in the Lua -
; only hues are themed here.
LiveFlyCore=255,208,155
LiveFlyHalo=232,125,68
LiveMoteCore=242,165,152
LiveMoteHalo=178,78,78
LiveStreak=192,132,110
LivePulseCore=255,241,205
LivePulseHalo=255,186,105

; NOTE: gradient defs must be meter-local options (GlassFace=) in each
; panel meter - a global variable definition is not accepted as a
; LinearGradient source in this Rainmeter build.

; --- Fonts (kept from the suite) ---
HeaderFont=Rajdhani
DataFont=Chakra Petch

; --- Programs (locked: PRIMARY Bionic, SECONDARY Brave) ---
PrimaryLabel=BIONIC
PrimaryPath=C:\Users\YOU\AppData\Local\Programs\Bionic\Bionic.exe
SecondaryLabel=BRAVE
SecondaryPath=C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe
; Round 14: Store version uninstalled; official desktop client now at
; the standard %APPDATA% location (spotify: protocol may still resolve
; to the removed Store app, so launch the exe directly)
SpotifyPath=C:\Users\YOU\AppData\Roaming\Spotify\Spotify.exe
ProtonVPNPath=C:\Program Files\Proton\VPN\ProtonVPN.Launcher.exe

; --- Skeleton: monitor 1 = the source (forest / work) ---
PrimX=(#Monitor1X#+538)
PrimY=(#Monitor1Y#+259)
PrimW=499
; Round 13: dock dropped - border tightened to the stats row
PrimH=464
AgendaX=(#Monitor1X#+77)
AgendaY=(#Monitor1Y#+821)
AgendaW=1840
AgendaH=200
SysX=(#Monitor1X#+977)
SysY=(#Monitor1Y#+821)
SysW=460
SysH=290
; Core-Ember slot = NETWORK orb, Core-Glem slot = PROTON VPN orb
; (folder/config names kept for position + Lumen broadcast compat)
EmberCX=(#Monitor1X#+221)
EmberCY=(#Monitor1Y#+146)
; orb geometry (shared by both status orbs) - Round 13: back down from the
; Round 12 rescale AND recentered: the halo ring reaches OrbCX-(OrbR+23),
; and Rainmeter CLIPS anything left/top of the skin window's 0 edge, so
; CX/CY must stay >= OrbR+24 or the perimeter circles get cut off.
OrbCX=92
OrbCY=92
OrbR=64
; --- Clock: time / date / weather (Round 15: scaled +50% for a
; center-screen posting; the user drags it home, position persists) ---
ClockX=(#Monitor1X#+1240)
ClockY=(#Monitor1Y#+36)
ClockW=510
ClockH=285
; Open-Meteo has no key; set your own coordinates + label here
WeatherLat=LATITUDE
WeatherLon=LONGITUDE
WeatherLabel=Your City

; --- Skeleton: monitor 2 = the depth (secondary / art / memos) ---
SecX=(#Monitor2X#+1152)
SecY=(#Monitor2Y#+259)
; Round 15: Brave rebuilt as the twin of the Bionic card (same
; geometry, same stats, same LUMEN pulse - TwinCores). SecY stays;
; Weather moved down to y810 so the taller card has clear air.
SecW=499
SecH=464
ArtX=(#Monitor2X#+1632)
ArtY=(#Monitor2Y#+65)
; Round 13: enlarged to host the canvas/video stage (Spicetify bridge)
; stage = 308x548 (9:16) at (16,8) + title/artist/transport/progress below
ArtW=340
ArtH=666
; --- Weather: standalone Open-Meteo card (replaces Memos, 2026-11-10) ---
WeatherX=(#Monitor2X#+1037)
WeatherY=(#Monitor2Y#+810)
WeatherW=320
WeatherH=212
GlemCX=(#Monitor2X#+1430)
GlemCY=(#Monitor2Y#+124)

; --- Wave: full-width realtime audio waveform (user-drawn line) ---
WaveX=(#Monitor1X#)
WaveY=(#Monitor1Y#+800)
WaveW=3440
WaveH=180

; --- Live layer bands (Round 16: single 3440x1440 canvas) ---
; forest = left ~0-1150, crest = center ~1150-2300, deep = right ~2300-3440
FireflyX1=80
FireflyX2=1150
FireflyY1=140
FireflyY2=1250
StreakX1=1250
StreakX2=2250
StreakY1=950
StreakY2=1400
PlanktonX1=2300
PlanktonX2=3360
PlanktonY1=80
PlanktonY2=1360
PulseX1=260
PulseX2=3180
PulseY=720

; --- LUMEN = LOAD (defaults; the Load hub overrides these live) ---
Lumen=0.15
LoadPct=15
GlowA=48
GlowA2=14

; --- Shared styles ---
[WText]
FontFace=#DataFont#
FontSize=12
FontColor=#TextC#
AntiAlias=1

[WHeader]
FontFace=#HeaderFont#
FontSize=16
FontColor=#TextC#
AntiAlias=1
InlineSetting=Case | Upper
InlinePattern=.*
InlineSetting2=Weight | 600
InlinePattern2=.*

[WDim]
FontFace=#DataFont#
FontSize=9
FontColor=#DimC#,205
AntiAlias=1
InlineSetting=Case | Upper
InlinePattern=.*

[WValue]
FontFace=#DataFont#
FontSize=13
FontColor=#Accent#,235
AntiAlias=1
InlineSetting=Weight | 700
InlinePattern=.*
