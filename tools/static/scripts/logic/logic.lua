-- Access logic of Castlevania: Belmont's Curse, ported from the APWorld (Rules.py + RuleTable.py).
-- rules_data.lua holds the rule trees; this file evaluates them.
--
-- A location is accessible when its region is reachable AND its own rule holds, exactly like Archipelago does.
-- Regions are reachable through the connections of RuleTable.py, starting from "Menu".

local function count(code)
  return Tracker:ProviderCountForCode(code)
end

-- "Has the item", for the APWorld item name `name`.
-- Named weapons also count when the matching "Progressive ..." item has reached their tier, and the virtues
-- when "Progressive Virtue" has reached their rank (the YAML option decides which form the pool uses,
-- the slot data doesn't tell us, so both are accepted).
local VIRTUE_INDEX = {}
for i, n in ipairs(VIRTUE_ORDER) do VIRTUE_INDEX[n] = i end

function has_item(name, n)
  n = n or 1
  local pg = PROG_GROUPS[name]
  if pg then
    local got = 0
    for _, c in ipairs(pg) do got = got + count(c) end
    return got >= n
  end
  local code = ITEM_CODES[name]
  if not code then return false end
  if count(code) >= n then return true end
  local w = WEAPON_TIERS[name]
  if w then
    local pc = PROG_CODES[w[1]]
    if pc and count(pc) >= w[2] then return true end
  end
  return false
end

local function group_count(name)
  local total = 0
  for _, code in ipairs(GROUP_CODES[name] or {}) do
    total = total + count(code)
  end
  return total
end

local reach, loc_access

local function eval(t, cur_id, depth)
  local k = t[1]
  if k == "true" then
    return true
  elseif k == "item" then
    return has_item(t[2], t[3])
  elseif k == "group" then
    return group_count(t[2]) >= t[3]
  elseif k == "region" then
    return reach(t[2], depth + 1)
  elseif k == "all_of_region" then
    for _, id in ipairs(RULES_DATA.region_locations[t[2]] or {}) do
      if id ~= cur_id and not loc_access(id, depth + 1) then return false end
    end
    return true
  elseif k == "and" then
    for _, c in ipairs(t[2]) do
      if not eval(c, cur_id, depth) then return false end
    end
    return true
  elseif k == "or" then
    for _, c in ipairs(t[2]) do
      if eval(c, cur_id, depth) then return true end
    end
    return false
  elseif k == "n_of" then
    local got = 0
    for _, c in ipairs(t[3]) do
      if eval(c, cur_id, depth) then got = got + 1 end
    end
    return got >= t[2]
  end
  return false
end

-- region -> list of incoming connections
local INCOMING = {}
for _, c in ipairs(RULES_DATA.connections) do
  INCOMING[c.dst] = INCOMING[c.dst] or {}
  table.insert(INCOMING[c.dst], c)
end

reach = function(region, depth)
  depth = depth or 0
  if region == "Menu" then return true end
  if depth > 40 then return false end -- safety net, the region graph has no cycles
  for _, c in ipairs(INCOMING[region] or {}) do
    if reach(c.src, depth + 1) and eval(c.rule, nil, depth + 1) then return true end
  end
  return false
end

loc_access = function(id, depth)
  depth = depth or 0
  local d = RULES_DATA.locations[id]
  if not d then return false end
  return reach(d.region, depth + 1) and eval(d.rule, id, depth + 1)
end

-- Entry points used by the access_rules of the location files ("$loc|<ap id>" and "$ending|<n>")
function loc(id)
  return loc_access(tonumber(id), 0)
end

function ending(i)
  local e = RULES_DATA.endings[tonumber(i)]
  if not e then return false end
  return reach(e.region, 0) and eval(e.rule, nil, 0)
end
