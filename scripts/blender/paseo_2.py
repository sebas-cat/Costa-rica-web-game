"""Paseo de los Estudiantes between Avenidas 8 and 10: rows fila-2e and fila-2w.

No photo of these fronts could be opened, so the fronts are invented. Mapped are the outlines, the shop names and their places,
and the floors of El Crisol, Laye and the second lot east. A review calls the Palí small and the building beside it newer.
Chinese words are generic ones (supermarket, restaurant, sweets) unless listed with the business.
"""
import math

from barrios import COLORS, arch, bars, disc, export, fbox, lathe, lettering, prism, shutter, spread
from paseo import lots

COLORS.update({
    "lit_p2sage": 0xB9C6AE, "lit_p2apricot": 0xDDB48C, "lit_p2sky": 0xAFC3CC, "lit_p2red": 0xA8453C, "lit_p2gold": 0xD0A653, "lit_p2cream": 0xE7DDC2, "lit_p2pearl": 0xD9D8D0,
    "lit_p2pink": 0xDDB3B1, "lit_p2rose": 0xB9696F, "lit_p2yellow": 0xE3C05A, "lit_p2market": 0x4C8A63, "lit_p2tile": 0x7E9A91, "lit_p2clay": 0xB27C5E, "lit_p2dark": 0x454A4E, "lit_p2jade": 0x5E9483, "roof_p2door": 0x4F5C64,
})
GOODS = ("lit_kidorange", "lit_kidgreen", "lit_p2yellow", "lit_p2red", "lit_greenmural")


def board(f, u, v, w, h, text, fill, ink, out=0.1, size=None):
    fbox(f, u, v, w, h, out, 0.16, fill)
    wide = sum(1.05 if ord(c) > 0x2E00 else 0.68 for c in text)
    size = size or min(h * 0.72, (w - 0.4) / wide)
    lettering(f, text, u, v + h / 2 - size * 0.34, out + 0.17, size, ink)


def upright(f, u, v, text, fill, ink, size=0.62):
    """Sign standing out from the wall, one character under the other on both faces."""
    h = len(text) * size * 1.12 + 0.3
    fbox(f, u, v, 0.2, h, 0.25, 0.85, fill)
    for q in (0.15, 0.85):
        fbox(f, u, v + h * q, 0.06, 0.06, 0, 0.3, "roof_iron")
    for k, c in enumerate(text):
        b = v + h - 0.15 - (k + 1) * size * 1.12 + 0.12
        lettering(lambda p, q, o: f(u + 0.08 + o, q, 0.675 - p), c, 0, b, 0, size, ink)
        lettering(lambda p, q, o: f(u - 0.08 - o, q, 0.675 + p), c, 0, b, 0, size, ink)


def awning(f, u, v, w, mat, out=1.5, stripe=None):
    n = round(w / 0.45) if stripe else 1
    for q in range(n):
        prism([(0.03, v), (out, v - 0.45), (out, v - 0.65), (0.03, v - 0.12)], w / n, stripe if q % 2 else mat, lambda a, b, o: f(u - w / 2 + q * w / n + o, b, a))


def glass(f, u, v, w, h, frame, bays=2, cross=0.65, out=0.02):
    """Framed window; cross is the height of the transom as a fraction."""
    fbox(f, u, v, w, h, out, 0.05, "glass_pane")
    for q in range(bays + 1):
        fbox(f, u + (q / bays - 0.5) * w, v, 0.08, h, out + 0.05, 0.06, frame)
    for q in (0, cross, 1):
        fbox(f, u, v + q * h - 0.04, w + 0.08, 0.08, out + 0.05, 0.06, frame)


def shop(f, u, w, h=2.7, frame="lit_p2dark", door=0):
    """Glazed shop with a solid foot, a door in bay `door` of three and goods behind the glass."""
    glass(f, u, -0.3, w, h + 0.3, frame, 3, 0.86)
    for q in range(3):
        c = u + (q - 1) * w / 3
        if q == door:
            fbox(f, c, -0.3, w / 3 - 0.14, h * 0.86, 0.07, 0.03, "roof_p2door")
            fbox(f, c + w / 9, 0.9, 0.05, 0.5, 0.1, 0.05, "lit_white")
        else:
            fbox(f, c, -0.3, w / 3 - 0.08, 0.8, 0.07, 0.03, frame)
            fbox(f, c, 0.9 + 0.3 * (q % 2), w / 3 * 0.45, 0.75, 0.07, 0.02, GOODS[(q + round(abs(u))) % 5])


def crates(f, u, w):
    """Fruit and vegetables on a stand against the wall."""
    n = round(w / 0.55)
    prism([(0.08, 0.85), (0.58, 0.5), (0.58, -0.3), (0.08, -0.3)], w, "lit_plank", lambda a, b, o: f(u - w / 2 + o, b, a))
    for q in range(n):
        prism([(0.1, 0.98), (0.56, 0.64), (0.56, 0.5), (0.1, 0.8)], w / n - 0.08, GOODS[q % 5], lambda a, b, o: f(u - w / 2 + (q + 0.08) * w / n + o, b, a))


def cooler(f, u, v):
    """Air-conditioning box on brackets."""
    fbox(f, u, v, 0.85, 0.6, 0.05, 0.38, "lit_whitestone")
    disc(f, u - 0.12, v + 0.3, 0.23, 0.43, 0.02, "roof_shutterbox", 10)
    fbox(f, u, v - 0.08, 0.7, 0.08, 0, 0.4, "roof_iron")


def lantern(f, u, v, o, r=0.26):
    x, y, z = f(u, v, o)
    lathe(x, y, z, [(r * 0.5, 0), (r, r * 0.6), (r, r * 1.1), (r * 0.5, r * 1.7)], "lit_p2red", 10)
    lathe(x, y, z + r * 1.7, [(r * 0.45, 0), (r * 0.45, 0.07)], "lit_p2gold", 8)
    lathe(x, y, z + r * 1.7 + 0.07, [(0.015, 0), (0.015, 0.3)], "roof_iron", 4)


def eave(f, u, v, w, out=1.1, h=0.8, mat="lit_p2tile"):
    """Chinese tiled eave: ribs, gold edge and raised corners."""
    prism([(0, v + h), (out, v + 0.12), (out, v), (0, v)], w, mat, lambda a, b, o: f(u - w / 2 + o, b, a))
    n = round(w / 0.55)
    for q in range(n + 1):
        prism([(0, v + h + 0.07), (out + 0.04, v + 0.19), (out + 0.04, v + 0.08), (0, v + h - 0.05)], 0.12, "lit_chinatilelight", lambda a, b, o: f(u - w / 2 + (w - 0.12) * q / n + o, b, a))
    fbox(f, u, v - 0.12, w, 0.14, 0, out - 0.05, "lit_p2gold")
    fbox(f, u, v + h - 0.02, w, 0.22, 0, 0.2, mat)
    for s in (-1, 1):
        prism([(s * (w / 2 - 0.9), v + 0.12), (s * w / 2, v + 0.12), (s * (w / 2 + 0.12), v + 0.62)], 0.14, "lit_p2gold", lambda a, b, o: f(u + a, b, out - 0.08 + o))


def lattice(f, u, v, w, h, mat="lit_p2gold", out=0.08):
    """Window screen of nested frames."""
    for k in (1, 0.62):
        for s in (-1, 1):
            fbox(f, u + s * w * k / 2, v + h * (1 - k) / 2, 0.06, h * k, out, 0.05, mat)
            fbox(f, u, v + h / 2 + s * h * k / 2 - 0.03, w * k, 0.06, out, 0.05, mat)
    fbox(f, u, v, 0.06, h * 0.19, out, 0.05, mat)
    fbox(f, u, v + h * 0.81, 0.06, h * 0.19, out, 0.05, mat)


def rail(f, u, v, w, out, mat="roof_iron"):
    """Balcony slab with a barred rail."""
    fbox(f, u, v - 0.2, w, 0.2, 0, out, "lit_p2pearl")
    fbox(f, u, v + 0.95, w, 0.06, out - 0.08, 0.06, mat)
    for q in range(round(w / 0.4) + 1):
        fbox(f, u + (q / round(w / 0.4) - 0.5) * (w - 0.05), v, 0.03, 0.95, out - 0.07, 0.03, mat)


def shell(l, top, wall, roof="roof_slab", rise=0.55, floors=2):
    """Walls, flat roof behind a parapet and plain rear windows. Returns the walls in outline order."""
    l.block(top, wall)
    l.block(top + 0.06, roof, top - 0.5)
    sides = list(l.walls(2))
    for g, n, _ in sides:
        fbox(g, 0, top - 0.02, n, rise, -0.2, 0.2, wall)
        fbox(g, 0, top + rise - 0.02, n + 0.04, 0.09, -0.24, 0.29, "lit_cement")
    back = max(sides, key=lambda s: s[2][1])
    for k in range(floors):
        for u in spread(max(1, round(back[1] / 4)), back[1]):
            fbox(back[0], u, 1.1 + k * 3.3, 1.3, 1.2, 0.02, 0.05, "glass_pane")
            fbox(back[0], u, 0.98 + k * 3.3, 1.5, 0.12, 0, 0.15, "lit_cement")
    # Tank, vent and stair hut.
    f, d = l.f, l.d
    x, y, z = f(-l.w / 4, top, -d * 0.6)
    lathe(x, y, z, [(0.75, 0), (0.75, 1.3), (0.3, 1.65)], "lit_blackpaint", 12)
    fbox(f, l.w / 5, top, 2.2, 2.1, -d * 0.7, 2.6, "lit_cement")
    for q in (0.3, 0.42):
        fbox(f, l.w / 6, top, 1.1, 0.8, -d * q, 1, "sheet_zinc")
    return sides


def lucky(l):
    """Corner of Avenida 8: rounded-off 1950s block with a ribbon window over Lucky Store and Bar Victoria."""
    W = "lit_p2sage"
    bar, corner, front, _, _ = shell(l, 7.3, W)
    for (g, n, _), s in zip((bar, corner, front), (1, 0, -1)):  # ledges run past the cut corner so that they meet
        fbox(g, s * 0.28, 3.35, n + (0.56 if s else 1.12), 0.22, 0, 1.2, "lit_p2cream")
        fbox(g, s * 0.11, 6.55, n + (0.22 if s else 0.44), 0.18, 0, 0.45, "lit_p2cream")
        fbox(g, 0, 4.35, n + 0.05, 0.14, 0, 0.16, "lit_p2cream")
        glass(g, 0, 4.5, n - 0.7, 1.75, "lit_p2cream", max(2, round(n / 1.25)))
        fbox(g, 0, -1, n, 1.5, 0, 0.06, "lit_p2jade")
    f, n, _ = front
    board(f, -0.3, 3.62, 6.4, 0.66, "LUCKY STORE", "lit_p2red", "lit_p2cream", 0.2)
    shop(f, -3.4, 3.9)
    shop(f, 0.9, 3.7, door=1)
    shutter(f, 4.4, -0.2, 2.4, 2.6)
    cooler(f, 4.8, 3.65)
    g, n, _ = corner
    fbox(g, 0, -0.3, 1.5, 2.75, 0.07, 0.05, "roof_side")
    glass(g, 0, 2.48, 1.5, 0.5, "lit_p2cream", 2, 0.5, 0.07)
    g, n, _ = bar
    board(g, 7.4, 3.62, 6, 0.66, "BAR VICTORIA", "lit_p2dark", "lit_p2yellow", 0.2)
    for u in (4.6, 10):
        bars(g, u, 0.8, 2, 1.6, 0.07)
    for u in (6.9, 7.8):  # swing doors under a dark opening
        fbox(g, u, 0.45, 0.8, 1.2, 0.12, 0.05, "roof_timberdoor")
    fbox(g, 7.35, -0.3, 1.9, 2.8, 0.07, 0.04, "roof_side")
    for i, u in enumerate((-9.6, -6.5, -3.3, -0.1)):
        shutter(g, u, 0, 2.6, 2.6, ("sheet_shutter", "lit_p2jade")[i % 2], 0.07)
    for u in (-8, 2):
        cooler(g, u, 3.65)


def bubble(l):
    """Two floors, mapped: Xing Fu Tang and Pupusas Costa Sivar under a white upper floor with a hung brise-soleil."""
    shell(l, 6.7, "lit_whitestone", rise=0.9)
    f, w = l.f, l.w
    fbox(f, 0, 3.75, w - 0.6, 2.6, 0.02, 0.05, "glass_pane")
    fbox(f, 0, 3.55, w - 0.2, 0.2, 0, 0.75, "lit_p2clay")
    fbox(f, 0, 6.35, w - 0.2, 0.2, 0, 0.75, "lit_p2clay")
    for q in range(19):
        fbox(f, (q / 18 - 0.5) * (w - 0.4), 3.75, 0.09, 2.6, 0.5, 0.2, "lit_slatlight")
    for s, text, fill, ink in ((-1, "XING FU TANG", "lit_p2red", "lit_p2gold"), (1, "COSTA SIVAR", "lit_busblue", "lit_white")):
        u = s * w / 4
        board(f, u, 2.75, w / 2 - 0.25, 0.7, text, fill, ink, 0.12)
        shop(f, u, w / 2 - 0.6, 2.6, "lit_p2clay" if s < 0 else "lit_p2pearl", 1 - s)
    lettering(f, "PUPUSAS", w / 4, 6.56, 0.66, 0.5, "lit_busblue")
    upright(f, -w / 2 + 0.4, 3.9, "幸福堂", "lit_p2red", "lit_p2gold")


def lockup(l):
    """Low house of painted concrete with a stepped parapet hiding a sheet roof. Nothing is mapped in it."""
    l.block(3.7, "lit_p2sky")
    l.gable(3.6, 1.5, "sheet_rust", 0.02)
    f, w = l.f, l.w
    prism([(-w / 2, 3.6), (w / 2, 3.6), (w / 2, 4.5), (w / 4, 4.5), (w / 4, 5.1), (-w / 4, 5.1), (-w / 4, 4.5), (-w / 2, 4.5)], 0.22, "lit_p2sky", lambda a, b, o: f(a, b, o - 0.1))
    fbox(f, 0, 5.08, w / 2 + 0.2, 0.12, -0.15, 0.4, "lit_white")
    for s in (-1, 1):
        fbox(f, s * w * 0.375, 4.48, w / 4, 0.12, -0.15, 0.4, "lit_white")
        fbox(f, s * (w / 2 - 0.2), -1, 0.4, 5.4, 0.12, 0.1, "lit_white")
    disc(f, 0, 4.4, 0.36, 0.12, 0.05, "lit_white", 16)
    disc(f, 0, 4.4, 0.24, 0.17, 0.03, "roof_side", 12)
    awning(f, 0, 3.55, w - 0.9, "sheet_zinc", 1.6)
    shutter(f, -1.35, -0.2, 2.9, 2.35, "lit_p2jade")
    fbox(f, 0.95, -0.3, 0.95, 2.4, 0.02, 0.06, "roof_timberdoor")
    bars(f, 2.2, 0.9, 1.15, 1.35)
    fbox(f, 2.2, 0.76, 1.3, 0.12, 0, 0.2, "lit_white")


def dumplings(l):
    """Former House of Dumplings (listed as closed, so unnamed): narrow red and gold restaurant with a tiled eave at each floor."""
    shell(l, 8.1, "lit_p2red", rise=0.3)
    f, w = l.f, l.w
    for s in (-1, 1):
        fbox(f, s * (w / 2 - 0.28), -1, 0.5, 9.1, 0.01, 0.4, "lit_faded")
        fbox(f, s * (w / 2 - 0.28), -0.3, 0.6, 0.7, 0.01, 0.5, "lit_chinastone")
    eave(f, 0, 7.55, w - 0.1, 1.3, 0.95)
    eave(f, 0, 3.25, w - 0.1, 1.5, 0.75)
    fbox(f, 0, 4.4, w - 1.2, 0.9, 0.02, 0.2, "lit_p2dark")
    for u in spread(3, w - 0.9):
        fbox(f, u, 5.6, 1.5, 1.55, 0.02, 0.05, "glass_pane")
        lattice(f, u, 5.6, 1.5, 1.55)
    fbox(f, 0, -0.3, 1.9, 2.8, 0.02, 0.05, "roof_side")
    for s in (-1, 1):
        prism(arch(0.12, 2.8), 0.12, "lit_p2gold", lambda a, b, o: f(s * 1 + a, b - 0.3, 0.02 + o))
        fbox(f, s * 2.05, 0.7, 1.55, 1.8, 0.02, 0.05, "glass_pane")
        lattice(f, s * 2.05, 0.7, 1.55, 1.8)
        fbox(f, s * 2.05, -0.3, 1.7, 1, 0.02, 0.12, "lit_faded")
        lantern(f, s * 1.05, 2.35, 1.15)
        lantern(f, s * 2.6, 2.35, 1.15)
    upright(f, w / 2 - 0.35, 4.15, "餐廳", "lit_p2gold", "lit_p2red", 0.75)


def excelente(l):
    """Excelente: three floors, apricot, with shallow balconies between tall piers over a wide shop."""
    W = "lit_p2apricot"
    shell(l, 10.3, W, floors=3)
    f, w = l.f, l.w
    bay = (w - 0.6) / 4
    for q in range(5):
        fbox(f, (q - 2) * bay, 3.5, 0.45, 7.7, 0, 0.35, "lit_p2cream")
    fbox(f, 0, 11.05, w - 0.1, 0.2, -0.1, 1, "lit_p2cream")
    for q in range(4):
        u = (q - 1.5) * bay
        for v in (4.2, 7.5):
            if q in (1, 2):
                rail(f, u, v, bay - 0.5, 0.85)
                glass(f, u, v, 2.3, 2.3, "lit_white", 2, 0.78)
            else:
                glass(f, u, v + 0.7, 2.3, 1.5, "lit_white", 3, 0.7)
                fbox(f, u, v + 0.52, 2.6, 0.12, 0, 0.2, "lit_p2cream")
                fbox(f, u, v - 0.4, bay - 0.5, 0.7, 0.01, 0.05, "lit_p2clay")
    cooler(f, -1.5 * bay + 0.8, 8.0 - 0.75)
    cooler(f, 1.5 * bay + 0.7, 4.0 - 0.15)
    board(f, 0, 2.95, w - 0.3, 0.95, "EXCELENTE", "lit_hotelblue", "lit_white", 0.36)
    for q, u in enumerate(spread(4, w)):
        if q == 3:
            shutter(f, u, -0.2, 3.2, 2.45)
        else:
            shop(f, u, 3.3, 2.75, door=q)
    for q in range(5):
        fbox(f, (q - 2) * bay, -1, 0.4, 3.9, 0.01, 0.3, "lit_p2clay")


def dachang(l):
    """Super Dachang on the corner of Avenida 10: long green fascia round both streets, produce outside, cream upper floor."""
    W = "lit_p2cream"
    _, front, side, notch, avenue, _ = shell(l, 7.2, W)
    for g, n, _ in (front, side, notch, avenue):
        fbox(g, 0, 2.85, n + (0.7 if n > 15 else 0), 1.25, 0, 0.35, "lit_p2market")
        fbox(g, 0, 4.1, n + (0.7 if n > 15 else 0), 0.12, 0, 0.42, "lit_p2yellow")
        fbox(g, 0, 6.7, n + 0.1, 0.2, 0, 0.3, "lit_p2market")
        k = max(1, round(n / 3.2))
        for i, u in enumerate(spread(k, n)):
            glass(g, u, 4.95, min(2.2, n / k - 0.6), 1.3, "lit_p2market", 2, 0.6)
            if i % 4 == 2:
                cooler(g, u + 1.55, 4.4)
    f, w, _ = front
    lettering(f, "SUPER DACHANG", 1.6, 3.15, 0.36, 0.95, "lit_white")
    lettering(f, "超市", -7.4, 3.13, 0.36, 0.98, "lit_p2yellow")
    for i, u in enumerate(spread(5, w)):
        if i == 2:
            fbox(f, u, -0.3, 3, 2.9, 0.02, 0.05, "glass_pane")
            fbox(f, u, 2.35, 3.1, 0.3, 0.07, 0.3, "roof_shutterbox")
            for q in (-1.4, 1.4):
                fbox(f, u + q, -0.3, 0.12, 2.65, 0.07, 0.1, "lit_p2market")
        else:
            glass(f, u, 0.95, 3.1, 1.75, "lit_white", 3, 0.8)
            fbox(f, u, -1, 3.1, 1.9, 0.01, 0.05, "lit_p2market")
            crates(f, u, 2.9)
    g, n, _ = side
    lettering(g, "SUPER DACHANG", -2.5, 3.15, 0.36, 0.9, "lit_white")
    for i, u in enumerate(spread(5, n)):
        if i in (0, 1):
            glass(g, u, 0.95, 3.1, 1.75, "lit_white", 3, 0.8)
            for q in range(3):
                fbox(g, u + q - 1, 1.1, 0.75, 1, 0.07, 0.02, GOODS[(q + i) % 5])
        else:
            shutter(g, u, -0.2, 3, 2.5, ("lit_p2market", "sheet_shutter")[i % 2])
    shop(notch[0], 0, 3.8, 2.7, "lit_white")
    g, n, _ = avenue
    board(g, -3.4, 3.05, 6, 0.8, "PACHIRA LODGE", "lit_white", "lit_greenmural", 0.36)
    board(g, 3.4, 3.05, 6.2, 0.8, "THE BIGBANG CLOSET", "lit_p2dark", "lit_white", 0.36)
    shop(g, -3.4, 4.5, 2.7, "lit_white")
    shop(g, 3.4, 4.5, 2.7, door=2)


def crisol(l):
    """Edificio El Crisol, three floors: modern block on the corner of Avenida 8 with thin fins, coloured panels and a wide canopy."""
    W = "lit_p2pearl"
    front, avenue, *_ = shell(l, 10.6, W, floors=3)
    for (g, n, _), k in ((front, 5), (avenue, 11)):
        bay = (n - 0.5) / k
        s = 1 if g is front[0] else -1
        for v, h, out in ((3.4, 0.28, 1.2), (7.02, 0.3, 0.3), (10.35, 0.25, 0.75)):  # each runs round the corner
            fbox(g, s * out / 2, v, n + out, h, 0, out, "lit_p2cream")
        fbox(g, s * (n / 2 + 0.1), 3.68, 1, 6.67, 0, 0.6, "lit_p2cream")
        fbox(g, s * (n / 2 - 0.04), -1, 0.8, 4.4, 0, 0.36, "lit_p2tile")
        for i in range(k + 1):
            fbox(g, (i - k / 2) * bay, 3.68, 0.22, 6.67, 0, 0.6, "lit_p2cream")
            fbox(g, (i - k / 2) * bay, -1, 0.42, 4.4, 0.01, 0.35, "lit_p2tile")
        for i in range(k):
            u = (i + 0.5 - k / 2) * bay
            for j, v in enumerate((3.85, 7.4)):
                fbox(g, u, v, bay - 0.22, 1, 0.02, 0.06, ("lit_p2jade", "lit_p2tile", "lit_p2jade", "lit_p2yellow")[(i * 3 + j) % 4])
                fbox(g, u, v + 1.05, bay - 0.22, 1.7, 0.02, 0.05, "glass_pane")
                fbox(g, u, v + 1.05, 0.08, 1.7, 0.07, 0.06, "lit_white")
                fbox(g, u, v + 1.55, bay - 0.22, 0.08, 0.07, 0.06, "lit_white")
            if i % 4 == 1:
                cooler(g, u, 4 + 3.55 * (i % 3 == 1))
    f, n, _ = front
    lettering(f, "EDIFICIO EL CRISOL", 0, 10.68, 0.02, 0.44, "lit_p2dark")
    bay = (n - 0.5) / 5
    for i, (text, fill, ink) in enumerate((("WIKIPED", "lit_p2yellow", "lit_p2dark"), ("TIENDA BC", "lit_kidteal", "lit_white"))):
        u = (-2 + i * 2) * bay
        board(f, u, 2.68, bay - 0.5, 0.62, text, fill, ink, 0.1)
        shop(f, u, bay - 0.55, 2.6, door=i)
    shutter(f, -bay, -0.2, bay - 0.65, 2.7)
    fbox(f, bay, -0.3, bay - 0.5, 3.2, 0.02, 0.05, "lit_chinastone")
    fbox(f, bay, -0.3, 1.7, 2.6, 0.07, 0.05, "glass_pane")
    fbox(f, bay, -0.3, 0.07, 2.6, 0.12, 0.05, "lit_goldframe")
    shop(f, 2 * bay, bay - 0.55, 3, door=2)
    g, n, _ = avenue
    bay = (n - 0.5) / 11
    for i in range(11):
        u = (i - 5) * bay
        if i % 3 == 1:
            shop(g, u, bay - 0.55, 3, door=i % 2)
        else:
            fbox(g, u, -0.3, bay - 0.65, 2.85, 0.02, 0.05, ("sheet_shutter", "", "sheet_teal")[i % 3])
            fbox(g, u, 2.55, bay - 0.5, 0.4, 0.02, 0.35, "roof_shutterbox")
    fbox(g, 4 * bay, 2.6, bay - 0.5, 0.7, 0.45, 0.1, "lit_p2red")
    lettering(g, "MASTER CELL", 4 * bay, 2.82, 0.56, 0.36, "lit_white")


def wong(l):
    """Plaza Wong: newer three-storey shopping centre, open galleries either side of a glazed red portal with tiled eaves."""
    f, w = l.f, l.w
    shell(l, 9.9, "lit_p2cream", rise=0.7, floors=3)
    R, G = "lit_p2red", "lit_p2gold"
    for q in range(6):  # glazed portal, 8 m wide
        fbox(f, (q - 2.5) * 1.2, 3.6, 1.12, 6.7, 0.3, 0.05, "glass_pane")
    fbox(f, 0, -0.3, 7.6, 11, 0, 0.3, "lit_p2dark")
    for v in (3.3, 6.65, 10):
        fbox(f, 0, v, 7.4, 0.35, 0.3, 0.2, G)
    for s in (-1, 1):
        x, y, z = f(s * 3.75, -0.5, 0.3)
        lathe(x, y, z, [(0.4, 0), (0.4, 0.9), (0.3, 1.05), (0.3, 11.3)], R, 14)
        for q in (-0.62, 0.62):  # sliding doors
            fbox(f, s * 1.9 + q, -0.3, 1.16, 2.9, 0.31, 0.04, "glass_pane")
        fbox(f, s * 1.9, 2.3, 2.5, 0.08, 0.36, 0.05, G)
        lantern(f, s * 2.6, 2.5, 1.2, 0.34)
    fbox(f, 0, 10.55, 8.6, 1, -1, 1.5, R)
    eave(f, 0, 11.5, 9.4, 1.5, 1.2)
    prism([(-1.4, 11.6), (0, 12.8), (0, 12.6), (-1.4, 11.5)], 9.4, "lit_p2tile", lambda a, b, o: f(o - 4.7, b, a))
    fbox(f, 0, 12.6, 9.6, 0.32, -0.1, 0.32, G)
    eave(f, 0, 3.5, 7, 1.6, 0.8)
    board(f, 0, 4.75, 6.3, 1.3, "PLAZA WONG", R, G, 0.42)
    lettering(f, "廣場", 0, 7.45, 0.46, 1.6, G)
    signs = {-1: (("lit_p2jade", "sheet_shutter"), ("lit_p2yellow", None), ("lit_p2rose", None)), 1: (("lit_kidteal", None), ("lit_p2clay", "sheet_shutter"), ("lit_p2market", None))}
    side = w / 2 - 4.2
    for s in (-1, 1):
        c = s * (4.15 + side / 2)
        for v in (3.6, 6.95):
            rail(f, c, v, side - 0.1, 1.35, "lit_p2red")
        fbox(f, c, 9.9, side - 0.1, 0.25, 0, 1.6, "lit_p2pearl")
        for q in (-1, 1):
            fbox(f, c + q * (side / 2 - 0.25), -1, 0.4, 10.9, 0.01, 0.55, R)
        fbox(f, c, 3.6, 0.3, 6.3, 1, 0.3, R)
        for i, u in enumerate(c + q for q in spread(3, side - 0.7)):
            ww = side / 3 - 0.45
            fill, closed = signs[s][i]
            if closed:
                shutter(f, u, -0.2, ww, 2.5, closed)
            else:
                shop(f, u, ww, 2.65, "lit_white", i)
            fbox(f, u, 2.75, ww, 0.5, 0.42 if closed else 0.1, 0.1, fill)
            for k, v in enumerate((3.6, 6.95)):
                glass(f, u, v, ww, 2.3, "lit_white", 2, 0.85)
                fbox(f, u, v + 2.45, ww, 0.5, 0.04, 0.12, signs[-s][(i + k) % 3][0])


def pali(l):
    """Palí: low yellow supermarket shed with its red sign, and Casa de Fiesta in the north bay."""
    f, w = l.f, l.w
    Y, R = "lit_p2yellow", "lit_p2red"
    l.block(5, "lit_softcream")
    l.gable(4.95, 2, "sheet_zinc", 0.02)
    m = -2.7  # middle of the supermarket; the party shop fills the last 5.4 m
    fbox(f, m, -1, w - 5.4, 7, 0, 0.12, Y)
    fbox(f, m, 5.95, w - 5.3, 0.16, -0.1, 0.35, R)
    fbox(f, m, 3.3, w - 5.4, 0.35, 0.12, 0.05, R)
    fbox(f, m, 3.95, 5.6, 1.75, 0.12, 0.14, R)
    lettering(f, "Palí", m, 4.3, 0.27, 1.5, "lit_white")
    awning(f, m, 3.3, w - 6, R, 1.4)
    glass(f, m, -0.3, 3.2, 2.8, "lit_white", 4, 0.82, 0.12)
    for q in (-0.4, 0.4):
        fbox(f, m + q, -0.3, 0.72, 2.2, 0.19, 0.03, "roof_side")
    for s in (-1, 1):
        u = m + s * 4
        glass(f, u, 0.9, 3.5, 1.6, "lit_white", 3, 0.8, 0.12)
        for q in range(3):
            fbox(f, u + (q - 1) * 1.16, 1, 0.85, 1.05, 0.19, 0.02, ("lit_white", Y, R)[(q + s) % 3])
        fbox(f, u, -0.3, 3.5, 0.9, 0.12, 0.05, R)
    for q in range(5):  # nested trolleys by the door
        fbox(f, m + 1.95 + q * 0.2, -0.3, 0.05, 1.15, 0.18, 0.38, "lit_wire")
    fbox(f, m + 2.4, 0.2, 1.1, 0.05, 0.18, 0.38, "lit_wire")
    u = w / 2 - 2.7
    fbox(f, u, 2.72, 5.36, 2.58, 0, 0.1, "lit_p2sky")
    for q, ww in ((-2.54, 0.28), (0.4, 0.38), (2.59, 0.18)):
        fbox(f, u + q, -1, ww, 3.72, 0, 0.1, "lit_p2sky")
    fbox(f, u, 5.3, 5.4, 0.14, -0.1, 0.32, "lit_white")
    board(f, u, 3.35, 4.9, 1.1, "CASA DE FIESTA", "lit_kidpink", "lit_white", 0.12)
    shop(f, u - 1.1, 2.6, 2.6, "lit_white", 2)
    shutter(f, u + 1.55, -0.2, 1.9, 2.4, "lit_p2rose", 0.12)
    for q in range(9):  # balloons over the sign
        x, y, z = f(u - 2.2 + q * 0.55, 4.45 + 0.18 * (q * 5 % 3), 0.35)
        lathe(x, y, z, [(0.04, 0), (0.17, 0.14), (0.2, 0.28), (0.1, 0.43)], ("lit_kidorange", "lit_kidsky", "lit_kidgreen", "lit_kidpink", "lit_p2yellow")[q % 5], 8)
    back = list(l.walls(2))[3]
    for q in spread(3, back[1]):
        shutter(back[0], q, -0.3, 3.2, 3.2)


def sweets(l):
    """Tang Dian Xuan, sweets and tea: narrow pink front with round windows, scalloped awning and cartoon cup."""
    shell(l, 6.9, "lit_p2pink", rise=0.2)
    f, w = l.f, l.w
    prism([(-w / 2, 6.8)] + [(w / 2 * math.cos(t), 7.2 + 1.1 * math.sin(t)) for t in (math.pi * (1 - q / 14) for q in range(15))] + [(w / 2, 6.8)], 0.22, "lit_p2pink", lambda a, b, o: f(a, b, o))
    for s in (-1, 1):
        disc(f, s * 2, 5.4, 0.88, 0.01, 0.12, "lit_white", 24)
        disc(f, s * 2, 5.4, 0.72, 0.13, 0.03, "glass_pane", 24)
        fbox(f, s * 2, 4.68, 0.07, 1.44, 0.16, 0.04, "lit_white")
        fbox(f, s * 2, 5.37, 1.44, 0.07, 0.16, 0.04, "lit_white")
    # Cup with a smiling face.
    prism([(-0.42, 4.55), (0.42, 4.55), (0.56, 5.9), (-0.56, 5.9)], 0.2, "lit_white", lambda a, b, o: f(a, b, 0.02 + o))
    prism([(-0.45, 4.75), (0.45, 4.75), (0.52, 5.4), (-0.52, 5.4)], 0.02, "lit_p2rose", lambda a, b, o: f(a, b, 0.23 + o))
    prism([(0.1, 6), (0.22, 6), (0.42, 6.75), (0.3, 6.75)], 0.1, "lit_kidteal", lambda a, b, o: f(a, b, 0.08 + o))
    fbox(f, 0, 5.88, 1.3, 0.14, 0.02, 0.26, "lit_kidteal")
    for s in (-1, 1):
        disc(f, s * 0.2, 5.14, 0.06, 0.26, 0.02, "lit_blackpaint", 10)
    prism([(0.17 * math.cos(t), 5 + 0.15 * math.sin(t)) for t in (math.pi * (1 + q / 6) for q in range(7))], 0.02, "lit_blackpaint", lambda a, b, o: f(a, b, 0.26 + o))
    board(f, 0, 3.5, w - 0.5, 0.8, "TANG DIAN XUAN", "lit_p2rose", "lit_white", 0.1)
    awning(f, 0, 3.4, w - 0.5, "lit_white", 1.4, "lit_p2rose")
    shop(f, -1.35, 3.4, 2.65, "lit_white", 2)
    glass(f, 1.95, 0.9, 1.9, 1.75, "lit_white", 1, 0.8)
    fbox(f, 1.95, -0.3, 1.9, 1.15, 0.02, 0.1, "lit_p2rose")
    upright(f, w / 2 - 0.35, 3.95, "甜品", "lit_kidteal", "lit_white")


def laye(l):
    """Restaurante Laye, two floors on the corner of Avenida 10: cut corner, red columns and one tiled eave running round it."""
    W = "lit_p2cream"
    R, G = "lit_p2red", "lit_p2gold"
    _, avenue, corner, front, _ = shell(l, 7.4, W, rise=0.35)
    for g, n, _ in (front, corner, avenue):
        eave(g, 0, 7.35, n + 0.15, 1.1, 0.75, "lit_p2jade")
        fbox(g, 0, 3.05, n + 0.05, 0.95, 0, 0.3, R)
        fbox(g, 0, 4, n + 0.1, 0.1, 0, 0.38, G)
        k = max(1, round(n / 2.6))
        for i in range(k + 1):
            x, y, z = g((i / k - 0.5) * (n - 0.44), -1, 0.1)
            lathe(x, y, z, [(0.19, 0), (0.19, 8.3)], R, 8)
        for i, u in enumerate(spread(k, n - 0.44)):
            fbox(g, u, 4.75, 1.6, 1.75, 0.02, 0.05, "glass_pane")
            if g is avenue[0] and i < k - 4:
                fbox(g, u, 4.75, 0.08, 1.75, 0.07, 0.05, R)
                fbox(g, u, 5.9, 1.6, 0.08, 0.07, 0.05, R)
            else:
                lattice(g, u, 4.75, 1.6, 1.75, R)
            if g is not avenue[0] or i >= k - 4:
                fbox(g, u, 0.6, 1.8, 2.1, 0.02, 0.05, "glass_pane")
                fbox(g, u, -0.4, 1.8, 1, 0.02, 0.1, "lit_chinastone")
                lattice(g, u, 0.6, 1.8, 2.1)
            elif i % 3 == 0:
                fbox(g, u, -0.4, 1.8, 2.7, 0.02, 0.05, "sheet_shutter")
                fbox(g, u, 2.3, 1.9, 0.4, 0.02, 0.35, "roof_shutterbox")
            else:
                fbox(g, u, 1, 1.4, 1.4, 0.02, 0.05, "glass_pane")
                fbox(g, u, 0.86, 1.6, 0.14, 0, 0.16, "lit_chinastone")
    g, n, _ = corner
    fbox(g, 0, -0.4, 1.6, 2.95, 0.15, 0.05, "roof_side")
    for q in (-0.62, 0.62):
        lantern(g, q, 2.35, 0.75, 0.2)
    lettering(g, "餐廳", 0, 3.2, 0.31, 0.68, G)
    lettering(front[0], "RESTAURANTE LAYE", 0, 3.33, 0.31, 0.52, G)
    lettering(avenue[0], "LAYE", avenue[1] / 2 - 4.6, 3.3, 0.31, 0.6, G)
    cooler(avenue[0], -8.1, 4.4)


def build():
    for key, fronts in (("fila-2e", (lucky, bubble, lockup, dumplings, excelente, dachang)), ("fila-2w", (crisol, wong, pali, sweets, laye))):
        for front, lot in zip(fronts, lots(key), strict=True):
            front(lot)
        export(key)
