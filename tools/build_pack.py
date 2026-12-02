#!/usr/bin/env python3
"""Builds the PopTracker pack for Castlevania: Belmont's Curse from cbc.json.

cbc.json comes from extract.py, which reads the APWorld source (worlds/cvbc/*.py).
Usage:  python3 build_pack.py <cbc.json> <output_dir> [--pins pins.json] [--maps-dir DIR]

--pins      optional JSON {"<area key>/<Archipelago location name>": [x, y]} (pixels of the area image) from the pin placer
--maps-dir  optional folder holding <area key>.png images that replace the generated schematic maps
--icons-dir optional folder with <item code>.png icons (codes as in items/items.json, plus chest_unopened / chest_opened)
--bundle    zip written by the offline pin placer (pins.json + images/<area>.<ext> + icons/<code>.<ext>);
            fills --pins, --maps-dir and --icons-dir for you
"""
import sys, argparse, glob, io, json, math, os, re, shutil, tempfile, zipfile
from PIL import Image, ImageDraw, ImageFont

GAME = "Castlevania: Belmont's Curse"

# area key, display name, location-name prefixes that belong to it
AREAS = [
    ("ps", "Paris Streets", ["PS"]),
    ("hic", "Holy Innocents' Cemetery", ["HIC"]),
    ("cop", "Catacombs of Paris", ["CoP", "Ferryman's Wharf"]),
    ("mh", "Main Hall", ["MH"]),
    ("l", "Library", ["L"]),
    ("nd", "Notre-Dame", ["ND"]),
    ("ct", "Clock Tower", ["CT"]),
    ("hom", "Hall of Mirrors", ["HoM"]),
    ("mq", "Master's Quarters", ["MQ"]),
    ("wom", "Works of Mercy", ["WOM"]),
]

# (code, display name, AP item name, type, icon label, category, max)
SK, KEY, EYE, WEP, VIR, TAR, AUG = "skill", "key", "eye", "weapon", "virtue", "tarot", "aug"
VIRT_ORDER = ["Virtue of Courage", "Virtue of Temperance", "Virtue of Justice", "Virtue of Prudence", "Tarot : The Self"]
ITEMS = [
    ("arcane_whip", "Arcane Whip", "Arcane Whip", "toggle", "AW", SK, 1),
    ("holy_light", "Holy Light", "Holy Light", "toggle", "HL", SK, 1),
    ("aerial_rush", "Aerial Rush", "Aerial Rush", "toggle", "AR", SK, 1),
    ("smash", "Smash", "Smash", "toggle", "SM", SK, 1),
    ("double_jump", "Double Jump", "Double Jump", "toggle", "DJ", SK, 1),
    ("fallen_key", "The Fallen's Key", "The Fallen's Key", "toggle", "FK", KEY, 1),
    ("warrior_key", "The Warrior's Key", "The Warrior's Key", "toggle", "WK", KEY, 1),
    ("prophetess_key", "The Prophetess's Key", "The Prophetess's Key", "toggle", "PK", KEY, 1),
    ("paintbrush", "Brauner's Paintbrush", "Brauner's Paintbrush", "toggle", "PB", KEY, 1),
    ("obol", "Ferryman's Obol", "Ferryman's Obol", "toggle", "OB", KEY, 1),
    ("shadow_confronted", "The Shadow Confronted", "The Shadow Confronted", "toggle", "SC", KEY, 1),
    ("oozing_eye", "Oozing Eye", "Oozing Eye", "toggle", "OE", EYE, 1),
    ("trembling_eye", "Trembling Eye", "Trembling Eye", "toggle", "TE", EYE, 1),
    ("thrilling_eye", "Thrilling Eye", "Thrilling Eye", "toggle", "TH", EYE, 1),
    ("whip", "Whip", "Whip", "toggle", "W1", WEP, 1),
    ("thorn_whip", "Thorn Whip", "Thorn Whip", "toggle", "W2", WEP, 1),
    ("morning_star", "Morning Star", "Morning Star", "toggle", "W3", WEP, 1),
    ("vampire_killer", "Vampire Killer", "Vampire Killer", "toggle", "W4", WEP, 1),
    ("longsword", "Longsword", "Longsword", "toggle", "O1", WEP, 1),
    ("bastard_sword", "Bastard Sword", "Bastard Sword", "toggle", "O2", WEP, 1),
    ("joyeuse", "Joyeuse", "Joyeuse", "toggle", "O3", WEP, 1),
    ("valmanway", "Valmanway", "Valmanway", "toggle", "O4", WEP, 1),
    ("burnt_sword_of_fierbois", "Burnt Sword of Fierbois", "Burnt Sword of Fierbois", "toggle", "T1", WEP, 1),
    ("claymore", "Claymore", "Claymore", "toggle", "T2", WEP, 1),
    ("durandal", "Durandal", "Durandal", "toggle", "T3", WEP, 1),
    ("excalibur", "Excalibur", "Excalibur", "toggle", "T4", WEP, 1),
    ("pair_longswords", "Pair of Longswords", "Pair of Longswords", "toggle", "D1", WEP, 1),
    ("rapiers", "Rapiers", "Rapiers", "toggle", "D2", WEP, 1),
    ("almace", "Almace and Hauteclaire", "Almace and Hauteclaire", "toggle", "D3", WEP, 1),
    ("war_famine", "War and Famine", "War and Famine", "toggle", "D4", WEP, 1),
    ("lance", "Lance", "Lance", "toggle", "S1", WEP, 1),
    ("halberd", "Halberd", "Halberd", "toggle", "S2", WEP, 1),
    ("gungnir", "Gungnir", "Gungnir", "toggle", "S3", WEP, 1),
    ("chauve_souris", "Chauve-Souris", "Chauve-Souris", "toggle", "S4", WEP, 1),
    ("cestus", "Cestus", "Cestus", "toggle", "F1", WEP, 1),
    ("jewel_knuckles", "Jewel Knuckles", "Jewel Knuckles", "toggle", "F2", WEP, 1),
    ("fists_of_talos", "Fists of Talos", "Fists of Talos", "toggle", "F3", WEP, 1),
    ("bernhard_s_wrath", "Bernhard's Wrath", "Bernhard's Wrath", "toggle", "F4", WEP, 1),
    ("rusted_harpe_and_aegis", "Rusted Harpe and Aegis", "Rusted Harpe and Aegis", "toggle", "H1", WEP, 1),
    ("fleuret_and_tower_shield", "Fleuret and Tower Shield", "Fleuret and Tower Shield", "toggle", "H2", WEP, 1),
    ("arondight_and_lancelot_s_shield", "Arondight and Lancelot's Shield", "Arondight and Lancelot's Shield", "toggle", "H3", WEP, 1),
    ("alucard_s_sword_and_shield", "Alucard's Sword and Shield", "Alucard's Sword and Shield", "toggle", "H4", WEP, 1),
    ("virtue_courage", "Virtue of Courage", "Virtue of Courage", "toggle", "COU", VIR, 1),
    ("virtue_temperance", "Virtue of Temperance", "Virtue of Temperance", "toggle", "TMP", VIR, 1),
    ("virtue_justice", "Virtue of Justice", "Virtue of Justice", "toggle", "JUS", VIR, 1),
    ("virtue_prudence", "Virtue of Prudence", "Virtue of Prudence", "toggle", "PRU", VIR, 1),
    ("brave_heart", "Brave Heart Fragment", "Brave Heart Fragment", "consumable", "BH", AUG, 24),
    ("wise_heart", "Wise Heart Fragment", "Wise Heart Fragment", "consumable", "WH", AUG, 24),
    ("atk_book", "ATK Book", "ATK Book", "consumable", "ATK", AUG, 14),
    ("def_book", "DEF Book", "DEF Book", "consumable", "DEF", AUG, 14),
]
TAROT = [("cursed", "CUR"), ("self", "SLF"), ("fallen", "FAL"), ("warrior", "WAR"), ("prophetess", "PRO"),
         ("builder", "BLD"), ("artist", "ART"), ("occultist", "OCC"), ("shadow", "SHA"), ("miser", "MIS"),
         ("whisperer", "WHI"), ("zealot", "ZEA"), ("temptress", "TEM"), ("brittle_king", "BRI"),
         ("judge", "JUD"), ("sage", "SAG")]
for slug, lab in TAROT:
    nice = slug.replace("_", " ").title().replace("The ", "")
    ap = "Tarot : The " + nice
    ITEMS.append(("tarot_" + slug, "The " + nice + " (Tarot)", ap, "toggle", lab, TAR, 1))

CAT_COLORS = {SK: "#b8862b", KEY: "#2b7fb8", EYE: "#a02bb8", WEP: "#b8412b", VIR: "#2bb86a", TAR: "#6a4fb8", AUG: "#b82b6a"}

REGION_COLORS = {
    "Paris Streets (Start)": "#4aa3df", "Paris Streets": "#2d7fbf", "Holy Innocents' Cemetery": "#7fbf4a",
    "Catacombs of Paris (Entrance)": "#d9a441", "Catacombs of Paris": "#bf7f2d", "Ferryman's Wharf": "#3fc7c7",
    "Mammon's Lair": "#e0c030", "Main Hall": "#c75a5a", "Library": "#9a6bd1", "Notre-Dame": "#d1d1d1",
    "Hall of Mirrors": "#6bd1b8", "Clock Tower": "#d17a3f", "Clock Tower (Upper)": "#f0a060",
    "Master's Quarter (Bad Ending)": "#8a2a2a", "Master's Quarter": "#e04a7a", "Works of Mercy (virtual)": "#8fa0b0",
}


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def find_font(size):
    cands = glob.glob("/usr/share/fonts/**/DejaVuSans.ttf", recursive=True) + \
            glob.glob("/usr/share/fonts/**/OpenSans*.ttf", recursive=True) + \
            glob.glob("/usr/share/fonts/**/Inter*.otf", recursive=True)
    for c in cands:
        try:
            return ImageFont.truetype(c, size)
        except Exception:
            continue
    return ImageFont.load_default()


def q(s):
    return json.dumps(s, ensure_ascii=False)


def lua_tree(t):
    k = t[0]
    if k == "true":
        return '{"true"}'
    if k == "item":
        return "{%s,%s,%d}" % (q("item"), q(t[1]), t[2])
    if k == "group":
        return "{%s,%s,%d}" % (q("group"), q(t[1]), t[2])
    if k in ("region", "all_of_region"):
        return "{%s,%s}" % (q(k), q(t[1]))
    if k in ("and", "or"):
        return "{%s,{%s}}" % (q(k), ",".join(lua_tree(c) for c in t[1]))
    if k == "n_of":
        return "{%s,%d,{%s}}" % (q("n_of"), t[1], ",".join(lua_tree(c) for c in t[2]))
    raise ValueError(t)


def tree_items(t, out):
    k = t[0]
    if k == "item":
        out.add(t[1])
    elif k in ("and", "or"):
        for c in t[1]:
            tree_items(c, out)
    elif k == "n_of":
        for c in t[2]:
            tree_items(c, out)


def split_location(name):
    """AP location name -> (area key, room id, room display, check name)"""
    if " : " in name:
        room, check = name.split(" : ", 1)
    else:
        m = re.match(r"^(WOM - .*) (\d+)$", name)
        if not m:
            raise ValueError("cannot split " + name)
        room, check = m.group(1), "Upgrade " + m.group(2)
    prefix = room.split(" - ", 1)[0] if " - " in room else room
    area = None
    for key, _disp, prefs in AREAS:
        if prefix in prefs:
            area = key
    if area is None:
        raise ValueError("no area for " + name)
    display = room.split(" - ", 1)[1] if " - " in room else room
    return area, room, display, check


# ---------------------------------------------------------------- images
def make_icon(path, label, color, size=40):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([1, 1, size - 2, size - 2], radius=8, fill=color, outline="#f2f2f2", width=2)
    font = find_font(15 if len(label) <= 2 else 12)
    w = d.textlength(label, font=font)
    d.text(((size - w) / 2, size / 2 - 9), label, font=font, fill="white")
    im.save(path)


def find_custom(dirpath, code):
    if not dirpath:
        return None
    for ext in ("png", "jpg", "jpeg", "webp", "gif"):
        p = os.path.join(dirpath, code + "." + ext)
        if os.path.exists(p):
            return p
    return None


def install_icon(src, dst, box=64):
    """Custom icon -> square transparent PNG, at most box x box (PopTracker scales it to the layout)."""
    im = Image.open(src).convert("RGBA")
    im.thumbnail((box, box), Image.LANCZOS)
    side = max(im.size)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    sq.save(dst)


def unpack_bundle(path, max_map_width=4096):
    """Reads the placer's zip. Returns (pins_json_path, maps_dir, icons_dir) inside a temp folder."""
    tmp = tempfile.mkdtemp(prefix="cbc_bundle_")
    maps_dir, icons_dir = os.path.join(tmp, "maps"), os.path.join(tmp, "icons")
    os.makedirs(maps_dir)
    os.makedirs(icons_dir)
    pins = os.path.join(tmp, "pins.json")
    area_keys = {k for k, *_ in AREAS} | {v[0] for v in INTERIOR.values()}
    icon_codes = {c for c, *_ in ITEMS} | {"marker_wharf", "marker_mirror"}
    Image.MAX_IMAGE_PIXELS = None
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            name = info.filename
            if name == "pins.json":
                open(pins, "wb").write(z.read(name))
                continue
            m = re.match(r"^(images|icons)/([A-Za-z0-9_]+)\.(png|jpe?g|webp|gif)$", name, re.I)
            if not m:
                continue
            kind, key = m.group(1).lower(), m.group(2)
            if (kind == "images" and key not in area_keys) or (kind == "icons" and key not in icon_codes):
                print("bundle: ignoring", name)
                continue
            im = Image.open(io.BytesIO(z.read(name)))
            if kind == "images":
                im = im.convert("RGB")
                if im.width > max_map_width:  # pins are rescaled through _image_sizes, so shrinking is safe
                    im = im.resize((max_map_width, round(im.height * max_map_width / im.width)), Image.LANCZOS)
                im.save(os.path.join(maps_dir, key + ".png"))
            else:
                im.convert("RGBA").save(os.path.join(icons_dir, key + ".png"))
    if not os.path.exists(pins):
        json.dump({}, open(pins, "w"))
    return pins, maps_dir, icons_dir


# ---------- --share: nothing from the game or the website ends up in the pack
# Pieces of a reference image that belong to another area (disconnected fragments), in source pixels (x0, y0, x1, y1).
# Every connected piece of floor touching one of these boxes is removed from the redrawn map.
MAP_REMOVE = {
    "l": [(0, 660, 140, 758)],       # bottom-left piece: belongs to Main Hall
    "mh": [(1500, 40, 1570, 95)],    # top-right piece: belongs to Library
}


# Rooms whose floor is not brown in the reference (unexplored / dark), in source pixels: inside the box, anything lighter than
# the black silhouettes and not brighter than the background counts as floor.
# Areas whose coloured gem markers (paired warp / mirror points) are kept: redrawn as own gems in the same colours.
MAP_KEEP_MARKS = {"hom"}
# a second pin for a check (placer pixels): HoM left-room ferryman spot also shows the Level Deviled reward
EXTRA_PINS = {("hom", "HoM - Level Deviled : Unique Reward"): [(895, 1040)]}

# The little direction arrows beside the marks: (x, y, _) in source pixels, read off the reference one by one.
# Each arrow points away from its mark (mark centre -> arrow), snapped to the 8 directions; the 3rd value is not used.
MAP_ARROWS = {
    "hom": [(409, 435, -135), (606, 458, -90), (158, 470, -66), (662, 479, -160), (227, 508, 180), (606, 510, -90),
            (373, 515, -135), (231, 520, -135), (391, 630, 180), (281, 659, 90), (588, 737, 180), (182, 739, 0),
            (371, 879, -135), (273, 899, -90), (687, 715, 45), (663, 868, -135)],
}

MAP_ELEVATORS = {"cop": [(766, 595, 800)], "ct": [(212, 110, 282), (196, 325, 525), (212, 565, 728), (556, 320, 567), (541, 610, 805)]}     # thin vertical lines in the source: (x, y0, y1)
INTERIOR = {"ps": ("psi", "Prison Tower (Indoor)"), "mh": ("mhi", "Main Hall (Indoor)")}    # second map tab that shares the check pool of its area
MAP_SPLIT = {"psi": 920 / 1902, "hom": 1197 / 2952, "ct": 1224 / 2664}     # tall maps: cut at the row that crosses the fewest rooms and set the two halves side by side (16:9 layouts)
MAP_EDGE_LINES = {"mhi", "psi", "mq", "hom", "ps", "hic", "cop", "mh", "l", "nd", "ct"}      # thin, faint walls: also draw the outline of the floor so no border is left open
MAP_EXTRA_FLOOR = {
    "mq": [(0, 30, 275, 130)],
}


def restyle_map(path, title=None, door_points=(), drop_rects=(), extra_floor=(), keep_marks=False, arrows_key=None):
    """Keeps the structure of a reference map (room shapes, walls, platforms, doors, levels) but redraws it as flat shapes and
    clean lines in an own palette. Only two masks are taken from the image (where the floor is, where the lines are);
    texture, art, text and watermarks are discarded."""
    import numpy as np, cv2
    Image.MAX_IMAGE_PIXELS = None
    src = np.array(Image.open(path).convert("RGB")).astype(np.float32)
    H, W = src.shape[:2]
    bright = src.mean(axis=2)
    warm = src[..., 0] - src[..., 2]
    bgwarm = float(np.median(warm))
    soft = cv2.GaussianBlur(warm, (0, 0), 1.0)
    floor = ((soft > bgwarm + 4) & (cv2.GaussianBlur(bright, (0, 0), 1.0) > 12)).astype(np.uint8)
    for x0, y0, x1, y1 in extra_floor:
        sm = cv2.GaussianBlur(bright, (0, 0), 1.2)[y0:y1, x0:x1]
        floor[y0:y1, x0:x1] |= ((sm > 12) & (sm < 28.5)).astype(np.uint8)
    # website markers drawn over the map (coloured gems, white arrows): not map art, erased and filled with floor
    hsv = cv2.cvtColor(src.astype(np.uint8), cv2.COLOR_RGB2HSV)
    Hh, Ss, Vv = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    icon = (((Ss > 100) & (Vv > 175)) | ((Hh >= 95) & (Hh <= 170) & (Ss > 70) & (Vv > 80)) | ((Vv > 235) & (Ss < 40))).astype(np.uint8)
    marks = []
    if keep_marks:   # one mark per coloured gem; the colour tells which pair it belongs to, the little arrow beside it its direction
        sat = (((Ss > 110) & (Vv > 170)) | ((Hh >= 95) & (Hh <= 170) & (Ss > 70) & (Vv > 110)) | ((Hh >= 15) & (Hh <= 35) & (Ss > 50) & (Vv > 245))).astype(np.uint8)
        gem = cv2.dilate(sat, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        n_, lab_, st_, cen_ = cv2.connectedComponentsWithStats(gem, connectivity=8)
        cream = ((Vv > 165) & (Ss < 140) & (Ss > 15)).astype(np.uint8)
        cream[cv2.dilate(gem, np.ones((9, 9), np.uint8)) > 0] = 0
        gems_ = []
        for i in range(1, n_):
            x_, y_, w_, h_, ar_ = st_[i]
            if ar_ < 60 or not (7 <= w_ <= 30 and 10 <= h_ <= 32): continue
            px_ = src[(lab_ == i) & (sat > 0)]
            vivid = px_[(px_.max(axis=1) - px_.min(axis=1)) > 60]
            hue_ = float(np.median(Hh[(lab_ == i) & (sat > 0)]))
            if ((px_.max(axis=1) - px_.min(axis=1)) > (100 if hue_ < 45 else 70)).mean() < 0.3 and px_.min(axis=1).mean() < 150: continue      # muted gold = wall line, not a gem
            col = tuple(int(v) for v in np.median(vivid if len(vivid) else px_, axis=0))
            hue = int(np.median(Hh[(lab_ == i) & (sat > 0)]))
            gems_.append([x_ + w_ / 2, y_ + h_ / 2, w_, h_, col, hue, None])
        # pale gems: a white core inside a pink rim splits into small pieces, so look for them separately
        pale = ((((Vv > 235) & (Ss < 50)) | ((Hh >= 135) & (Hh <= 170) & (Ss > 60) & (Vv > 120)))).astype(np.uint8)
        pale = cv2.dilate(pale, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        npl, lpl, spl, cpl = cv2.connectedComponentsWithStats(pale, connectivity=8)
        for i in range(1, npl):
            x_, y_, w_, h_, ar_ = spl[i]
            if ar_ < 50 or not (7 <= w_ <= 30 and 10 <= h_ <= 32): continue
            cx_, cy_ = x_ + w_ / 2, y_ + h_ / 2
            if any(abs(g_[0] - cx_) < 8 and abs(g_[1] - cy_) < 10 for g_ in gems_): continue
            gems_.append([cx_, cy_, w_, h_, (214, 150, 214), 150, None])
        # each little arrow belongs to the nearest mark that has none yet (marks can be stacked closely)
        na, la, sa, ca = cv2.connectedComponentsWithStats(cream, connectivity=8)
        pairs = []
        for j in range(1, na):
            if sa[j, cv2.CC_STAT_AREA] < 6: continue
            for gi, g_ in enumerate(gems_):
                dx, dy = ca[j][0] - g_[0], ca[j][1] - g_[1]
                dist = max(abs(dx) - g_[2] / 2, 0) + max(abs(dy) - g_[3] / 2, 0)
                if dist < 16: pairs.append((dist, j, gi, dx, dy))
        used_a, used_g = set(), set()
        for dist, j, gi, dx, dy in sorted(pairs):
            if j in used_a or gi in used_g: continue
            used_a.add(j); used_g.add(gi)
            g_ = gems_[gi]
            g_[6] = ("R" if dx > 0 else "L") if abs(dx) / max(g_[2], 1) > abs(dy) / max(g_[3], 1) else ("D" if dy > 0 else "U")
        marks = [tuple(g_) for g_ in gems_]
    if keep_marks:
        icon |= cv2.dilate(gem, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
        icon |= cv2.dilate(cream, np.ones((3, 3), np.uint8))
    icon = cv2.dilate(icon, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(floor, connectivity=8)       # drops the title label and other stray blobs
    if n > 1:
        big = max(st[i, cv2.CC_STAT_AREA] for i in range(1, n))
        drop = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] < big // 30]
        floor[np.isin(lab, drop)] = 0
        # the biggest dropped blob that is wider than tall is the area title: its box tells where to write our own
        tb = [st[i] for i in drop if st[i, cv2.CC_STAT_WIDTH] > 2.2 * st[i, cv2.CC_STAT_HEIGHT] and st[i, cv2.CC_STAT_WIDTH] > 30]
        title_box = max(tb, key=lambda r: r[cv2.CC_STAT_AREA]) if tb else None
    else:
        title_box = None
    markzone = np.zeros((H, W), np.uint8)                          # only where our own marks and their arrows sit (the raw colour masks also catch gold wall lines)
    for m_ in marks:
        cv2.ellipse(markzone, (int(m_[0]), int(m_[1])), (int(m_[2] / 2 + 6), int(m_[3] / 2 + 6)), 0, 0, 360, 1, -1)
    for ax_, ay_, _a in (MAP_ARROWS.get(arrows_key, ()) if keep_marks else ()):
        cv2.circle(markzone, (int(ax_), int(ay_)), 9, 1, -1)
    fl9 = (icon > 0) & (cv2.dilate(floor, np.ones((9, 9), np.uint8)) > 0)
    fl9 &= markzone > 0
    floor[fl9] = 1
    for x0, y0, x1, y1 in drop_rects:
        n, lab, st, _ = cv2.connectedComponentsWithStats(floor, connectivity=8)
        hit = np.unique(lab[y0:y1, x0:x1]); hit = hit[hit > 0]
        floor[np.isin(lab, hit)] = 0
    # line art: much brighter than its surroundings (walls, platforms, doors, ladders)
    b1 = cv2.GaussianBlur(bright, (0, 0), 0.7)
    local = cv2.GaussianBlur(bright, (0, 0), 4)
    if marks:                                                     # the title text and stray bits are not marks: keep those on the map
        inside = cv2.dilate(floor, np.ones((3, 3), np.uint8), iterations=3)
        marks = [g_ for g_ in marks if inside[int(g_[1]), int(g_[0])] > 0]
    pr97 = float(np.percentile(bright[floor == 1], 97)) if floor.any() else 255.0
    zone = cv2.dilate(floor, np.ones((3, 3), np.uint8), iterations=2)
    # Soft layers (0..1) taken straight from the reference, with no thresholding or morphology: thin walls keep their place and
    # width. They are enlarged smoothly and only then turned into crisp, antialiased shapes.
    ls = np.clip(((b1 - local) - (3.0 if arrows_key == 'mq' else 1.5)) / (9.0 if arrows_key == 'mq' else 7.0), 0, 1)
    ls = np.maximum(ls, (b1 > pr97 * 0.9).astype(np.float32))
    ls = ls * zone
    ls[icon > 0] = 0
    warm_s = cv2.GaussianBlur(warm, (0, 0), 0.6)
    fs_ = np.clip((warm_s - (bgwarm + 5.0)) / 6.0, 0, 1)
    gate = cv2.dilate(floor, np.ones((3, 3), np.uint8))
    fs_ = np.maximum(fs_, ls) * gate
    fs_[cv2.GaussianBlur(bright, (0, 0), 1.5) < 11] = 0          # black smoke/shadow around the map is never floor
    fillm = (icon > 0) & (cv2.dilate(floor, np.ones((9, 9), np.uint8)) > 0)
    fillm &= markzone > 0
    fs_[fillm] = 1
    for x0, y0, x1, y1 in extra_floor:
        fs_[y0:y1, x0:x1] = np.maximum(fs_[y0:y1, x0:x1], floor[y0:y1, x0:x1].astype(np.float32))
    if arrows_key in MAP_EDGE_LINES:
        fm = (fs_ > 0.5).astype(np.uint8)
        fm = cv2.morphologyEx(fm, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        if arrows_key != 'hom':                                    # tiny dark specks inside the floor are texture, not holes
            nh, lh, sh, _ = cv2.connectedComponentsWithStats((1 - fm).astype(np.uint8), connectivity=4)
            for i_ in range(1, nh):
                if sh[i_, cv2.CC_STAT_AREA] < 30 and sh[i_, cv2.CC_STAT_WIDTH] < 8 and sh[i_, cv2.CC_STAT_HEIGHT] < 8:
                    m_ = lh == i_
                    fm[m_] = 1; fs_[m_] = 1; ls[m_] = 0
        edge = fm - cv2.erode(fm, np.ones((3, 3), np.uint8))
        ls = np.maximum(ls, cv2.GaussianBlur(edge.astype(np.float32), (0, 0), 0.6) * 1.6)
        nl, ll, sl, _ = cv2.connectedComponentsWithStats((ls > 0.3).astype(np.uint8), connectivity=8)
        for i_ in range(1, nl):
            if sl[i_, cv2.CC_STAT_AREA] < (40 if arrows_key == 'mq' else 14): ls[ll == i_] = 0        # texture specks inside the floor are not walls
    lines, floor_soft = ls, fs_
    # doors are not auto-detected: they come from the pin placer (door mode), in the pixels of the source image
    doors = [(float(x), float(y)) for x, y in door_points]
    # Everything below is drawn at K times the size of the source and shrunk by half at the end, so edges come out smooth
    K = max(1, min(3, 5300 // W))
    F = 1
    def up(f):
        return np.clip(cv2.resize(f.astype(np.float32), (W * K, H * K), interpolation=cv2.INTER_CUBIC), 0, 1)
    def smooth(x, lo, hi):
        x = np.clip((x - lo) / (hi - lo), 0, 1)
        return x * x * (3 - 2 * x)
    fa = smooth(up(floor_soft), 0.35, 0.65)
    la = smooth(up(lines), 0.25, 0.5)
    floor_h = (fa > 0.5).astype(np.uint8)
    g = max(2, W // 500) * K
    glow_h = cv2.dilate(floor_h, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * g + 1, 2 * g + 1))) - floor_h
    base_ = np.zeros((H * K, W * K, 3), np.float32)
    base_[:] = (20, 30, 44)                                       # deep navy
    base_[glow_h > 0] = (28, 44, 62)
    base_ = base_ * (1 - fa[..., None]) + np.array((46, 98, 106), np.float32) * fa[..., None]     # teal floor
    base_ = base_ * (1 - la[..., None]) + np.array((226, 208, 150), np.float32) * la[..., None]   # sand walls and platforms
    out = np.clip(base_, 0, 255).astype(np.uint8)
    del base_
    def poly(pts, color, thick=-1):
        q = (np.array(pts) * 16).astype(np.int32)
        if thick < 0: cv2.fillPoly(out, [q], color, cv2.LINE_AA, 4)
        else: cv2.polylines(out, [q], True, color, thick, cv2.LINE_AA, 4)
    for mx, my, mw, mh, col, hue, d in marks:                       # own mirror marks: lens (blue / purple / pink) or tablet (yellow / orange)
        cx, cy = (mx + 0.5) * K, (my + 0.5) * K
        a_, b_ = max(mw, 11) * K * 0.5 * 1.35, max(mh, 16) * K * 0.5 * 1.35      # a bit bigger than the original
        tablet = hue < 45
        if tablet:
            r_ = a_ * 0.35
            outline = [(cx - a_ + r_ * (1 - np.cos(t)) if k < 2 else cx + a_ - r_ * (1 - np.cos(t)), 0) for k in range(0) for t in ()]
            def rr(sc):
                A, B, R = a_ * sc, b_ * sc, a_ * 0.3 * sc
                pts = []
                for (ox, oy, t0) in ((cx + A - R, cy - B + R, -90), (cx + A - R, cy + B - R, 0), (cx - A + R, cy + B - R, 90), (cx - A + R, cy - B + R, 180)):
                    for t in np.linspace(t0, t0 + 90, 8): pts.append((ox + R * np.cos(np.radians(t)), oy + R * np.sin(np.radians(t))))
                return pts
            poly(rr(1.25), (20, 30, 44)); poly(rr(1.12), (226, 208, 150)); poly(rr(0.95), (20, 30, 44)); poly(rr(0.82), col)
            hl = [(cx - a_ * 0.55, cy - b_ * 0.1), (cx - a_ * 0.05, cy - b_ * 0.6), (cx + a_ * 0.25, cy - b_ * 0.6), (cx - a_ * 0.55, cy + b_ * 0.35)]
        else:
            def lens(sc):
                ys_ = np.linspace(-1, 1, 24)
                right = [(cx + a_ * sc * (1 - abs(y) ** 2.2) ** 0.75, cy + b_ * sc * y) for y in ys_]
                left = [(cx - a_ * sc * (1 - abs(y) ** 2.2) ** 0.75, cy + b_ * sc * y) for y in ys_[::-1]]
                return right + left
            poly(lens(1.28), (20, 30, 44)); poly(lens(1.14), (226, 208, 150)); poly(lens(0.97), (20, 30, 44)); poly(lens(0.84), col)
            hl = [(cx - a_ * 0.4, cy - b_ * 0.25), (cx - a_ * 0.05, cy - b_ * 0.6), (cx + a_ * 0.2, cy - b_ * 0.55), (cx - a_ * 0.4, cy + b_ * 0.25)]
        poly(hl, tuple(min(255, int(c_ * 0.5 + 130)) for c_ in col))
    for ex_, ey0_, ey1_ in MAP_ELEVATORS.get(arrows_key, ()):       # elevators: thin lines between floors, too faint to survive the extraction
        cv2.line(out, (int((ex_ + 0.5) * K * 16), int(ey0_ * K * 16)), (int((ex_ + 0.5) * K * 16), int(ey1_ * K * 16)), (226, 208, 150), max(3, K + 1), cv2.LINE_AA, 4)
    todo = []
    if keep_marks:                                                 # every arrow goes to its own mark: nearest pairs first
        pr = sorted(((g[0] - ax_) ** 2 + (g[1] - ay_) ** 2, ai, gi) for ai, (ax_, ay_, _) in enumerate(MAP_ARROWS.get(arrows_key, ())) for gi, g in enumerate(marks))
        ua, ug = set(), set()
        for _d, ai, gi in pr:
            if ai in ua or gi in ug: continue
            ua.add(ai); ug.add(gi); todo.append((MAP_ARROWS[arrows_key][ai], marks[gi]))
    for (ax_, ay_, _a), gm in todo:
        ang_ = round(np.degrees(np.arctan2(ay_ - gm[1], ax_ - gm[0])) / 45) * 45               # away from the mark
        px_ = gm[0] + (ax_ - gm[0]) * 1.35; py_ = gm[1] + (ay_ - gm[1]) * 1.35               # it moves outwards with the bigger mark
        cx, cy = (px_ + 0.5) * K, (py_ + 0.5) * K
        L = 7.5 * K; th = np.radians(ang_)
        base = [(1.0, 0.0), (-0.65, 0.85), (-0.2, 0.0), (-0.65, -0.85)]          # chevron: tip, wing, notch, wing
        chev = [(cx + L * (u * np.cos(th) - v * np.sin(th)), cy + L * (u * np.sin(th) + v * np.cos(th))) for u, v in base]
        poly(chev, (20, 30, 44), 2 * K); poly(chev, (255, 236, 190))
    im = Image.fromarray(out)
    if title and title_box is not None:
        from PIL import ImageDraw
        d = ImageDraw.Draw(im)
        bx, by, bw, bh = (int(v * K) for v in title_box[:4])
        fs = max(12 * K, int(bh * 1.1))
        if arrows_key in ('mhi', 'psi'): fs = max(fs, int(W * K / 55))
        font = find_font(fs)
        while d.textlength(title, font=font) > bw * (3.4 if arrows_key in ('mhi', 'psi') else 1.3) and fs > 8:
            fs -= 1; font = find_font(fs)
        d.text((max(bx, 12 * K) if arrows_key in ('mhi', 'psi') else bx + bw / 2 - d.textlength(title, font=font) / 2, by + bh / 2 - fs / 2 - 1), title, font=font, fill=(226, 208, 150))
    im.save(path)
    return len(doors)


def split_map_image(path, frac, title=None, title_at='under', src=None, bg=(20, 30, 44), sand=(226, 208, 150)):
    """Cuts a tall map at row frac*H and puts the two halves side by side (top half on the left), keeping the title."""
    import numpy as np, cv2
    from PIL import ImageDraw
    im = Image.open(path).convert("RGB"); a = np.array(im).astype(int); H, W = a.shape[:2]
    m = ((np.abs(a - np.array([20, 30, 44])).sum(2) > 60) & (np.abs(a - np.array([28, 44, 62])).sum(2) > 30)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((9, 9), np.uint8)))
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 20000 and st[i, cv2.CC_STAT_HEIGHT] < 150:      # title letters are not map: erased, we write the title again
            m[lab == i] = 0; a[lab == i] = (20, 30, 44)
    erased = (a == np.array(bg)).all(2) if src else None
    if src:   # cut the same pieces out of the original-art map (same geometry, original colours)
        o = np.array(Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)).astype(int)
        o[(np.abs(a - np.array([20, 30, 44])).sum(2) == 0) & (m == 0) & False] = bg
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] < 20000 and st[i, cv2.CC_STAT_HEIGHT] < 150:
                o[lab == i] = bg
        a = o
    im = Image.fromarray(a.astype(np.uint8))
    y = int(round(frac * H)); pad = max(30, W // 60)
    def box(mm, oy):
        ys, xs = np.where(mm); return xs.min() - pad, xs.max() + pad, ys.min() + oy - pad, ys.max() + oy + pad
    t = box(m[:y], 0); b = box(m[y:], y)
    t = (max(t[0], 0), min(t[1], W), max(t[2], 0), y); b = (max(b[0], 0), min(b[1], W), y, min(b[3], H))
    top = im.crop((t[0], t[2], t[1], t[3])); bot = im.crop((b[0], b[2], b[1], b[3]))
    for piece, edge_bottom in ((top, True), (bot, False)):                     # the cut walls get a closing line
        arr = np.array(piece); h_ = arr.shape[0]; th = max(5, W // 450)
        rows_ = slice(h_ - pad - th, h_ - pad) if edge_bottom else slice(pad, pad + th)
        band = slice(h_ - pad, h_) if edge_bottom else slice(0, pad)
        mm = (np.abs(arr[rows_].astype(int) - np.array(bg)).sum(2) > 60)
        for rr in range(rows_.start, rows_.stop):
            arr[rr][mm[rr - rows_.start]] = sand
        piece.paste(Image.fromarray(arr))
    gap = 3 * pad
    Wn = top.width + gap + bot.width; Hn = max(top.height, bot.height)
    out = Image.new("RGB", (Wn, Hn), tuple(bg)); out.paste(top, (0, 0)); out.paste(bot, (top.width + gap, 0))
    d = ImageDraw.Draw(out)
    if title:
        fs = max(36, int(W / 60)); font = find_font(fs)
        if title_at == 'topright':                                          # no free room under the top piece: the empty corner of the other half
            d.text((Wn - d.textlength(title, font=font) - 2 * pad, 2 * pad), title, font=font, fill=sand)
        else:
            d.text((top.width / 2 - d.textlength(title, font=font) / 2, max(top.height, 0) + (Hn - top.height) / 2 - fs / 2), title, font=font, fill=sand)
    out.save(path)
    return out.size


# ---------- map markers that are not checks: Ferryman's Wharf (teleport rooms) and Mirror of Life (save / heal / respawn rooms)
MARKERS = {"wharf": ("marker_wharf", "Ferryman's Wharf", "#3fc7c7"), "mirror": ("marker_mirror", "Mirror of Life", "#e66a9c"),
           "seal_ps": ("seal_ps", "Seal: Paris Streets", "#8fc4f2"), "seal_mh": ("seal_mh", "Seal: Main Hall", "#8fc4f2"),
           "seal_ct": ("seal_ct", "Seal: Clock Tower", "#8fc4f2"), "seal_nd": ("seal_nd", "Seal: Notre-Dame", "#8fc4f2")}


def marker_badge(kind, d, custom=None):
    """Round badge of diameter d: the user's own icon when given, otherwise an original generic glyph."""
    from PIL import ImageDraw
    if custom:
        im = Image.open(custom).convert("RGBA"); im.thumbnail((d, d), Image.LANCZOS)
        sq = Image.new("RGBA", (d, d), (0, 0, 0, 0)); sq.paste(im, ((d - im.width) // 2, (d - im.height) // 2)); return sq
    S = d * 4; col = MARKERS[kind][2]
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.ellipse([S * .04, S * .04, S * .96, S * .96], fill="#10161f", outline=col, width=max(3, S // 14))
    c, u = S / 2, S / 100.0
    if kind == "wharf":       # little boat on two waves
        g.polygon([(c - 26 * u, c + 6 * u), (c + 26 * u, c + 6 * u), (c + 16 * u, c + 20 * u), (c - 16 * u, c + 20 * u)], fill=col)
        g.polygon([(c, c - 30 * u), (c + 20 * u, c + 1 * u), (c, c + 1 * u)], fill="#f2f2f2")
        g.line([(c, c - 32 * u), (c, c + 6 * u)], fill="#f2f2f2", width=max(2, int(3 * u)))
        for k in (-1, 1): g.arc([c + k * 14 * u - 14 * u, c + 20 * u, c + k * 14 * u + 14 * u, c + 36 * u], 200, 340, fill=col, width=max(2, int(3 * u)))
    else:                     # heart inside a mirror frame
        g.rounded_rectangle([c - 24 * u, c - 32 * u, c + 24 * u, c + 32 * u], radius=int(18 * u), outline="#f2f2f2", width=max(2, int(3.5 * u)))
        g.ellipse([c - 15 * u, c - 14 * u, c, c + 3 * u], fill=col); g.ellipse([c, c - 14 * u, c + 15 * u, c + 3 * u], fill=col)
        g.polygon([(c - 15 * u, c - 4 * u), (c + 15 * u, c - 4 * u), (c, c + 18 * u)], fill=col)
    return im.resize((d, d), Image.LANCZOS)


def bake_markers(map_path, marks, sx, sy, size, icons_dir, share):
    """Draws the markers placed in the placer onto the map image (they are not checks, so they have no pin)."""
    marks = [m for m in marks if m and m[0] in MARKERS and not (share and m[0].startswith("seal_"))]
    if not marks: return 0
    im = Image.open(map_path).convert("RGBA"); d = int(size * 2)
    cache = {}
    # seals always go right next to a safe-room (mirror) icon, at the same height; one seal per area (the one closest to a mirror is kept)
    mirrors = [(x, y) for k, x, y in marks if k == "mirror"]
    if mirrors:
        keep, best = [], {}
        for kind, x, y in marks:
            if not kind.startswith("seal_"): keep.append([kind, x, y]); continue
            mx, my = min(mirrors, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
            dist = ((mx - x) ** 2 + (my - y) ** 2) ** .5
            if kind not in best or dist < best[kind][0]: best[kind] = (dist, mx, my)
        for kind, (dist, mx, my) in best.items():
            _si = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "seals", kind + ".png"))
            w = max(1, round(_si.width * int(d * 1.25) / _si.height))
            off = (d / 2 + d * 0.14 + w / 2) / sx               # px on the map -> placer coordinates
            keep.append([kind, mx + off, my])
        marks = keep
    for kind, x, y in marks:
        if kind not in cache:
            if kind.startswith("seal_"):      # the area seals: tall capsule glyphs, drawn as they are
                sp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "seals", kind + ".png")
                sim = Image.open(sp).convert("RGBA"); hh = int(d * 1.25)
                cache[kind] = sim.resize((max(1, round(sim.width * hh / sim.height)), hh), Image.LANCZOS)
            else:
                cp = None if share else find_custom(icons_dir, MARKERS[kind][0])
                cache[kind] = marker_badge(kind, d, cp)
        b = cache[kind]; im.alpha_composite(b, (int(round(x * sx - b.width / 2)), int(round(y * sy - b.height / 2))))
    im.convert("RGB").save(map_path)
    return len(marks)


def glyph_icon(path, code, label, cat, size=64):
    """Original generic icon: simple geometric symbol per kind of item, own colours."""
    from PIL import ImageDraw
    if not code.startswith("chest_"):
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import glyphs
            glyphs.draw(code, size).save(path); return
        except Exception as e:
            print("glyphs fallback for", code, e)
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = {"skill": "#7b5cd6", "key": "#d2a23a", "eye": "#c24e6a", "weapon": "#4f86c6", "virtue": "#3fa58a",
           "aug": "#d9794a", "tarot": "#8a6fb0", "chest": "#b08850"}.get(cat, "#888888")
    d.rounded_rectangle([8, 8, S - 8, S - 8], radius=S // 6, fill="#1d2430", outline=col, width=S // 24)
    c, r = S // 2, S // 3
    w = S // 14
    if cat == "key":
        d.ellipse([c - r, c - r - S // 12, c, c - r // 4 - S // 12 + r], outline=col, width=w)
        d.line([c - r // 2, c + S // 12, c + r, c + r], fill=col, width=w)
        d.line([c + r // 2, c + r // 2 + S // 24, c + r // 2 + S // 10, c + r // 2 - S // 12], fill=col, width=w)
    elif cat == "eye":
        d.ellipse([c - r, c - r // 2, c + r, c + r // 2], outline=col, width=w)
        d.ellipse([c - r // 3, c - r // 3, c + r // 3, c + r // 3], fill=col)
    elif cat == "weapon":
        n = code
        if "whip" in n or n in ("morning_star", "vampire_killer"):
            d.arc([c - r, c - r, c + r, c + r], 200, 520, fill=col, width=w)
        elif "shield" in n or "aegis" in n:
            d.line([c - r, c + r, c + r // 2, c - r // 2], fill=col, width=w)
            d.polygon([(c + r // 4, c), (c + r, c), (c + r, c + r // 2), (c + r // 2 + r // 4, c + r), (c + r // 4, c + r // 2)], outline=col, width=w // 2 + 2)
        elif n in ("cestus", "jewel_knuckles", "fists_of_talos", "bernhard_s_wrath"):
            d.rounded_rectangle([c - r // 1.3, c - r // 2, c + r // 1.3, c + r // 2], radius=S // 12, outline=col, width=w)
            for k in range(4): d.line([c - r // 2 + k * r // 3, c - r // 3, c - r // 2 + k * r // 3, c + r // 6], fill=col, width=w // 2 + 1)
        elif n in ("lance", "halberd", "gungnir", "chauve_souris"):
            d.line([c - r, c + r, c + r // 2, c - r // 2], fill=col, width=w // 2 + 2)
            d.polygon([(c + r // 2, c - r // 2 - S // 8), (c + r // 2 + S // 14, c - r // 2), (c + r // 2 - S // 14, c - r // 2)], fill=col)
        else:
            dual = n in ("pair_longswords", "rapiers", "almace", "war_famine")
            for k in ((-S // 10, S // 10) if dual else (0,)):
                d.line([c - r + k, c + r, c + r + k, c - r], fill=col, width=w)
                d.line([c - r // 2 + k, c + r // 3, c + k, c + r // 1.5], fill=col, width=w)
    elif cat == "virtue":
        d.polygon([(c - r, c - r), (c + r, c - r), (c + r, c), (c, c + r + S // 12), (c - r, c)], outline=col, width=w)
    elif cat == "aug":
        d.rectangle([c - r // 1.4, c - r, c + r // 1.4, c + r], outline=col, width=w)
        d.line([c, c - r, c, c + r], fill=col, width=w // 2)
    elif cat == "tarot":
        d.rounded_rectangle([c - r // 1.5, c - r, c + r // 1.5, c + r], radius=S // 20, outline=col, width=w)
        d.ellipse([c - r // 4, c - r // 4, c + r // 4, c + r // 4], fill=col)
    elif cat == "chest":
        d.rectangle([c - r, c - r // 2, c + r, c + r // 1.5], outline=col, width=w)
        d.line([c - r, c, c + r, c], fill=col, width=w // 2)
        if code == "chest_opened": d.polygon([(c - r, c - r // 2), (c + r, c - r // 2), (c + r - S // 12, c - r)], outline=col)
    else:  # skills
        pts = [(c + int(r * (1 if k % 2 == 0 else .45) * __import__("math").cos(k * 3.14159 / 4 - 1.5708)), c + int(r * (1 if k % 2 == 0 else .45) * __import__("math").sin(k * 3.14159 / 4 - 1.5708))) for k in range(8)]
        d.polygon(pts, outline=col, width=w // 2 + 2)
    font = find_font(S // 5)
    tw = d.textlength(label, font=font)
    d.text(((S - tw) / 2, S - S // 4 - 6), label, font=font, fill="#f2f2f2")
    im.resize((size, size), Image.LANCZOS).save(path)


def make_chest(path, opened):
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    body = "#555555" if opened else "#8a5a2b"
    trim = "#888888" if opened else "#e0b030"
    d.rectangle([3, 10, 20, 20], fill=body, outline=trim, width=1)
    if opened:
        d.polygon([(3, 10), (20, 10), (22, 4), (5, 4)], fill="#444444", outline=trim)
    else:
        d.rectangle([3, 5, 20, 11], fill=body, outline=trim, width=1)
        d.rectangle([10, 9, 13, 13], fill=trim)
    im.save(path)


def make_map(path, title, rooms, regions_used):
    """rooms: list of (display, region, [check names]). One small slot per check inside its room tile.
    Writes the image and returns ({(display, check): (x, y)}, (W, H))."""
    total = sum(len(r[2]) for r in rooms)
    cols = 4 if total > 30 else 3
    tw, gap, margin, head, foot, pitch = 240, 14, 20, 58, 40, 28
    per = (tw - 16) // pitch
    f = find_font(13)
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    tiles = []
    for disp, region, checks in rooms:
        lines, cur = [], ""
        for w in disp.split():
            t = (cur + " " + w).strip()
            if probe.textlength(t, font=f) <= tw - 20:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        lines = lines[:3]
        lab = 16 * len(lines) + 14
        nrows = max(1, math.ceil(len(checks) / per))
        tiles.append((disp, region, checks, lines, lab, lab + nrows * pitch + 6))
    rows_ = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    H = head + sum(max(t[5] for t in r) for r in rows_) + gap * (len(rows_) - 1) + foot + margin
    W = margin * 2 + cols * tw + (cols - 1) * gap
    im = Image.new("RGB", (W, H), "#15151d")
    d = ImageDraw.Draw(im)
    d.text((margin, 12), title, font=find_font(24), fill="#f0e6c8")
    d.text((margin, 42), "schematic room map, not to scale - one slot per check", font=find_font(11), fill="#8a8a99")
    pos = {}
    y = head
    for r in rows_:
        rh = max(t[5] for t in r)
        for c, (disp, region, checks, lines, lab, th) in enumerate(r):
            x = margin + c * (tw + gap)
            col = REGION_COLORS.get(region, "#888888")
            d.rounded_rectangle([x, y, x + tw, y + th], radius=8, fill="#262634", outline=col, width=2)
            ty = y + 8
            for ln in lines:
                d.text((x + 10, ty), ln, font=f, fill="#e8e8f0")
                ty += 16
            for i, ck in enumerate(checks):
                rr, cc = divmod(i, per)
                pos[(disp, ck)] = (x + 8 + pitch // 2 + cc * pitch, y + lab + pitch // 2 + rr * pitch - 4)
        y += rh + gap
    ly, lx, lf = H - foot + 6, margin, find_font(11)
    for rg in regions_used:
        d.rectangle([lx, ly + 3, lx + 10, ly + 13], fill=REGION_COLORS.get(rg, "#888"))
        d.text((lx + 15, ly), rg, font=lf, fill="#b8b8c8")
        lx += 15 + int(d.textlength(rg, font=lf)) + 16
        if lx > W - 150:
            lx, ly = margin, ly + 16
    im.save(path)
    return pos, (W, H)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("out")
    ap.add_argument("--pins")
    ap.add_argument("--maps-dir")
    ap.add_argument("--icons-dir")
    ap.add_argument("--bundle")
    ap.add_argument("--maps-ready", action="store_true", help="the bundle maps are already the redrawn ones (the placer ships them): --share keeps them as they are")
    ap.add_argument("--share", action="store_true", help="shareable build: maps redrawn in own palette, icons replaced by original generic glyphs")
    ap.add_argument("--version", default="0.1")
    a = ap.parse_args()
    if a.bundle:
        bp_, bm_, bi_ = unpack_bundle(a.bundle)
        a.pins, a.maps_dir, a.icons_dir = a.pins or bp_, a.maps_dir or bm_, a.icons_dir or bi_

    data = json.load(open(a.data, encoding="utf-8"))
    LOC, ITM = data["locations"], data["items"]
    pins_override = json.load(open(a.pins)) if a.pins else {}
    out = a.out
    for sub in ("images/items", "images/maps", "items", "maps", "locations", "layouts",
                "scripts/logic", "scripts/autotracking"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)

    # ---- items
    code_of = {ap_name: code for code, _n, ap_name, *_ in ITEMS}
    needed = set()
    for t in list(data["location_rules"].values()) + list(data["ending_rules"].values()) + [c[2] for c in data["connections"]]:
        tree_items(t, needed)
    missing = sorted(n for n in needed if n not in code_of and not (n.startswith("Progressive ") and (ITM[n]["cat"] == "WEAPON" or n == "Progressive Virtue")))
    assert not missing, "rule items without a tracker item: %s" % missing
    for n in code_of:
        assert n in ITM, "tracker item %s not in the APWorld item table" % n

    items_json = []
    for code, name, ap_name, typ, label, cat, mx in ITEMS:
        make_icon(os.path.join(out, "images/items", code + ".png"), label, CAT_COLORS[cat])
        cp = find_custom(a.icons_dir, code)
        if a.share:
            glyph_icon(os.path.join(out, "images/items", code + ".png"), code, label, cat); cp = None
        if cp:
            install_icon(cp, os.path.join(out, "images/items", code + ".png"))
        e = {"name": name, "type": typ, "img": "images/items/%s.png" % code, "codes": code}
        if typ == "consumable":
            e.update({"min_quantity": 0, "max_quantity": mx, "increment": 1, "decrement": 1})
        items_json.append(e)
    json.dump(items_json, open(os.path.join(out, "items/items.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    # ---- group locations into area -> room -> checks
    tree = {k: {} for k, *_ in AREAS}
    for name, l in LOC.items():
        area, room, disp, check = split_location(name)
        r = tree[area].setdefault(room, {"display": disp, "checks": [], "regions": []})
        r["checks"].append((check, l["id"], name))
        r["regions"].append(l["region"])

    region_order = [c[0] for c in data["connections"]]  # rough progression order
    def region_rank(rg):
        for i, c in enumerate(data["connections"]):
            if c[1] == rg:
                return i
        return -1

    maps_json, loc_mapping, area_files = [], {}, []
    interior_tabs = []
    pin_sizes = pins_override.get("_image_sizes", {})
    for key, disp_area, _p in AREAS:
        rooms = tree[key]
        for r in rooms.values():
            r["main_region"] = max(set(r["regions"]), key=r["regions"].count)
        ordered = sorted(rooms.items(), key=lambda kv: (region_rank(kv[1]["main_region"]), kv[1]["display"]))
        used = []
        for _k, r in ordered:
            if r["main_region"] not in used:
                used.append(r["main_region"])
        entries = []  # (room display, check name, ap id or None, access rule)
        room_list = []
        for _k, r in ordered:
            cks = sorted(r["checks"], key=lambda c: c[2])
            room_list.append((r["display"], r["main_region"], [c[0] for c in cks]))
            entries += [(r["display"], c[0], c[1], "$loc|%d" % c[1], c[2]) for c in cks]
        if key == "mq":
            ends = ["Bad Ending", "Neutral Ending", "True Ending"]
            room_list.append(("Endings", "Master's Quarter", ends))
            entries += [("Endings", en, None, "$ending|%d" % i, en) for i, en in enumerate(ends, 1)]
        map_path = os.path.join(out, "images/maps", key + ".png")
        if key == "wom" and not a.share and a.icons_dir and os.path.exists(os.path.join(a.icons_dir, "tarot_self.png")):
            import wom_art
            pos, (W, H) = wom_art.make_wom_map(map_path, disp_area, room_list, a.icons_dir)
        else:
            pos, (W, H) = make_map(map_path, disp_area, room_list, used)
        custom = bool(a.maps_dir) and os.path.exists(os.path.join(a.maps_dir, key + ".png"))
        size, sx, sy = 22, 1.0, 1.0
        if custom:
            shutil.copy(os.path.join(a.maps_dir, key + ".png"), map_path)
            if a.share and not a.maps_ready:
                from_sz = pins_override.get("_image_sizes", {}).get(key)
                im_ = Image.open(map_path)
                dsx = im_.width / from_sz[0] if from_sz else 1.0
                dsy = im_.height / from_sz[1] if from_sz else 1.0
                im_.close()
                dpts = [(x * dsx, y * dsy) for x, y in pins_override.get("_doors", {}).get(key, [])]
                nd = restyle_map(map_path, disp_area, dpts, MAP_REMOVE.get(key, ()), MAP_EXTRA_FLOOR.get(key, ()), key in MAP_KEEP_MARKS, key)
                print("share: %s redrawn, %d doors" % (key, nd))
            W, H = Image.open(map_path).size
            size = max(16, min(30, W // 75))
            ps = pin_sizes.get(key)
            if ps and tuple(ps) != (W, H):
                sx, sy = W / ps[0], H / ps[1]
        if custom:
            nmk = bake_markers(map_path, pins_override.get("_marks", {}).get(key, []), sx, sy, size, a.icons_dir, a.share)
            if nmk: print("markers: %s %d drawn" % (key, nmk))
            if key == "nd" and not a.share:
                import sheets
                print("note sheets strip: nd ->", sheets.append_strip(map_path))
            if key == "l" and not a.share:
                import sheets
                print("library panels strip: l ->", sheets.append_library_strip(map_path))
        maps_json.append({"name": key, "location_size": size, "location_border_thickness": 2,
                          "img": "images/maps/%s.png" % key})
        # interior tab of the area: its own map image, same pool of checks (each check is pinned on whichever map it is on)
        ik = INTERIOR.get(key)
        iinfo = None
        if ik and a.maps_dir and os.path.exists(os.path.join(a.maps_dir, ik[0] + ".png")):
            ipath = os.path.join(out, "images/maps", ik[0] + ".png")
            shutil.copy(os.path.join(a.maps_dir, ik[0] + ".png"), ipath)
            if a.share and not a.maps_ready:
                from_sz = pins_override.get("_image_sizes", {}).get(ik[0])
                im_ = Image.open(ipath)
                dsx_ = im_.width / from_sz[0] if from_sz else 1.0
                im_.close()
                restyle_map(ipath, ik[1], (), (), (), False, ik[0])
            iW, iH = Image.open(ipath).size
            isz = max(16, min(30, iW // 75))
            ips = pin_sizes.get(ik[0])
            isx, isy = (iW / ips[0], iH / ips[1]) if ips and tuple(ips) != (iW, iH) else (1.0, 1.0)
            iinfo = (ik[0], isz, isx, isy)
            bake_markers(ipath, pins_override.get("_marks", {}).get(ik[0], []), isx, isy, isz, a.icons_dir, a.share)
            maps_json.append({"name": ik[0], "location_size": isz, "location_border_thickness": 2, "img": "images/maps/%s.png" % ik[0]})
            interior_tabs.append((ik[0], ik[1], key))
        children, names, parked = [], set(), 0
        for room_disp, check, lid, rule, full in entries:
            ov = pins_override.get("%s/%s" % (key, full))
            iov = pins_override.get("%s/%s" % (iinfo[0], full)) if iinfo else None
            mls = []
            if iov:
                mls.append({"map": iinfo[0], "x": int(iov[0] * iinfo[2]), "y": int(iov[1] * iinfo[3])})
            if ov:
                x, y = ov[0] * sx, ov[1] * sy
            elif iov:
                x = y = None
            elif custom:  # not placed yet: park it along the top edge so it stays visible
                x, y, parked = size + parked * size * 1.3, size, parked + 1
            else:
                x, y = pos[(room_disp, check)]
            nm = full  # exact Archipelago location name
            assert nm not in names, nm
            names.add(nm)
            if x is not None:
                mls.insert(0, {"map": key, "x": int(x), "y": int(y)})
            for ex, ey in EXTRA_PINS.get((key, full), []):
                mls.append({"map": key, "x": int(ex * sx), "y": int(ey * sy)})
            children.append({"name": nm, "map_locations": mls,
                             "sections": [{"name": full, "item_count": 1,
                                           "access_rules": [rule]}]})
            if lid is not None:
                loc_mapping[lid] = "@%s/%s/%s" % (disp_area, nm, full)
        # checks pinned on the very same spot are one pin: one location node, one section per check (exact AP names kept)
        spots, order = [], []
        for ch in children:
            ml = ch["map_locations"][0] if ch["map_locations"] else None
            if not (ml and pins_override.get("%s/%s" % (ml["map"], ch["name"]))):
                order.append([ch]); continue
            thr = 12 * (sx if ml["map"] == key else (iinfo[2] if iinfo else 1.0))      # placer pins within 12 px = same spot
            for cl in spots:
                m0 = cl[0]["map_locations"][0]
                if m0["map"] == ml["map"] and abs(m0["x"] - ml["x"]) <= thr and abs(m0["y"] - ml["y"]) <= thr:
                    cl.append(ch); break
            else:
                spots.append([ch]); order.append(spots[-1])
        children, used = [], set()
        for grp_ in order:
            if len(grp_) == 1:
                children.append(grp_[0]); used.add(grp_[0]["name"]); continue
            _rp = {g["name"].split(" : ")[0] for g in grp_}
            if len(_rp) == 1:
                base = _rp.pop()
            else:
                base = os.path.commonprefix([g["name"] for g in grp_]).rstrip(" :-(")
                base = base[:base.rfind(" ")] if base and any(g["name"] != base and not g["name"].startswith(base + " ") for g in grp_) else base
                base = base or ("Endings" if key == "mq" else grp_[0]["name"].split(" : ")[0])
            gname, n_ = base, 2
            while gname in used or gname in names:
                gname = "%s #%d" % (base, n_); n_ += 1
            used.add(gname)
            mls_all = []
            for g in grp_:
                for m in g["map_locations"]:
                    if not any(o["map"] == m["map"] for o in mls_all): mls_all.append(m)
            children.append({"name": gname, "map_locations": mls_all, "sections": [sc for g in grp_ for sc in g["sections"]]})
            for g in grp_:
                for lid_, path_ in list(loc_mapping.items()):
                    if path_ == "@%s/%s/%s" % (disp_area, g["name"], g["sections"][0]["name"]):
                        loc_mapping[lid_] = "@%s/%s/%s" % (disp_area, gname, g["sections"][0]["name"])
        fn = "locations/%s.json" % key
        json.dump([{"name": disp_area, "children": children}], open(os.path.join(out, fn), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        area_files.append(fn)
    json.dump(maps_json, open(os.path.join(out, "maps/maps.json"), "w", encoding="utf-8"), indent=2)
    assert len(loc_mapping) == len(LOC), (len(loc_mapping), len(LOC))

    # ---- logic data (Lua)
    L = ["-- Rules data, from the CBC APWorld (RuleTable.py). Built by tools/build_pack.py: change the tool, not this file.\n",
         "RULES_DATA = {\n  connections = {\n"]
    for src, dst, rule in data["connections"]:
        L.append("    {src=%s, dst=%s, rule=%s},\n" % (q(src), q(dst), lua_tree(rule)))
    L.append("  },\n  locations = {\n")
    by_region = {}
    for name, l in LOC.items():
        L.append("    [%d] = {region=%s, rule=%s},\n" % (l["id"], q(l["region"]), lua_tree(data["location_rules"][name])))
        by_region.setdefault(l["region"], []).append(l["id"])
    L.append("  },\n  region_locations = {\n")
    for rg, ids in by_region.items():
        L.append("    [%s] = {%s},\n" % (q(rg), ",".join(str(i) for i in ids)))
    L.append("  },\n  endings = {\n")
    for i, en in enumerate(["Bad Ending", "Neutral Ending", "True Ending"], 1):
        L.append("    [%d] = {name=%s, region=%s, rule=%s},\n" % (i, q(en), q(data["endings"][en]["region"]), lua_tree(data["ending_rules"][en])))
    L.append("  },\n}\n\nITEM_CODES = {\n")
    for code, _n, ap_name, *_ in ITEMS:
        L.append("  [%s] = %s,\n" % (q(ap_name), q(code)))
    L.append("}\n\nWEAPON_TIERS = {\n")
    for ap_name, code in code_of.items():
        i = ITM[ap_name]
        if i["cat"] == "WEAPON" and i["tier"]:
            L.append("  [%s] = {%s, %d},\n" % (q(ap_name), q(i["group"]), i["tier"]))
    L.append("}\n\nPROG_CODES = {}\n\n")
    L.append("-- \"Progressive <class>\" as used in rules: how many weapons of the class are owned\nPROG_GROUPS = {\n")
    for n, i in ITM.items():
        if i["cat"] == "WEAPON" and i["tier"] is None and n.startswith("Progressive "):
            g = n[len("Progressive "):]
            L.append("  [%s] = {%s},\n" % (q(n), ", ".join(q(code_of[w]) for w, wi in sorted(((w, wi) for w, wi in ITM.items() if wi["cat"] == "WEAPON" and wi["group"] == g and wi["tier"]), key=lambda x: x[1]["tier"]))))
    L.append("  [\"Progressive Virtue\"] = {%s},\n" % ", ".join(q(code_of[n]) for n in VIRT_ORDER))
    L.append("}\n\n")
    L.append("-- order in which the progressive virtue gives them (the 5th is The Self); same as progressive_virtue_order in Rules.py\n")
    L.append('VIRTUE_ORDER = {"Virtue of Courage", "Virtue of Temperance", "Virtue of Justice", "Virtue of Prudence", "Tarot : The Self"}\n\n')
    L.append('GROUP_CODES = {["Heart Fragments"] = {"brave_heart", "wise_heart"}}\n')
    open(os.path.join(out, "scripts/logic/rules_data.lua"), "w", encoding="utf-8").write("".join(L))

    # ---- autotracking mappings
    M = ["-- Built by tools/build_pack.py. AP item id -> {tracker code, type}\nITEM_MAPPING = {\n"]
    for code, _n, ap_name, typ, *_ in ITEMS:
        M.append("  [%d] = {%s, %s}, -- %s\n" % (ITM[ap_name]["id"], q(code), q(typ), ap_name))
    M.append("}\n\n-- Progressive weapon items tier order\nPROG_WEAPONS = {\n")
    for g in ['Whip', 'OHSword', 'THSword', 'Dual Blades', 'Spear', 'Fists', 'Sword and Shield']:
        pid = ITM["Progressive " + g]["id"]
        M.append("  [%d] = {%s},\n" % (pid, ", ".join(q(code_of[n]) for n, i in sorted(((n, i) for n, i in ITM.items() if i["cat"] == "WEAPON" and i["group"] == g and i["tier"]), key=lambda x: x[1]["tier"]))))
    M.append("  [%d] = {%s}, -- Progressive Virtue\n" % (ITM["Progressive Virtue"]["id"], ", ".join(q(code_of[n]) for n in VIRT_ORDER)))
    M.append("}\n")
    open(os.path.join(out, "scripts/autotracking/item_mapping.lua"), "w", encoding="utf-8").write("".join(M))
    Lm = ["-- Built by tools/build_pack.py. AP location id -> tracker section path\nLOCATION_MAPPING = {\n"]
    for lid in sorted(loc_mapping):
        Lm.append("  [%d] = %s,\n" % (lid, q(loc_mapping[lid])))
    Lm.append("}\n")
    open(os.path.join(out, "scripts/autotracking/location_mapping.lua"), "w", encoding="utf-8").write("".join(Lm))

    # ---- layouts
    def grid(rows, size=40):
        return {"type": "itemgrid", "item_size": str(size), "item_margin": "2,2", "h_alignment": "left", "rows": rows}

    def grp(title, rows):
        return {"type": "group", "header": title, "content": grid(rows)}

    tarot_codes = ["tarot_" + s for s, _ in TAROT]
    # items live in one low strip under the map (maps are wider than tall): groups side by side, two rows each
    items_panel = {"type": "array", "orientation": "horizontal", "h_alignment": "left", "content": [
        grp("Skills / Eyes", [["arcane_whip", "holy_light", "aerial_rush", "smash", "double_jump"], ["oozing_eye", "trembling_eye", "thrilling_eye"]]),
        grp("Keys", [["fallen_key", "warrior_key", "prophetess_key"], ["paintbrush", "obol", "shadow_confronted"]]),
        grp("Virtues / Augs", [["virtue_courage", "virtue_temperance", "virtue_justice", "virtue_prudence"], ["brave_heart", "wise_heart", "atk_book", "def_book"]]),
        grp("Weapons", [["whip", "thorn_whip", "morning_star", "vampire_killer", "longsword", "bastard_sword", "joyeuse", "valmanway",
                         "burnt_sword_of_fierbois", "claymore", "durandal", "excalibur", "pair_longswords", "rapiers", "almace", "war_famine"],
                        ["lance", "halberd", "gungnir", "chauve_souris", "cestus", "jewel_knuckles", "fists_of_talos", "bernhard_s_wrath",
                         "rusted_harpe_and_aegis", "fleuret_and_tower_shield", "arondight_and_lancelot_s_shield", "alucard_s_sword_and_shield"]]),
        grp("Tarot Cards", [tarot_codes[:8], tarot_codes[8:]]),
    ]}
    json.dump({"items_panel": items_panel}, open(os.path.join(out, "layouts/items.json"), "w"), indent=2)
    tabs = []
    for key, disp, _p in AREAS:
        tabs.append({"title": disp, "content": {"type": "map", "maps": [key]}})
        for ik_, idisp, parent in interior_tabs:
            if parent == key:
                tabs.append({"title": idisp, "content": {"type": "map", "maps": [ik_]}})
    tracker = {
        "tracker_default": {"type": "container", "background": "#10101a", "content": {
            "type": "dock", "content": [
                {"type": "array", "orientation": "vertical", "dock": "bottom", "content": [{"type": "layout", "key": "items_panel"}]},
                {"type": "tabbed", "tabs": tabs}]}},
        "tracker_broadcast": {"type": "container", "background": "#10101a", "content": {"type": "layout", "key": "items_panel"}},
    }
    json.dump(tracker, open(os.path.join(out, "layouts/tracker.json"), "w"), indent=2)

    # ---- manifest + init
    manifest = {"name": "Castlevania: Belmont's Curse", "game_name": GAME,
                "package_version": a.version, "package_uid": "cbc_archipelago_tracker",
                "author": "Heldof",
                "variants": {"map_tracker": {"display_name": "Map Tracker", "flags": ["ap", "uat"]}}}
    json.dump(manifest, open(os.path.join(out, "manifest.json"), "w"), indent=2)
    init = ['-- Castlevania: Belmont\'s Curse PopTracker pack\n',
            'ScriptHost:LoadScript("scripts/logic/rules_data.lua")\n',
            'ScriptHost:LoadScript("scripts/logic/logic.lua")\n',
            'Tracker:AddItems("items/items.json")\n',
            'Tracker:AddMaps("maps/maps.json")\n']
    for fn in area_files:
        init.append('Tracker:AddLocations("%s")\n' % fn)
    init += ['Tracker:AddLayouts("layouts/items.json")\n',
             'Tracker:AddLayouts("layouts/tracker.json")\n',
             'if PopVersion and PopVersion >= "0.18.0" then\n  ScriptHost:LoadScript("scripts/autotracking/archipelago.lua")\n  ScriptHost:LoadScript("scripts/autotracking/area_tabs.lua")\nend\n']
    open(os.path.join(out, "scripts/init.lua"), "w", encoding="utf-8").write("".join(init))

    # ---- hand-written files (logic interpreter, autotracking, README)
    static = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
    if os.path.isdir(static):
        shutil.copytree(static, out, dirs_exist_ok=True)
    print("built:", len(LOC), "locations,", len(ITEMS), "tracker items,", len(AREAS), "maps ->", out)


if __name__ == "__main__":
    main()
