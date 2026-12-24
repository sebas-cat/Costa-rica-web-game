"""Paseo de los Estudiantes between Avenidas 10 and 12: rows fila-3e and fila-3w.

Outlines, business names and the west side's floor counts are mapped. No photo of these fronts was found: they are invented.
"""
import math

from barrios import COLORS, arch, around, bars, disc, export, fbox, lathe, lettering, prism, shutter, spread
from paseo import lots

COLORS.update({
    "lit_p3sand": 0xD6C6A8, "lit_p3plum": 0x6A5866, "lit_p3teal": 0x6FA39C, "lit_p3rose": 0xD3A798, "lit_p3lime": 0x9DB765, "lit_p3adobe": 0xE2D6BC, "lit_p3moss": 0x6B8768,
    "lit_p3tile": 0xDDDDD6, "lit_p3red": 0xA6473C, "lit_p3gold": 0xD0AC58, "lit_p3aya": 0x5B8DB3, "lit_p3ayadeep": 0x3F6488, "lit_p3sage": 0xB2C0A4, "lit_p3honey": 0xD4B173,
    "lit_p3coal": 0x565B60, "lit_p3beige": 0xCFC3AC, "lit_p3sky": 0x9FB3C0, "lit_p3clay": 0xBE8B70, "lit_p3amber": 0xD59A56, "roof_p3tank": 0x4C5358, "sheet_p3white": 0xCDD1CF,
})


def sign(f, u, v, w, h, text, fill, ink, out=0.08, size=None):
    fbox(f, u, v, w, h, out, 0.16, fill)
    size = size or min(h * 0.72, (w - 0.3) / len(text) * 1.45)
    lettering(f, text, u, v + (h - size * 0.7) / 2, out + 0.17, size, ink)


def blade(f, u, v, w, h, text, fill, ink):
    """Upright sign at right angles to the wall, one letter per line, readable from both sides."""
    fbox(f, u, v, 0.24, h, 0.3, w, fill)
    for q in (0.15, 0.85):
        fbox(f, u, v + h * q, 0.06, 0.06, -0.05, 0.37, "roof_iron")
    step = (h - 0.2) / len(text)
    for s in (1, -1):
        for i, c in enumerate(text):
            lettering(lambda a, b, o: f(u + s * (0.12 + o), b, 0.3 + w / 2 - s * a), c, 0, v + h - 0.1 - step * (i + 0.86), 0.01, min(step, w) * 1.02, ink)


def awning(f, u, v, w, mat, reach=1.4):
    prism([(0, v), (reach, v - 0.5), (reach, v - 0.72), (reach - 0.06, v - 0.72), (0, v - 0.12)], w, mat, lambda a, b, o: f(u - w / 2 + o, b, a))


def panes(f, u, v, w, h, k, mat="lit_white", rail=0.7):
    """Ribbon of k panes with sill and frame."""
    fbox(f, u, v, w, h, 0.02, 0.05, "glass_pane")
    for q in range(k + 1):
        fbox(f, u + (q / k - 0.5) * w, v, 0.09, h, 0.03, 0.1, mat)
    for q in (0, rail, 1):
        fbox(f, u, v + q * h - 0.04, w + 0.09, 0.08, 0.03, 0.12, mat)
    fbox(f, u, v - 0.18, w + 0.3, 0.12, 0, 0.22, mat)


def shop(f, u, w, h=2.7, door=0.0, mat="lit_white"):
    """Shop window on a low wall, glass door at offset `door`."""
    fbox(f, u, 0, w, h, 0.02, 0.05, "glass_pane")
    fbox(f, u, 0, w, 0.45, 0.08, 0.06, mat)
    for q in (-0.5, 0.5):
        fbox(f, u + q * w, 0, 0.1, h, 0.03, 0.12, mat)
    fbox(f, u, h - 0.05, w + 0.1, 0.1, 0.03, 0.12, mat)
    fbox(f, u + door, 0, 1.3, 2.25, 0.15, 0.03, "roof_side")
    for q in (-0.65, 0, 0.65):
        fbox(f, u + door + q, 0, 0.06, 2.25, 0.16, 0.05, mat)


def cooler(f, u, v):
    """Air-conditioning unit on brackets."""
    fbox(f, u, v, 0.95, 0.65, 0.08, 0.36, "lit_offwhite", 0.03)
    disc(f, u - 0.14, v + 0.33, 0.24, 0.44, 0.02, "roof_p3tank", 10)
    for q in (-0.35, 0.35):
        fbox(f, u + q, v - 0.08, 0.05, 0.08, 0, 0.44, "roof_iron")


def cables(f, w, v):
    for q, o in ((0, 0.05), (0.13, 0.07)):
        fbox(f, 0, v + q, w, 0.03, o, 0.03, "roof_iron")


def tank(l, u, top, o):
    x, y, z = l.f(u, top, o)
    for q in around(4, 0.8):
        lathe(x + 0.45 * math.cos(q), y + 0.45 * math.sin(q), z - 0.1, [(0.05, 0), (0.05, 0.9)], "roof_iron", 5)
    lathe(x, y, z + 0.8, [(0.7, 0), (0.7, 1.25), (0.25, 1.55)], "roof_p3tank", 12)


def shell(l, top, mat, roof="roof_slab", rise=0.0):
    """Walls, a parapet towards the street and a flat or sheet roof behind it."""
    l.block(top, mat)
    fbox(l.f, 0, top, l.w, 0.7, -0.25, 0.25, mat)
    fbox(l.f, 0, top + 0.7, l.w, 0.12, -0.32, 0.42, "lit_cement")
    if rise:
        l.gable(top, rise, roof, -0.4)
    else:
        fbox(l.f, 0, top, l.w - 0.3, 0.06, -l.d + 1.5, l.d - 2, roof)


def rear(l, *levels):
    """Small windows on the wall farthest from the street."""
    f, n, _ = max(l.walls(4), key=lambda q: q[2][1])
    for v in levels:
        for u in spread(max(1, round(n / 4)), n):
            fbox(f, u, v, 1.4, 1.1, 0.01, 0.05, "glass_pane")


def facing(l, e, n, shortest=3):
    """Frame, length and height of the ground for the wall whose middle is nearest to a map point."""
    f, w, (x, y) = min(l.walls(shortest), key=lambda q: math.dist(l.world(*q[2]), (e, n)))
    return f, w, l.rise(x, y) - l.z


def viper(l):
    """Avenida 10 corner: ribbon windows and a concrete canopy turn the cut corner; bar on the avenue, soda on the boulevard."""
    shell(l, 7.4, "lit_p3sand")
    north, corner = facing(l, 206, -422), facing(l, 195, -423)
    for f, n, g in ((l.f, l.w, 0), corner, north):
        fbox(f, 0, 3.35, n + 0.5, 0.22, 0, 1.2, "lit_cement")
        fbox(f, 0, 7, n, 0.35, 0, 0.3, "lit_cement")
        panes(f, 0, 4.7, n - 0.9, 1.6, max(3, round(n / 1.25)), "lit_cement")
        fbox(f, 0, g - 1, n, 1.7, 0, 0.06, "lit_p3plum")
    f, n, g = north
    fbox(f, 0, g, n, 3.3 - g, 0.01, 0.05, "lit_p3plum")
    sign(f, 1, 3.75, 7.5, 0.85, "THE VIPER BAR", "lit_blackpaint", "lit_p3lime", 0.3)
    fbox(f, 1, g, 2, 2.4, 0.08, 0.05, "roof_side")
    for q in (-0.5, 0.5):
        fbox(f, 1 + q, g + 0.1, 0.9, 2.2, 0.13, 0.04, "lit_p3moss")
    for u in (-6.2, -3, 5, 7.8):
        bars(f, u, g + 1, 2, 1.5, 0.08)
    f, n, g = corner
    fbox(f, 0, g, 2.2, 2.6, 0.08, 0.05, "glass_pane")
    fbox(f, 0, g, 0.08, 2.6, 0.13, 0.05, "lit_white")
    sign(f, 0, 2.75, 3.3, 0.5, "LABUENAHIERBA", "lit_p3moss", "lit_white")
    f = l.f
    fbox(f, 0, 0, l.w, 3.3, 0.01, 0.03, "lit_p3adobe")
    shutter(f, -6.4, 0, 3.4, 2.5)
    shutter(f, -2.4, 0, 3, 2.5)
    shop(f, 3.2, 4.6, 2.5, 1.2, "lit_p3clay")
    sign(f, 3.2, 3.7, 6.6, 0.75, "SABORES DE DOÑA CELIA", "lit_p3amber", "lit_white", 0.3)
    bars(f, 7.4, 1, 1.9, 1.5, 0.05)
    cooler(f, -4.5, 3.75)
    tank(l, 3, 7.4, -9)
    tank(l, 5, 7.4, -9)
    cables(f, l.w, 6.75)


def paradise(l):
    """One building painted as two: closed teal club front with a rounded parapet, white Hobby Center with display windows."""
    f, w = l.f, l.w
    l.block(6.6, "lit_p3teal")
    l.gable(6.6, 1.7, "sheet_rust", -0.4)
    a, b = -w / 4 - 0.1, w / 4 + 0.1
    wa, wb = w / 2 - 0.2, w / 2 - 0.2
    prism([(-wa / 2, 6.6), (wa / 2, 6.6), (wa / 2, 7.4)] + [(1.9 * math.cos(t), 7.4 + 1.1 * math.sin(t)) for t in (math.pi * q / 10 for q in range(11))] + [(-wa / 2, 7.4)], 0.3, "lit_p3teal", lambda p, q, o: f(a + p, q, o - 0.3))
    fbox(f, a, 6.45, wa + 0.2, 0.18, 0, 0.3, "lit_p3gold")
    fbox(f, a, -1, wa, 4.3, 0, 0.08, "lit_p3plum")
    sign(f, a, 3.5, wa - 0.3, 1.25, "PARADISE LATINO", "lit_p3plum", "lit_p3gold", 0.1, 0.72)
    fbox(f, a, 0, 2.3, 2.7, 0.09, 0.05, "roof_side")
    for q in (-0.56, 0.56):
        fbox(f, a + q, 0.05, 1.04, 2.3, 0.14, 0.05, "lit_p3red")
        disc(f, a + q, 1.6, 0.22, 0.19, 0.03, "glass_amber", 12)
    awning(f, a, 3.3, 2.9, "lit_p3gold", 1.2)
    for u in (a - 2.2, a + 2.2):
        fbox(f, u, 5.3, 1.3, 0.75, 0.01, 0.06, "glass_pane")
        fbox(f, u, 0.9, 0.9, 1.7, 0.09, 0.04, "lit_p3gold")
        fbox(f, u, 1, 0.74, 1.5, 0.13, 0.02, "lit_p3plum")
    fbox(f, 0, -1, 0.4, 8.5, -0.1, 0.4, "lit_cement")
    # Hobby Center.
    fbox(f, b, -1, wb, 8.3, -0.2, 0.27, "lit_offwhite")
    fbox(f, b, 7.3, wb + 0.1, 0.14, -0.26, 0.45, "lit_cement")
    g = lambda u, v, o: f(u, v, o + 0.07)
    panes(g, b, 5, wb - 1, 1.5, 5, "lit_hotelblue")
    sign(g, b, 3.45, wb - 0.3, 1, "HOBBY CENTER", "lit_hotelblue", "lit_white")
    shop(g, b, wb - 0.6, 3, 1.5, "lit_hotelblue")
    for q in range(8):
        fbox(g, b - 2.55 + q % 4 * 0.75, 0.55 + q // 4 * 0.95, 0.62, 0.42 + q % 3 * 0.12, 0.08, 0.03, ("lit_p3amber", "lit_p3red", "lit_kidteal", "lit_p3lime", "lit_p3aya")[q * 3 % 5])
    tank(l, b, 7.2, -8)


def balconies(l):
    """Three rose storeys with railed balconies over shuttered shops."""
    f, w = l.f, l.w
    shell(l, 10, "lit_p3rose")
    for v in (3.3, 6.6):
        fbox(f, 0, v, w, 0.25, 0, 0.16, "lit_cement")
        for i, u in enumerate(spread(3, w)):
            if i == 1:
                panes(f, u, v + 1.2, 2.6, 1.4, 4)
                cooler(f, u + 0.7, v + 0.32)
                continue
            fbox(f, u, v, 3.5, 0.2, 0.02, 1.1, "lit_cement")
            fbox(f, u, v + 0.25, 2.6, 2.3, 0.02, 0.05, "glass_pane")
            for q in (-1.3, 0, 1.3):
                fbox(f, u + q, v + 0.25, 0.09, 2.3, 0.07, 0.05, "lit_white")
            fbox(f, u, v + 1.1, 3.5, 0.07, 1.04, 0.06, "roof_iron")
            for q in range(15):
                fbox(f, u + (q / 14 - 0.5) * 3.44, v + 0.2, 0.035, 0.9, 1.05, 0.035, "roof_iron")
            for q in (-1.72, 1.72):
                fbox(f, u + q, v + 1.1, 0.05, 0.07, 0, 1.06, "roof_iron")
    fbox(f, 0, -1, w, 1.6, 0, 0.06, "lit_p3clay")
    for u in (-5.2, 5.2):
        shutter(f, u, 0, 3.4, 2.5, "sheet_shutter", 0.07)
    shop(f, -0.75, 3.6, 2.6, 0.8)
    fbox(f, 2.35, 0, 1, 2.3, 0.02, 0.07, "roof_timberdoor")
    sign(f, -0.75, 2.75, 3.8, 0.5, "BAZAR", "lit_white", "lit_p3red")
    cables(f, w, 6.3)
    tank(l, -3, 10, -7)
    x = facing(l, 212, -466)[0]
    for u in (-12, -4, 6, 14):
        for v in (4.5, 7.8):
            fbox(x, u, v, 1.3, 1.2, 0.01, 0.05, "glass_pane")
    rear(l, 1.2, 4.5, 7.8)


def adobe(l):
    """Old low house: tiled roof with a deep eave, dark plinth, tall shuttered windows."""
    f, w = l.f, l.w
    l.block(4.1, "lit_p3adobe")
    fbox(f, 0, 4.1, w - 0.5, 0.12, -17.5, 8.8, "sheet_rust")
    prism([(0.95, 3.95), (0.95, 4.1), (-3.9, 6.1), (-8.7, 4.25), (-8.7, 4.1), (0, 4.1)], w, "sheet_orange", lambda a, b, o: f(o - w / 2, b, a))
    fbox(f, 0, 6.03, w, 0.16, -4.05, 0.3, "lit_p3clay")
    for q in range(15):
        fbox(f, (q / 14 - 0.5) * (w - 0.4), 3.82, 0.1, 0.13, 0, 0.9, "roof_brown")
    fbox(f, 0, -1, w, 1.75, 0, 0.09, "lit_p3moss")
    fbox(f, 0, 0.75, w, 0.08, 0, 0.13, "lit_white")
    for i, u in enumerate(spread(6, w)):
        if i in (1, 4):
            fbox(f, u, 0, 1.5, 3.1, 0.02, 0.1, "lit_white")
            fbox(f, u, 0, 1.2, 2.45, 0.12, 0.04, "roof_timberdoor")
            fbox(f, u, 2.55, 1.2, 0.42, 0.12, 0.04, "glass_pane")
            for q in (-0.3, 0.3):
                for v in (0.25, 1.35):
                    fbox(f, u + q, v, 0.4, 0.9, 0.16, 0.03, "lit_slatdark")
            continue
        fbox(f, u, 0.9, 1.5, 2.2, 0.02, 0.09, "lit_white")
        bars(f, u, 1, 1.2, 2, 0.11, "lit_white", 0.17)
    fbox(f, 0, 0.4, 0.05, 3.4, 0.08, 0.08, "lit_p3moss")
    cables(f, w, 3.55)
    x = facing(l, 194, -483)[0]
    for u in (-2.2, 1.8):
        fbox(x, u, 1.2, 1.1, 1.4, 0.01, 0.06, "glass_pane")


def holiday(l):
    """Holiday building: three pale-tiled storeys between fins, blue glass, a tower for the upright sign."""
    f, w = l.f, l.w
    shell(l, 10.2, "lit_p3tile")
    for v in (3.7, 7):
        for u in spread(4, w - 2.6):
            panes(f, u + 1.3, v + 0.75, 2.3, 1.75, 3, "lit_p3ayadeep", 0.3)
        fbox(f, 1.3, v - 0.1, w - 2.6, 0.45, 0, 0.18, "lit_p3sky")
    for q in range(5):
        fbox(f, 1.3 + (q / 4 - 0.5) * (w - 3), 3.3, 0.28, 7.5, 0, 0.45, "lit_p3tile")
    t = -w / 2 + 1.3
    fbox(f, t, -1, 2.6, 13.4, -2.4, 2.65, "lit_p3red")
    fbox(f, t, 12.4, 2.8, 0.18, -2.5, 2.85, "lit_p3gold")
    for i, c in enumerate("HOLIDAY"):
        lettering(f, c, t, 10.9 - i * 1.12, 0.26, 1.15, "lit_p3gold")
    fbox(f, t, 0, 1.6, 2.4, 0.26, 0.05, "glass_pane")
    fbox(f, t, 0, 0.07, 2.4, 0.31, 0.04, "lit_p3gold")
    fbox(f, t, 2.6, 2.4, 0.14, 0.25, 1, "lit_p3gold")
    fbox(f, 1.3, 3.2, w - 2.6, 0.2, 0, 1.3, "lit_cement")
    a, b, c = spread(3, w - 2.6)
    shop(f, a + 1.3, 3.1, 2.8, 0.6)
    shop(f, b + 1.3, 3.1, 2.8, -0.6)
    shutter(f, c + 1.3, 0, 3, 2.6)
    cooler(f, 2.9, 7.05)
    tank(l, 3, 10.2, -8)
    for e, n in ((201, -500), (200, -514)):
        x = facing(l, e, n)[0]
        for u in (-8, 0, 8):
            fbox(x, u, 8, 1.3, 1.1, 0.01, 0.05, "glass_pane")
    rear(l, 1.2, 4.6, 8)


def lantern(f, u, v, o, top):
    """Red lantern standing at v, its cord fixed at top."""
    x, y, z = f(u, v, o)
    lathe(x, y, z, [(0.1, 0), (0.24, 0.1), (0.29, 0.25), (0.24, 0.4), (0.1, 0.5)], "lit_p3red", 9)
    for q in (-0.06, 0.5):
        lathe(x, y, z + q, [(0.12, 0), (0.12, 0.07)], "lit_p3gold", 8)
    lathe(x, y, z, [(0.015, 0.55), (0.015, top - v)], "roof_iron", 4)


def hotpot(l):
    """Avenida 12 corner: red and gold hot pot house under a tiled eave, bar on the corner, small offices along the avenue."""
    f, w = l.f, l.w
    shell(l, 7.2, "lit_p3adobe")
    south, n, g = facing(l, 199, -526)
    r = -1.6
    rw = w - 3.2
    fbox(f, r, -1, rw, 8.2, 0, 0.1, "lit_p3red")
    for q in range(4):
        fbox(f, r + (q / 3 - 0.5) * (rw - 0.35), 0, 0.35, 6.6, 0.1, 0.2, "lit_chinared")
    for i, u in enumerate(spread(3, rw)):
        k = lambda a, b, o: f(a, b, o + 0.1)
        fbox(k, r + u, 4.7, 2, 1.5, 0.01, 0.05, "glass_amber")
        for q in range(5):
            fbox(k, r + u + (q - 2) * 0.48, 4.7, 0.06, 1.5, 0.06, 0.05, "lit_p3gold")
        for v in (4.68, 5.1, 5.75, 6.17):
            fbox(k, r + u, v, 2, 0.06, 0.07, 0.05, "lit_p3gold")
        if i != 1:
            shop(k, r + u, 2.1, 2.5, 0, "lit_p3gold")
        else:
            fbox(k, r + u, 0, 2, 2.6, 0.02, 0.05, "roof_side")
            for q in (-0.48, 0.48):
                fbox(k, r + u + q, 0, 0.9, 2.3, 0.07, 0.05, "lit_p3red")
                disc(k, r + u + q * 0.4, 1.2, 0.09, 0.12, 0.05, "lit_p3gold", 8)
    # Two tiled eaves with upturned ends.
    for v in (7.1, 4.05):
        prism([(0.08, v + 0.6), (1.35, v), (1.35, v - 0.12), (0.08, v + 0.2)], rw + 0.3, "sheet_chinatile", lambda a, b, o: f(r - rw / 2 - 0.15 + o, b, a))
        for q in range(19):
            u = r + (q / 18 - 0.5) * (rw + 0.2)
            prism([(0.08, v + 0.7), (1.4, v + 0.08), (1.4, v), (0.08, v + 0.6)], 0.13, "lit_chinatilelight", lambda a, b, o: f(u - 0.065 + o, b, a))
        for q in (-1, 1):
            prism([(0, -0.1), (0.62, -0.1), (0.8, 0.34), (0.45, 0.12), (0, 0.06)], 0.16, "lit_chinatilelight", lambda a, b, o: f(r + q * (rw / 2 - 0.5 + a), v + b, 1.26 + o))
    sign(f, r, 2.85, rw - 0.5, 0.85, "HOLIDAY HOT POT 火鍋", "lit_chinared", "lit_p3gold", 0.3)
    for u in (-3.95, 3.95):
        lantern(f, r + u, 2.42, 1.05, 4.05)
    # Bar on the corner.
    u = w / 2 - 1.6
    shop(f, u, 2.6, 2.6, 0, "lit_p3moss")
    panes(f, u, 4.6, 2.1, 1.5, 2)
    sign(f, u, 3.1, 3, 0.8, "EL SALUDABLE VIPER", "lit_p3moss", "lit_white")
    h = lambda a, b, o: south(a, b + g, o)
    fbox(south, 0, g - 1, n, 1.7, 0, 0.06, "lit_p3clay")
    fbox(south, 0, 6.85, n, 0.3, 0, 0.25, "lit_cement")
    awning(h, -9, 3.4, 7, "lit_p3moss")
    sign(h, -9, 3.45, 6.8, 0.75, "BAR Y RESTAURANTE EL SALUDABLE VIPER", "lit_p3adobe", "lit_p3moss", 0.05, 0.36)
    for u in (-11, -7.4):
        shop(h, u, 3, 2.6, 0.4, "lit_p3moss")
    for u in (-3.2, 0.2):
        bars(h, u, 1, 1.7, 1.5, 0.07)
    sign(h, 5, 2.85, 5.6, 0.7, "SCOTT'S WALKING TOURS", "lit_p3aya", "lit_white")
    shop(h, 5, 4, 2.6, -1)
    sign(h, 10.8, 2.85, 4.2, 0.7, "SERVICIO OSTER", "lit_white", "lit_p3red")
    shutter(h, 10.8, 0, 3.2, 2.3)
    for u in spread(7, n):
        panes(south, u, 4.75, 1.9, 1.4, 2)
    for u in (-5.6, 5.6):
        cooler(south, u, 4.2)
    tank(l, -2, 7.2, -14)
    rear(l, 4.6)


def aya(l):
    """AyA: the former Autofores car showroom (that history is in La Nación), seen as a 1960s frame with fins over a glass ground floor."""
    top = 9.4
    l.block(top, "lit_offwhite")
    l.block(top + 0.05, "roof_slab", top)
    f, w = l.f, l.w
    north = [facing(l, *p) for p in ((168, -423), (153, -427), (135, -430))]
    for x, n, g in ((f, w, 0), *north):
        k = max(2, round(n / 3.6))
        bay = n / k
        fbox(x, 0, 4, n + 0.02, 0.9, 0, 0.5, "lit_p3ayadeep")
        fbox(x, 0, top - 0.55, n + 0.02, 1.05, -0.3, 0.9, "lit_white")
        fbox(x, 0, 5.8, n - 0.4, 2.3, 0.02, 0.05, "glass_pane")
        fbox(x, 0, 6.9, n - 0.4, 0.1, 0.07, 0.05, "lit_white")
        fbox(x, 0, g, n - 0.4, 3.9 - g, 0.02, 0.05, "glass_pane")
        fbox(x, 0, g - 1, n, 1.7, 0.01, 0.12, "lit_p3aya")
        fbox(x, 0, g + 2.6, n - 0.4, 0.1, 0.07, 0.06, "lit_white")
        for q in range(k + 1):
            fbox(x, (q / k - 0.5) * (n - 0.5), g - 1, 0.5, top - g + 0.4, 0, 0.36, "lit_white")
        for q in range(k * 3):
            fbox(x, ((q + 0.5) / k / 3 - 0.5) * (n - 0.5), 5.6, 0.12, 2.7, 0.08, 0.5, "lit_p3sky")
        for u in spread(k, n - 0.5):
            fbox(x, u, g + 0.7, 0.07, 3.2 - g, 0.07, 0.06, "lit_white")
    fbox(f, w / 2, -1, 0.76, top + 0.4, -0.3, 0.68, "lit_white")
    fbox(f, w / 2, 4, 1.04, 0.9, -0.3, 0.82, "lit_p3ayadeep")
    # Entrance and sign tower on the boulevard.
    fbox(f, 0, 0, 3, 2.55, 0.14, 0.05, "roof_side")
    for q in (-1.5, -0.75, 0, 0.75, 1.5):
        fbox(f, q, 0, 0.08, 2.55, 0.19, 0.05, "lit_white")
    fbox(f, 0, 3.1, 6, 0.25, 0.1, 1.9, "lit_white")
    lettering(f, "ACUEDUCTOS Y ALCANTARILLADOS", -1.6, 4.23, 0.51, 0.62, "lit_white")
    t = w / 2 - 2.2
    fbox(f, t, -1, 3.4, top + 2.9, -1.5, 2.2, "lit_p3aya")
    fbox(f, t, top + 1.9, 3.6, 0.18, -1.6, 2.4, "lit_white")
    lettering(f, "AyA", t, top - 0.4, 0.71, 1.7, "lit_white")
    for q in range(3):
        wave = [(-1.3 + i * 0.26, 0.11 * math.sin(i * 1.26)) for i in range(11)]
        prism(wave + [(a, b - 0.13) for a, b in wave[::-1]], 0.05, "lit_white", lambda a, b, o: f(t + a, top - 0.9 - q * 0.32 + b, 0.71 + o))
    # Club on the avenue side of the corner.
    x, n, g = north[0]
    fbox(x, -11, g, 4.4, 2.9, 0.13, 0.26, "lit_p3plum")
    fbox(x, -11, g, 1.8, 2.3, 0.4, 0.04, "roof_side")
    sign(x, -11, g + 2.95, 4.8, 0.8, "ORÁCULO CLUB BAR", "lit_blackpaint", "lit_p3gold", 0.4)
    # Plant on the roof.
    for u, o, a, b, h in ((-3, -17, 8, 6, 2.6), (4, -30, 5, 7, 1.6), (-4, -38, 3, 3, 1.3)):
        fbox(f, u, top, a, h, o, b, "lit_cement")
    for q in range(4):
        fbox(f, 4.5, top, 1.6, 1.1, -10 - q * 2.6, 1.7, "sheet_zinc")
    for e, m in ((115, -448), (126, -468), (140, -456)):
        x, n, g = facing(l, e, m)
        for u in spread(round(n / 5), n):
            for v in (1.6, 6):
                fbox(x, u, v, 2.4, 1.5, 0.01, 0.05, "glass_pane")


def ramen(l):
    """Igo Ramen: narrow timber front with a slatted upper floor, cloth curtain and lanterns."""
    f, w = l.f, l.w
    shell(l, 6.5, "lit_p3coal", "sheet_rust", 1.5)
    fbox(f, 0, 3.75, w - 0.8, 2.4, 0.02, 0.05, "glass_pane")
    for q in range(17):
        fbox(f, (q / 16 - 0.5) * (w - 0.8), 3.6, 0.13, 2.75, 0.12, 0.14, "lit_slat")
    for v in (3.75, 6.05):
        fbox(f, 0, v, w - 0.6, 0.14, 0.06, 0.07, "lit_slatdark")
    fbox(f, 0, 0, w - 0.6, 2.75, 0.01, 0.08, "lit_slatdark")
    fbox(f, 1.5, 0.95, 3.2, 1.45, 0.1, 0.04, "glass_pane")
    for q in range(5):
        fbox(f, 1.5 + (q - 2) * 0.78, 0.95, 0.07, 1.45, 0.14, 0.05, "lit_slat")
    fbox(f, -1.8, 0, 1.9, 2.4, 0.1, 0.04, "roof_side")
    for q in range(4):
        fbox(f, -1.8 + (q - 1.5) * 0.47, 1.75, 0.43, 0.7, 0.42, 0.03, "lit_p3red")
    fbox(f, -1.8, 2.45, 2.1, 0.05, 0.4, 0.06, "lit_slat")
    for q in (-1, 1):
        fbox(f, -1.8 + q, 2.45, 0.05, 0.05, 0.05, 0.36, "lit_slat")
    prism([(0, 3.45), (1.15, 3.05), (1.15, 2.95), (0, 3.2)], w - 0.3, "sheet_chinatile", lambda a, b, o: f(o - w / 2 + 0.15, b, a))
    sign(f, 0.9, 4.45, 4.4, 0.95, "IGO RAMEN", "lit_p3red", "lit_white", 0.28)
    blade(f, -w / 2 + 0.5, 3.8, 0.8, 1.9, "拉麺", "lit_offwhite", "lit_p3red")
    for u in (-3.2, -0.4, 3.1):
        lantern(f, u, 2.42, 0.55, 3.12)


def sage(l):
    """Plain two-storey block: louvred windows, sheet awning over two roller shutters."""
    f, w = l.f, l.w
    shell(l, 6.9, "lit_p3sage", "sheet_zinc", 1.6)
    for u in spread(3, w):
        fbox(f, u, 4.3, 2, 1.7, 0, 0.12, "lit_white")
        fbox(f, u, 4.4, 1.8, 1.5, 0.12, 0.02, "glass_pane")
        for q in range(7):
            fbox(f, u, 4.45 + q * 0.21, 1.8, 0.05, 0.13, 0.08, "lit_wire")
    awning(f, 0, 3.55, w - 0.3, "sheet_rust", 1.6)
    for u in (-2.7, 0.9):
        shutter(f, u, 0, 3, 2.35)
    fbox(f, 3.6, 0, 1.1, 2.4, 0.02, 0.06, "lit_p3moss")
    fbox(f, 3.6, 1.6, 0.7, 0.55, 0.08, 0.03, "glass_pane")
    fbox(f, 0, 6.35, w, 0.16, 0, 0.12, "lit_white")
    cooler(f, 1.55, 3.63)
    cables(f, w, 3.7)


def pediment(l):
    """Five metres wide: ochre front with a stepped gable, arched window and a small balcony."""
    f, w = l.f, l.w
    l.block(6.4, "lit_p3honey")
    l.gable(6.4, 1.2, "sheet_rust", -0.4)
    prism([(-w / 2, 6.4), (w / 2, 6.4), (w / 2, 7), (w / 2 - 0.9, 7), (0.9, 8.1), (-0.9, 8.1), (-w / 2 + 0.9, 7), (-w / 2, 7)], 0.3, "lit_p3honey", lambda a, b, o: f(a, b, o - 0.3))
    fbox(f, 0, 6.3, w, 0.16, 0, 0.2, "lit_white")
    fbox(f, 0, 8.1, 2, 0.14, -0.35, 0.45, "lit_white")
    disc(f, 0, 7.25, 0.36, 0, 0.08, "lit_white", 14)
    prism(arch(2, 2.6), 0.08, "lit_white", lambda a, b, o: f(a, 3.5 + b, o))
    prism(arch(1.7, 2.4), 0.03, "glass_pane", lambda a, b, o: f(a, 3.55 + b, 0.08 + o))
    fbox(f, 0, 3.5, 0.08, 2.4, 0.11, 0.05, "lit_white")
    fbox(f, 0, 3.28, 3, 0.2, 0, 0.95, "lit_white")
    fbox(f, 0, 4.35, 3, 0.07, 0.86, 0.07, "roof_iron")
    for q in range(13):
        fbox(f, (q / 12 - 0.5) * 2.9, 3.48, 0.035, 0.88, 0.88, 0.035, "roof_iron")
    for q in (-1.46, 1.46):
        fbox(f, q, 4.35, 0.05, 0.07, 0, 0.86, "roof_iron")
    shutter(f, -0.75, 0, 2.8, 2.3)
    fbox(f, 1.6, 0, 1, 2.3, 0.02, 0.06, "roof_timberdoor")


def fitclub(l):
    """Fit Club: charcoal frame around a two-storey glass front, machines visible behind the upper windows."""
    f, w = l.f, l.w
    shell(l, 7.8, "lit_p3coal")
    fbox(f, 0, 4.4, w - 1.6, 2.8, 0.02, 0.05, "glass_pane")
    for q in range(7):
        fbox(f, (q / 6 - 0.5) * (w - 1.6), 4.4, 0.1, 2.8, 0.03, 0.12, "roof_iron")
    # Treadmills as flat shapes on the glass.
    for u in spread(6, w - 1.6):
        prism([(-0.55, 0.1), (0.45, 0.1), (0.62, 1.15), (0.3, 1.15), (0.3, 1.05), (0.48, 1.05), (0.36, 0.26), (-0.55, 0.26)], 0.02, "roof_iron", lambda a, b, o: f(u + a, 4.4 + b, 0.07 + o))
    for u in (-w / 2 + 0.4, w / 2 - 0.4):
        fbox(f, u, -1, 0.8, 9.6, 0, 0.6, "lit_p3amber")
    fbox(f, 0, 7.6, w - 1.6, 0.9, 0, 0.5, "lit_p3amber")
    fbox(f, 0, 3.1, w - 1.6, 1.2, 0, 0.55, "lit_blackpaint")
    lettering(f, "FIT CLUB", -2.4, 3.36, 0.56, 1, "lit_p3amber")
    lettering(f, "BARRIO CHINO", 3.4, 3.48, 0.56, 0.55, "lit_white")
    shop(f, -3.2, 5.6, 2.9, 1.6, "roof_iron")
    shop(f, 3.2, 5.6, 2.9, -1.6, "roof_iron")
    blade(f, w / 2 - 0.4, 4.6, 0.85, 2.7, "FIT", "lit_blackpaint", "lit_p3amber")
    for u in (-4, -1, 2):
        fbox(f, u, 7.8, 1.5, 1, -7, 1.3, "sheet_zinc")
    rear(l, 1.2, 4.8)


def patronato(l):
    """Government office: beige concrete with deep window frames, brick plinth and barred ground floor."""
    f, w = l.f, l.w
    shell(l, 7.4, "lit_p3beige")
    fbox(f, 0, -1, w, 2, 0, 0.1, "lit_p3clay")
    fbox(f, 0, 3.4, w, 0.3, 0, 0.7, "lit_cement")
    fbox(f, 0, 7.15, w, 0.3, 0, 0.5, "lit_cement")
    for u in spread(5, w - 0.4):
        for s in (-1, 1):
            fbox(f, u + s * 0.86, 4.6, 0.16, 2.1, 0, 0.5, "lit_offwhite")
        for v in (4.6, 6.55):
            fbox(f, u, v, 1.88, 0.16, 0, 0.52, "lit_offwhite")
        fbox(f, u, 4.76, 1.56, 1.8, 0.02, 0.05, "glass_pane")
        fbox(f, u, 4.76, 0.07, 1.8, 0.07, 0.05, "lit_white")
    a = spread(5, w - 0.4)
    for u in (a[0], a[1], a[3], a[4]):
        bars(f, u, 1.15, 1.6, 1.7, 0.03, "lit_white")
    fbox(f, 0, 0, 1.9, 2.8, 0, 0.2, "lit_offwhite")
    fbox(f, 0, 0, 1.5, 2.4, 0.2, 0.03, "glass_pane")
    fbox(f, 0, 0, 0.07, 2.4, 0.23, 0.04, "lit_white")
    lettering(f, "MINISTERIO DE JUSTICIA", 0, 4.05, 0.01, 0.42, "lit_plankbrown")
    lettering(f, "PATRONATO DE CONSTRUCCIONES", 0, 3.45, 0.71, 0.24, "lit_plankbrown")
    cooler(f, a[4], 3.72)
    rear(l, 1.2, 4.8)


def sliver(l):
    """Four-metre front, with a blocked-out door and one window per floor; two small sheds behind it."""
    f, w = l.f, l.w
    shell(l, 6.2, "lit_p3sky", "sheet_rust", 0.9)
    panes(f, 0, 4.1, 2.4, 1.4, 3)
    awning(f, 0, 3.2, w - 0.3, "lit_p3ayadeep", 1.1)
    fbox(f, 0, -1, w, 1.7, 0, 0.05, "lit_p3ayadeep")
    fbox(f, -1.1, 0, 1, 2.25, 0.02, 0.07, "roof_timberdoor")
    bars(f, 0.75, 0.9, 1.7, 1.35, 0.06)


def behind(shed, annex):
    """Rear pieces beside the car park off Avenida 12."""
    for l, top, text, fill, ink, e, n in ((shed, 3.6, "PARQUEO", "lit_p3aya", "lit_white", 149, -520), (annex, 4.2, "THAI GASTRO 750", "lit_p3plum", "lit_p3gold", 137, -518)):
        l.block(top, "lit_p3adobe")
        l.block(top + 0.12, "sheet_rust", top)
        f, w, g = facing(l, e, n)
        sign(f, 0, g + 2.7, w - 0.2, 0.7, text, fill, ink)
        fbox(f, 0, g, w * 0.55, 2.3, 0.02, 0.06, "glass_pane" if l is annex else "roof_side")


def bay(l):
    """Brick-coloured front with a projecting window bay over a shuttered shop."""
    f, w = l.f, l.w
    shell(l, 7, "lit_p3clay", "sheet_zinc", 1.4)
    prism([(-2.4, 0), (-1.8, 0.9), (1.8, 0.9), (2.4, 0)], 2.8, "lit_offwhite", lambda a, b, o: f(a, 3.6 + o, b))
    g = lambda u, v, o: f(u, v, o + 0.9)
    panes(g, 0, 4.5, 3.2, 1.45, 4, "lit_p3clay")
    fbox(f, 0, 6.4, 5.2, 0.16, 0, 1.1, "lit_cement")
    fbox(f, 0, 3.5, 5.2, 0.12, 0, 1.05, "lit_cement")
    fbox(f, 0, 6.75, w, 0.18, 0, 0.16, "lit_offwhite")
    shutter(f, -1.2, 0, 3.5, 2.5)
    bars(f, 1.95, 0, 1.2, 2.5, 0.03, "lit_offwhite", 0.17)


def paguemenos(l):
    """Corner supermarket: one tall storey, ribbed white cladding with the name in red, outlet shop on the corner."""
    f, w = l.f, l.w
    l.block(6.2, "lit_offwhite")
    l.block(6.26, "roof_slab", 6.2)
    south, n, g = facing(l, 164, -522)
    for x, m, h in ((f, w, 0), (south, n, g), facing(l, 174, -521, 1)):
        fbox(x, 0, 3.6, m + 0.12, 3.2, -0.12, 0.24, "sheet_p3white")
        for q in range(int(m / 0.55) + 1):
            fbox(x, (q / int(m / 0.55) - 0.5) * m, 3.75, 0.09, 2.75, 0.12, 0.05, "lit_offwhite")
        fbox(x, 0, 6.6, m + 0.3, 0.35, -0.2, 0.5, "lit_p3red")
        fbox(x, 0, 3.35, m + 0.3, 0.35, 0, 0.9, "lit_p3red")
        fbox(x, 0, h - 1, m, 1.6, 0, 0.05, "lit_p3red")
    u = 2.6
    sign(f, u, 4.35, 10.6, 1.75, "PAGUE MENOS", "lit_p3red", "lit_white", 0.18, 1.5)
    sign(f, u, 3.75, 4.8, 0.55, "SUPERMERCADO", "lit_white", "lit_p3red", 0.2)
    for a, door in ((-2.9, 0), (0.7, 0.6), (4.5, -0.8)):
        shop(f, u + a, 3.4, 3, door, "lit_p3red")
    for q, a in enumerate((-4.15, -1.7, -0.55, 0.15, 4.85, 5.6)):
        fbox(f, u + a, 1.45, 0.62, 0.8, 0.19, 0.02, ("lit_p3gold", "lit_white", "lit_p3lime")[q % 3])
    shop(facing(l, 174, -521, 1)[0], 0, 1.8, 2.8, 0, "lit_p3gold")
    c = -w / 2 + 2.6
    sign(f, c, 3.8, 4.7, 1.2, "PURA OFERTA", "lit_p3gold", "lit_p3red", 0.2)
    sign(f, c, 5.1, 3, 0.75, "OUTLET", "lit_p3red", "lit_white", 0.2)
    shop(f, c, 4.2, 2.8, 0.8, "lit_p3gold")
    h = lambda a, b, o: south(a, b + g, o)
    sign(south, 0.5, 4.4, 8.5, 1.4, "PAGUE MENOS", "lit_p3red", "lit_white", 0.18)
    shop(h, 5.2, 4, 2.7, 0, "lit_p3gold")
    for a in (-5, -0.8):
        shutter(h, a, 0, 3.4, 2.5)
    for q in range(3):
        fbox(f, 2 + q * 2.4, 6.2, 1.7, 1.1, -9, 1.5, "sheet_zinc")


def east(l):
    for lot, make in zip(l, (viper, paradise, balconies, adobe, holiday, hotpot), strict=True):
        make(lot)


def west(l):
    behind(*l[7:9])
    for lot, make in zip(l[:7] + l[9:], (aya, ramen, sage, pediment, fitclub, patronato, sliver, bay, paguemenos), strict=True):
        make(lot)


def build():
    for key, fronts in (("fila-3e", east), ("fila-3w", west)):
        fronts(lots(key))
        export(key)


if __name__ == "__main__":
    build()
