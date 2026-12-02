-- Archipelago autotracking for Castlevania: Belmont's Curse
ScriptHost:LoadScript("scripts/autotracking/item_mapping.lua")
ScriptHost:LoadScript("scripts/autotracking/location_mapping.lua")

CUR_INDEX = -1
SLOT_DATA = nil

local function resetAll()
  for _, path in pairs(LOCATION_MAPPING) do
    local obj = Tracker:FindObjectForCode(path)
    if obj then
      obj.AvailableChestCount = obj.ChestCount
    end
  end
  for _, v in pairs(ITEM_MAPPING) do
    local obj = Tracker:FindObjectForCode(v[1])
    if obj then
      if v[2] == "toggle" then
        obj.Active = false
      elseif v[2] == "consumable" then
        obj.AcquiredCount = 0
      end
    end
  end
end

function onClear(slot_data)
  CUR_INDEX = -1
  SLOT_DATA = slot_data
  resetAll()
end

function onItem(index, item_id, item_name, player_number)
  if index <= CUR_INDEX then return end
  CUR_INDEX = index
  local pw = PROG_WEAPONS[item_id]
  if pw then
    -- "Progressive <class>": unlock the next weapon of the class
    for _, code in ipairs(pw) do
      local o = Tracker:FindObjectForCode(code)
      if o and not o.Active then o.Active = true; break end
    end
    return
  end
  local v = ITEM_MAPPING[item_id]
  if not v then return end
  local obj = Tracker:FindObjectForCode(v[1])
  if not obj then return end
  if v[2] == "toggle" then
    obj.Active = true
  elseif v[2] == "consumable" then
    obj.AcquiredCount = obj.AcquiredCount + 1
  end
end

function onLocation(location_id, location_name)
  local path = LOCATION_MAPPING[location_id]
  if not path then return end
  local obj = Tracker:FindObjectForCode(path)
  if obj and obj.AvailableChestCount > 0 then
    obj.AvailableChestCount = obj.AvailableChestCount - 1
  end
end

Archipelago:AddClearHandler("cbc clear handler", onClear)
Archipelago:AddItemHandler("cbc item handler", onItem)
Archipelago:AddLocationHandler("cbc location handler", onLocation)
