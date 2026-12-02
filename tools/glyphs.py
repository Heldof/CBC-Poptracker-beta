"""Original item pictograms for the shareable build (drawn from scratch, nothing traced from the game).
Same layout language as the game's inventory: shield plates for skills, diamond plates for tarot,
tall stained-glass cards for virtues, orbs for eyes, a diagonal weapon on a dark plate.
draw(code, size) -> RGBA image."""
import math
from PIL import Image, ImageDraw, ImageFilter

N = 256            # drawing canvas, downsampled at the end
GOLD, DARK, INK = "#d6a94a", "#17131d", "#0d0a12"


def _new():
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _rot(layer, ang, c=(N // 2, N // 2)):
    return layer.rotate(ang, resample=Image.BICUBIC, center=c)


def _glow(im, col, cx, cy, r, a=110):
    g = Image.new("RGBA", (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (a,) if isinstance(col, tuple) else col)
    g = g.filter(ImageFilter.GaussianBlur(r / 2.2))
    im.alpha_composite(g)


def _rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- plates
def plate_square(col):
    im, d = _new()
    d.rounded_rectangle([6, 6, N - 6, N - 6], radius=34, fill=DARK, outline=col, width=7)
    d.rounded_rectangle([20, 20, N - 20, N - 20], radius=24, outline=_rgb(col) + (70,), width=3)
    _glow(im, _rgb(col), N // 2, N // 2, 70, 50)
    return im


def plate_shield(col):
    im, d = _new()
    pts = [(28, 20), (N - 28, 20), (N - 28, 140), (N // 2, N - 14), (28, 140)]
    d.polygon(pts, fill=DARK, outline=col, width=8)
    d.line([(40, 34), (N - 40, 34)], fill=_rgb(col) + (120,), width=3)
    _glow(im, _rgb(col), N // 2, 110, 60, 55)
    return im


def plate_diamond(col, fill="#1a1422"):
    im, d = _new()
    c = N // 2
    d.polygon([(c, 8), (N - 8, c), (c, N - 8), (8, c)], fill=fill, outline=GOLD, width=8)
    d.polygon([(c, 34), (N - 34, c), (c, N - 34), (34, c)], outline=_rgb(col) + (200,), width=4)
    _glow(im, _rgb(col), c, c, 56, 70)
    return im


def plate_card(cols):
    """tall stained-glass card: vertical bands of glass between lead lines"""
    im, d = _new()
    x0, x1, y0, y1 = 52, N - 52, 8, N - 8
    d.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=DARK, outline=GOLD, width=7)
    w = (x1 - x0 - 16) / 3
    for i, c in enumerate(cols):
        xa = x0 + 8 + i * w
        d.rectangle([xa + 2, y0 + 12, xa + w - 2, y1 - 12], fill=_rgb(c) + (150,))
    return im


def plate_orb(col, dark):
    im, d = _new()
    c = N // 2
    d.ellipse([10, 10, N - 10, N - 10], fill=col, outline=INK, width=8)
    for i in range(14, 70, 7):                       # soft shading rings
        t = i / 70
        a = tuple(int(x * (1 - .45 * t)) for x in _rgb(col))
        d.ellipse([10 + i, 10 + i, N - 10 - i, N - 10 - i], fill=a + (255,)) if False else None
    hi = Image.new("RGBA", (N, N), (0, 0, 0, 0)); hd = ImageDraw.Draw(hi)
    hd.ellipse([46, 30, 130, 96], fill=(255, 255, 255, 90))
    hi = hi.filter(ImageFilter.GaussianBlur(12)); im.alpha_composite(hi)
    return im


# ---------------------------------------------------------------- symbols (centered, ~ 120 px box)
def sym_star(d, c, r, col, n=4, inner=.35, w=0):
    pts = []
    for k in range(n * 2):
        rr = r if k % 2 == 0 else r * inner
        a = math.pi * k / n - math.pi / 2
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    d.polygon(pts, fill=col)


def sym_heart(d, c, r, col, outline=None):
    x, y = c
    d.ellipse([x - r, y - r * .9, x, y + r * .1], fill=col)
    d.ellipse([x, y - r * .9, x + r, y + r * .1], fill=col)
    d.polygon([(x - r * .97, y - r * .15), (x + r * .97, y - r * .15), (x, y + r * 1.0)], fill=col)


def sym_flame(d, c, r, col, core="#fff0b0"):
    x, y = c
    d.polygon([(x, y - r * 1.15), (x + r * .55, y - r * .2), (x + r * .8, y + r * .35), (x + r * .4, y + r * .95),
               (x - r * .4, y + r * .95), (x - r * .8, y + r * .35), (x - r * .45, y - r * .25), (x - r * .2, y - r * .55)], fill=col)
    d.polygon([(x, y - r * .2), (x + r * .3, y + r * .4), (x + r * .15, y + r * .8), (x - r * .15, y + r * .8), (x - r * .3, y + r * .4)], fill=core)


def sym_cross(d, c, r, col, w=None):
    w = w or r * .28
    d.rectangle([c[0] - w / 2, c[1] - r, c[0] + w / 2, c[1] + r], fill=col)
    d.rectangle([c[0] - r * .7, c[1] - r * .45, c[0] + r * .7, c[1] - r * .45 + w], fill=col)


def sym_eye(d, c, r, col, pupil="#101010"):
    x, y = c
    d.polygon([(x - r, y), (x - r * .4, y - r * .5), (x + r * .4, y - r * .5), (x + r, y), (x + r * .4, y + r * .5), (x - r * .4, y + r * .5)], fill=col)
    d.ellipse([x - r * .3, y - r * .3, x + r * .3, y + r * .3], fill=pupil)
    d.ellipse([x - r * .1, y - r * .22, x + r * .08, y - r * .04], fill="#ffffff")


def sym_sword(d, c, r, col, guard=None, blade_w=None, pommel=None):
    """upright sword centred at c, length 2r"""
    x, y = c
    bw = blade_w or r * .16
    guard = guard or col
    d.polygon([(x - bw, y + r * .1), (x - bw, y - r * .8), (x, y - r * 1.05), (x + bw, y - r * .8), (x + bw, y + r * .1)], fill=col)
    d.line([x, y - r * .85, x, y + r * .05], fill="#ffffff", width=max(2, int(bw * .35)))
    d.rounded_rectangle([x - r * .5, y + r * .1, x + r * .5, y + r * .24], radius=4, fill=guard)
    d.rectangle([x - bw * .6, y + r * .24, x + bw * .6, y + r * .8], fill="#6b4a2b")
    d.ellipse([x - bw * 1.1, y + r * .76, x + bw * 1.1, y + r * 1.0], fill=guard)


def sym_shield(d, c, r, col, edge="#f0e4c0"):
    x, y = c
    d.polygon([(x - r * .8, y - r * .8), (x + r * .8, y - r * .8), (x + r * .8, y + r * .1), (x, y + r * 1.0), (x - r * .8, y + r * .1)], fill=col, outline=edge, width=6)


def sym_coin(d, c, r, col):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline="#7a5a14", width=6)
    d.ellipse([x - r * .72, y - r * .72, x + r * .72, y + r * .72], outline="#7a5a14", width=4)


def sym_scales(d, c, r, col):
    x, y = c
    d.line([x, y - r, x, y + r * .8], fill=col, width=9)
    d.line([x - r * .9, y - r * .55, x + r * .9, y - r * .55], fill=col, width=9)
    for sx in (-.9, .9):
        d.line([x + sx * r, y - r * .55, x + sx * r * .6, y + r * .1], fill=col, width=4)
        d.line([x + sx * r, y - r * .55, x + sx * r * 1.4, y + r * .1], fill=col, width=4)
        d.pieslice([x + sx * r - r * .55, y - r * .15, x + sx * r + r * .55, y + r * .65], 0, 180, fill=col)
    d.rectangle([x - r * .5, y + r * .78, x + r * .5, y + r * .95], fill=col)


def sym_cup(d, c, r, col):
    x, y = c
    d.pieslice([x - r * .8, y - r * .9, x + r * .8, y + r * .5], 0, 180, fill=col)
    d.rectangle([x - r * .8, y - r * .45, x + r * .8, y - r * .3], fill=col)
    d.rectangle([x - r * .1, y + r * .2, x + r * .1, y + r * .75], fill=col)
    d.rounded_rectangle([x - r * .5, y + r * .72, x + r * .5, y + r * .9], radius=4, fill=col)


def sym_wing(d, c, r, col):
    x, y = c
    for i in range(3):
        o = i * r * .5
        d.polygon([(x - r * .9, y + r * .4 - o * .2), (x + r * .6 - o * .15, y - r * .6 + o * .35 - r * .15),
                   (x + r * .95, y - r * .2 + o * .5), (x - r * .1, y + r * .9 - o * .45)], outline=col, width=5) if False else None
    d.polygon([(x - r, y + r * .7), (x - r * .75, y - r * .3), (x - r * .2, y - r * .9), (x + r * .5, y - r * .8), (x + r, y - r * .3),
               (x + r * .35, y - r * .25), (x + r * .55, y + r * .15), (x + r * .05, y + r * .15), (x + r * .15, y + r * .55), (x - r * .35, y + r * .35)], fill=col)


def sym_crown(d, c, r, col):
    x, y = c
    d.polygon([(x - r, y + r * .6), (x - r, y - r * .5), (x - r * .45, y), (x, y - r * .8), (x + r * .45, y), (x + r, y - r * .5), (x + r, y + r * .6)], fill=col)
    d.line([x - r * .1, y - r * .6, x + r * .15, y - r * .05, x - r * .1, y + r * .3, x + r * .1, y + r * .6], fill=DARK, width=6)


def sym_lips(d, c, r, col):
    x, y = c
    d.polygon([(x - r, y), (x - r * .5, y - r * .5), (x, y - r * .25), (x + r * .5, y - r * .5), (x + r, y), (x + r * .5, y + r * .55), (x - r * .5, y + r * .55)], fill=col)
    d.line([x - r, y, x - r * .5, y + r * .12, x + r * .5, y + r * .12, x + r, y], fill=DARK, width=5)


def sym_bat(d, c, r, col):
    x, y = c
    d.polygon([(x, y - r * .3), (x + r * .25, y - r * .7), (x + r * .35, y - r * .3), (x + r * 1.0, y - r * .6), (x + r * .85, y + r * .1),
               (x + r * .5, y + r * .05), (x + r * .3, y + r * .5), (x, y + r * .25), (x - r * .3, y + r * .5), (x - r * .5, y + r * .05),
               (x - r * .85, y + r * .1), (x - r * 1.0, y - r * .6), (x - r * .35, y - r * .3), (x - r * .25, y - r * .7)], fill=col)


def sym_fist(d, c, r, col):
    x, y = c
    d.rounded_rectangle([x - r * .75, y - r * .5, x + r * .75, y + r * .45], radius=14, fill=col)
    for k in range(4):
        xx = x - r * .6 + k * r * .4
        d.rounded_rectangle([xx, y - r * .68, xx + r * .34, y - r * .15], radius=8, fill=col, outline=DARK, width=3)
    d.rounded_rectangle([x - r * .5, y + r * .4, x + r * .5, y + r * .85], radius=8, fill=col)


def sym_hammer(d, c, r, col):
    x, y = c
    d.rectangle([x - r * .1, y - r * .4, x + r * .1, y + r * 1.0], fill="#8a6a40")
    d.rounded_rectangle([x - r * .85, y - r * .85, x + r * .85, y - r * .3], radius=8, fill=col)


def sym_brush(d, c, r, col, tip="#d04a4a"):
    x, y = c
    d.line([x - r * .8, y + r * .9, x + r * .35, y - r * .35], fill="#8a6a40", width=14)
    d.polygon([(x + r * .15, y - r * .15), (x + r * .55, y - r * .55), (x + r * 1.0, y - r * 1.0), (x + r * .75, y - r * .35), (x + r * .45, y - r * .05)], fill=tip)
    d.line([x + r * .1, y - r * .1, x + r * .55, y - r * .55], fill=col, width=14)


def sym_pent(d, c, r, col):
    x, y = c
    pts = [(x + r * math.cos(math.pi * 2 * k / 5 - math.pi / 2), y + r * math.sin(math.pi * 2 * k / 5 - math.pi / 2)) for k in range(5)]
    seq = [pts[i] for i in (0, 2, 4, 1, 3, 0)]
    d.line(seq, fill=col, width=8, joint="curve")
    d.ellipse([x - r * 1.05, y - r * 1.05, x + r * 1.05, y + r * 1.05], outline=col, width=6)


def sym_moon(d, c, r, col, bg):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    d.ellipse([x - r * .45, y - r * 1.1, x + r * 1.25, y + r * .8], fill=bg)


def sym_book(d, c, r, col, mark=None):
    x, y = c
    d.rounded_rectangle([x - r * .8, y - r * .95, x + r * .8, y + r * .95], radius=8, fill=col, outline=INK, width=5)
    d.rectangle([x - r * .8, y - r * .95, x - r * .55, y + r * .95], fill=INK)
    d.rectangle([x - r * .35, y + r * .5, x + r * .65, y + r * .62], fill="#f0e4c0")


def sym_gem(d, c, r, col):
    x, y = c
    d.polygon([(x - r * .6, y - r * .8), (x + r * .6, y - r * .8), (x + r, y - r * .2), (x, y + r), (x - r, y - r * .2)], fill=col, outline="#ffffff", width=3)
    d.line([x - r, y - r * .2, x + r, y - r * .2], fill="#ffffff", width=3)


def sym_skull(d, c, r, col):
    x, y = c
    d.ellipse([x - r * .8, y - r * .9, x + r * .8, y + r * .45], fill=col)
    d.rectangle([x - r * .45, y + r * .2, x + r * .45, y + r * .85], fill=col)
    for sx in (-.35, .35):
        d.ellipse([x + sx * r - r * .22, y - r * .3, x + sx * r + r * .22, y + r * .12], fill=DARK)


def sym_hood(d, c, r, col):
    x, y = c
    d.polygon([(x, y - r), (x + r * .75, y - r * .3), (x + r * .85, y + r * .9), (x - r * .85, y + r * .9), (x - r * .75, y - r * .3)], fill=col)
    d.ellipse([x - r * .42, y - r * .4, x + r * .42, y + r * .45], fill=DARK)
    for sx in (-.17, .17):
        d.ellipse([x + sx * r - 7, y - 4, x + sx * r + 7, y + 10], fill="#ffffff")


def sym_chain_ball(d, c, r, col):
    x, y = c
    d.ellipse([x + r * .1, y - r * .1, x + r * .95, y + r * .75], fill=col, outline=INK, width=4)
    for a in range(0, 360, 45):
        px, py = x + r * .52 + r * .62 * math.cos(math.radians(a)), y + r * .32 + r * .62 * math.sin(math.radians(a))
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=col)


# ---------------------------------------------------------------- weapons (drawn upright then rotated)
def _upright(fn, ang=-40, dx=0):
    lay, d = _new()
    fn(d)
    if dx:
        lay = lay.transform(lay.size, Image.AFFINE, (1, 0, -dx, 0, 1, 0))
    return _rot(lay, ang)


def w_sword(col, guard, long=1.0, bw=None, flare=None, pommel_gem=None, charred=False):
    def f(d):
        c = (N // 2, N // 2 + 8)
        sym_sword(d, c, 96 * long, col, guard=guard, blade_w=bw or 15)
        if flare:
            d.polygon([(c[0] - 15, c[1] - 90 * long), (c[0] - 34, c[1] - 55 * long), (c[0] - 15, c[1] - 62 * long)], fill=flare)
        if pommel_gem:
            d.ellipse([c[0] - 8, c[1] + 12, c[0] + 8, c[1] + 28], fill=pommel_gem)
        if charred:
            for k in range(5):
                d.polygon([(c[0] - 15, c[1] - 80 + k * 26), (c[0] - 4, c[1] - 70 + k * 26), (c[0] - 15, c[1] - 60 + k * 26)], fill="#e8742c")
    return f


def w_rapier(col, guard):
    def f(d):
        x, y = N // 2, N // 2 + 6
        d.polygon([(x - 6, y + 6), (x - 6, y - 90), (x, y - 108), (x + 6, y - 90), (x + 6, y + 6)], fill=col)
        d.pieslice([x - 40, y - 8, x + 40, y + 44], 0, 180, fill=guard)
        d.rectangle([x - 6, y + 28, x + 6, y + 74], fill="#6b4a2b")
        d.ellipse([x - 11, y + 70, x + 11, y + 92], fill=guard)
    return f


def w_spear(col, head, kind):
    def f(d):
        x, y = N // 2, N // 2
        d.rectangle([x - 5, y - 40, x + 5, y + 110], fill="#7a5a3a")
        d.rectangle([x - 5, y + 70, x + 5, y + 80], fill=head)
        if kind == "lance":
            d.polygon([(x - 18, y - 36), (x, y - 108), (x + 18, y - 36)], fill=col)
            d.polygon([(x - 22, y - 30), (x + 22, y - 30), (x + 22, y - 40), (x - 22, y - 40)], fill=head)
        elif kind == "halberd":
            d.polygon([(x - 6, y - 40), (x, y - 112), (x + 6, y - 40)], fill=col)
            d.polygon([(x + 5, y - 70), (x + 54, y - 80), (x + 46, y - 34), (x + 5, y - 28)], fill=col)
            d.polygon([(x - 5, y - 36), (x - 28, y - 20), (x - 5, y - 50)], fill=col)
        elif kind == "gungnir":
            d.polygon([(x - 8, y - 40), (x, y - 118), (x + 8, y - 40)], fill=col)
            for s in (-1, 1):
                d.polygon([(x + s * 6, y - 40), (x + s * 30, y - 58), (x + s * 22, y - 20)], fill=head)
                d.polygon([(x + s * 6, y - 4), (x + s * 26, y - 20), (x + s * 18, y + 14)], fill=head)
        else:  # chauve souris: bat-wing blade
            d.polygon([(x - 6, y - 40), (x, y - 112), (x + 6, y - 40)], fill=col)
            for s in (-1, 1):
                d.polygon([(x + s * 4, y - 20), (x + s * 56, y - 62), (x + s * 40, y - 34), (x + s * 48, y - 14), (x + s * 26, y - 22), (x + s * 20, y), (x + s * 8, y - 8)], fill=head)
    return f


def w_whip(kind, col, acc):
    im, d = _new()
    if kind == "whip":
        d.line([(60, 200), (92, 120), (140, 96), (176, 120), (190, 72), (166, 44)], fill=col, width=11, joint="curve")
    elif kind == "thorn":
        pts = [(60, 200), (92, 120), (140, 96), (176, 120), (190, 72), (166, 44)]
        d.line(pts, fill=col, width=11, joint="curve")
        for (a, b), s in zip(pts[1:-1], (1, -1, 1, -1)):
            d.polygon([(a - 6, b - 6), (a + s * 26, b - 18), (a + 6, b + 6)], fill=acc)
    elif kind == "star":
        d.line([(50, 206), (80, 150), (110, 120)], fill=col, width=9, joint="curve")
        sym_star(d, (160, 86), 52, acc, n=8, inner=.55)
        d.ellipse([140, 66, 180, 106], fill=col)
    else:  # vampire killer: chain + crimson
        pts = [(52, 206), (84, 150), (120, 128), (160, 112), (186, 72)]
        for i in range(len(pts) - 1):
            for t in range(0, 10):
                px = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t / 10; py = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t / 10
                d.rounded_rectangle([px - 8, py - 5, px + 8, py + 5], radius=4, outline=col, width=4)
        sym_flame(d, (190, 56), 26, acc)
    d.rounded_rectangle([40, 194, 82, 222], radius=6, fill="#6b4a2b", outline=INK, width=3)
    return im


def w_fists(col, trim, gem=None):
    im, d = _new()
    sym_fist(d, (N // 2, N // 2 + 6), 80, col)
    d.rectangle([N // 2 - 60, N // 2 + 62, N // 2 + 60, N // 2 + 82], fill=trim)
    for k in range(4):
        xx = N // 2 - 48 + k * 32
        d.ellipse([xx, N // 2 - 70, xx + 22, N // 2 - 52], fill=trim)
    if gem:
        d.polygon([(N // 2, N // 2 - 24), (N // 2 + 16, N // 2), (N // 2, N // 2 + 24), (N // 2 - 16, N // 2)], fill=gem, outline="#ffffff", width=3)
    return im


# ---------------------------------------------------------------- composition
def weapon_icon(code):
    P = {  # (accent colour of plate, blade, guard)
    }
    col, base = "#b0402b", None
    im = plate_square("#8a3a30")
    lay = None
    if code == "whip": lay = w_whip("whip", "#d8b27a", "#d8b27a"); col = "#a86a3a"
    elif code == "thorn_whip": lay = w_whip("thorn", "#5ea04a", "#a8e090"); col = "#3f8a3f"
    elif code == "morning_star": lay = w_whip("star", "#9aa0aa", "#c8ccd4"); col = "#6a7a8a"
    elif code == "vampire_killer": lay = w_whip("vk", "#d6a94a", "#e8402c"); col = "#c0322c"
    elif code in ("longsword", "bastard_sword", "joyeuse", "valmanway"):
        spec = {"longsword": ("#cfd6df", "#8a8f99", 1.0, 15, None, None, "#7a8aa0"),
                "bastard_sword": ("#c8ccd4", "#b08a40", 1.06, 17, None, None, "#b08a40"),
                "joyeuse": ("#f0e4b0", "#d6a94a", 1.0, 14, None, "#4fe0d0", "#d6a94a"),
                "valmanway": ("#7fd6a0", "#2f7a4a", 1.04, 14, None, "#9affc0", "#3f9a5a")}[code]
        lay = _upright(w_sword(spec[0], spec[1], spec[2], spec[3], spec[4], spec[5]), -40); col = spec[6]
    elif code in ("burnt_sword_of_fierbois", "claymore", "durandal", "excalibur"):
        spec = {"burnt_sword_of_fierbois": ("#6a5048", "#3a2c28", 1.18, 22, None, None, True, "#c0602c"),
                "claymore": ("#cfd6df", "#8a8f99", 1.18, 20, None, None, False, "#7a8aa0"),
                "durandal": ("#f4efe0", "#d6a94a", 1.2, 22, None, "#e8402c", False, "#d6a94a"),
                "excalibur": ("#e8f4ff", "#6ab0e0", 1.22, 20, "#bfe4ff", "#6ab0e0", False, "#6ab0e0")}[code]
        lay = _upright(w_sword(spec[0], spec[1], spec[2], spec[3], spec[4], spec[5], spec[6]), -40); col = spec[7]
        if code == "excalibur":
            _glow(im, (150, 210, 255), 150, 100, 70, 90)
    elif code in ("pair_longswords", "rapiers", "almace", "war_famine"):
        spec = {"pair_longswords": (lambda: w_sword("#cfd6df", "#8a8f99", .9, 13), "#7a8aa0"),
                "rapiers": (lambda: w_rapier("#e0e6ee", "#b08a40"), "#b08a40"),
                "almace": (lambda: w_sword("#f4efe0", "#d6a94a", .9, 13), "#d6a94a"),
                "war_famine": (lambda: w_sword("#8a2a2a", "#2a2a2a", .9, 14), "#b0322c")}[code]
        col = spec[1]
        lay = _new()[0]
        for a in (-62, -18):
            l2 = _upright(spec[0](), a)
            if code == "war_famine" and a == -18:
                l2 = _upright(w_sword("#3a3a44", "#8a2a2a", .9, 14), a)
            lay.alpha_composite(l2)
    elif code in ("lance", "halberd", "gungnir", "chauve_souris"):
        spec = {"lance": ("#cfd6df", "#8a8f99", "lance", "#7a8aa0"), "halberd": ("#cfd6df", "#b08a40", "halberd", "#b08a40"),
                "gungnir": ("#f0e4b0", "#d6a94a", "gungnir", "#d6a94a"), "chauve_souris": ("#9a6ad0", "#c8a0f0", "bat", "#8a5ab8")}[code]
        lay = _upright(w_spear(spec[0], spec[1], spec[2]), -35); col = spec[3]
    elif code in ("cestus", "jewel_knuckles", "fists_of_talos", "bernhard_s_wrath"):
        spec = {"cestus": ("#a0522d", "#6b3a1c", None, "#a0522d"), "jewel_knuckles": ("#7a7f8a", "#d6a94a", "#e8402c", "#7a7f8a"),
                "fists_of_talos": ("#c88a3a", "#6a4a1c", "#ffd36a", "#c88a3a"), "bernhard_s_wrath": ("#8a2a2a", "#e8742c", "#ffb04a", "#c0322c")}[code]
        lay = w_fists(spec[0], spec[1], spec[2]); col = spec[3]
    else:  # sword and shield
        spec = {"rusted_harpe_and_aegis": ("#9a6a4a", "#7a5a40", "#8a5a30"), "fleuret_and_tower_shield": ("#cfd6df", "#4a6a9a", "#7a8aa0"),
                "arondight_and_lancelot_s_shield": ("#e8f0ff", "#3a5a9a", "#6a8ad0"), "alucard_s_sword_and_shield": ("#f4efe0", "#8a2a2a", "#d6a94a")}[code]
        lay, d = _new()
        sym_shield(d, (N // 2 + 26, N // 2 + 24), 72, spec[1], edge="#f0e4c0")
        sym_star(d, (N // 2 + 26, N // 2 + 22), 34, "#f0e4c0", n=4)
        sw = _upright(w_sword(spec[0], spec[2], 1.0, 13), -22, dx=-46)
        lay.alpha_composite(sw); col = spec[2]
    if code in ("whip", "thorn_whip", "morning_star", "vampire_killer") or True:
        pass
    pl = plate_square(col)
    pl.alpha_composite(lay)
    return pl


def draw_icon(code):
    c = code
    if c.startswith("tarot_"):
        sym = {"cursed": ("#b86ad0", lambda d, m: sym_bat(d, m, 70, "#d9b4f0")), "self": ("#e0b060", lambda d, m: sym_fist(d, m, 58, "#e8c890")),
               "fallen": ("#e8742c", lambda d, m: sym_flame(d, m, 62, "#ff9a3c")), "warrior": ("#8ab0e0", lambda d, m: sym_sword(d, m, 66, "#dfe8f4", "#d6a94a")),
               "prophetess": ("#6ab0e0", lambda d, m: sym_eye(d, m, 70, "#bfe4ff", "#1a4a7a")), "builder": ("#d09040", lambda d, m: sym_hammer(d, m, 62, "#c8ccd4")),
               "artist": ("#d04a7a", lambda d, m: sym_brush(d, m, 62, "#d6a94a")), "occultist": ("#b86ad0", lambda d, m: sym_pent(d, m, 56, "#e0b0f0")),
               "shadow": ("#6a6ad0", lambda d, m: sym_moon(d, m, 62, "#a8a8f0", "#17131d")), "miser": ("#d6a94a", lambda d, m: sym_coin(d, m, 56, "#f0c850")),
               "whisperer": ("#c0322c", lambda d, m: sym_lips(d, m, 66, "#e0504a")), "zealot": ("#e8c04a", lambda d, m: sym_cross(d, m, 66, "#ffe08a")),
               "temptress": ("#d04a7a", lambda d, m: sym_heart(d, m, 62, "#e8608a")), "brittle_king": ("#b0a080", lambda d, m: sym_crown(d, m, 62, "#d8c89a")),
               "judge": ("#c8ccd4", lambda d, m: sym_scales(d, m, 60, "#dfe4ec")), "sage": ("#4fb0a0", lambda d, m: sym_book(d, m, 56, "#4fb0a0"))}[c[6:]]
        im = plate_diamond(sym[0]); d = ImageDraw.Draw(im); sym[1](d, (N // 2, N // 2))
        return im
    if c.startswith("virtue_"):
        cols = {"courage": ("#e8742c", "#f0c850", "#e8742c"), "temperance": ("#4fb0a0", "#8ad0e0", "#4fb0a0"),
                "justice": ("#6a8ad0", "#e8d890", "#6a8ad0"), "prudence": ("#9a6ad0", "#e8a0c8", "#9a6ad0")}[c[7:]]
        im = plate_card(cols); d = ImageDraw.Draw(im)
        m = (N // 2, N // 2)
        {"courage": lambda: sym_flame(d, m, 52, "#fff0b0", "#e8742c"), "temperance": lambda: sym_cup(d, m, 54, "#fff4d0"),
         "justice": lambda: sym_scales(d, m, 50, "#fff4d0"), "prudence": lambda: sym_eye(d, m, 54, "#fff4d0", "#5a2a7a")}[c[7:]]()
        return im
    if c in ("arcane_whip", "holy_light", "aerial_rush", "smash", "double_jump"):
        col = {"arcane_whip": "#9a6ad0", "holy_light": "#e8c04a", "aerial_rush": "#4fc0d0", "smash": "#e8742c", "double_jump": "#d6a94a"}[c]
        im = plate_shield(col); d = ImageDraw.Draw(im); m = (N // 2, 100)
        if c == "arcane_whip": d.line([(80, 150), (110, 90), (150, 70), (176, 100), (160, 130)], fill="#d0a8f0", width=12, joint="curve"); sym_star(d, (176, 100), 22, "#f0e0ff", 4)
        elif c == "holy_light": sym_star(d, m, 66, "#fff0b0", n=8, inner=.4); d.ellipse([m[0] - 18, m[1] - 18, m[0] + 18, m[1] + 18], fill="#ffffff")
        elif c == "aerial_rush": sym_wing(d, m, 58, "#bff4fa")
        elif c == "smash": sym_fist(d, (m[0], m[1] + 4), 44, "#ffb070"); sym_star(d, (m[0] + 40, m[1] - 46), 26, "#fff0b0", 6, .5)
        else:
            for dy in (-36, 6):
                d.line([m[0] - 44, m[1] + 34 + dy, m[0], m[1] - 6 + dy, m[0] + 44, m[1] + 34 + dy], fill="#f0d070", width=14, joint="curve")
        return im
    if c in ("fallen_key", "warrior_key", "prophetess_key"):
        col = {"fallen_key": "#c0322c", "warrior_key": "#8ab0e0", "prophetess_key": "#e8c04a"}[c]
        im = plate_square(col); d = ImageDraw.Draw(im)
        lay, ld = _new()
        x = N // 2
        ld.ellipse([x - 34, 26, x + 34, 94], outline=col, width=14)
        if c == "warrior_key": ld.polygon([(x - 12, 52), (x, 40), (x + 12, 52), (x, 76)], fill=col)
        if c == "prophetess_key": sym_star(ld, (x, 60), 14, "#fff0b0", 4)
        if c == "fallen_key": ld.ellipse([x - 8, 52, x + 8, 68], fill=col)
        ld.rectangle([x - 7, 94, x + 7, 222], fill=col)
        for k, wd in enumerate((36, 26, 36)):
            ld.rectangle([x + 7, 150 + k * 22, x + 7 + wd, 164 + k * 22], fill=col)
        im.alpha_composite(_rot(lay, -30))
        return im
    if c == "paintbrush":
        im = plate_square("#d04a7a"); d = ImageDraw.Draw(im); sym_brush(d, (N // 2, N // 2), 100, "#e8e0d0", "#d04a7a"); return im
    if c == "obol":
        im = plate_square("#d6a94a"); d = ImageDraw.Draw(im); sym_coin(d, (N // 2, N // 2), 78, "#f0c850")
        d.arc([N // 2 - 34, N // 2 - 34, N // 2 + 34, N // 2 + 34], 20, 340, fill="#7a5a14", width=9); d.line([N // 2, N // 2 - 34, N // 2, N // 2 + 40], fill="#7a5a14", width=9); return im
    if c == "shadow_confronted":
        im = plate_square("#8a8aa0"); d = ImageDraw.Draw(im); sym_hood(d, (N // 2, N // 2 + 6), 84, "#b8b8cc"); return im
    if c in ("oozing_eye", "trembling_eye", "thrilling_eye"):
        im = plate_orb("#e8892c", None); d = ImageDraw.Draw(im); m = (N // 2, N // 2)
        d.ellipse([m[0] - 62, m[1] - 62, m[0] + 62, m[1] + 62], outline=INK, width=8)
        d.line([m[0] - 62, m[1], m[0] + 62, m[1]], fill=INK, width=9)
        if c == "oozing_eye":
            for dx in (-36, 0, 36): d.polygon([(m[0] + dx - 12, m[1] + 6), (m[0] + dx + 12, m[1] + 6), (m[0] + dx, m[1] + 44 + abs(dx) // 3)], fill=INK)
        elif c == "trembling_eye":
            d.line([m[0] - 62, m[1] - 34, m[0] - 30, m[1] - 52, m[0], m[1] - 34, m[0] + 30, m[1] - 52, m[0] + 62, m[1] - 34], fill=INK, width=8)
            d.line([m[0] - 62, m[1] + 34, m[0] - 30, m[1] + 52, m[0], m[1] + 34, m[0] + 30, m[1] + 52, m[0] + 62, m[1] + 34], fill=INK, width=8)
        else:
            sym_star(d, (m[0], m[1] - 50), 28, INK, 4); sym_star(d, (m[0], m[1] + 54), 22, INK, 4)
        d.ellipse([m[0] - 22, m[1] - 22, m[0] + 22, m[1] + 22], fill=INK)
        return im
    if c in ("brave_heart", "wise_heart"):
        col = "#e8402c" if c == "brave_heart" else "#3f8ae0"
        im = plate_square(col); d = ImageDraw.Draw(im); sym_heart(d, (N // 2, N // 2 - 4), 72, col)
        d.polygon([(N // 2 - 36, N // 2 - 40), (N // 2 - 14, N // 2 - 56), (N // 2 - 14, N // 2 - 34)], fill=(255, 255, 255, 170))
        d.line([N // 2 + 10, N // 2 - 40, N // 2 - 4, N // 2 + 8, N // 2 + 16, N // 2 + 22], fill=INK, width=6)   # crack: it is a fragment
        return im
    if c in ("atk_book", "def_book"):
        col = "#e8402c" if c == "atk_book" else "#3f8ae0"
        im = plate_square(col); d = ImageDraw.Draw(im); sym_book(d, (N // 2, N // 2), 88, col)
        if c == "atk_book": sym_sword(d, (N // 2 + 8, N // 2 - 10), 40, "#f0e4c0", "#f0e4c0", 8)
        else: sym_shield(d, (N // 2 + 8, N // 2 - 14), 34, "#f0e4c0", edge=INK)
        return im
    return weapon_icon(c)



# ================================================================ weapons v2: hilt up, blade down, coloured aura behind (like the inventory art)
def aura(im, col, kind="leaf", a=150):
    g = Image.new("RGBA", (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(g); c = _rgb(col) + (a,)
    if kind == "leaf":
        d.polygon([(40, 30), (150, 10), (230, 110), (190, 240), (120, 200), (60, 120)], fill=c)
    elif kind == "flame":
        for x0, h in ((50, 150), (90, 190), (130, 160), (170, 200)):
            d.polygon([(x0, 250), (x0 + 20, 250 - h), (x0 + 44, 250)], fill=c)
    elif kind == "rays":
        for k in range(12):
            ang = math.radians(k * 30)
            d.polygon([(N // 2, N // 2), (N // 2 + 160 * math.cos(ang - .1), N // 2 + 160 * math.sin(ang - .1)),
                       (N // 2 + 160 * math.cos(ang + .1), N // 2 + 160 * math.sin(ang + .1))], fill=c)
    elif kind == "storm":
        d.ellipse([30, 60, 226, 230], fill=c)
        d.polygon([(200, 20), (150, 110), (190, 110), (130, 220)], fill=_rgb("#bff4ff") + (170,))
    else:
        d.ellipse([20, 20, 236, 236], fill=c)
    g = g.filter(ImageFilter.GaussianBlur(14)); im.alpha_composite(g)


def sword_down(d, cx, top, blade_col, edge, guard, guard_col, grip, pommel, length=150, bw=15, fuller=True, gem=None, tip="point"):
    """hilt at the top, blade pointing down; guard styles: curve scallop cross ornate star"""
    y = top
    d.rectangle([cx - 6, y, cx + 6, y + 30], fill=grip)                      # grip
    for k in range(3): d.line([cx - 6, y + 6 + k * 9, cx + 6, y + 10 + k * 9], fill=INK, width=2)
    if pommel == "round": d.ellipse([cx - 12, y - 16, cx + 12, y + 6], fill=guard_col, outline=INK, width=3)
    elif pommel == "gem": d.ellipse([cx - 11, y - 18, cx + 11, y + 4], fill=guard_col, outline=INK, width=3); d.ellipse([cx - 5, y - 12, cx + 5, y - 2], fill=gem or "#5ff0d8")
    elif pommel == "cross": d.rectangle([cx - 4, y - 24, cx + 4, y + 4], fill=guard_col); d.rectangle([cx - 14, y - 16, cx + 14, y - 8], fill=guard_col)
    else: d.polygon([(cx, y - 18), (cx + 11, y - 4), (cx, y + 6), (cx - 11, y - 4)], fill=guard_col, outline=INK, width=2)
    g0 = y + 30
    if guard == "curve":
        d.polygon([(cx - 52, g0 - 18), (cx - 40, g0 + 6), (cx - 12, g0 + 14), (cx + 12, g0 + 14), (cx + 40, g0 + 6), (cx + 52, g0 - 18), (cx + 38, g0 - 2), (cx, g0 + 2), (cx - 38, g0 - 2)], fill=guard_col, outline=INK, width=3)
    elif guard == "scallop":
        d.polygon([(cx - 48, g0 - 4), (cx - 34, g0 - 14), (cx - 16, g0 - 2), (cx, g0 - 10), (cx + 16, g0 - 2), (cx + 34, g0 - 14), (cx + 48, g0 - 4), (cx + 28, g0 + 18), (cx + 8, g0 + 12), (cx - 8, g0 + 12), (cx - 28, g0 + 18)], fill=guard_col, outline=INK, width=3)
    elif guard == "cross":
        d.rectangle([cx - 56, g0, cx + 56, g0 + 12], fill=guard_col, outline=INK, width=3)
        for s in (-1, 1): d.polygon([(cx + s * 56, g0 - 6), (cx + s * 66, g0 + 6), (cx + s * 56, g0 + 18)], fill=guard_col, outline=INK, width=2)
    elif guard == "ornate":
        d.polygon([(cx - 60, g0 - 22), (cx - 18, g0 - 4), (cx - 16, g0 + 30), (cx + 16, g0 + 30), (cx + 18, g0 - 4), (cx + 60, g0 - 22), (cx + 44, g0 + 14), (cx + 14, g0 + 16), (cx - 14, g0 + 16), (cx - 44, g0 + 14)], fill=guard_col, outline=INK, width=3)
        d.polygon([(cx, g0 - 6), (cx + 9, g0 + 8), (cx, g0 + 22), (cx - 9, g0 + 8)], fill=gem or "#5ff0d8")
    else:  # star: broad swept wings
        d.polygon([(cx - 64, g0 - 10), (cx - 26, g0 - 8), (cx, g0 - 22), (cx + 26, g0 - 8), (cx + 64, g0 - 10), (cx + 36, g0 + 24), (cx, g0 + 14), (cx - 36, g0 + 24)], fill=guard_col, outline=INK, width=3)
        sym_star(d, (cx, g0 + 4), 16, "#fff0b0", 4)
    b0 = g0 + 14
    d.polygon([(cx - bw, b0), (cx + bw, b0), (cx + bw, b0 + length * .8), (cx, b0 + length), (cx - bw, b0 + length * .8)], fill=blade_col, outline=INK, width=3)
    d.polygon([(cx, b0), (cx + bw, b0), (cx + bw, b0 + length * .8), (cx, b0 + length)], fill=edge)
    if fuller: d.line([cx, b0 + 6, cx, b0 + length * .78], fill=(255, 255, 255, 150), width=3)
    return b0 + length


def _blade_rot(fn, ang):
    lay, d = _new(); fn(d); return _rot(lay, ang)


def shield_emblem(d, cx, cy, r, base, trim, kind):
    d.polygon([(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy + r * .2), (cx, cy + r * 1.15), (cx - r, cy + r * .2)], fill=base, outline=trim, width=6)
    if kind == "lion":
        for a in range(0, 360, 30):
            d.polygon([(cx, cy - r * .15), (cx + r * .62 * math.cos(math.radians(a - 12)), cy - r * .15 + r * .62 * math.sin(math.radians(a - 12))),
                       (cx + r * .62 * math.cos(math.radians(a + 12)), cy - r * .15 + r * .62 * math.sin(math.radians(a + 12)))], fill=trim)
        d.ellipse([cx - r * .3, cy - r * .45, cx + r * .3, cy + r * .15], fill=base, outline=INK, width=3)
    elif kind == "fleur":
        for dx in (-.5, 0, .5):
            d.polygon([(cx + dx * r, cy - r * .55), (cx + dx * r + r * .18, cy - r * .1), (cx + dx * r, cy + r * .3), (cx + dx * r - r * .18, cy - r * .1)], fill=trim)
        d.rectangle([cx - r, cy - r * .95, cx + r, cy - r * .7], fill=trim)
    elif kind == "stripe":
        d.polygon([(cx - r, cy - r * .2), (cx - r * .3, cy - r), (cx + r * .3, cy - r), (cx - r, cy + r * .4)], fill=trim)
        d.polygon([(cx - r * .1, cy + r * 1.0), (cx + r, cy + r * .1), (cx + r, cy - r * .5), (cx + r * .3, cy + r * .2)], fill=trim)
    else:  # wolf: head with pointed ears
        d.polygon([(cx - r * .7, cy - r * .85), (cx - r * .4, cy - r * .35), (cx + r * .4, cy - r * .35), (cx + r * .7, cy - r * .85), (cx + r * .6, cy + r * .2), (cx, cy + r * .75), (cx - r * .6, cy + r * .2)], fill=trim)
        for s in (-1, 1): d.polygon([(cx + s * r * .45, cy - r * .1), (cx + s * r * .2, cy - r * .05), (cx + s * r * .3, cy + r * .08)], fill="#ffd36a")


def gauntlet(d, cx, cy, s, col, trim, claws=False, spikes=False):
    d.rounded_rectangle([cx - 36 * s, cy - 10 * s, cx + 36 * s, cy + 52 * s], radius=int(14 * s), fill=col, outline=INK, width=4)
    for k in range(4):
        xx = cx - 34 * s + k * 17.5 * s
        d.rounded_rectangle([xx, cy - 44 * s, xx + 16 * s, cy - 4 * s], radius=int(7 * s), fill=col, outline=INK, width=3)
        if claws: d.polygon([(xx + 1, cy - 44 * s), (xx + 8 * s, cy - 70 * s), (xx + 15 * s, cy - 44 * s)], fill=trim)
        if spikes: d.polygon([(xx + 3, cy - 40 * s), (xx + 8 * s, cy - 52 * s), (xx + 13 * s, cy - 40 * s)], fill=trim)
    d.rectangle([cx - 38 * s, cy + 40 * s, cx + 38 * s, cy + 58 * s], fill=trim, outline=INK, width=3)
    for k in range(4): d.line([cx - 30 * s + k * 20 * s, cy + 42 * s, cx - 30 * s + k * 20 * s, cy + 56 * s], fill=INK, width=2)


def weapon_icon(code):
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); d0 = ImageDraw.Draw(im)
    d0.rounded_rectangle([6, 6, N - 6, N - 6], radius=30, fill="#120f16")
    rim = "#8a8f99"
    S = {  # code: (aura colour, aura kind, rim colour)
        "whip": ("#a8683a", "leaf", "#a8683a"), "thorn_whip": ("#3f8a3f", "leaf", "#4fa04f"), "morning_star": ("#d6a94a", "rays", "#d6a94a"),
        "vampire_killer": ("#f0c850", "rays", "#f0c850"), "longsword": ("#3f8a4a", "leaf", "#5fa05a"), "bastard_sword": ("#6a7a8a", "leaf", "#8a95a5"),
        "joyeuse": ("#3fa060", "leaf", "#d6a94a"), "valmanway": ("#7fd6a0", "leaf", "#cfeedd"), "burnt_sword_of_fierbois": ("#e8742c", "flame", "#c0602c"),
        "claymore": ("#f0b050", "flame", "#d6a94a"), "durandal": ("#f4d070", "rays", "#f0c850"), "excalibur": ("#e0609a", "flame", "#e8a0c0"),
        "pair_longswords": ("#6a4ac0", "round", "#5a7ad0"), "rapiers": ("#6a4ac0", "round", "#6a8ad0"), "almace": ("#4a6ad0", "storm", "#6a8ad0"),
        "war_famine": ("#7a3ac0", "round", "#c0322c"), "lance": ("#a02830", "round", "#4fb0a0"), "halberd": ("#a02830", "round", "#4fb0a0"),
        "gungnir": ("#a02830", "round", "#d6a94a"), "chauve_souris": ("#2fb090", "leaf", "#3fd0a0"), "cestus": ("#a03a2a", "flame", "#b0502a"),
        "jewel_knuckles": ("#8a3a2a", "flame", "#8a95a5"), "fists_of_talos": ("#e8742c", "flame", "#e8742c"), "bernhard_s_wrath": ("#c0322c", "flame", "#e8402c"),
        "rusted_harpe_and_aegis": ("#d6a94a", "round", "#d6a94a"), "fleuret_and_tower_shield": ("#8a95a5", "round", "#8a95a5"),
        "arondight_and_lancelot_s_shield": ("#c0322c", "round", "#d8c8c8"), "alucard_s_sword_and_shield": ("#c0322c", "round", "#d8d0d0")}[code]
    aura(im, S[0], S[1])
    lay, d = _new(); cx = N // 2
    if code in ("whip", "thorn_whip"):
        col = "#8a6a46" if code == "whip" else "#4f8a3a"
        pts = [(200, 220), (206, 150), (170, 96), (110, 90), (80, 130), (112, 172), (160, 160), (170, 110), (140, 60), (96, 30)]
        P_ = [pts[0]] + pts + [pts[-1]]; sm = []
        for i in range(1, len(P_) - 2):
            for t in range(12):
                u = t / 12
                sm.append(tuple(.5 * ((2 * P_[i][k]) + (-P_[i - 1][k] + P_[i + 1][k]) * u + (2 * P_[i - 1][k] - 5 * P_[i][k] + 4 * P_[i + 1][k] - P_[i + 2][k]) * u * u + (-P_[i - 1][k] + 3 * P_[i][k] - 3 * P_[i + 1][k] + P_[i + 2][k]) * u ** 3) for k in (0, 1)))
        for j in range(len(sm) - 1):
            w = max(5, 15 - j // 8)
            d.line([sm[j], sm[j + 1]], fill=INK, width=w + 5)
        for j in range(len(sm) - 1):
            w = max(5, 15 - j // 8)
            d.line([sm[j], sm[j + 1]], fill=col, width=w)
            d.ellipse([sm[j][0] - w / 2, sm[j][1] - w / 2, sm[j][0] + w / 2, sm[j][1] + w / 2], fill=col)
        pts = [sm[min(len(sm) - 1, k * 11)] for k in range(1, 10)] + [sm[-1]] if False else pts
        if code == "thorn_whip":
            for (px, py), sgn in zip(pts[1:-1], (1, -1, 1, -1, 1, -1, 1, -1)):
                d.polygon([(px - 5, py - 5), (px + sgn * 24, py - 14), (px + 5, py + 6)], fill="#b8e890", outline=INK)
        d.rounded_rectangle([188, 196, 214, 244], radius=6, fill="#4a3320", outline=INK, width=3)
        for k in range(3): d.line([188, 206 + k * 12, 214, 210 + k * 12], fill="#b08a50", width=3)
    elif code in ("morning_star", "vampire_killer"):
        gold = code == "vampire_killer"
        for t in range(9):
            px, py = 64 + t * 12, 36 + t * 10
            d.ellipse([px - 9, py - 6, px + 9, py + 6], outline=INK, width=6); d.ellipse([px - 9, py - 6, px + 9, py + 6], outline="#cfd6df", width=3)
        if code == "morning_star":
            sym_star(d, (150, 150), 64, "#cfd6df", 8, .55); d.ellipse([122, 122, 178, 178], fill="#9aa0aa", outline=INK, width=4); sym_star(d, (150, 150), 22, "#fff0b0", 4)
        else:
            sym_star(d, (150, 150), 66, "#f0c850", 4, .32); sym_star(d, (150, 150), 40, "#fff7d0", 4, .4); d.rectangle([160, 164, 214, 176], fill="#6b4a2b")
        d.rounded_rectangle([190, 176, 232, 236], radius=8, fill="#4a3320", outline=INK, width=3)
    elif code in ("longsword", "bastard_sword", "joyeuse", "valmanway", "burnt_sword_of_fierbois", "claymore", "durandal", "excalibur"):
        P = {"longsword": ("#a8c8a8", "#789878", "curve", "#4a8a50", "#3a2a1a", "round", 130, 15, None),
             "bastard_sword": ("#cfd6df", "#8a95a5", "scallop", "#9aa0aa", "#4a3a2a", "round", 135, 17, None),
             "joyeuse": ("#f4eec0", "#d8cc80", "ornate", "#e8c04a", "#6a4a2a", "gem", 140, 15, "#5ff0d8"),
             "valmanway": ("#e8f4ec", "#a8d8b8", "cross", "#f0f4e0", "#3a4a3a", "cross", 150, 12, None),
             "burnt_sword_of_fierbois": ("#4a3a38", "#2a2020", "cross", "#6a4a44", "#2a1a1a", "diamond", 160, 20, None),
             "claymore": ("#e8e0c0", "#c8b880", "ornate", "#e8b84a", "#5a3a22", "diamond", 165, 20, "#ffe08a"),
             "durandal": ("#f6efd0", "#e0cc80", "ornate", "#f0c850", "#6a4a2a", "gem", 170, 22, "#e8402c"),
             "excalibur": ("#3a3448", "#6a5a88", "star", "#8a78b8", "#2a2236", "diamond", 170, 20, None)}[code]
        sword_down(d, cx, 26, P[0], P[1], P[2], P[3], P[4], P[5], P[6], P[7], True, P[8])
        if code == "burnt_sword_of_fierbois":
            for k in range(6): d.polygon([(cx - 20, 110 + k * 24), (cx - 4, 120 + k * 24), (cx - 20, 130 + k * 24)], fill="#e8742c")
    elif code in ("pair_longswords", "rapiers", "almace", "war_famine"):
        if code == "rapiers":
            for x0 in (84, 172):
                l2, ld = _new()
                ld.rectangle([x0 - 4, 40, x0 + 4, 74], fill="#3a2a1a"); ld.ellipse([x0 - 8, 22, x0 + 8, 42], fill="#d6a94a", outline=INK, width=3)
                ld.arc([x0 - 38, 56, x0 + 38, 110], 0, 180, fill="#d6a94a", width=9); ld.ellipse([x0 - 16, 66, x0 + 16, 94], outline="#d6a94a", width=7)
                ld.polygon([(x0 - 5, 96), (x0 + 5, 96), (x0 + 2, 232), (x0 - 2, 232)], fill="#e6ecf4", outline=INK)
                lay.alpha_composite(l2)
        else:
            P = {"pair_longswords": (("#cfd6df", "#8a95a5", "curve", "#6a8ad0", "#4a3a2a", "round"), ("#cfd6df", "#8a95a5", "curve", "#d6a94a", "#4a3a2a", "round")),
                 "almace": (("#f6efd0", "#d8cc80", "ornate", "#e8c04a", "#6a4a2a", "gem"), ("#e8f0ff", "#a8b8d8", "ornate", "#6a8ad0", "#3a3a5a", "gem")),
                 "war_famine": (("#4a4a56", "#2a2a34", "cross", "#c0322c", "#2a1a1a", "diamond"), ("#8a2a2a", "#5a1a1a", "cross", "#e8742c", "#2a1a1a", "diamond"))}[code]
            for x0, p, top in ((84, P[0], 30), (172, P[1], 50)):
                sword_down(d, x0, top, p[0], p[1], p[2], p[3], p[4], p[5], 140, 11, True, "#5ff0d8")
    elif code in ("lance", "halberd", "gungnir", "chauve_souris"):
        l2, ld = _new()
        ld.rectangle([cx - 6, 20, cx + 6, 150], fill="#5a3a22", outline=INK, width=3)
        ld.rectangle([cx - 9, 70, cx + 9, 84], fill="#d6a94a", outline=INK, width=2)
        if code == "lance":
            ld.polygon([(cx - 22, 150), (cx, 236), (cx + 22, 150)], fill="#a8d8d0", outline=INK, width=3); ld.polygon([(cx, 150), (cx + 22, 150), (cx, 236)], fill="#5fb0a8")
            ld.polygon([(cx - 30, 144), (cx + 30, 144), (cx + 22, 158), (cx - 22, 158)], fill="#d6a94a", outline=INK, width=3)
        elif code == "halberd":
            ld.polygon([(cx - 6, 150), (cx, 240), (cx + 6, 150)], fill="#a8d8d0", outline=INK, width=3)
            ld.polygon([(cx + 4, 120), (cx + 64, 112), (cx + 50, 170), (cx + 4, 178)], fill="#cfe8e4", outline=INK, width=3)
            ld.polygon([(cx - 4, 150), (cx - 34, 170), (cx - 4, 176)], fill="#d6a94a", outline=INK, width=3)
        elif code == "gungnir":
            ld.polygon([(cx - 9, 150), (cx, 244), (cx + 9, 150)], fill="#f4efc0", outline=INK, width=3)
            for sgn in (-1, 1):
                ld.polygon([(cx + sgn * 8, 150), (cx + sgn * 40, 124), (cx + sgn * 30, 190)], fill="#e8c04a", outline=INK, width=3)
                ld.polygon([(cx + sgn * 8, 190), (cx + sgn * 34, 176), (cx + sgn * 24, 222)], fill="#e8c04a", outline=INK, width=3)
        else:
            ld.polygon([(cx - 6, 150), (cx, 240), (cx + 6, 150)], fill="#7ae0c0", outline=INK, width=3)
            for sgn in (-1, 1):
                ld.polygon([(cx + sgn * 6, 140), (cx + sgn * 66, 116), (cx + sgn * 50, 146), (cx + sgn * 62, 170), (cx + sgn * 38, 164), (cx + sgn * 28, 196), (cx + sgn * 14, 170)], fill="#2a8a70", outline=INK, width=3)
        lay.alpha_composite(_rot(l2, 35))
    elif code in ("cestus", "jewel_knuckles", "fists_of_talos", "bernhard_s_wrath"):
        P = {"cestus": ("#8a3a2a", "#c08a50", False, False), "jewel_knuckles": ("#8a95a5", "#d6a94a", False, True),
             "fists_of_talos": ("#c88a3a", "#6a4a1c", False, True), "bernhard_s_wrath": ("#7a2020", "#e8742c", True, False)}[code]
        gauntlet(d, 88, 110, 1.05, P[0], P[1], P[2], P[3]); gauntlet(d, 172, 120, 1.05, P[0], P[1], P[2], P[3])
        if code == "jewel_knuckles":
            for x in (88, 172): d.polygon([(x, 98), (x + 10, 112), (x, 126), (x - 10, 112)], fill="#e8402c", outline="#ffffff")
    else:
        E = {"rusted_harpe_and_aegis": ("#8a6a3a", "#d6a94a", "lion"), "fleuret_and_tower_shield": ("#2a3a6a", "#d8d0b8", "fleur"),
             "arondight_and_lancelot_s_shield": ("#b83a3a", "#e8e0e0", "stripe"), "alucard_s_sword_and_shield": ("#d8d4d4", "#8a2a2a", "wolf")}[code]
        sw = {"rusted_harpe_and_aegis": ("#9a8a7a", "#6a5a4a", "curve", "#8a6a3a"), "fleuret_and_tower_shield": ("#e6ecf4", "#a8b8d8", "scallop", "#d6a94a"),
              "arondight_and_lancelot_s_shield": ("#e8f0ff", "#a8b8e8", "ornate", "#6a8ad0"), "alucard_s_sword_and_shield": ("#f4efe0", "#c8b8a0", "star", "#d6a94a")}[code]
        l2, ld = _new(); sword_down(ld, 176, 40, sw[0], sw[1], sw[2], sw[3], "#3a2a1a", "round", 150, 12, True, None)
        lay.alpha_composite(_rot(l2, 10, (176, 120)))
        shield_emblem(d, 92, 132, 66, E[0], E[1], E[2])
        if code in ("rusted_harpe_and_aegis", "fleuret_and_tower_shield"): sym_crown(d, (92, 58), 20, E[1])
    # drop shadow + weapon
    sh = Image.new("RGBA", (N, N), (0, 0, 0, 0)); sh.paste((0, 0, 0, 140), mask=lay.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(4))
    im.alpha_composite(sh, (4, 5)); im.alpha_composite(lay)
    fr = Image.new("RGBA", (N, N), (0, 0, 0, 0)); fd = ImageDraw.Draw(fr)
    fd.rounded_rectangle([6, 6, N - 6, N - 6], radius=30, outline=S[2], width=7)
    mask = Image.new("L", (N, N), 0); ImageDraw.Draw(mask).rounded_rectangle([6, 6, N - 6, N - 6], radius=30, fill=255)
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0)); out.paste(im, mask=mask); out.alpha_composite(fr)
    return out



# ================================================================ v2: skills (ornate gold shield), paintbrush, shadow
def skill_plate(tint):
    im, d = _new()
    pts = [(26, 18), (N - 26, 18), (N - 26, 138), (N // 2, N - 10), (26, 138)]
    d.polygon(pts, fill="#2a1d12", outline="#e8c04a", width=9)
    ins = [(44, 36), (N - 44, 36), (N - 44, 132), (N // 2, N - 40), (44, 132)]
    d.polygon(ins, fill="#100c12", outline="#8a6a24", width=4)
    for (x, y) in ((26, 18), (N - 26, 18)):
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill="#f0d070", outline=INK, width=2)
    _glow(im, _rgb(tint), N // 2, 112, 62, 70)
    return im


def skill_icon(code):
    c = code
    im = skill_plate({"arcane_whip": "#c040d0", "holy_light": "#f0c850", "aerial_rush": "#3fd0c0", "smash": "#f08a2c", "double_jump": "#4a90e0"}[c])
    d = ImageDraw.Draw(im); cx, cy = N // 2, 106
    if c == "arcane_whip":
        pts = [(cx - 44, cy + 62), (cx - 54, cy + 14), (cx - 20, cy - 36), (cx + 30, cy - 40), (cx + 52, cy - 4), (cx + 20, cy + 22), (cx - 6, cy + 4)]
        for k in range(len(pts) - 1): d.line([pts[k], pts[k + 1]], fill="#c040d0", width=16); d.line([pts[k], pts[k + 1]], fill="#e8a0f0", width=7)
        d.rounded_rectangle([cx - 62, cy + 52, cx - 30, cy + 92], radius=6, fill="#b08a40", outline=INK, width=3)
        for a in (20, 60, 110, 200, 250):                                  # arcane crackle
            r0, r1 = 58, 90; x0, y0 = cx + r0 * math.cos(math.radians(a)), cy + r0 * math.sin(math.radians(a))
            d.line([x0, y0, cx + (r0 + 16) * math.cos(math.radians(a + 8)), cy + (r0 + 16) * math.sin(math.radians(a + 8)), cx + r1 * math.cos(math.radians(a - 4)), cy + r1 * math.sin(math.radians(a - 4))], fill="#e060f0", width=4)
    elif c == "holy_light":
        for k in range(16):                                                # cog-like sun ring
            a = math.radians(k * 22.5); d.polygon([(cx + 52 * math.cos(a - .1), cy + 52 * math.sin(a - .1)), (cx + 72 * math.cos(a - .05), cy + 72 * math.sin(a - .05)), (cx + 72 * math.cos(a + .05), cy + 72 * math.sin(a + .05)), (cx + 52 * math.cos(a + .1), cy + 52 * math.sin(a + .1))], fill="#e8c04a")
        d.ellipse([cx - 56, cy - 56, cx + 56, cy + 56], outline="#f0d070", width=8); d.ellipse([cx - 36, cy - 36, cx + 36, cy + 36], fill="#fff2b0")
        d.arc([cx - 24, cy - 24, cx + 24, cy + 24], 30, 330, fill="#e8a020", width=7); d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill="#e8a020")
    elif c == "aerial_rush":
        for k, ln in enumerate((50, 70, 40)): d.line([cx - 80, cy - 40 + k * 28, cx - 80 + ln, cy - 40 + k * 28], fill="#3fd0c0", width=7)
        d.polygon([(cx - 14, cy - 66), (cx + 30, cy - 66), (cx + 30, cy + 8), (cx + 66, cy + 30), (cx + 66, cy + 62), (cx - 20, cy + 62), (cx - 20, cy + 28), (cx - 14, cy + 8)], fill="#c89a4a", outline=INK, width=4)
        d.rectangle([cx - 16, cy - 66, cx + 32, cy - 50], fill="#f0d070", outline=INK, width=3)
        d.polygon([(cx - 22, cy + 20), (cx - 72, cy + 4), (cx - 56, cy + 22), (cx - 74, cy + 34), (cx - 46, cy + 40), (cx - 62, cy + 56), (cx - 20, cy + 50)], fill="#e8f8f4", outline=INK, width=3)   # little wing
    elif c == "smash":
        sym_star(d, (cx, cy + 52), 70, "#f08a2c", 8, .45); sym_star(d, (cx, cy + 52), 42, "#fff0b0", 8, .5)
        d.ellipse([cx - 14, cy - 70, cx + 14, cy - 42], fill="#e8c890"); d.line([cx, cy - 42, cx, cy + 10], fill="#e8c890", width=11)
        d.line([cx, cy - 28, cx - 44, cy - 50], fill="#e8c890", width=9); d.line([cx, cy - 28, cx + 44, cy + 6], fill="#e8c890", width=9)
        d.line([cx, cy + 10, cx - 30, cy + 54], fill="#e8c890", width=9); d.line([cx, cy + 10, cx + 30, cy + 54], fill="#e8c890", width=9)
        for a in (-70, -35, 0): d.line([cx + 58 * math.cos(math.radians(a - 90)) - 20, cy + 40, cx + 58 * math.cos(math.radians(a - 90)) - 20, cy + 6], fill="#f0c850", width=4) if False else None
    else:  # double jump: a gold arrow and two expanding air rings under it
        for k, (ry, col) in enumerate(((96, "#2a5aa8"), (62, "#4a90e0"))):
            d.ellipse([cx - 62 + k * 10, cy + ry - 22, cx + 62 - k * 10, cy + ry + 22], outline=col, width=10)
        for dy, col in ((-64, "#f0d070"), (-26, "#e8c04a")):
            d.polygon([(cx - 50, cy + dy + 36), (cx, cy + dy - 14), (cx + 50, cy + dy + 36), (cx + 50, cy + dy + 62), (cx, cy + dy + 12), (cx - 50, cy + dy + 62)], fill=col, outline=INK, width=3)
        for x, y in ((cx - 72, cy + 8), (cx + 72, cy + 28)): sym_star(d, (x, y), 9, "#bfe4ff", 4)
    return im


def paintbrush_icon():
    im, d = _new()
    d.rounded_rectangle([6, 6, N - 6, N - 6], radius=30, fill="#1a1210", outline="#b0502a", width=7)
    _glow(im, _rgb("#e8742c"), N // 2, N // 2, 70, 60)
    lay, ld = _new()
    # long horizontal brush: bronze ferrule + handle + gold knob, bristles dipped in crimson
    ld.rounded_rectangle([46, 118, 196, 138], radius=9, fill="#7a4a24", outline=INK, width=3)
    for x in range(60, 190, 22): ld.line([x, 120, x + 8, 136], fill="#a8703a", width=3)
    ld.ellipse([30, 112, 58, 144], fill="#e8c04a", outline=INK, width=3)
    ld.rectangle([190, 112, 216, 144], fill="#d6a94a", outline=INK, width=3); ld.line([203, 114, 203, 142], fill=INK, width=2)
    ld.polygon([(216, 112), (252, 124), (252, 136), (216, 144)], fill="#e8dcc0", outline=INK, width=3)
    ld.polygon([(236, 120), (254, 126), (254, 134), (236, 140)], fill="#d03a4a")
    # (tip right, handle left) -> rotate for a lively diagonal
    ld.ellipse([20, 116, 34, 140], fill="#fff0b0") if False else None
    lay = _rot(lay, 14)
    # paint splatter
    for (x, y, r) in ((70, 70, 10), (96, 54, 6), (48, 96, 6), (214, 188, 9), (190, 206, 5)): d.ellipse([x - r, y - r, x + r, y + r], fill="#d03a4a")
    im.alpha_composite(lay)
    return im


def shadow_icon():
    im, d = _new()
    d.rounded_rectangle([6, 6, N - 6, N - 6], radius=30, fill="#cfc4e2", outline="#6a4a9a", width=7)
    _glow(im, _rgb("#e020c8"), N // 2, 120, 70, 80)
    lay, ld = _new(); cx = N // 2
    for k in range(7):                                    # smoke wisps rising and curling behind the head
        x0 = 40 + k * 29
        pts = [(x0, 236), (x0 + (-1) ** k * 18, 170), (x0 + (-1) ** k * -10, 110), (x0 + (-1) ** k * 22, 52), (x0 + (-1) ** k * 6, 16)]
        P_ = [pts[0]] + pts + [pts[-1]]; sm = []
        for i in range(1, len(P_) - 2):
            for t in range(10):
                u = t / 10
                sm.append(tuple(.5 * ((2 * P_[i][q]) + (-P_[i - 1][q] + P_[i + 1][q]) * u + (2 * P_[i - 1][q] - 5 * P_[i][q] + 4 * P_[i + 1][q] - P_[i + 2][q]) * u * u + (-P_[i - 1][q] + 3 * P_[i][q] - 3 * P_[i + 1][q] + P_[i + 2][q]) * u ** 3) for q in (0, 1)))
        for j in range(len(sm) - 1):
            ld.line([sm[j], sm[j + 1]], fill="#6a2a9a" if k % 2 else "#2a1a3a", width=max(4, 20 - j // 3))
    ld.polygon([(30, 244), (46, 200), (96, 178), (cx, 190), (160, 178), (210, 200), (226, 244)], fill="#1c1624", outline=INK, width=3)   # shoulders
    ld.ellipse([cx - 52, 62, cx + 52, 196], fill="#1c1624", outline=INK, width=3)                                                    # dark head
    ld.pieslice([cx - 44, 80, cx + 44, 190], 90, 270, fill="#c8c8d6")                                                               # half pale face
    ld.line([cx, 80, cx, 190], fill=INK, width=3)
    for sx in (-1, 1):
        ld.polygon([(cx + sx * 10, 124), (cx + sx * 34, 114), (cx + sx * 32, 134), (cx + sx * 12, 138)], fill="#ff30e0")
        ld.ellipse([cx + sx * 22 - 3, 120, cx + sx * 22 + 3, 128], fill="#ffffff")
    ld.line([cx - 14, 168, cx + 14, 168], fill="#3a3a44", width=4)
    im.alpha_composite(lay)
    return im


def _shade(base, k):
    r, g, b = _rgb(base)
    if k >= 0: return tuple(int(v + (255 - v) * k) for v in (r, g, b))
    return tuple(int(v * (1 + k)) for v in (r, g, b))


def faceted_gem(d, cx, cy, outline, base, inner=.55, light=(-1, -1), frame="#4a4036", fw=14):
    """outline: unit-ish polygon points (relative); facets = outer ring -> inner ring -> centre"""
    O = [(cx + x, cy + y) for x, y in outline]
    I = [(cx + x * inner, cy + y * inner) for x, y in outline]
    d.polygon([(cx + x * 1.0, cy + y * 1.0) for x, y in outline], fill=frame, outline=INK, width=4)
    n = len(O)
    Oi = [(cx + x * .88, cy + y * .88) for x, y in outline]
    for k in range(n):
        a, b = Oi[k], Oi[(k + 1) % n]; ia, ib = I[k], I[(k + 1) % n]
        mx, my = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy; L = math.hypot(mx, my) or 1
        lit = (mx * light[0] + my * light[1]) / L / 1.414
        d.polygon([a, b, ib, ia], fill=_shade(base, .45 * lit - .05), outline=_shade(base, -.45), width=2)         # crown facets
        mx2, my2 = (ia[0] + ib[0]) / 2 - cx, (ia[1] + ib[1]) / 2 - cy; L2 = math.hypot(mx2, my2) or 1
        lit2 = (mx2 * light[0] + my2 * light[1]) / L2 / 1.414
        d.polygon([ia, ib, (cx, cy)], fill=_shade(base, .3 * lit2 + .1), outline=_shade(base, -.4), width=2)       # table facets
    d.line([Oi[0], Oi[1]], fill=(255, 255, 255, 200), width=4)


def gem_icon(code):
    spec = {"fallen_key": ("#b02ae8", "#3a2448", "hex"), "warrior_key": ("#ff8a2a", "#4a2a1a", "kite"), "prophetess_key": ("#2fd8b8", "#1c3a38", "drop")}[code]
    im, d = _new()
    d.rounded_rectangle([6, 6, N - 6, N - 6], radius=30, fill="#14101a", outline=_shade(spec[0], -.1), width=7)
    _glow(im, _rgb(spec[0]), N // 2, N // 2, 84, 110)
    d = ImageDraw.Draw(im); cx, cy = N // 2, N // 2
    if spec[2] == "hex":      # fallen: flat-topped hexagon cut
        pts = [(math.cos(math.radians(a)) * 88, math.sin(math.radians(a)) * 82) for a in range(0, 360, 60)]
    elif spec[2] == "kite":   # warrior: pointed kite / shield cut
        pts = [(0, -96), (68, -36), (56, 36), (0, 98), (-56, 36), (-68, -36)]
    else:                     # prophetess: teardrop / pear
        pts = [(0, -98), (34, -54), (70, 4), (60, 58), (0, 92), (-60, 58), (-70, 4), (-34, -54)]
    faceted_gem(d, cx, cy, pts, spec[0], frame=spec[1])
    _glow(im, (255, 255, 255), cx - 30, cy - 40, 16, 70)
    return im


def eye_icon(code):
    import random
    rnd = random.Random(code)
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = cy = N // 2; R = 118
    d.ellipse([cx - R - 6, cy - R - 2, cx + R + 6, cy + R + 8], fill=INK)
    # glossy sphere: layered offset discs from red rim to golden centre
    stops = [("#8a2a2a", 0, 0), ("#c84a38", 4, -4), ("#e87a2a", 12, -12), ("#f6a22a", 26, -24), ("#fbc23a", 46, -42), ("#ffe070", 78, -70), ("#fff2a8", 98, -90)]
    for col, shrink, off in stops:
        r = R - shrink
        d.ellipse([cx - r + off * .35, cy - r + off * .45, cx + r + off * .35 * 0.0, cy + r + off * .45 * 0.4], fill=col) if False else d.ellipse([cx - r + off * .25, cy - r + off * .3, cx + r + off * .25 - shrink * .2, cy + r + off * .3 - shrink * .25], fill=col)
    sph = im.copy(); mask = Image.new("L", (N, N), 0); ImageDraw.Draw(mask).ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    sph = sph.filter(ImageFilter.GaussianBlur(7)); im.paste(sph, mask=mask)
    d = ImageDraw.Draw(im)
    d.arc([cx - R + 9, cy - R + 9, cx + R - 9, cy + R - 9], 25, 155, fill="#f4b0a4", width=7)       # pink rim light
    for _ in range(9):                                                                              # a few fine veins, mostly low/right
        a_ = rnd.uniform(-.3, 2.6); r0 = rnd.uniform(60, 100); x, y = cx + r0 * math.cos(a_), cy + r0 * math.sin(a_)
        pts = [(x, y)]
        for k in range(3):
            a_ += rnd.uniform(-.35, .35); r0 -= rnd.uniform(10, 20); pts.append((cx + r0 * math.cos(a_), cy + r0 * math.sin(a_)))
        d.line(pts, fill="#ffe27a", width=2)
    hl = Image.new("RGBA", (N, N), (0, 0, 0, 0)); ImageDraw.Draw(hl).ellipse([cx - 78, cy - 100, cx + 6, cy - 44], fill=(255, 255, 255, 110))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(10)))
    gl = Image.new("RGBA", (N, N), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    K = .5
    P = lambda pts: [(x * K - 2, y * K - 6) for x, y in pts]          # coordinates measured on the 512px original
    E = lambda c, rx, ry: [(c[0] - rx) * K - 2, (c[1] - ry) * K - 6, (c[0] + rx) * K - 2, (c[1] + ry) * K - 6]
    DK = "#120806"
    def taper(A, B, w, pk=.4):
        dx, dy = B[0] - A[0], B[1] - A[1]; L = math.hypot(dx, dy); nx, ny = -dy / L * w, dx / L * w
        M = (A[0] + dx * pk, A[1] + dy * pk)
        return [A, (M[0] + nx, M[1] + ny), B, (M[0] - nx, M[1] - ny)]
    if code == "oozing_eye":     # tilted stem from the top edge to lower-left, spike crossbar, small ring with a horn on its right
        gd.polygon(P([(276, 14), (302, 30), (160, 230), (108, 376), (92, 370), (118, 236)]), fill=DK)
        gd.polygon(P(taper((62, 212), (282, 360), 15, .32)), fill=DK)
        gd.ellipse(E((246, 112), 66, 60), fill=DK)
        gd.ellipse(E((246, 114), 52, 46), fill="#6a3410"); gd.ellipse(E((244, 118), 46, 40), fill="#f8dc6a")
        gd.polygon(P([(320, 92), (356, 84), (392, 70), (414, 66), (408, 104), (384, 122), (352, 124), (328, 112)]), fill=DK)
    elif code == "trembling_eye":    # big ringed lens, upper-left, split by a thin diagonal bar
        c = (192, 166)
        gd.ellipse(E(c, 130, 124), fill=DK); gd.ellipse(E(c, 114, 108), fill="#6a3410")
        gd.ellipse(E(c, 102, 96), fill="#f2c040")
        gd.pieslice(E(c, 102, 96), 196, 20, fill="#f8e890")
        gd.polygon(P([(96, 100), (110, 86), (316, 168), (300, 190)]), fill="#3a1a08")
        gd.ellipse(E((150, 212), 44, 30), fill="#fff0a0")
    else:    # thrilling: dark rift with a slit up to the top edge, pale triangle floating in it
        hole = [(70, 150), (112, 100), (170, 62), (220, 52), (306, 22), (314, 80), (296, 130), (304, 215), (262, 292), (206, 270), (160, 284), (122, 246), (96, 234), (70, 192), (36, 178)]
        gd.polygon(P(hole), fill=DK)
        gd.polygon(P([(108, 158), (268, 92), (246, 238)]), fill="#e6d68a", outline="#7a5a20")
        gd.polygon(P([(268, 92), (246, 238), (196, 196)]), fill="#b8a258")
        gd.polygon(P([(112, 158), (262, 96), (190, 150)]), fill="#f6eab0")
        gd.line(P([(108, 158), (268, 92), (246, 238), (108, 158)]), fill="#6a4a18", width=3)
    m2 = Image.new("L", (N, N), 0); ImageDraw.Draw(m2).ellipse([cx - R + 2, cy - R + 2, cx + R - 2, cy + R - 2], fill=255)
    gl.putalpha(Image.composite(gl.split()[3], Image.new("L", (N, N), 0), m2))
    im.alpha_composite(gl)
    return im


_old_draw_icon = draw_icon
def draw_icon(code):
    if code in ("arcane_whip", "holy_light", "aerial_rush", "smash", "double_jump"): return skill_icon(code)
    if code in ("fallen_key", "warrior_key", "prophetess_key"): return gem_icon(code)
    if code in ("oozing_eye", "trembling_eye", "thrilling_eye"): return eye_icon(code)
    if code == "paintbrush": return paintbrush_icon()
    if code == "shadow_confronted": return shadow_icon()
    return _old_draw_icon(code)



_old_weapon_icon = weapon_icon
def weapon_icon(code):
    try:
        import importlib; w2 = importlib.import_module("glyphs_w2")
    except Exception:
        import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import glyphs_w2 as w2
    lay = w2.build(code)
    if lay is None:
        return _old_weapon_icon(code)
    A = {"morning_star": ("#d6a94a", "rays", "#d6a94a"), "vampire_killer": ("#f0c850", "rays", "#f0c850"), "longsword": ("#3f8a4a", "leaf", "#5fa05a"),
         "bastard_sword": ("#2f6a4a", "leaf", "#8a95a5"), "joyeuse": ("#3fa060", "leaf", "#d6a94a"), "valmanway": ("#5fb080", "leaf", "#cfeedd"),
         "burnt_sword_of_fierbois": ("#e07a8a", "flame", "#c0602c"), "claymore": ("#e08a60", "flame", "#d6a94a"), "durandal": ("#c070a0", "flame", "#f0c850"),
         "excalibur": ("#e0609a", "flame", "#e8a0c0"), "pair_longswords": ("#6a4ac0", "round", "#5a7ad0"), "rapiers": ("#6a4ac0", "round", "#6a8ad0"),
         "almace": ("#6a4ac0", "storm", "#6a8ad0"), "war_famine": ("#7a3ac0", "round", "#c0322c"), "lance": ("#a02830", "round", "#4fb0a0"),
         "halberd": ("#a02830", "round", "#4fb0a0"), "gungnir": ("#a02830", "round", "#d6a94a"), "chauve_souris": ("#2fb090", "leaf", "#3fd0a0"),
         "cestus": ("#a03a2a", "flame", "#b0502a"), "jewel_knuckles": ("#8a3a2a", "flame", "#b0502a"), "fists_of_talos": ("#e8742c", "flame", "#8a95a5"),
         "bernhard_s_wrath": ("#c0322c", "flame", "#e8402c")}[code]
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle([6, 6, N - 6, N - 6], radius=30, fill="#120f16")
    aura(im, A[0], A[1])
    sh = Image.new("RGBA", (N, N), (0, 0, 0, 0)); sh.paste((0, 0, 0, 130), mask=lay.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(4))
    im.alpha_composite(sh, (4, 5)); im.alpha_composite(lay)
    fr = Image.new("RGBA", (N, N), (0, 0, 0, 0)); ImageDraw.Draw(fr).rounded_rectangle([6, 6, N - 6, N - 6], radius=30, outline=A[2], width=7)
    mask = Image.new("L", (N, N), 0); ImageDraw.Draw(mask).rounded_rectangle([6, 6, N - 6, N - 6], radius=30, fill=255)
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0)); out.paste(im, mask=mask); out.alpha_composite(fr)
    return out


def draw(code, size=64):
    im = draw_icon(code)
    return im.resize((size, size), Image.LANCZOS)


if __name__ == "__main__":
    import sys, glob, os
    codes = sorted(k for k in (os.path.basename(f)[:-4] for f in glob.glob(sys.argv[1] + "/*.png")) if not k.startswith("marker_"))
    W, S = 12, 96
    sh = Image.new("RGB", (W * S, ((len(codes) + W - 1) // W) * S), (30, 34, 44))
    for i, k in enumerate(codes):
        im = draw(k, S - 6); sh.paste(im, ((i % W) * S + 3, (i // W) * S + 3), im)
    sh.save(sys.argv[2])
