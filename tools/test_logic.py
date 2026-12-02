"""Checks the Lua logic of the pack against an independent Python port of the APWorld rules (Rules.py semantics)."""
import json, random, sys, importlib.util
from lupa import LuaRuntime

data = json.load(open(sys.argv[1], encoding="utf-8"))
pack = sys.argv[2]
spec = importlib.util.spec_from_file_location("bp", sys.argv[3]); bp = importlib.util.module_from_spec(spec); spec.loader.exec_module(bp)
ITEMS = bp.ITEMS
code_of = {ap: code for code, _n, ap, *_ in ITEMS}
ap_of = {code: ap for ap, code in code_of.items()}
ITM, LOC = data["items"], data["locations"]
VIRT = ["Virtue of Courage", "Virtue of Temperance", "Virtue of Justice", "Virtue of Prudence", "Tarot : The Self"]

# ---------- Python reference (port of Rules.py build_rule / item_rule, progressive weapons on or off)
def make_ref(inv, progressive):
    def has(name, n):
        d = ITM[name]
        if progressive and d["cat"] == "WEAPON" and d["tier"] is not None:
            return inv.get("Progressive " + d["group"], 0) >= d["tier"]
        return inv.get(name, 0) >= n
    inc = {}
    for s, d, r in data["connections"]:
        inc.setdefault(d, []).append((s, r))
    def ev(t, cur):
        k = t[0]
        if k == "true": return True
        if k == "item": return has(t[1], t[2])
        if k == "group": return inv.get("Brave Heart Fragment", 0) + inv.get("Wise Heart Fragment", 0) >= t[2]
        if k == "region": return reach(t[1])
        if k == "all_of_region":
            return all(access(n) for n, l in LOC.items() if l["region"] == t[1] and n != cur)
        if k == "and": return all(ev(c, cur) for c in t[1])
        if k == "or": return any(ev(c, cur) for c in t[1])
        if k == "n_of": return sum(1 for c in t[2] if ev(c, cur)) >= t[1]
        raise ValueError(k)
    def reach(rg):
        if rg == "Menu": return True
        return any(reach(s) and ev(r, None) for s, r in inc.get(rg, []))
    def access(name):
        return reach(LOC[name]["region"]) and ev(data["location_rules"][name], name)
    def ending(n):
        e = data["endings"][n]
        return reach(e["region"]) and ev(data["ending_rules"][n], None)
    return access, ending

# ---------- Lua side
lua = LuaRuntime(unpack_returned_tuples=True)
state = {}
lua.execute("Tracker = {}")
lua.globals().Tracker.ProviderCountForCode = lua.eval("function(f) return function(self, code) return f(code) end end")(lambda code: state.get(code, 0))
lua.globals().ScriptHost = lua.table()
for f in ("scripts/logic/rules_data.lua", "scripts/logic/logic.lua"):
    lua.execute(open(pack + "/" + f, encoding="utf-8").read())
lua_loc, lua_end = lua.globals().loc, lua.globals()["ending"]

def set_inv(inv):
    state.clear()
    for ap, n in inv.items():
        if ap in code_of: state[code_of[ap]] = n
        elif ap.startswith("Progressive ") and ap != "Progressive Virtue":   # what the autotracker does: next weapon of the class
            g = ap[len("Progressive "):]
            tiers = sorted((i["tier"], nm) for nm, i in ITM.items() if i["cat"] == "WEAPON" and i["group"] == g and i["tier"])
            for _t, nm in tiers[:n]: state[code_of[nm]] = 1

def random_inv(rng, progressive):
    p = rng.choice([0.2, 0.4, 0.6, 0.8, 0.95])
    inv = {}
    for ap in [k for k, v in ITM.items() if v["cat"] == "WEAPON" and v["tier"] is None]:
        if progressive and ap in ("Progressive Whip", "Progressive Dual Blades", "Progressive OHSword", "Progressive THSword", "Progressive Spear", "Progressive Fists", "Progressive Sword and Shield"):
            inv[ap] = rng.randint(0, 4) if rng.random() < p else 0
    for code, _n, ap, typ, _l, cat, mx in ITEMS:
        is_prog_weapon = ITM[ap]["cat"] == "WEAPON" and ITM[ap]["tier"] is not None
        if typ == "consumable":
            if ap.startswith("Progressive Virtue"): continue
            if ap.startswith("Progressive ") and not progressive: continue
            inv[ap] = rng.randint(0, mx) if rng.random() < p else 0
        elif is_prog_weapon and progressive:
            continue
        elif rng.random() < p:
            inv[ap] = 1
    return inv

rng = random.Random(7)
bad = 0; checks = 0
for i in range(400):
    prog = i % 2 == 0
    inv = random_inv(rng, prog)
    set_inv(inv)
    access, ending = make_ref(inv, prog)
    for name, l in LOC.items():
        a, b = bool(access(name)), bool(lua_loc(l["id"]))
        checks += 1
        if a != b:
            bad += 1
            if bad < 8: print("MISMATCH", name, a, b, "prog" if prog else "named")
    for j, en in enumerate(["Bad Ending", "Neutral Ending", "True Ending"], 1):
        checks += 1
        if bool(ending(en)) != bool(lua_end(j)):
            bad += 1; print("ENDING MISMATCH", en)
print("compared %d results, %d mismatches" % (checks, bad))

# every item, then no item
full = {}
for code, _n, ap, typ, _l, cat, mx in ITEMS:
    if ap.startswith("Progressive Virtue"): continue
    full[ap] = mx if typ == "consumable" else 1
set_inv(full)
print("all items: %d/%d locations, endings %s" % (sum(bool(lua_loc(l["id"])) for l in LOC.values()), len(LOC), [bool(lua_end(j)) for j in (1, 2, 3)]))
set_inv({})
free = [n for n, l in LOC.items() if lua_loc(l["id"])]
print("no items: %d accessible" % len(free)); print(" regions:", sorted({LOC[n]["region"] for n in free}))
sys.exit(1 if bad else 0)
