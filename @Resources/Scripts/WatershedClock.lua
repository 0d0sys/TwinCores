-- WatershedClock.lua - logic for the Clock skin (time / date / weather).
-- Time strings are composed here so leading zeros can be trimmed and
-- the seconds/meridian readout can hug the big time's right edge.
-- Weather arrives via WebParser (Open-Meteo, no API key); the WMO
-- weather_code number is mapped to a short ASCII label plus a themed
-- color: clear = Accent, rain/storm = Accent2, snow = pale TextC,
-- cloud/fog = DimC. Pure ASCII on purpose (encoding-safe).

-- WMO weather interpretation codes -> { label, color group }
local COND = {
  [0]  = { 'CLEAR',           'clear' },
  [1]  = { 'MOSTLY CLEAR',    'clear' },
  [2]  = { 'PARTLY CLOUDY',   'cloud' },
  [3]  = { 'OVERCAST',        'cloud' },
  [45] = { 'FOG',             'fog'   },
  [48] = { 'FOG',             'fog'   },
  [51] = { 'LIGHT DRIZZLE',   'rain'  },
  [53] = { 'DRIZZLE',         'rain'  },
  [55] = { 'HEAVY DRIZZLE',   'rain'  },
  [56] = { 'FREEZING DRIZZLE','rain'  },
  [57] = { 'FREEZING DRIZZLE','rain'  },
  [61] = { 'LIGHT RAIN',      'rain'  },
  [63] = { 'RAIN',            'rain'  },
  [65] = { 'HEAVY RAIN',      'rain'  },
  [66] = { 'FREEZING RAIN',   'rain'  },
  [67] = { 'FREEZING RAIN',   'rain'  },
  [71] = { 'LIGHT SNOW',      'snow'  },
  [73] = { 'SNOW',            'snow'  },
  [75] = { 'HEAVY SNOW',      'snow'  },
  [77] = { 'SNOW GRAINS',     'snow'  },
  [80] = { 'LIGHT SHOWERS',   'rain'  },
  [81] = { 'SHOWERS',         'rain'  },
  [82] = { 'HEAVY SHOWERS',   'rain'  },
  [85] = { 'SNOW SHOWERS',    'snow'  },
  [86] = { 'SNOW SHOWERS',    'snow'  },
  [95] = { 'THUNDERSTORM',    'storm' },
  [96] = { 'STORM + HAIL',    'storm' },
  [99] = { 'STORM + HAIL',    'storm' },
}

-- color group -> { FontColor, FontSize } for the condition line
local GROUP = {
  clear = { '#Accent#', 220 },
  cloud = { '#DimC#',   205 },
  fog   = { '#DimC#',   205 },
  rain  = { '#Accent2#',225 },
  snow  = { '#TextC#',  225 },
  storm = { '#Accent2#',255 },
}

local lastTime = ''
local wasDown = false

local function str(name)
  local m = SKIN:GetMeasure(name)
  if not m then return nil end
  local s = m:GetStringValue()
  if s == nil or s == '' or s == '-1' then return nil end
  return s
end

local function setText(section, option, value)
  SKIN:Bang('!SetOption', section, option, value)
  SKIN:Bang('!UpdateMeter', section)
end

-- called by OnErrorAction on the WebParser parent measure
function WeatherDown()
  wasDown = true
  setText('WeatherTemp', 'Text', '- -')
  setText('WeatherCond', 'Text', 'WEATHER OFFLINE')
  setText('WeatherCond', 'FontColor', '#DimC#,180')
  SKIN:Bang('!Redraw')
end

function Initialize()
  lastTime = ''
  wasDown = false
end

function Update()
  -- --- time ---
  local t = os.date('%I:%M'):gsub('^0', '')
  if t ~= lastTime then
    lastTime = t
    setText('TimeMain', 'Text', t)
    -- hug the seconds readout to the time's right edge
    -- (Round 15: time is card-centered, so the hug anchors on the axis)
    local m = SKIN:GetMeter('TimeMain')
    local w = (m and m:GetW()) or 0
    if w < 60 then w = 180 end
    local cw = tonumber(SKIN:GetVariable('ClockW')) or 510
    setText('TimeSec', 'X', tostring(cw / 2 + w / 2 + 15))
  end
  setText('TimeSec', 'Text', os.date('%S') .. ' ' .. os.date('%p'))

  -- --- date ---
  setText('DateLine', 'Text', os.date('%A, %B %d'):upper())

  -- --- weather ---
  local temp = str('MTemp')
  local code = str('MCode')
  local isDay = str('MDay')
  local hi = str('MHi')
  local lo = str('MLo')

  if temp and code then
    wasDown = false
    local info = COND[tonumber(code)] or { 'UNKNOWN', 'cloud' }
    local label = info[1]
    -- clear skies read differently after dark
    if info[2] == 'clear' and isDay == '0' then label = 'CLEAR NIGHT' end

    setText('WeatherTemp', 'Text', string.format('%.0fF', tonumber(temp) or 0))
    setText('WeatherCond', 'Text', label)
    local g = GROUP[info[2]] or GROUP.cloud
    setText('WeatherCond', 'FontColor', g[1] .. ',' .. g[2])

    local f = function(v) return string.format('%.0f', tonumber(v) or 0) end
    setText('WeatherHiLo', 'Text', 'H ' .. f(hi) .. ' / L ' .. f(lo))
  elseif not wasDown then
    -- parser children not ready yet (first load); keep the quiet state
    setText('WeatherCond', 'Text', 'WATCHING THE SKY')
  end

  SKIN:Bang('!Redraw')
  return 0
end
