-- WatershedWeather.lua - logic for the standalone Weather skin.
-- Replaces the retired Memos skin (2026-11-10). Weather arrives
-- via WebParser (Open-Meteo, no API key): current temp + condition,
-- plus a 3-day forecast row (day name / condition dot / H-L range).
-- The WMO weather_code number maps to a short ASCII label plus a
-- themed color: clear = Accent, rain/storm = Accent2, snow = pale
-- TextC, cloud/fog = DimC. Dot colors are set as variable names so
-- they follow theme hot-switches. Pure ASCII on purpose.

-- WMO weather interpretation codes -> { label, color group }
local COND = {
  [0]  = { 'CLEAR',            'clear' },
  [1]  = { 'MOSTLY CLEAR',     'clear' },
  [2]  = { 'PARTLY CLOUDY',    'cloud' },
  [3]  = { 'OVERCAST',         'cloud' },
  [45] = { 'FOG',              'fog'   },
  [48] = { 'FOG',              'fog'   },
  [51] = { 'LIGHT DRIZZLE',    'rain'  },
  [53] = { 'DRIZZLE',          'rain'  },
  [55] = { 'HEAVY DRIZZLE',    'rain'  },
  [56] = { 'FREEZING DRIZZLE', 'rain'  },
  [57] = { 'FREEZING DRIZZLE', 'rain'  },
  [61] = { 'LIGHT RAIN',       'rain'  },
  [63] = { 'RAIN',             'rain'  },
  [65] = { 'HEAVY RAIN',       'rain'  },
  [66] = { 'FREEZING RAIN',    'rain'  },
  [67] = { 'FREEZING RAIN',    'rain'  },
  [71] = { 'LIGHT SNOW',       'snow'  },
  [73] = { 'SNOW',             'snow'  },
  [75] = { 'HEAVY SNOW',       'snow'  },
  [77] = { 'SNOW GRAINS',      'snow'  },
  [80] = { 'LIGHT SHOWERS',    'rain'  },
  [81] = { 'SHOWERS',          'rain'  },
  [82] = { 'HEAVY SHOWERS',    'rain'  },
  [85] = { 'SNOW SHOWERS',     'snow'  },
  [86] = { 'SNOW SHOWERS',     'snow'  },
  [95] = { 'THUNDERSTORM',     'storm' },
  [96] = { 'STORM + HAIL',     'storm' },
  [99] = { 'STORM + HAIL',     'storm' },
}

-- color group -> variable name + alpha for the condition line
local GROUP = {
  clear = { '#Accent#',  220 },
  cloud = { '#DimC#',    205 },
  fog   = { '#DimC#',    205 },
  rain  = { '#Accent2#', 225 },
  snow  = { '#TextC#',   225 },
  storm = { '#Accent2#', 255 },
}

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

local function split(s)
  local out = {}
  for v in string.gmatch(s or '', '([^,]+)') do out[#out + 1] = v end
  return out
end

local function dayName(iso)
  -- "2026-11-11" -> "WED"
  local y, m, d = iso:match('^(%d+)-(%d+)-(%d+)')
  if not y then return '---' end
  local t = os.time({ year = tonumber(y), month = tonumber(m), day = tonumber(d), hour = 12 })
  return os.date('%a', t):upper()
end

-- called by OnErrorAction on the WebParser parent measure
function WeatherDown()
  wasDown = true
  setText('TempMain', 'Text', '--')
  setText('Cond', 'Text', 'WEATHER OFFLINE')
  setText('Cond', 'FontColor', '#DimC#,180')
  SKIN:Bang('!Redraw')
end

function Initialize()
  wasDown = false
end

function Update()
  local temp = str('MTemp')
  local code = str('MCode')
  local isDay = str('MDay')
  local times = split(str('MTime'))
  local codes = split(str('MCodes'))
  local maxs = split(str('MMax'))
  local mins = split(str('MMin'))

  if temp and code then
    wasDown = false
    local info = COND[tonumber(code)] or { 'UNKNOWN', 'cloud' }
    local label = info[1]
    -- clear skies read differently after dark
    if info[2] == 'clear' and isDay == '0' then label = 'CLEAR NIGHT' end

    setText('TempMain', 'Text', string.format('%.0f', tonumber(temp) or 0))
    -- hug the F unit to the temp's right edge
    -- (Round 15: temp is card-centered, so the hug anchors on the axis)
    local m = SKIN:GetMeter('TempMain')
    local w = (m and m:GetW()) or 0
    if w < 10 then w = 40 end
    local cw = tonumber(SKIN:GetVariable('WeatherW')) or 320
    setText('UnitF', 'X', tostring(cw / 2 + w / 2 + 6))

    -- Round 15: centered layout - today's high/low rides the
    -- condition line (forecast arrays, index 1 = today)
    local f = function(v) return string.format('%.0f', tonumber(v) or 0) end
    setText('Cond', 'Text', label .. ' - H ' .. f(maxs[1]) .. ' / L ' .. f(mins[1]))
    local g = GROUP[info[2]] or GROUP.cloud
    setText('Cond', 'FontColor', g[1] .. ',' .. g[2])

    -- --- 3-day forecast row ---
    for i = 1, 3 do
      local c = tonumber(codes[i])
      local di = COND[c] or { '', 'cloud' }
      local dg = GROUP[di[2]] or GROUP.cloud
      setText('Day' .. i, 'Text', dayName(times[i] or ''))
      -- dot color via variable name -> follows theme hot-switches
      setText('DayDot' .. i, 'Shape',
        string.format('Ellipse %d,158,9,9 | Fill Color %s,255 | StrokeWidth 0',
          53 + (i - 1) * 98, dg[1]))
      setText('DayRange' .. i, 'Text', f(maxs[i]) .. '/' .. f(mins[i]))
    end
  elseif not wasDown then
    -- parser children not ready yet (first load); keep the quiet state
    setText('Cond', 'Text', 'WATCHING THE SKY')
  end

  SKIN:Bang('!Redraw')
  return 0
end
