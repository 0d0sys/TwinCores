-- CanvasWatch.lua - polls the local canvas bridge (canvas-bridge.py,
-- port 8795) and toggles the Art panel between the video stage
-- (WebView2 measure) and the album-cover fallback.
-- Poll cadence ~4 s; staleness guard per bookmark fact 31.
-- Round 15: WNP stale-state auto-heal (bookmark fact 32): if a cached
-- track title exists but the WNP player connection reports dead
-- (Status=0) for STALE_AFTER seconds, refresh the Art skin to
-- re-init the plugin measures. Cooldown + attempt cap persist across
-- the refresh itself via @Resources/Data/wnp-heal.txt.

local pollEvery = 4
local tick = 0
local pending = false
local pendingAt = 0
local lastState = -1

-- auto-heal config
local STALE_AFTER = 10      -- seconds of title-but-no-player before healing
local COOLDOWN = 120        -- min seconds between heal attempts
local MAX_HEALS = 3         -- attempts before waving the flag
local HEAL_WINDOW = 1800    -- attempts reset after 30 min of health

local missRun = 0   -- consecutive empty polls while a canvas was live
local lastCover = nil  -- last cover path applied to the [Art] meter
local staleTicks = 0
local healCount = 0
local lastHeal = 0
local lastIdleText = nil

local DATA = ''  -- @Resources\Data, resolved in Initialize (SKIN:GetVariable('@')
             -- is the suite's portable way to the shared @Resources folder; the
             -- old hardcoded absolute path leaked machine details)

local function logLine(...)
  local fh = io.open(DATA .. 'canvaswatch-debug.txt', 'a')
  if fh then
    fh:write(os.date('%H:%M:%S'), ' ', ...)
    fh:write("\n")
    fh:close()
  end
end

local function readHealState()
  local fh = io.open(DATA .. 'wnp-heal.txt', 'r')
  if not fh then return 0, 0 end
  local c, t = fh:read('*n', '*n')
  fh:close()
  return c or 0, t or 0
end

local function writeHealState()
  local fh = io.open(DATA .. 'wnp-heal.txt', 'w')
  if fh then
    fh:write(healCount, ' ', lastHeal, "\n")
    fh:close()
  end
end

local function setIdleText(text)
  if text == lastIdleText then return end
  lastIdleText = text
  SKIN:Bang('!SetOption', 'Idle', 'Text', text)
  SKIN:Bang('!UpdateMeter', 'Idle')
  SKIN:Bang('!Redraw')
end

function Initialize()
  DATA = (SKIN:GetVariable('@') or '') .. 'Data/'
  lastState = -1
  missRun = 0
  staleTicks = 0
  healCount, lastHeal = readHealState()
  -- long stretch of health (or ancient state file) -> fresh budget
  if os.time() - lastHeal > HEAL_WINDOW then healCount = 0 end
  lastIdleText = nil
end

function Polled()
  pending = false
  local m = SKIN:GetMeasure('MeasureCanvasPoll')
  local out = m and m:GetStringValue() or ''
  local url = out:match('"url"%s*:%s*"(.-)"') or ''
  local active = (url ~= '') and 1 or 0
  -- Round 16: one failed/empty poll must not flap the panel back to
  -- album mode (a transient curl hiccup killed a playing canvas).
  -- Require 3 consecutive empty reads while the video stage is live.
  if active == 0 and lastState == 1 then
    missRun = missRun + 1
    if missRun < 3 then return end
  else
    missRun = 0
  end
  -- Round 14 debug: log ONLY flip transitions (a full per-poll dump floods the file)
  if active ~= lastState then
    local wv = SKIN:GetMeasure('MeasureWebView')
    local wvstate = wv and wv:GetValue() or -99
    logLine('FLIP active=', active, ' from=', lastState, ' webview-state=', wvstate, ' url=', url:sub(1, 60))
  end
  if active ~= lastState then
    lastState = active
    -- video stage on: hide cover fallback. off: show cover again.
    SKIN:Bang('!SetOption', 'MeasureWebView', 'Hidden', 1 - active)
    SKIN:Bang('!SetOption', 'Art', 'Hidden', active)
    SKIN:Bang('!SetOption', 'ArtFrame', 'Hidden', active)
    SKIN:Bang('!SetOption', 'Idle', 'Hidden', active)
    SKIN:Bang('!UpdateMeasure', 'MeasureWebView')
    SKIN:Bang('!UpdateMeter', 'Art')
    SKIN:Bang('!UpdateMeter', 'ArtFrame')
    SKIN:Bang('!UpdateMeter', 'Idle')
    SKIN:Bang('!Redraw')
  end
end

function Update()
  tick = tick + 1

  -- Round 16: cover fallback is driven HERE, not by MeasureName on the
  -- [Art] meter. A dead WNP plugin (SAC block) or a track with no art
  -- returns "0"; only real, existing file paths reach the meter. Idle
  -- shows the theme-neutral art-idle.png placeholder.
  local cover = SKIN:GetMeasure('MeasureCover')
  local coverPath = cover and cover:GetStringValue() or ''
  if coverPath ~= lastCover then
    lastCover = coverPath
    local ok = false
    if coverPath:match('^%a:[\\/]') then
      local fh = io.open(coverPath, 'rb')
      if fh then fh:close() ok = true end
    end
    SKIN:Bang('!SetOption', 'Art', 'ImageName',
              ok and coverPath or '#@#Icons\\art-idle.png')
    SKIN:Bang('!UpdateMeter', 'Art')
    SKIN:Bang('!Redraw')
  end

  if pending and tick - pendingAt > pollEvery + 2 then pending = false end
  if not pending and (tick == 3 or tick % pollEvery == 0) then
    pending = true
    pendingAt = tick
    SKIN:Bang('!CommandMeasure', 'MeasureCanvasPoll', 'Run')
  end

  -- --- WNP stale detection / auto-heal ---
  local title = SKIN:GetMeasure('MeasureTitle')
  local status = SKIN:GetMeasure('MeasureStatus')
  local titleStr = title and title:GetStringValue() or ''
  local statusVal = status and status:GetValue() or 0
  local mismatch = (titleStr ~= '' and statusVal == 0) and 1 or 0

  if mismatch == 0 then
    staleTicks = 0
    if statusVal > 0 and healCount > 0 then
      -- connection is healthy again: restore the full heal budget
      healCount = 0
      lastHeal = 0
      writeHealState()
    end
    setIdleText('NOTHING PLAYING')
  else
    staleTicks = staleTicks + 1
    if staleTicks >= STALE_AFTER
       and os.time() - lastHeal >= COOLDOWN
       and healCount < MAX_HEALS then
      healCount = healCount + 1
      lastHeal = os.time()
      writeHealState()
      logLine('HEAL attempt ', healCount, '/', MAX_HEALS,
              ' (title="', titleStr:sub(1, 40), '" status=0 for ', staleTicks, 's)')
      -- refresh re-inits the WNP plugin measures; Lua state reloads
      -- from wnp-heal.txt (cooldown + budget survive the refresh)
      SKIN:Bang('!Refresh')
      return
    end
    if staleTicks >= STALE_AFTER and healCount >= MAX_HEALS then
      setIdleText('WNP STALE - SEE LOG')
    end
  end
end
