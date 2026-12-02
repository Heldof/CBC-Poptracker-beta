import ast, json, sys
repo, out = sys.argv[1], sys.argv[2]

def assigned(path, name):
    tree = ast.parse(open(path, encoding="utf-8").read())
    for n in tree.body:
        if isinstance(n, ast.AnnAssign) and getattr(n.target, "id", None) == name:
            return n.value
        if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == name for t in n.targets):
            return n.value
    raise KeyError(name)

def val(node):
    if isinstance(node, ast.Constant): return node.value
    if isinstance(node, ast.Attribute): return node.attr  # C_BC_Category.RELIC -> RELIC, ItemClassification.useful -> useful
    raise ValueError(ast.dump(node))

def table(path, name):
    d = assigned(path, name)
    res = {}
    for k, v in zip(d.keys, d.values):
        args = [val(a) for a in v.args]
        kw = {kk.arg: val(kk.value) for kk in v.keywords}
        res[val(k)] = (args, kw)
    return res

base = repo + "/worlds/cvbc/"
locs = {}
for name, (a, kw) in table(base + "Locations.py", "location_table").items():
    locs[name] = dict(id=a[0], region=a[1], vanilla=a[2], cat=a[3], prereq=a[4] if len(a) > 4 else "Nothing extra")
endings = {n: dict(region=a[1]) for n, (a, kw) in table(base + "Locations.py", "ending_table").items()}
items = {}
for name, (a, kw) in table(base + "Items.py", "item_table").items():
    items[name] = dict(id=a[0], cls=a[1], cat=a[2], count=kw.get("count", 1), group=kw.get("progressive_group"), tier=kw.get("progressive_tier"))
rt = base + "RuleTable.py"
conns = [list(ast.literal_eval(e)) for e in assigned(rt, "connections").elts] if False else ast.literal_eval(assigned(rt, "connections"))
lrules = ast.literal_eval(assigned(rt, "location_rules"))
erules = ast.literal_eval(assigned(rt, "ending_rules"))
json.dump(dict(locations=locs, endings=endings, items=items, connections=conns, location_rules=lrules, ending_rules=erules), open(out, "w"), indent=1)
from collections import Counter
print(len(locs), "locations;", len(items), "items;", len(conns), "connections")
print(Counter(l["region"] for l in locs.values()))
print(Counter(l["cat"] for l in locs.values()))
