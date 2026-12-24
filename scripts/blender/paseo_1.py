"""Paseo de los Estudiantes, part 1: beside the Chinese gate, and Calle 9 between Avenidas 6 and 8.

From 2017 photos at micostaricadeantano.com (img_4885, img_4886): Mr. Li, the green building and its low neighbours, Banco Cathay,
the coral balconies, the bare concrete building. From the user's photos: the Panda building on the old Cinema 2000 lot. From a
La Nacion photo: the red mansard next door. The other fronts are invented around the mapped business names.
"""
import math

from barrios import COLORS, ball, bars, box, disc, export, fbox, lathe, lettering, parked, prism, shutter, spread, tag
from paseo import lots

COLORS.update({
    "lit_p1panda": 0xA3A5AD, "lit_p1pandadark": 0x6C6F78, "glass_p1green": 0x5FA57C, "lit_p1railglass": 0xA9CEC3, "lit_p1violet": 0xB9A3D6, "lit_p1sweet": 0x86BCD2, "lit_p1fence": 0x4B628C,
    "lit_p1bank": 0xAEB4BD, "lit_p1bankdark": 0x7C8187, "lit_p1coral": 0xC9847C, "lit_p1balcony": 0x9C5148, "lit_p1lime": 0x90B46C, "sheet_p1green": 0x4E8A4C,
    "lit_p1orange": 0xC4694A, "lit_p1signred": 0xA8443F, "lit_p1sheet": 0x9AA0A6, "lit_p1signcream": 0xDDD5A6, "sheet_p1maroon": 0x84484A, "lit_p1beige": 0xD9C6A2,
    "sheet_p1roof": 0xA2655C, "lit_p1tarp": 0xE4E1DA, "lit_p1net": 0x4F9478, "sheet_p1galv": 0xA3A8AB, "sheet_p1red": 0x8C4038, "sheet_p1yellow": 0xC99C58,
    "lit_p1bare": 0xBDB7AC, "lit_p1stain": 0xA19B90, "lit_p1rain": 0xB1ABA0, "lit_p1billboard": 0xB9CCD0, "lit_p1pink": 0xCFB0A2, "lit_p1lourdes": 0xC8C9C2, "lit_p1jer": 0xDFE3E6, "lit_p1jerblue": 0x4A78A6,
    "lit_p1ochre": 0xD3B06E, "lit_p1teal": 0x7FA9A2, "lit_p1gold": 0xD0A650, "lit_p1chinared": 0xA8564E, "lit_p1dark": 0x4A4D50, "lit_p1yomi": 0xE3BFC4,
})
GLASS, IRON, WHITE, GOLD, RED = "glass_pane", "roof_iron", "lit_white", "lit_p1gold", "lit_p1chinared"


def faces(lot, *sides, shortest=2.0):
    """Walls facing the street (0), its left (-1) or right (1) side street, or the back (2), as (frame, length). Cut corners count as street."""
    for f, n, _ in lot.walls(shortest):
        a, b = f(0, 0, 0), f(0, 0, 1)
        x, y = b[0] - a[0], b[1] - a[1]
        if (0 if y < -0.5 else 2 if y > 0.8 else 1 if x > 0 else -1) in sides:
            yield f, n


def back(lot, *levels):
    for f, n in faces(lot, 2, shortest=2.8):
        for u in spread(max(1, round(n / 4)), n):
            for v in levels:
                fbox(f, u, v, 1.4, 1.2, 0, 0.05, GLASS)


def eave(lot, v, h, out, mat):
    """Slab over the whole lot, reaching out over every wall but the back one, with mitred corners."""
    ring = lot.rings[0]
    lines = []
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        n = math.dist((ax, ay), (bx, by))
        nx, ny = (by - ay) / n, (ax - bx) / n
        lines.append((nx, ny, ax * nx + ay * ny + (0 if ny > 0.8 else out)))
    points = []
    for (a, b, c), (d, e, g) in zip(lines[-1:] + lines[:-1], lines):
        k = a * e - b * d
        points.append(((c * e - b * g) / k, (a * g - c * d) / k))
    prism(points, h, mat, lambda x, y, o: (x, y, lot.z + v + o))


def glazed(f, u, v, w, h, n, mat=IRON, rail=0.65):
    """Window or shop front in n panes; rail: height of the crossbar as a share of h."""
    fbox(f, u, v, w, h, 0.02, 0.05, GLASS)
    for q in range(n + 1):
        fbox(f, u + (q / n - 0.5) * (w - 0.07), v, 0.07, h, 0.07, 0.06, mat)
    for q in (0, rail, 1):
        fbox(f, u, v + q * (h - 0.07), w, 0.07, 0.07, 0.05, mat)


def board(f, u, v, w, h, text, fill, ink, out=0.1, depth=0.2):
    fbox(f, u, v, w, h, out, depth, fill)
    size = min(h * 0.72, (w - 0.3) / sum(1.05 if c > "\u2e80" else 0.68 for c in text))
    lettering(f, text, u, v + (h - size * 0.7) / 2, out + depth, size, ink)


def awning(f, u, v, w, out, mat, drop=0.5):
    prism([(0.05, v), (out, v - drop), (out, v - drop - 0.22), (0.05, v - 0.1)], w, mat, lambda a, b, o: f(u - w / 2 + o, b, a))


def wave(f, u, v, w, h, out, step, amp, mat):
    """Corrugated sheet or hanging cloth: folds of the given step and depth."""
    n = 2 * round(w / step)
    line = [((q / n - 0.5) * w, amp * (q % 2)) for q in range(n + 1)]
    prism([(-w / 2, -0.05), (w / 2, -0.05)] + line[::-1], h, mat, lambda a, b, o: f(u + a, v + o, out + b))


def upright(f, u, v, h, text, fill, ink):
    """Sign standing out from the wall, letters stacked, read from both sides."""
    fbox(f, u, v, 0.22, h, 0.35, 0.9, fill)
    for q in (0.12, 0.88):
        fbox(f, u, v + q * h, 0.06, 0.06, 0, 0.36, IRON)
    s = h / len(text)
    for i, c in enumerate(text):
        z = v + h - (i + 0.85) * s
        for d in (-1, 1):
            lettering(lambda a, b, o: f(u + d * (0.11 + o), b, 0.8 - d * a), c, 0, z, 0, min(0.8, s * 0.95), ink)


def cooler(f, u, v):
    fbox(f, u, v, 0.85, 0.6, 0.08, 0.35, "lit_offwhite")
    disc(f, u - 0.12, v + 0.3, 0.22, 0.43, 0.02, "lit_p1dark", 10)
    fbox(f, u, v - 0.06, 0.7, 0.06, 0, 0.4, IRON)


def rail(f, u, v, w, out, h=0.9):
    for q in range(int(w / 0.22) + 1):
        fbox(f, u + (q / int(w / 0.22) - 0.5) * w, v, 0.03, h, out, 0.03, IRON)
    fbox(f, u, v + h, w + 0.06, 0.06, out - 0.02, 0.07, IRON)


def lantern(f, u, v, o):
    x, y, z = f(u, v, o)
    lathe(x, y, z, [(0.09, 0), (0.22, 0.09), (0.26, 0.22), (0.22, 0.35), (0.09, 0.44)], RED, 8)
    lathe(x, y, z, [(0.1, 0.43), (0.1, 0.5), (0.02, 0.52), (0.02, 0.9)], GOLD, 6)


def tiled(f, u, v, w, out):
    """Chinese tile canopy with turned-up ends."""
    prism([(0.05, v), (out, v - 0.45), (out, v - 0.6), (0.05, v - 0.2)], w, "sheet_chinatile", lambda a, b, o: f(u - w / 2 + o, b, a))
    for q in range(int(w / 0.4) + 1):
        c = u + (q / int(w / 0.4) - 0.5) * (w - 0.1)
        prism([(0.05, v + 0.07), (out + 0.04, v - 0.38), (out + 0.04, v - 0.45), (0.05, v)], 0.1, "lit_chinatilelight", lambda a, b, o: f(c - 0.05 + o, b, a))
    fbox(f, u, v, w + 0.2, 0.16, 0, 0.22, "lit_chinastone")
    for d in (-1, 1):
        prism([(0, v - 0.45), (0.5, v - 0.1), (0.42, v - 0.32), (0, v - 0.6)][::d], 0.14, "lit_chinastone", lambda a, b, o: f(u + d * (w / 2 + a), b, out - 0.14 + o))


def mrli(lot):
    """Grey sheeted upper floor with a ribbon of windows under a dark roof; white recess with balcony on the right."""
    f, w = lot.f, lot.w
    lot.block(6.1, "lit_p1sheet")
    lot.gable(6.1, 1.3, "roof_dark", 0.6)
    glazed(f, -1.05, 4.75, 3.3, 1.2, 4, WHITE, 0.6)
    for g, n in faces(lot, -1, shortest=8):
        glazed(g, n / 2 - 4.5, 4.75, 8.4, 1.2, 8, WHITE, 0.6)
        glazed(g, n / 2 - 13, 4.75, 5, 1.2, 4, WHITE, 0.6)
        fbox(g, 0, -1, n, 4.1, 0, 0.06, "lit_p1pink")
        shutter(g, n / 2 - 2.5, 0.1, 2.4, 2.3)
        bars(g, n / 2 - 7, 1.2, 1.6, 1.2, 0.07)
    fbox(f, 1.7, 3.3, 2.1, 2.7, 0, 0.05, WHITE)
    fbox(f, 1.3, 3.4, 0.8, 2, 0.05, 0.04, "roof_timberdoor")
    glazed(lambda a, b, o: f(a, b, o + 0.04), 2.2, 4.3, 0.7, 1.1, 1, "lit_cement")
    fbox(f, 1.7, 5.6, 2.1, 0.22, 0, 1.2, "lit_p1balcony")
    fbox(f, 1.7, 3.1, 2.1, 0.25, 0, 1, "lit_p1balcony")
    rail(f, 1.7, 3.35, 2, 0.94)
    fbox(f, -1, 3.2, 3.4, 1.35, 0.08, 0.6, "lit_p1signcream")
    fbox(f, -1, 3.27, 3.26, 1.21, 0.68, 0.02, WHITE)
    fbox(f, -1, 3.65, 3.26, 0.1, 0.7, 0.02, GOLD)
    lettering(f, "Mr. Li", -1, 3.86, 0.7, 0.72, GOLD)
    lettering(f, "RESTAURANTE", -1, 3.38, 0.7, 0.24, "lit_p1dark")
    awning(f, -1, 3.1, 3.4, 1, "lit_p1signred", 0.3)
    glazed(f, -1.75, 0.1, 1.7, 2.4, 2)
    fbox(f, -0.25, 0, 1, 2.45, 0.02, 0.08, "roof_reddoor")
    fbox(f, 0.6, 0, 0.35, 3.1, 0, 0.12, "lit_p1signred")
    shutter(f, 1.8, 0, 1.8, 2.25)
    board(f, 1.75, 2.68, 1.9, 0.4, "SALÓN", "lit_p1signred", WHITE, 0.44, 0.1)
    back(lot, 1.3, 4.5)


def samuelito(lot):
    """Lime green building with two green sheet eaves, bakery below."""
    f, w = lot.f, lot.w
    lot.block(9.7, "lit_p1lime")
    lot.block(9.8, "sheet_zinc", 9.7)
    for g, n in faces(lot, -1, 0, 1, shortest=8):
        m, u0 = (n, 0) if n < 10 else (9, n / 2 - 4.5 if g(1, 0, 0)[1] < g(0, 0, 0)[1] else 4.5 - n / 2)
        for v, out in ((8.3, 0.95), (5.75, 0.7)):
            awning(g, u0, v, m + 0.5, out, "sheet_p1green", 0.35)
        glazed(g, u0, 6.2, m - 1.4, 1.45, round(m / 1.4), WHITE, 0.6)
    fbox(f, -0.6, 4.05, 5.6, 1.15, 0.05, 0.12, "lit_offwhite")
    cooler(f, 3.2, 4.3)
    board(f, 0, 2.95, w - 0.3, 0.95, "PANADERÍA SAMUELITO", "lit_plankbrown", "lit_p1signcream", 0.12, 0.3)
    awning(f, -1.5, 2.95, 4.6, 0.9, "lit_p1ochre", 0.3)
    glazed(f, -2.4, 0.7, 2.7, 1.8, 3, "lit_slatdark")
    fbox(f, -2.4, 0, 2.8, 0.7, 0, 0.16, "lit_slatdark")
    for q in range(6):
        for v in (0.95, 1.45):
            disc(f, -3.45 + q * 0.42, v, 0.13, 0.13, 0.04, ("lit_slatlight", "lit_p1ochre")[q % 2], 7)
    fbox(f, -0.2, 0, 1.3, 2.4, 0.02, 0.05, "roof_side")
    shutter(f, 2.5, 0, 2.7, 2.4)
    back(lot, 1.3, 4.5, 7)


def licras(lot):
    """Low red fascia; rolls of cloth in the window."""
    f, w = lot.f, lot.w
    lot.block(4.5, "lit_p1signred")
    lot.block(4.6, "sheet_rust", 4.5)
    board(f, 0, 3, w - 0.1, 1.5, "RAUL LICRAS", "lit_p1signred", WHITE, 0.02, 0.8)
    fbox(f, 0, 2.86, w - 0.1, 0.1, 0.02, 0.86, "lit_cement")
    glazed(f, -1.3, 0.3, 4, 2.45, 4, "lit_offwhite", 1)
    for q in range(11):
        x, y, z = f(-3 + q * 0.34, 0.32, 0.22)
        lathe(x, y, z, [(0.11, 0), (0.11, 1.1 + q * 5 % 4 * 0.14)], ("lit_kidpink", "lit_p1teal", "lit_kidyellow", "lit_tagpurple", "lit_p1coral")[q % 5], 7)
    fbox(f, -1.3, 0, 4.1, 0.3, 0, 0.35, "lit_cement")
    fbox(f, 1.6, 0, 1.2, 2.5, 0.02, 0.05, "roof_side")
    shutter(f, 2.9, 0, 1.1, 2.3, "lit_p1teal")
    back(lot, 1.4)


def orange(lot):
    """Orange sliver with a lime cornice and a green sign with two round pictures."""
    f, w = lot.f, lot.w
    lot.block(5, "lit_p1orange")
    fbox(f, 0, 4.75, w + 0.1, 0.35, 0.01, 0.85, "lit_p1lime")
    fbox(f, 0, 3.1, w, 1.65, 0.01, 0.6, "lit_p1orange")
    fbox(f, 0, 3.25, w - 0.3, 1.35, 0.61, 0.04, "sheet_p1green")
    for d, mat in ((-0.65, "lit_kidyellow"), (0.65, "lit_offwhite")):
        disc(f, d, 3.92, 0.5, 0.65, 0.03, mat, 14)
        disc(f, d, 3.92, 0.3, 0.68, 0.03, "lit_kidorange", 10)
    for u in (-1.35, 0.1, 1.35):
        fbox(f, u, 0, 0.18, 2.7, 0, 0.2, "lit_p1lime")
    shutter(f, -0.65, 0, 1.2, 2.3, "lit_p1teal")
    fbox(f, 0.72, 0, 1, 2.4, 0.02, 0.05, "roof_side")
    back(lot, 1.4)


def cathay(lot):
    """Grey two-storey corner under a deep dark eave with rainwater pipes; round golden emblem on the avenue side."""
    lot.block(7.5, "lit_p1bank")
    eave(lot, 7.4, 0.55, 1.1, "lit_p1bankdark")
    lot.gable(7.9, 1.3, "sheet_p1roof", -0.6)
    for f, n in faces(lot, -1, 0):
        fbox(f, 0, 3.35, n, 0.3, 0, 0.16, "lit_p1bankdark")
        k = max(1, round(n / 3.4))
        for i, u in enumerate(spread(k, n)):
            if n > 3:
                glazed(f, u, 4.7, 1.15, 2, 1, "lit_p1dark")
                fbox(f, u + n / k / 2 - 0.2, 0, 0.3, 7.4, 0, 0.14, "lit_p1bankdark" if i % 2 else "lit_p1bank")
                fbox(f, u + n / k / 2 - 0.42, 0.1, 0.09, 7.2, 0.02, 0.1, "lit_p1dark")
        if n < 3:
            glazed(f, 0, 0, 1.7, 2.7, 2, "lit_p1dark", 0.85)
            glazed(f, 0, 4.7, 1.2, 2, 2, "lit_p1dark")
        elif n < 15:
            for u in spread(4, n):
                glazed(f, u, 0.5, 2.3, 2.6, 2, "lit_p1dark")
            u, v = n / 2 - 1.75, 3.95
            disc(f, u, v, 0.7, 0.17, 0.1, "lit_p1bankdark", 24)
            disc(f, u, v, 0.63, 0.27, 0.04, GOLD, 24)
            for t in range(6):
                a = t * math.pi / 3
                disc(f, u + 0.37 * math.cos(a), v + 0.37 * math.sin(a), 0.13, 0.31, 0.02, "lit_p1signcream", 10)
            fbox(f, u, v - 0.15, 0.3, 0.3, 0.31, 0.04, "lit_p1signcream")
    f, w = lot.f, lot.w
    board(f, -4.6, 3.62, 6.6, 0.85, "BANCO CATHAY", "lit_p1bankdark", GOLD, 0.16, 0.12)
    for u, m in ((-7.1, 2.5), (-3.2, 2)):
        glazed(f, u, 0.45, m, 2.75, 2, "lit_p1dark")
    glazed(f, -4.9, 0, 1, 2.6, 1, "lit_cement", 0.85)
    fbox(f, 0.2, 0.75, 1, 1.5, 0.12, 0.25, "lit_p1jerblue")
    fbox(f, 0.2, 1.45, 0.6, 0.45, 0.37, 0.03, GLASS)
    # Shop in the south half.
    fbox(f, 5.1, 0, 6.6, 3.3, 0.01, 0.17, "lit_slatdark")
    for u, m in ((3.2, 2.2), (7, 2.2)):
        glazed(lambda a, b, o: f(a, b, o + 0.17), u, 0.7, m, 1.9, 2, "lit_slatlight")
    fbox(f, 5.1, 0, 1.2, 2.4, 0.17, 0.05, "roof_side")
    for q in range(4):
        fbox(f, 4.66 + q * 0.3, 1.75, 0.26, 0.65, 0.25, 0.03, RED)
    board(f, 5.1, 2.75, 6, 0.75, "CASA RAMEN", "lit_p1dark", "lit_p1signcream", 0.18, 0.16)
    for u in (2.1, 8.1):
        lantern(f, u, 2.32, 0.36)
    cooler(f, 5.1, 3.8)
    back(lot, 1.3, 4.9)


def hotpot(lot):
    """Low white row: Nijo, then the red and gold hot pot restaurant."""
    f, w = lot.f, lot.w
    lot.block(4.8, "lit_offwhite")
    lot.gable(4.4, 1.1, "sheet_zinc", -0.3)
    fbox(f, 0, 4.7, w, 0.25, -0.2, 0.35, "lit_cement")
    u = -w / 2 + 1.8
    board(f, u, 3, 3.2, 1, "NIJO", "lit_p1dark", WHITE)
    glazed(f, u - 0.55, 0.5, 1.9, 2.2, 2, "lit_slatlight")
    fbox(f, u + 1, 0, 0.95, 2.4, 0.02, 0.06, "lit_slatlight")
    a, m = 1.75, w - 3.7
    fbox(f, a, 0, m, 4.7, 0, 0.12, RED)
    for q in range(4):
        fbox(f, a + (q / 3 - 0.5) * (m - 0.3), 0, 0.3, 3.1, 0.12, 0.2, "lit_p1balcony")
        fbox(f, a + (q / 3 - 0.5) * (m - 0.3), 2.85, 0.36, 0.12, 0.12, 0.24, GOLD)
    for i, c in enumerate(a + q for q in spread(3, m)):
        g = lambda p, q, o: f(p, q, o + 0.12)
        if i == 1:
            fbox(g, c, 0, 1.9, 2.6, 0, 0.05, "roof_reddoor")
            for d in (-0.47, 0.47):
                fbox(g, c + d, 0.15, 0.8, 2.3, 0.05, 0.04, RED)
                disc(g, c + d * 0.4, 1.2, 0.09, 0.09, 0.05, GOLD, 8)
        else:
            glazed(g, c, 0.7, 1.9, 1.9, 4, GOLD, 0.75)
    tiled(f, a, 3.75, m - 0.3, 1.1)
    board(f, a, 3.95, m - 0.5, 0.75, "LA CASA DE HOT POT 火锅", RED, GOLD, 0.14, 0.12)
    for u in (-0.9, 0.6, 2.9, 4.4):
        lantern(f, u, 2.4, 0.75)
    back(lot, 1.4)


def bosque(lot):
    """Coral three-storey block: flat bay on the left, a blue strip, then maroon balconies in front of dark rooms."""
    f, w = lot.f, lot.w
    lot.block(10.4, "lit_p1coral")
    lot.gable(10.4, 1.5, "sheet_p1roof", 0.15)
    for v in (4.4, 7.6):
        glazed(f, -w / 2 + 2.4, v, 2.4, 1.6, 3, WHITE)
    fbox(f, -w / 2 + 5.05, 0, 0.9, 10.3, 0, 0.12, "lit_p1jerblue")
    a, m = 2.8, w - 5.8
    for v in (3.5, 6.75, 10):
        fbox(f, a, v, m, 0.28, 0, 1.45, "lit_p1balcony")
    for v in (3.78, 7.03):
        fbox(f, a, v, m, 0.95, 1.25, 0.18, "lit_p1balcony")
        for d in (-1, 1):
            fbox(f, a + d * (m / 2 - 0.08), v, 0.16, 0.95, 0.02, 1.23, "lit_p1balcony")
        glazed(f, a, v + 0.02, m - 0.6, 2.4, 6, "lit_slatdark", 0.8)
    for q in range(4):
        fbox(f, a + (q / 3 - 0.5) * (m - 0.35), 3.7, 0.3, 6.4, 1, 0.24, "lit_p1coral")
    for q in range(5):
        fbox(f, a - 1.5 + q * 0.55, 7.95, 0.34, 0.6 - q % 2 * 0.15, 1.3, 0.06, ("lit_kidsky", WHITE, "lit_p1pink")[q % 3])
    board(f, 1.8, 2.55, w - 4.2, 0.95, "MINI SUPER EL BOSQUE", "sheet_p1green", WHITE, 0.12, 0.35)
    awning(f, -w / 2 + 2.2, 3.3, 3.8, 1.1, "lit_p1signred")
    shutter(f, -w / 2 + 2.2, 0, 3, 2.35)
    for u in (-1.5, 6.7):
        glazed(f, u, 0.1, 3, 2.35, 3)
    fbox(f, 2.6, 0, 4.6, 2.45, 0.02, 0.05, "roof_side")
    for q in range(4):
        u = 0.85 + q * 1.15
        fbox(f, u, 0.1, 0.95, 0.75, 0.1, 0.45, "lit_slat")
        for k in range(3):
            disc(f, u - 0.28 + k * 0.28, 0.88, 0.13, 0.3, 0.2, ("lit_kidorange", "lit_kidgreen", "lit_kidred", "lit_kidyellow")[(q + k // 2) % 4], 7)
    for g, n in faces(lot, -1, shortest=8):
        for u in (n / 2 - 3, n / 2 - 8, n / 2 - 14):
            glazed(g, u, 7.6, 2, 1.4, 2, WHITE)
            glazed(g, u, 5.35, 2, 1.1, 2, WHITE)
    back(lot, 1.3, 4.5, 7.7)


def licha(lot):
    """Beige two-storey house with a ribbed red mansard, orange-framed barred windows, and a black gate on the right."""
    f, w = lot.f, lot.w
    lot.block(6.3, "lit_p1beige")
    lot.block(8.1, "lit_p1beige", 6.3)
    prism([(0.02, 8.3), (0.35, 8.3), (0.75, 6.15), (0.02, 6.15)], w, "sheet_p1maroon", lambda a, b, o: f(o - w / 2, b, a))
    for q in range(1, 9):
        fbox(lambda p, r, o: f(p, r, o + (8.3 - r) * 0.186), 0, 6.15 + q * 0.24, w, 0.05, 0.36, 0.03, "lit_p1balcony")
    lot.block(8.35, "sheet_rust", 8.1)
    for u in spread(4, w):
        fbox(f, u, 4, 2.3, 1.85, 0, 0.08, "lit_p1ochre")
        bars(f, u, 4.15, 2, 1.55, 0.09)
    fbox(f, 0, 3.55, w, 0.18, 0, 0.14, "lit_p1ochre")
    a = -w / 2 + 2.7
    board(f, a, 2.65, 5, 0.8, "HOKA", "lit_p1dark", "lit_kidorange", 0.08, 0.3)
    glazed(f, a - 0.8, 0.6, 2.9, 1.9, 3)
    fbox(f, a - 0.8, 0, 3, 0.6, 0, 0.18, "lit_p1dark")
    fbox(f, a + 1.5, 0, 1.1, 2.45, 0.02, 0.05, "roof_side")
    c = 1.35
    board(f, c, 2.65, 5, 0.8, "LICHA CAFÉ", "lit_softcream", "lit_plankbrown", 0.08, 0.2)
    awning(f, c, 2.66, 5, 1.3, "lit_tan", 0.25)
    for d in (-1.55, 1.55):
        glazed(f, c + d, 0.45, 1.7, 1.75, 1, WHITE)
        fbox(f, c + d, 0, 1.8, 0.45, 0, 0.4, "lit_plankbrown")
        for q in range(5):
            disc(f, c + d - 0.6 + q * 0.3, 0.55, 0.15, 0.2, 0.12, ("sheet_p1green", "lit_p1lime")[q % 2], 6)
    fbox(f, c, 0, 1, 2.2, 0.02, 0.06, "lit_slatdark")
    g = w / 2 - 1.2
    fbox(f, g, 0, 2.2, 3.3, 0.01, 0.04, "roof_side")
    for q in range(12):
        fbox(f, g - 1.05 + q * 0.19, 0, 0.05, 3.2, 0.1, 0.05, IRON)
    for v in (0.1, 1.5, 3.15):
        fbox(f, g, v, 2.25, 0.08, 0.09, 0.07, IRON)
    back(lot, 1.3, 4.5)


def bear(f, u, v, o, s=1.0):
    """Sitting panda figure."""
    for du, dv, do, r, mat in ((0, 0.45, 0, 0.42, WHITE), (0, 1.02, 0.05, 0.31, WHITE), (-0.24, 1.3, 0, 0.11, "roof_side"), (0.24, 1.3, 0, 0.11, "roof_side"),
                               (-0.12, 1.06, 0.29, 0.07, "roof_side"), (0.12, 1.06, 0.29, 0.07, "roof_side"), (-0.36, 0.6, 0.12, 0.17, "roof_side"),
                               (0.36, 0.6, 0.12, 0.17, "roof_side"), (-0.25, 0.16, 0.3, 0.19, "roof_side"), (0.25, 0.16, 0.3, 0.19, "roof_side")):
        ball(f(u + du * s, v + dv * s, o + do * s), r * s, mat, 1, 8)


def panda(lot):
    """Panda building on the old Cinema 2000 lot, from three photos: supermarket below, restaurant behind a glass balcony, green glass box, rooftop cafe."""
    f, w = lot.f, lot.w
    G, D, GREEN, PANE = "lit_p1panda", "lit_p1pandadark", "glass_p1green", "lit_p1railglass"
    left, right = -w / 2, w / 2
    lot.block(11.9, G)
    # Street level: stair to the restaurant, then the supermarket.
    fbox(f, left + 1.15, 0, 1.5, 3.6, 0.02, 0.2, WHITE)
    fbox(f, left + 1.15, 1.3, 1.1, 2, 0.22, 0.03, "lit_p1stain")
    fbox(f, left + 2.05, 0, 0.3, 3.6, 0.02, 0.26, "lit_p1violet")
    fbox(f, left + 3.35, 0, 2.3, 3.6, 0.02, 0.04, WHITE)
    for q in range(8):
        fbox(f, left + 3.1, q * 0.24, 1.7, 0.24, 0.06, 0.66 - q * 0.08, ("lit_p1dark", "lit_p1balcony")[q % 2])
    fbox(f, left + 3.35, 3.35, 1.9, 0.12, 0.06, 0.5, "glass_blue")
    fbox(f, left + 3.35, -0.1, 2, 0.14, 0.75, 1.2, RED)
    fbox(f, left + 4.75, 0, 0.5, 3.6, 0.02, 0.3, "lit_plankbrown")
    fbox(f, left + 6.4, 0, 2.8, 3.5, 0.02, 0.04, "roof_side")
    for q in range(4):
        fbox(f, left + 6.4, 2.75 + q * 0.18, 2.3 - q * 0.3, 0.04, 0.06, 0.02, "glass_globe")
    fbox(f, left + 8.3, 0, 0.9, 3.6, 0.02, 0.34, WHITE)
    c = left + 11.2
    glazed(f, c, 0.05, 4.7, 3.5, 3, D, 1)
    for r in range(5):
        for q in range(12):
            disc(f, c - 2.05 + q * 0.373, 1.15 + r * 0.42, 0.13, 0.07, 0.03, (WHITE, WHITE, "lit_p1lime")[(q + r) % 3], 6)
    for q in range(6):
        fbox(f, c - 1.9 + q * 0.76, 0.12, 0.66, 0.7, 0.08, 0.04, ("sheet_p1green", RED, "lit_p1lime")[q % 3])
    fbox(f, right - 1.15, 0, 0.9, 2.7, 0.02, 0.05, "roof_side")
    fbox(f, right - 0.4, 0, 0.5, 3.6, 0.02, 0.3, WHITE)
    # Sign band carrying the balcony.
    fbox(f, 0, 3.6, w, 1.4, 0, 1.5, D)
    lettering(f, "Restaurante Panda", left + 2.9, 4.1, 1.5, 0.55, "glass_globe")
    disc(f, left + 6.15, 4.3, 0.45, 1.52, 0.04, WHITE, 14)
    for a, b, r in ((-0.33, 0.33, 0.16), (0.33, 0.33, 0.16), (-0.16, 0.05, 0.11), (0.16, 0.05, 0.11), (0, -0.16, 0.06)):
        disc(f, left + 6.15 + a, 4.3 + b, r, 1.58, 0.03, "roof_side", 8)
    lettering(f, "熊猫超市", left + 8.75, 3.98, 1.5, 0.95, "glass_globe")
    lettering(f, "SUPER PANDA", left + 12.7, 4.08, 1.5, 0.52, "glass_globe")
    glazed(f, 0, 5, w - 1, 3.2, 7, D, 1)
    fbox(f, 0, 6.75, w * 0.66, 1.15, 0.12, 0.1, "roof_side")
    disc(f, -w * 0.25, 7.32, 0.5, 0.22, 0.05, WHITE, 14)
    disc(f, -w * 0.25 + 0.12, 7.25, 0.24, 0.28, 0.03, RED, 8)
    lettering(f, "熊猫餐厅", 0.7, 6.97, 0.22, 1, "glass_globe")
    railing = lambda g, u, v, n, o: [fbox(g, u, v, n, 1, o, 0.05, PANE), fbox(g, u, v + 1, n, 0.06, o - 0.02, 0.09, "sheet_p1galv")] + [
        fbox(g, u + d, v, 0.06, 1, o - 0.06, 0.05, "sheet_p1galv") for d in spread(round(n / 1.6), n)]
    railing(f, 0, 5, w - 0.1, 1.4)
    for d in (left + 1, right - 1):
        bear(f, d, 5, 0.85)
    # Glass box above, then the open terrace under a rising pergola.
    fbox(f, 0, 8.2, w, 0.6, 0, 2, G)
    for d in spread(8, w):
        disc(lambda a, b, o: f(d + a, 8.19 - o, 1 + b), 0, 0, 0.1, 0, 0.02, "glass_globe", 6)
    fbox(f, 0, 8.8, w - 0.1, 2.9, 0, 1.9, GREEN)
    for q in range(9):
        fbox(f, (q / 8 - 0.5) * (w - 0.2), 8.8, 0.06, 2.9, 1.9, 0.04, PANE)
    fbox(f, 0, 11.6, w, 0.45, 0, 2, G)
    railing(f, 0, 12.05, w - 0.1, 1.85)
    deep = 15
    fbox(f, 0, 11.9, w - 1, 2.9, 1.2 - lot.d, lot.d - 1.2 - deep, G)
    glazed(lambda a, b, o: f(a, b, o - deep), 0, 11.95, w - 1.6, 2.6, 6, IRON, 1)
    slope = lambda o: 14.85 + (o + deep) * 0.075
    prism([(-deep, slope(-deep)), (2, slope(2)), (2, slope(2) + 0.1), (-deep, slope(-deep) + 0.1)], w + 0.6, PANE, lambda a, b, o: f(o - w / 2 - 0.3, b, a))
    for q in range(6):
        d = (q / 5 - 0.5) * (w + 0.3)
        prism([(-deep, slope(-deep) - 0.3), (2, slope(2) - 0.3), (2, slope(2) - 0.02), (-deep, slope(-deep) - 0.02)], 0.12, IRON, lambda a, b, o: f(d - 0.06 + o, b, a))
    for q in range(7):
        o = -deep + 0.2 + q * 2.75
        fbox(f, 0, slope(o) - 0.22, w + 0.4, 0.14, o, 0.1, IRON)
        if q % 2 == 0:
            for d in (left + 0.4, right - 0.4):
                fbox(f, d, 11.9, 0.22, slope(o) - 12.1, o, 0.22, IRON)
    fbox(f, 0, slope(2) + 0.1, w + 0.4, 0.8, 1.9, 0.05, PANE)
    for side in (-1, 1):
        for g, n in faces(lot, side, shortest=20):
            u = side * -(n / 2 - deep / 2)
            for v, h, mat in ((3.6, 1.4, D), (8.2, 0.6, G), (11.6, 0.45, G)):
                fbox(g, side * -(n / 2 - 1.2), v, 2.4, h, 0, 0.12, mat)
            railing(g, u, 11.95, deep, 0.02)
            if side < 0:
                continue
            glazed(g, -n / 2 + 10, 5.7, 4, 1.8, 2, WHITE, 1)
            glazed(g, -n / 2 + 1.1, 8.9, 1.9, 2.5, 1, G, 1)
            for q in range(4):
                fbox(g, -n / 2 + 6.5 + q * 6.6, 8.9, 5, 2.2, 0.02, 0.05, GREEN)
                for d in range(9):
                    fbox(g, -n / 2 + 4.3 + q * 6.6 + d * 0.55, 8.9, 0.05, 2.2, 0.07, 0.03, "sheet_p1green")
            fbox(g, -n / 2 + 6.5, 13.9, 7.5, 1, 0.02, 0.1, D)
            lettering(g, "Café Panda", -n / 2 + 6.5, 14.12, 0.12, 0.95, "glass_globe")
    back(lot, 1.3, 5.6, 9)


def kiosk(lot):
    """Sweet stall under a blue board on the south corner, and the grey shuttered ground floor beside the car park."""
    f, w = lot.f, lot.w
    lot.block(3.5, "lit_p1stain")
    lot.block(4.6, "lit_p1panda", 3.5)
    fbox(f, 0.2, 0, w - 0.8, 2.6, 0.02, 0.05, "lit_p1balcony")
    fbox(f, 0.2, 0, w - 1.2, 1, 0.07, 0.45, "lit_p1signred")
    fbox(f, 0.9, 1, 0.7, 0.8, 0.12, 0.35, WHITE)
    disc(f, 0.9, 1.45, 0.2, 0.47, 0.03, "lit_p1rain", 10)
    disc(f, -0.6, 2.1, 0.25, 0.07, 0.25, GOLD, 8)
    board(f, 0, 2.75, w, 1, "Sweet", "lit_p1sweet", RED, 0.02, 0.35)
    for g, n in faces(lot, 1, shortest=8):
        fbox(g, -n / 2 + 1.6, 2.75, 3.2, 1, 0.02, 0.2, "lit_p1sweet")
        for q in (0, 1):
            shutter(g, -n / 2 + 6.4 + q * 5.6, 0, 5.2, 2.7)
        for q in range(9):
            fbox(g, -n / 2 + 4 + q * 1.35, 0, 0.09, 2.4, 0.6, 0.09, "lit_p1fence")
        for v in (0.1, 2.3):
            fbox(g, -n / 2 + 9.4, v, 10.9, 0.07, 0.62, 0.05, "lit_p1fence")
    for x, y, paint in ((219.5, -317, "lit_p1dark"), (225.5, -317.3, "lit_p1stain")):
        a, b = lot.loc(x, y)
        parked(a, b, lot.turn + 90, paint, lot.rise(a, b))


def store(lot):
    """Low rear store behind the kiosk."""
    lot.block(3.5, "lit_p1stain")
    lot.block(4.6, "lit_p1panda", 3.5)
    for g, n in faces(lot, 1):
        shutter(g, 0, 0, n - 1.2, 2.7)


def concreto(lot):
    """Bare concrete building with a sloping flank and a deep roof edge; a low pink shop stands at the avenue corner."""
    f, w, d = lot.f, lot.w, lot.d
    lot.block(4.2, "lit_p1pink")
    lot.block(4.3, "sheet_rust", 4.2)
    m = 12.4
    c = (m - w) / 2
    side = lambda pts, n, mat, u=c: prism(pts, n, mat, lambda a, b, o: f(u - n / 2 + o, b, a))
    side([(0, 4.2), (0, 10), (0.02 - d, 11.6), (0.02 - d, 4.2)], m, "lit_p1bare")
    side([(1.5, 9.75), (1.5, 10.55), (-d, 12.3), (-d, 11.5), (0.02, 9.35)], m + 0.06, "lit_p1bare")
    fbox(f, c, -1, m, 5.2, 0, 0.08, "lit_p1bare")
    glazed(f, c, 7.55, m - 0.5, 1.75, 9, "lit_p1stain", 0.7)
    fbox(f, c, 6.3, m, 1.15, 0, 0.75, "lit_p1bare")
    fbox(f, 0.9, 6.42, 4.2, 0.9, 0.75, 0.06, WHITE)
    fbox(f, c, 4.25, m - 0.3, 2, 0.02, 0.05, "roof_brown")
    glazed(f, c, 4.6, m - 0.8, 1.6, 8, "lit_p1stain", 0.3)
    fbox(f, c, 3.95, m, 0.4, 0, 0.9, "lit_p1stain")
    cooler(f, c - 3, 4.7)
    for i, (text, fill, ink) in enumerate((("ZAPATERÍA", "lit_p1jerblue", WHITE), ("ESTILOS MATERNITY", "lit_p1yomi", "lit_tagpurple"), ("BAZAR", "lit_p1signred", WHITE))):
        u = c + (i - 1) * m / 3
        board(f, u, 2.95, m / 3 - 0.4, 0.7, text, fill, ink, 0.1, 0.12)
        awning(f, u, 3, m / 3 - 0.3, 1.2, "lit_p1signred", 0.4)
        if i == 1:
            glazed(f, u, 0.4, 3.2, 2.1, 3, WHITE, 1)
            for q in (-1, 0, 1):
                x, y, z = f(u + q, 0.42, 0.25)
                lathe(x, y, z, [(0.08, 0), (0.24, 0.5), (0.13, 0.85), (0.2, 1.2), (0.06, 1.4), (0.1, 1.5), (0.09, 1.65)], ("lit_kidpink", "lit_p1teal", "lit_p1coral")[q], 8)
        else:
            shutter(f, u - 0.8, 0, 1.9, 2.3)
            fbox(f, u + 0.95, 0, 1.3, 2.3, 0.02, 0.06, GLASS)
    # Flank over the avenue: rain streaks and a faded hoarding.
    g = lambda a, b, o: f(c + m / 2 + o, b, -a)
    for q in range(24):
        a, h = 0.5 + q * 0.75, 1 + q * 7 % 11 * 0.35
        fbox(g, a, 9.4 + a * 0.09 - h, 0.12 + q * 5 % 7 * 0.07, h, 0, 0.03, "lit_p1rain")
    fbox(g, 8, 5.3, 5, 2.5, 0.05, 0.12, "lit_p1billboard")
    fbox(g, 8, 5.3, 5, 0.5, 0.17, 0.02, "sheet_p1green")
    for f, n in faces(lot, 0, 1):
        if n > 17:
            f0, u, n = f, 6.2, 5.6
        else:
            f0, u = f, 0
        for q in range(int(n / 0.45)):
            fbox(f0, u + (q + 0.5) * 0.45 - n / 2, 3.3, 0.06, 0.85, 0, 0.05, "lit_p1balcony")
        fbox(f0, u, 4.1, n + 0.3, 0.2, 0, 0.3, "lit_cement")
        if n > 3:
            awning(f0, u, 3.25, n - 0.6, 1.4, "lit_p1signred", 0.5)
            for i, p in enumerate(spread(max(2, round(n / 3)), n)):
                (shutter if i % 2 else glazed)(f0, u + p, 0.02, 2, 2.35, *(() if i % 2 else (2,)))
        else:
            glazed(f0, 0, 0, 1.7, 2.5, 2, WHITE, 0.85)
    x, y, z = lot.f(c + 3, 11.4, -14)
    lathe(x, y, z, [(0.75, 0), (0.75, 1.5), (0.2, 1.8)], "lit_p1dark", 12)
    back(lot, 1.2)


def zaguan(lot):
    """Narrow two-storey front over a barred passage."""
    f, w = lot.f, lot.w
    lot.block(6.7, "lit_mauve")
    lot.block(6.8, "sheet_rust", 6.7)
    fbox(f, 0, 6.3, w, 0.4, 0, 0.35, "lit_softcream")
    fbox(f, 0, 3.3, w, 0.2, 0, 0.8, "lit_softcream")
    rail(f, 0, 3.5, w - 0.2, 0.7)
    glazed(f, -0.7, 3.5, 1.4, 2.2, 2, WHITE, 0.8)
    cooler(f, 1.2, 4.6)
    bars(f, -0.9, 0, 1.5, 2.5, 0.02, "lit_softcream")
    shutter(f, 0.95, 0, 1.5, 2.3)
    back(lot, 1.3, 4.3)


def lourdes(lot):
    """Three-storey commercial building: long balcony slabs, five bays, shops under a red awning."""
    f, w = lot.f, lot.w
    lot.block(10.6, "lit_p1lourdes")
    lot.block(10.7, "roof_slab", 10.6)
    fbox(f, 0, 9.9, w, 1.3, -0.1, 0.5, "lit_p1lourdes")
    lettering(f, "EDIFICIO LOURDES", 0, 10.2, 0.4, 0.75, "lit_p1dark")
    k = 5
    for i, u in enumerate(spread(k, w)):
        for v in (4.05, 7.2):
            fbox(f, u, v - 0.35, w / k, 0.3, 0, 1.05, "lit_cement")
            if (i + (v > 5)) % 2:
                fbox(f, u, v - 0.05, w / k - 0.5, 0.95, 0.85, 0.12, "lit_p1stain")
                glazed(f, u, v, w / k - 1.2, 2.3, 3, "lit_p1dark", 0.8)
            else:
                rail(f, u, v - 0.05, w / k - 0.5, 0.9)
                glazed(f, u - 0.6, v, 2, 2.3, 2, "lit_p1dark", 0.8)
                cooler(f, u + 1.3, v + 1.3)
    for q in range(k + 1):
        fbox(f, (q / k - 0.5) * (w - 0.4), 0, 0.4, 9.95, 0, 0.98, "lit_p1lourdes") if q % 5 == 0 else fbox(f, (q / k - 0.5) * (w - 0.4), 0, 0.36, 9.95, 0, 0.45, "lit_p1lourdes")
    shops = ((None, None), ("SUPER LE", "lit_p1signred"), ("SUPER LE", None), ("CELULARES", "lit_p1jerblue"), (None, None))
    for i, ((text, fill), u) in enumerate(zip(shops, spread(k, w))):
        n = w / k - 0.7
        if i in (1, 2):
            glazed(f, u, 0.1, n, 2.5, 3)
            fbox(f, u - 0.5, 0.3, 1.8, 1.3, 0.13, 0.05, ("lit_kidyellow", "lit_p1teal")[i - 1])
        elif i == 3:
            glazed(f, u - 0.7, 0.7, 2.3, 1.8, 2, WHITE)
            fbox(f, u + 1.1, 0, 1.1, 2.5, 0.02, 0.06, "roof_side")
        else:
            shutter(f, u, 0, n - 0.3, 2.3)
        if i == 4:
            tag(f, u - 0.6, 0.5, 2, 0.7, "lit_p1coral", "lit_p1dark", 0.1, 1)
        if fill:
            m = n if i == 3 else 2 * n + 0.6
            board(f, u if i == 3 else 0 - w / k / 2, 2.8, m, 0.8, text, fill, WHITE, 0.46, 0.2)
        elif not text:
            awning(f, u, 3.5, n + 0.2, 1.5, "lit_p1signred", 0.6)
    upright(f, w / k / 2 + 0.5, 4.4, 4, "SUPER", "lit_p1signcream", "lit_p1signred")
    back(lot, 1.3, 4.5, 7.7)


def jerusalen(lot):
    """Department store: ribbed pale cladding with a big name, all glass below."""
    f, w = lot.f, lot.w
    lot.block(8.6, "lit_p1jer")
    lot.block(8.7, "sheet_zinc", 8.6)
    wave(f, 0, 3.6, w, 5.4, 0.1, 0.45, 0.07, "lit_p1jer")
    fbox(f, 0, 8.95, w + 0.1, 0.25, -0.1, 0.5, "lit_p1jerblue")
    fbox(f, 0, 3.35, w + 0.1, 0.35, 0, 0.95, "lit_p1jerblue")
    board(f, 0, 5.1, w - 1.6, 2.2, "JERUSALÉN", "lit_p1jerblue", WHITE, 0.18, 0.15)
    lettering(f, "ALMACÉN", 0, 7.65, 0.18, 0.75, "lit_p1jerblue")
    for u in spread(3, w):
        glazed(f, u, 0.15, w / 3 - 0.6, 3.1, 3, "lit_offwhite", 0.8)
    for q in range(4):
        fbox(f, (q / 3 - 0.5) * (w - 0.4), 0, 0.45, 3.4, 0, 0.3, "lit_p1jer")
    for u in (-w / 3, w / 3):
        for q in range(7):
            fbox(f, u - 1.35 + q * 0.45, 0.25, 0.36, 0.5 + q * 3 % 4 * 0.22, 0.13, 0.16, ("lit_kidpink", "lit_kidsky", "lit_kidyellow", "lit_p1lime")[q % 4])
    fbox(f, 0, 0.1, 1.7, 2.3, 0.13, 0.04, "roof_side")
    back(lot, 1.3, 4.8)


def adobe(lot):
    """Old single-storey front with a stepped parapet and three doors."""
    f, w = lot.f, lot.w
    lot.block(4.6, "lit_p1ochre")
    lot.gable(4.4, 1.5, "sheet_rust", -0.25)
    prism([(-w / 2, 4.5), (w / 2, 4.5), (w / 2, 5.2), (1.9, 5.2), (1.5, 5.9), (-1.5, 5.9), (-1.9, 5.2), (-w / 2, 5.2)], 0.3, "lit_p1ochre", lambda a, b, o: f(a, b, o - 0.25))
    fbox(f, 0, 4.4, w, 0.18, 0, 0.18, "lit_softcream")
    fbox(f, 0, 0, w, 0.7, 0, 0.07, "lit_p1balcony")
    disc(f, 0, 5.4, 0.3, 0.05, 0.05, "lit_softcream", 14)
    for i, u in enumerate(spread(3, w)):
        fbox(f, u, 0, 2.5, 3.2, 0, 0.09, "lit_softcream")
        if i == 1:
            shutter(lambda a, b, o: f(a, b, o + 0.08), u, 0, 2.1, 2.5, "lit_p1teal")
        else:
            for d in (-0.52, 0.52):
                fbox(f, u + d, 0, 0.98, 2.25, 0.1, 0.04, "roof_timberdoor")
                fbox(f, u + d, 0.3, 0.66, 0.75, 0.14, 0.03, "roof_brown")
                fbox(f, u + d, 1.25, 0.66, 0.8, 0.14, 0.03, "roof_brown")
            bars(f, u, 2.35, 2.04, 0.6, 0.09)
    awning(f, 0, 3.75, 3, 1.1, "sheet_zinc", 0.35)
    back(lot, 1.3)


def bodega(lot):
    """Slim two-storey shop with a continuous window band."""
    f, w = lot.f, lot.w
    lot.block(7.4, "lit_p1teal")
    lot.block(7.5, "sheet_rust", 7.4)
    fbox(f, 0, 7, w, 0.7, -0.1, 0.35, "lit_softcream")
    fbox(f, 0, 4.05, w - 0.5, 2.2, 0, 0.1, "lit_softcream")
    glazed(lambda a, b, o: f(a, b, o + 0.08), 0, 4.3, w - 0.9, 1.7, 5, "lit_p1teal", 0.7)
    fbox(f, 0, 6.35, w, 0.15, 0, 0.7, "lit_softcream")
    board(f, 0, 2.9, w - 0.3, 0.85, "JERUSALÉN", "lit_p1jerblue", WHITE, 0.08, 0.2)
    shutter(f, -1.8, 0, 2.7, 2.35)
    glazed(f, 1.7, 0.1, 3, 2.6, 3, WHITE, 0.85)
    for q in range(4):
        fbox(f, 0.75 + q * 0.62, 0.2, 0.45, 0.8 + q % 2 * 0.3, 0.13, 0.3, ("lit_kidyellow", "lit_kidpink", "lit_p1lime", "lit_kidsky")[q])
    back(lot, 1.3, 4.5)


def baiji(lot):
    """Red and gold corner restaurant with tile canopies; two small shops at its north end."""
    lot.block(7.9, "lit_warmcream")
    lot.block(8, "roof_slab", 7.9)
    f, w = lot.f, lot.w
    cut = 5.6  # width of the two shops
    for g, n in faces(lot, -1, 0):
        m, c = (w - cut, -cut / 2) if n > 15 and n < 17 else (n, 0)
        fbox(g, c, 0, m, 7.85, 0, 0.1, RED)
        fbox(g, c, 7.85, m + 0.3, 0.45, -0.2, 0.55, GOLD)
        h = lambda a, b, o, g=g: g(a, b, o + 0.1)
        k = max(1, round(m / 3.3))
        for i, u in enumerate(c + q for q in spread(k, m)):
            glazed(h, u, 4.75, min(2.2, m / k - 0.8), 1.7, 4, GOLD, 0.7)
            if n < 5:
                fbox(h, u, 0, 2, 2.6, 0, 0.05, "roof_reddoor")
                for d in (-0.5, 0.5):
                    fbox(h, u + d, 0.15, 0.85, 2.3, 0.05, 0.04, "lit_p1balcony")
                    disc(h, u + d * 0.4, 1.2, 0.1, 0.09, 0.05, GOLD, 8)
            elif i < 4:
                glazed(h, u, 0.75, 2.3, 1.85, 3, GOLD, 0.75)
            for d in (-1, 1):
                if i == 0 or d > 0:
                    fbox(h, u + d * (m / k / 2 - 0.12 if abs(u + d * m / k / 2 - c) > m / 2 - 0.2 else m / k / 2), 0, 0.22, 7.8, 0, 0.12, "lit_p1balcony")
        tiled(h, c, 3.75, m - 0.9, 1)
        if 3 < n < 5:
            lettering(h, "餐厅", 0, 6.75, 0.03, 0.8, GOLD)
        elif m > 9:
            board(h, c, 6.65, 7.5, 1, "RESTAURANTE BAI JI" if n < 17 else "BAI JI", RED, GOLD, 0.12, 0.15)
            for u in spread(4, m):
                lantern(h, c + u + 0.2, 2.35, 0.65)
    a = w / 2 - cut / 2
    for u, text, fill, ink in ((a + 1.4, "YOMI", "lit_p1yomi", "lit_tagpurple"), (a - 1.4, "TORNILLOS", "lit_p1ochre", "lit_p1dark")):
        board(f, u, 2.85, 2.6, 0.75, text, fill, ink)
        glazed(f, u, 4.6, 1.8, 1.7, 2, "lit_p1dark")
    awning(f, a + 1.4, 2.86, 2.6, 0.9, "lit_p1yomi", 0.25)
    glazed(f, a + 1, 0.5, 1.6, 2, 2, WHITE)
    fbox(f, a + 2.25, 0, 0.8, 2.4, 0.02, 0.06, "lit_p1yomi")
    shutter(f, a - 1.4, 0, 2.2, 2.3)
    fbox(f, a, 6.95, cut, 0.25, 0, 0.3, "lit_p1stain")
    fbox(f, a, 3.75, cut, 0.2, 0, 0.5, "lit_p1stain")
    cooler(f, a, 5)
    upright(f, a - cut / 2 + 0.05, 4.3, 2.2, "餐厅", RED, GOLD)
    back(lot, 1.3, 4.7)


def build():
    for key, fronts in (("fila-0e", (mrli,)), ("fila-0w", (samuelito, licras, orange)), ("fila-1e", (cathay, hotpot, bosque, licha, panda, kiosk, store)),
                        ("fila-1w", (concreto, zaguan, lourdes, jerusalen, adobe, bodega, baiji))):
        for lot, front in zip(lots(key), fronts, strict=True):
            front(lot)
        export(key)
