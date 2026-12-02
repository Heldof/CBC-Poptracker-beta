-- Auto tab switch when the plugin detects a new area or room has been loaded.
-- A debug "unknown" message is displayed if an area was not defined. Just for debug purposes.

local AUTO_TAB = true
local PRINT_UNKNOWN = true

-- { text the scene name contains, tab title }; first match wins
local AREA_TABS = {
  -- indoor rows first, they also contain the outdoor name
  { "prison tower (indoor)", "Prison Tower (Indoor)" },
  { "main hall (indoor)", "Main Hall (Indoor)" },
  { "paris streets", "Paris Streets" },
  { "holy innocents", "Holy Innocents' Cemetery" },
  { "catacombs", "Catacombs of Paris" },
  { "main hall", "Main Hall" },
  { "library", "Library" },
  { "notre", "Notre-Dame" },
  { "clock tower", "Clock Tower" },
  { "hall of mirrors", "Hall of Mirrors" },
  { "master", "Master's Quarters" },
  { "works of mercy", "Works of Mercy" },
  -- level scene names from the game
  { "01_streets_poor", "Paris Streets" },
  { "06_mainhall", "Main Hall" },
  { "08_library", "Library" },
  { "09_clocktower", "Clock Tower" },
  { "10_hallofmirrors", "Hall of Mirrors" },
  { "11_masterquarter", "Master's Quarters" },
  { "cemetery", "Holy Innocents' Cemetery" },
  { "innocents", "Holy Innocents' Cemetery" },
  { "notredame", "Notre-Dame" },
  { "worksofmercy", "Works of Mercy" },
}

-- Ignores a swap in every loading screen/menu/non gameplay scene.
local IGNORE = { [""] = true, boot = true, bootloader = true, init = true, splashscreen = true, mainmenu = true }

-- Rooms IDs that go in the "indoor" tabs
local INDOOR_ROOMS = {
  { "01_streets_poor", "_uid130", "Prison Tower (Indoor)" },
  { "01_streets_poor", "_uid131", "Prison Tower (Indoor)" },
  { "01_streets_poor", "_uid132", "Prison Tower (Indoor)" },
  { "01_streets_poor", "_uid94", "Prison Tower (Indoor)" },
  { "01_streets_poor", "room_gym_boss_jeannedarc_uid69", "Prison Tower (Indoor)" },
  { "mainhall", "mainhall_saveroom_040_uid223", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_saveroom_070_uid264", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_saveroom_060_uid167", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_saveroom_050_uid149", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_saveroom_090_uid269", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_561_uid222", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_09_uid254", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_08_uid253", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_16_uid261", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_17_uid262", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_302_uid231", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_031_uid232", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_211_uid230", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_24_uid272", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_012_uid234", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_27_uid276", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_02_uid247", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_01_uid246", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_051_uid240", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_04_uid249", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_21_uid267", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_041_uid238", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_20_uid266", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_19_uid265", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_562_uid236", "Main Hall (Indoor)" },
  { "mainhall", "mainhall_mvp_room_1987_uid242", "Main Hall (Indoor)" },
}

local last_tab = nil

local function resolve(area)
  local a = string.lower(area)
  for _, row in ipairs(AREA_TABS) do
    if string.find(a, string.lower(row[1]), 1, true) then return row[2] end
  end
  return nil
end

local function indoor_tab(area, room)
  if type(area) ~= "string" or type(room) ~= "string" then return nil end
  local a, r = string.lower(area), string.lower(room)
  for _, row in ipairs(INDOOR_ROOMS) do
    if string.find(a, row[1], 1, true) and string.sub(r, -#row[2]) == row[2] then return row[3] end
  end
  return nil
end

local function on_area(store, changed)
  local area = store:ReadVariable("area")
  if type(area) ~= "string" or IGNORE[string.lower(area)] then return end
  local tab = resolve(area)
  if tab ~= nil then tab = indoor_tab(area, store:ReadVariable("room")) or tab end
  if tab == nil then
    if PRINT_UNKNOWN then print("CBC area: " .. area .. " (no tab mapped)") end
    return
  end
  if AUTO_TAB and tab ~= last_tab then
    last_tab = tab
    Tracker:UiHint("ActivateTab", tab)
  end
end

if ScriptHost.AddVariableWatch then
  ScriptHost:AddVariableWatch("cbc_area_tabs", { "area", "room" }, on_area)
end
