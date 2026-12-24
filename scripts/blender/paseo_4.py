"""Paseo de los Estudiantes, Avenidas 12 to 14 and the corner of Avenida 14 (rows fila-4e and fila-4w).

The Concejo Municipal (Edificio Tomás López de El Corral) follows two 2022 photos and one from 1956 on micostaricadeantano.com.
For every other building only the outline and the business names are mapped: its front is invented.
"""
import math

from barrios import COLORS, arch, bars, box, disc, export, fbox, hip_roof, lathe, lettering, prism, shutter, spread
from paseo import lots

COLORS.update({
    "lit_p4olive": 0xC2B47C, "lit_p4olivedark": 0xB3A570, "lit_p4rust": 0xA17A5C, "lit_p4grille": 0x8C7F70,
    "lit_p4bank": 0xDDE1E4, "lit_p4bankblue": 0x4F6C9C, "lit_p4sage": 0xBCC6B0, "lit_p4mint": 0xA9CDB8, "lit_p4plum": 0x8A7F90,
    "lit_p4rose": 0xDDA999, "lit_p4sand": 0xDCCB9E, "lit_p4ice": 0xC2D6E0, "lit_p4beirute": 0x4D7FB0, "lit_p4wine": 0x95504C,
    "lit_p4sky": 0xA8C4D6, "lit_p4brick": 0xB5917D, "lit_p4aqua": 0x8FBFBB, "lit_p4lemon": 0xE4D596, "lit_p4leaf": 0x7FA37C,
    "lit_p4clay": 0xC99A7C, "lit_p4castle": 0xCFC6B6, "sheet_p4green": 0x86A596, "lit_p4red": 0xA65850, "lit_p4gold": 0xD6B25C, "lit_p4stone": 0xBDB9B0, "lit_p4orange": 0xD09A6C,
})
W, K = "lit_white", "lit_blackpaint"


def board(f, u, v, w, h, text, fill, ink, out=0.1, size=None):
    fbox(f, u, v, w, h, out, 0.14, fill)
    size = size or min(h * 0.7, w * 0.92 / len(text) * 1.5)
    lettering(f, text, u, v + (h - size * 0.7) / 2, out + 0.15, size, ink)


def blade(f, u, v, h, text, fill, ink):
    """Upright sign on brackets, square to the wall, read from both directions."""
    fbox(f, u, v, 0.2, h, 0.3, 0.85, fill)
    for q in (0.12, 0.84):
        fbox(f, u, v + h * q, 0.06, 0.06, 0, 0.3, "roof_iron")
    size = min(0.6, h / len(text) / 1.08)
    for side in (1, -1):
        lettering(lambda a, b, o: f(u + side * (0.1 + o), b, 0.725 - side * a), "\n".join(text), 0, v + h - size * 0.95, 0.01, size, ink)


def awning(f, u, v, w, mats, reach=1.4):
    n = len(mats)
    for i, mat in enumerate(mats):
        prism([(0.05, v), (reach, v - 0.5), (reach, v - 0.72), (0.05, v - 0.12)], w / n, mat, lambda a, b, o: f(u - w / 2 + i * w / n + o, b, a))


def ribbon(f, u, v, w, h, k, trim=W):
    """Window band of k bays with a transom."""
    fbox(f, u, v, w, h, 0.02, 0.05, "glass_pane")
    for i in range(k + 1):
        fbox(f, u + (i / k - 0.5) * w, v, 0.09, h, 0.07, 0.06, trim)
    for q in (0, 0.68, 1):
        fbox(f, u, v + q * h - 0.04, w + 0.09, 0.08, 0.07, 0.08, trim)


def door(f, u, w=1.0, h=2.2, mat="roof_timberdoor", v=0.0):
    fbox(f, u, v, w + 0.2, h + 0.1, 0.02, 0.05, W)
    fbox(f, u, v, w, h, 0.07, 0.04, mat)


def cooler(f, u, v):
    """Outdoor unit of an air conditioner."""
    fbox(f, u, v, 0.85, 0.6, 0.12, 0.32, "lit_offwhite")
    disc(f, u - 0.12, v + 0.3, 0.23, 0.44, 0.02, "roof_plinth", 10)
    fbox(f, u, v - 0.06, 0.9, 0.06, 0, 0.46, "roof_iron")


def flat(s, top, wall, cap="roof_slab"):
    """Walls and deck, with a low parapet towards the street."""
    s.block(top, wall)
    s.block(top + 0.08, cap, top)
    fbox(s.f, 0, top - 0.3, s.w, 1.0, -0.25, 0.4, wall)
    fbox(s.f, 0, top + 0.7, s.w, 0.14, -0.3, 0.55, "lit_cement")


def side(s, near):
    """Frame and length of the long wall whose middle is closest to a map point."""
    x, y = s.loc(*near)
    return min(s.walls(), key=lambda q: math.dist(q[2], (x, y)))[:2]


def ledge(s, points, reach, v, h, mat):
    """Level slab around the outside of consecutive outline points, mitred at the corners."""
    units = [((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)) for a, b in zip(points, points[1:])]
    outer = []
    for p, (ax, ay), (bx, by) in zip(points, units[:1] + units, units + units[-1:]):
        k = reach / (1 + ax * bx + ay * by)
        outer.append((p[0] + (ay + by) * k, p[1] - (ax + bx) * k))
    prism(outer + points[::-1], h, mat, lambda x, y, o: (x, y, s.z + v + o))


def bcr(s):
    f, w = s.f, s.w
    B = "lit_p4bankblue"
    flat(s, 7.8, "lit_p4bank")
    g, n = side(s, (205, -535))
    ledge(s, s.rings[0][:3], 0.35, 3.3, 1.15, B)
    ledge(s, s.rings[0][:3], 0.45, 4.45, 0.1, W)
    for h, m in ((f, w), (g, n)):
        fbox(h, 0, -1, m, 1.3, 0, 0.1, "lit_p4stone")
    for u in spread(4, w):
        ribbon(f, u, 0.35, w / 4 - 0.45, 2.75, 2, "lit_cement")
        fbox(f, u, 5.1, w / 4 - 0.45, 2, 0.02, 0.06, "glass_pane")
        for q in range(6):
            fbox(f, u, 5.15 + q * 0.33, w / 4 - 0.45, 0.07, 0.08, 0.16, W)
    fbox(f, 0, 0.32, 1.9, 2.5, 0.16, 0.05, "roof_side")
    lettering(f, "BCR", -3.4, 3.5, 0.36, 1.0, W)
    lettering(f, "BANCO DE COSTA RICA", 2.0, 3.68, 0.36, 0.56, W)
    blade(f, w / 2 - 0.6, 4.7, 2.6, "BCR", B, W)
    fbox(f, -w / 2 + 2, 0.4, 0.8, 1.7, 0.14, 0.3, B)  # cash machine
    fbox(f, -w / 2 + 2, 1.3, 0.5, 0.4, 0.44, 0.03, "glass_blue")
    for i, u in enumerate(spread(9, n)):
        ribbon(g, u, 5.1, 2.6, 1.7, 2, "lit_cement")
        if i < 7:
            bars(g, u, 1, 2.4, 1.8, step=0.6)
        fbox(g, u + n / 18, 0.3, 0.3, 7.4, 0, 0.12, W)
    lettering(g, "BCR", 8, 3.5, 0.36, 1.0, W)
    fbox(g, spread(9, n)[8], 0.35, 3.6, 2.6, 0.02, 0.05, "glass_pane")
    door(g, spread(9, n)[7], 1.1, 2.4)
    board(g, spread(9, n)[8], 2.55, 3.4, 0.6, "Donella Beauty", "lit_kidpink", W, 0.12)
    box(s.x + 2, 14, s.z + 7.88, 3, 2.4, 1.3, "roof_rib")


def fabrica(s):
    f, w = s.f, s.w
    flat(s, 10.2, "lit_p4sage")
    for v in (3.35, 6.8):
        fbox(f, 0, v, w, 0.28, 0, 0.85, "lit_p4stone")
    for i in range(8):
        fbox(f, (i / 7 - 0.5) * (w - 0.3), 3.63, 0.22, 6.5, 0, 0.6, W)
    for i in range(7):
        u = ((i + 0.5) / 7 - 0.5) * (w - 0.3)
        for v in (3.95, 7.4):
            fbox(f, u, v + 0.75, 1.6, 1.7, 0.02, 0.05, "glass_pane")
            fbox(f, u, v + 1.95, 1.6, 0.07, 0.07, 0.05, W)
            fbox(f, u, v, 1.6, 0.68, 0.02, 0.08, "lit_p4aqua" if (i + v) % 2 < 1 else "lit_p4leaf")
    fbox(f, -2.3, 0.1, 8.9, 2.4, 0.02, 0.05, "glass_pane")
    for i, mat in enumerate(("lit_kidteal", "lit_p4gold", "lit_kidpink", "lit_kidsky")):  # posters in the print shop's window
        fbox(f, -5.9 + i * 1.3 + (i > 1) * 2, 0.7, 0.95, 1.3, 0.08, 0.02, mat)
    fbox(f, -2.6, 0.05, 1.3, 2.3, 0.08, 0.04, "roof_side")
    board(f, -2.3, 2.5, 8.9, 0.82, "FÁBRICA DE DISEÑO", K, W)
    shutter(f, 4.6, 0, 3.8, 2.6)
    for u, v in ((-5.0, 6.05), (3.0, 9.4)):
        cooler(f, u, v)


def soda(s):
    f, w = s.f, s.w
    M = "lit_p4mint"
    s.block(4.3, M)
    s.gable(4.3, 1.6, "sheet_rust", 0.15)
    prism([(-w / 2, 3.9), (w / 2, 3.9), (w / 2, 5.0), (1.6, 5.0), (1.2, 5.7), (-1.2, 5.7), (-1.6, 5.0), (-w / 2, 5.0)], 0.3, M, lambda a, b, o: f(a, b, o - 0.1))
    for u, ww, v in ((0, 2.5, 5.7), (-w / 4 - 0.75, w / 2 - 1.4, 5.0), (w / 4 + 0.75, w / 2 - 1.4, 5.0)):
        fbox(f, u, v, ww, 0.13, -0.15, 0.45, W)
    fbox(f, 0, -1, w, 1.7, 0, 0.09, "lit_greentrim")
    for u in (-2.3, 2.3):
        fbox(f, u, 0.85, 1.7, 2.0, 0.02, 0.06, W)
        bars(f, u, 1, 1.4, 1.7, 0.08, W)
    door(f, 0, 1.3, 2.4, "roof_side")
    awning(f, 0, 3.5, w - 0.6, ("lit_greentrim", W) * 5, 1.2)
    lettering(f, "SODA", 0, 4.35, 0.21, 0.8, "lit_greentrim")


def dclub(s):
    f, w = s.f, s.w
    P = "lit_p4plum"
    flat(s, 7.2, P)
    fbox(f, 0, -1, w, 4.3, 0, 0.12, K)
    fbox(f, 0, 3.3, w, 0.2, 0, 1.0, "lit_p4stone")
    for u in (-2.2, 2.2):
        shutter(f, u, 0, 1.9, 2.4, "sheet_shutter", 0.13)
    fbox(f, 0, 0, 1.4, 2.4, 0.13, 0.05, "lit_brickmaroon")
    board(f, 0, 3.75, 5.4, 1.0, "BAR D'CLUB", K, "lit_p4gold")
    for u in spread(3, w):
        fbox(f, u, 5.15, 1.5, 1.4, 0.02, 0.05, "glass_rose")
        for q in (-0.75, 0, 0.75):
            fbox(f, u + q, 5.15, 0.07, 1.4, 0.07, 0.05, K)
    blade(f, -w / 2 + 0.45, 4.0, 2.9, "BAR", "lit_p4wine", "lit_p4gold")


def balcon(s, wall, trim, rail):
    """Narrow two-storey house with a balcony over the shop."""
    f, w = s.f, s.w
    s.block(6.7, wall)
    s.gable(6.7, 1.5, "sheet_crimson")
    fbox(f, 0, 3.2, w, 0.22, 0, 1.15, trim)
    fbox(f, 0, 4.3, w - 0.1, 0.08, 1.02, 0.08, rail)
    for q in range(int(w / 0.22)):
        fbox(f, ((q + 0.5) / int(w / 0.22) - 0.5) * (w - 0.2), 3.42, 0.04, 0.88, 1.04, 0.04, rail)
    for u in (-w / 2 + 0.1, w / 2 - 0.1):
        fbox(f, u, 3.42, 0.12, 3.26, 1.0, 0.12, trim)
        fbox(f, u, 3.5, 0.05, 0.9, 0, 1.02, rail)
    fbox(f, 0, 6.5, w, 0.2, 0, 1.2, trim)
    prism([(0, 6.72), (1.4, 6.5), (1.4, 6.6), (0, 6.95)], w, "sheet_crimson", lambda a, b, o: f(o - w / 2, b, a))
    for u in spread(2, w):
        fbox(f, u, 3.42, 1.4, 2.5, 0.02, 0.05, trim)
        for q in (-0.31, 0.31):
            fbox(f, u + q, 3.45, 0.57, 2.35, 0.07, 0.05, "roof_timberdoor")
            fbox(f, u + q, 4.5, 0.4, 1.1, 0.12, 0.02, "glass_pane")


def cinco(s):
    """Plain cream block: shutters below, ribbon window above."""
    f, w = s.f, s.w
    flat(s, 7.6, "lit_p4sand")
    fbox(f, 0, 3.35, w, 0.3, 0, 1.2, "lit_eave")
    ribbon(f, 0, 4.7, w - 0.9, 1.7, 6, "lit_brickdark")
    fbox(f, 0, 3.8, w - 0.9, 0.75, 0.02, 0.08, "lit_brick")
    for u, mat in ((-2.55, "sheet_shutter"), (2.55, "sheet_p4green")):
        shutter(f, u, 0, 2.6, 2.55, mat)
    door(f, 0, 1.0, 2.3, "lit_brickmaroon")
    cooler(f, 2.6, 6.75)


def beirute(s):
    f, w = s.f, s.w
    B = "lit_p4beirute"
    flat(s, 6.4, "lit_p4ice")
    fbox(f, 0, 3.4, w, 2.7, 0, 0.3, B)
    fbox(f, 0, 3.25, w, 0.16, 0, 0.9, W)
    fbox(f, 0, 6.1, w, 0.16, 0.05, 0.35, W)
    lettering(f, "BEIRUTE", 0, 4.45, 0.31, 1.75, W)
    lettering(f, "REFRIGERACIÓN INDUSTRIAL", 0, 3.7, 0.31, 0.6, W)
    for i, u in enumerate(spread(3, w)):
        fbox(f, u, 0.15, w / 3 - 0.4, 2.9, 0.02, 0.05, "glass_pane")
        for q in ((-1.75, 1.75) if i != 1 else (-1.75, -0.8, 0.8, 1.75)):
            fbox(f, u + q, 0.15, 0.08, 2.9, 0.07, 0.05, W)
        if i != 1:  # white goods in the window
            for q in range(3):
                fbox(f, u + (q - 1) * 1.05, 0.3, 0.75, (1.8, 1.1, 1.5)[q], 0.07, 0.04, "lit_offwhite")
                fbox(f, u + (q - 1) * 1.05, 0.95, 0.75, 0.05, 0.11, 0.02, "lit_cement")
    for u in (-3, 0.2, 3.4):
        box(s.x + u, s.y + 4.5, s.z + 6.48, 2, 1.4, 1.1, "roof_rib")
        lathe(s.x + u, s.y + 4.5, s.z + 7.58, [(0.5, 0), (0.5, 0.18)], "roof_plinth", 12)


def el13(s):
    """Old corner house: tall doors with fanlights, plinth, sheet roof."""
    Y, T = "lit_p4wine", "lit_p4sand"
    s.block(4.9, Y)
    s.block(5.1, "sheet_zinc", 4.9)
    xs, ys = zip(*s.rings[0])
    hip_roof((s.x - s.w / 2 + max(xs)) / 2 + 0.2, (min(ys) + max(ys)) / 2, s.z + 5.1, max(xs) - s.x + s.w / 2 + 0.2, max(ys) - min(ys), 1.2, "sheet_zinc")  # stays below the taller neighbour
    ledge(s, s.rings[0][1:], 0.3, 4.5, 0.4, T)
    g, n = side(s, (194, -620))
    for f, m, _ in s.walls(1.5):
        if m < 5:  # the rounded corner
            fbox(f, 0, -1, m, 1.7, 0, 0.1, "lit_plankbrown")
    for f, m, k in ((s.f, s.w, 4), (g, n, 8)):
        fbox(f, 0, -1, m, 1.7, 0, 0.1, "lit_plankbrown")
        for i, u in enumerate(spread(k, m)):
            tall = i % 3 == (1 if k == 4 else 0)
            v, h = (0, 3.4) if tall else (0.95, 2.45)
            prism(arch(1.5, h + 0.2, 6), 0.12, T, lambda a, b, o: f(u + a, v + b, o))
            prism(arch(1.2, h, 6), 0.17, "roof_timberdoor" if tall else "glass_pane", lambda a, b, o: f(u + a, v + b, o))
            fbox(f, u, v + h - 0.72, 1.2, 0.08, 0.17, 0.05, T)
            fbox(f, u, v, 0.07, h - 0.7, 0.17, 0.05, T)
    f = s.f
    board(f, 0, 3.65, 3.4, 0.75, "BAR EL 13", K, "lit_p4gold", 0.15)
    blade(f, -s.w / 2 + 0.6, 2.5, 1.9, "13", K, "lit_p4gold")
    board(g, -1, 3.62, 5.2, 0.7, "CENTRAL DE MOTOS CR", W, "lit_p4red", 0.15)
    board(g, 8.6, 3.62, 3, 0.7, "MAFRASA", "lit_p4beirute", W, 0.15)


def concejo(s):
    """1956 market hall turned council chamber: olive walls, rust fins and corner pylons, all-round canopy, grilles below."""
    O, R = "lit_p4olive", "lit_p4rust"
    s.block(8.5, O)
    s.block(8.58, "roof_slab", 8.5)
    curve, n1 = side(s, (180, -652))
    fins, n2 = side(s, (177, -637))
    north, n3 = side(s, (209, -635))

    def pylon(f, u, top=9.9):
        fbox(f, u, 3.5, 1.0, top - 3.5, -0.8, 1.35, R)
        for q in range(3):
            fbox(f, u, 8.2 + q * 0.13, 1.06, 0.06, -0.8, 1.4, "lit_p4sand")

    def floor(f, n):
        """Plinth and lintel shared by all street sides."""
        fbox(f, 0, -1.5, n, 2.3, 0, 0.08, O)
        fbox(f, 0, 0.8, n, 0.12, 0, 0.14, R)
        fbox(f, 0, 3.05, n, 0.35, 0, 0.1, R)

    def grilles(f, us, w, step=0.24):
        for u in us:
            fbox(f, u, 0.95, w, 2.05, 0.02, 0.04, "roof_side")
            for q in range(round(w / step)):
                fbox(f, u + ((q + 0.5) / round(w / step) - 0.5) * w, 0.95, 0.06, 2.05, 0.1, 0.05, "lit_p4grille")
            for u1 in (u - w / 2 - 0.2, u + w / 2 + 0.2):
                fbox(f, u1, -1, 0.34, 4.05, 0, 0.17, R)

    def upper(f, us, w):
        for u in us:
            ribbon(f, u, 5.0, w - 0.3, 1.9, 4, "roof_iron")
            for u1 in (u - w / 2, u + w / 2):
                fbox(f, u1, 4.8, 0.24, 2.3, 0, 0.32, R)
        a, b = us[0] - w / 2 - 0.12, us[-1] + w / 2 + 0.12
        for v in (4.72, 7.0):
            fbox(f, (a + b) / 2, v, b - a, 0.16, 0, 0.4, R)

    street = [s.rings[0][i] for i in (-2, -1, 0, 1)]
    ledge(s, street, 1.3, 3.4, 0.22, R)
    ledge(s, street, 1.1, 3.62, 0.1, "lit_cement")

    # End wall on Calle 9: four windows between five fins that rise past the parapet.
    floor(fins, n2)
    fbox(fins, 0, 4.35, n2 - 1.6, 0.16, 0, 0.45, R)
    bay = 1.75
    for i in range(5):
        fbox(fins, (i - 2) * bay, 4.51, 0.16, 4.35, 0, 0.6, R)
    for i in range(4):
        u = (i - 1.5) * bay
        ribbon(fins, u, 5.15, bay - 0.3, 1.85, 2, "roof_iron")
    for v in (5.0, 7.05):
        fbox(fins, 0, v, 4 * bay, 0.14, 0, 0.45, R)
    grilles(fins, (-4.3, 4.3), 2.2)
    fbox(fins, 0, 0.95, 5.4, 2.05, 0.02, 0.05, "lit_p4grille")
    fbox(fins, 0.4, 1.7, 1.8, 1.25, 0.07, 0.05, "glass_pane")
    for q in range(8):
        fbox(fins, -0.4 + q * 0.23, 1.7, 0.05, 1.25, 0.12, 0.04, "roof_iron")
    fbox(fins, 0, 3.7, 5, 0.2, 0.92, 0.06, "roof_iron")  # rail behind the letters
    lettering(fins, "CONCEJO MUNICIPAL", 0, 3.86, 1.0, 0.5, "lit_plankbrown")
    pylon(fins, -n2 / 2 + 0.55)
    pylon(fins, n2 / 2 - 0.55)
    # Side on Transversal 9, up to the fish shop's blue awning.
    floor(curve, n1)
    fbox(curve, 0, 3.72, n1 - 1.2, 0.85, 0, 0.1, "lit_p4olivedark")
    for q in range(5):
        fbox(curve, 0, 3.82 + q * 0.15, n1 - 1.2, 0.04, 0.1, 0.03, O)
    upper(curve, [(i - 1.5) * 4.3 for i in range(4)], 4.3)
    grilles(curve, (-7.4, -3.6), 3.2)
    grilles(curve, (-0.6, 2.3), 2.2)
    shutter(curve, 5.4, 0, 1.9, 2.4, "sheet_shutter", 0.16)
    shutter(curve, 8.1, 0, 2.6, 2.4, "sheet_shutter", 0.16)
    awning(curve, 6.9, 3.35, 5.6, ("lit_p4beirute",), 1.6)
    lettering(curve, "PESCADERÍA", 6.9, 2.66, 1.61, 0.3, W)
    pylon(curve, n1 / 2 - 0.55)
    # Avenida 14: the 1956 photo shows a stair with tall windows between pylons partway along.
    floor(north, n3)
    stair = n3 / 2 - 24
    for u in (stair - 3.6, stair + 3.6):
        pylon(north, u)
    fbox(north, stair, 4.5, 5.6, 3.3, 0.02, 0.05, "glass_pane")
    for i in range(5):
        fbox(north, stair + (i - 2) * 1.4, 4.3, 0.16, 4.5, 0, 0.55, R)
    upper(north, [stair + 6.6 + i * 4.8 for i in range(4)], 4.8)
    upper(north, [stair - 6.8 - i * 4.8 for i in range(6)], 4.8)
    k = 14
    for i, u in enumerate(spread(k, n3)):
        if i == 8:
            door(north, u, 2.2, 2.6, "roof_side")
        else:
            grilles(north, (u,), n3 / k - 0.9, 0.5)
    fbox(north, stair - 15, 3.7, 7, 0.2, 0.92, 0.06, "roof_iron")
    lettering(north, "MUNICIPALIDAD DE SAN JOSÉ", stair - 15, 3.86, 1.0, 0.5, "lit_plankbrown")


def noya(s):
    f, w = s.f, s.w
    s.block(4.0, "lit_p4sky")
    s.block(4.08, "sheet_zinc", 4.0)
    fbox(f, 0, 3.3, w, 1.6, -0.15, 0.35, "lit_p4sky")
    fbox(f, 0, 4.9, w, 0.12, -0.2, 0.45, W)
    fbox(f, 0, -1, w, 1.6, 0, 0.08, "lit_navy")
    door(f, -1.45, 1.1, 2.3, "glass_pane")
    fbox(f, 0.75, 0.75, 2.6, 1.85, 0.02, 0.05, W)
    fbox(f, 0.75, 0.85, 2.4, 1.65, 0.07, 0.04, "glass_pane")
    for q in range(4):
        fbox(f, -0.05 + q * 0.53, 1.1 + q % 2 * 0.2, 0.36, 0.5, 0.11, 0.02, ("lit_p4gold", W, "lit_p4aqua", "lit_kidpink")[q])
    board(f, 0, 3.55, w - 0.4, 0.95, "IMPRESOS NOYA", W, "lit_navy", 0.21)
    awning(f, 0, 3.25, w - 0.2, ("lit_awningblue",), 1.1)


def azulejo(s):
    """Aqua two-storey front, tiled ground floor."""
    f, w = s.f, s.w
    flat(s, 7.0, "lit_p4aqua")
    fbox(f, 0, -1, w, 4.1, 0, 0.1, "lit_offwhite")
    fbox(f, 0, 3.1, w, 0.25, 0, 1.3, W)
    for u in (-2.1, 2.1):
        fbox(f, u, 4.0, 2.5, 2.2, 0.02, 0.1, W)
        ribbon(lambda a, b, o: f(a, b, o + 0.1), u, 4.15, 2.2, 1.9, 3, W)
        fbox(f, u, 6.35, 2.7, 0.12, 0, 0.6, W)
    shutter(f, -2.0, 0, 3.2, 2.5, "sheet_p4green", 0.11)
    fbox(f, 1.1, 0, 1.1, 2.4, 0.11, 0.05, "roof_timberdoor")
    bars(f, 2.75, 0.9, 1.5, 1.6, 0.11, W)
    cooler(f, 0, 4.6)


def torre(s):
    """Narrow three-storey brick front."""
    f, w = s.f, s.w
    flat(s, 10.4, "lit_p4brick")
    for v in (3.3, 6.75):
        fbox(f, 0, v, w, 0.3, 0, 0.22, "lit_eave")
    for u in (-w / 2 + 0.2, w / 2 - 0.2):
        fbox(f, u, 0, 0.4, 10.1, 0, 0.22, "lit_eave")
    for v in (4.4, 7.8):
        ribbon(f, 0, v, 3.9, 1.7, 4, "lit_eave")
        fbox(f, 0, v - 0.65, 3.9, 0.55, 0.02, 0.3, "lit_p4leaf")  # planter
    cooler(f, 0, 9.65)
    shutter(f, 0.95, 0, 3.2, 2.5)
    door(f, -1.85, 0.95, 2.3, "roof_bluedoor")


def deco(s):
    """Single storey behind a stepped 1940s parapet."""
    f, w = s.f, s.w
    Y = "lit_p4lemon"
    s.block(4.4, Y)
    s.block(4.48, "sheet_rust", 4.4)
    for ww, top, out in ((w, 5.1, 0.1), (6.4, 5.8, 0.18), (3, 6.4, 0.26)):
        fbox(f, 0, 3.6, ww, top - 3.6, -0.3, 0.3 + out, Y)
        fbox(f, 0, top, ww, 0.12, -0.33, 0.42 + out, W)
    for q in (-0.6, 0, 0.6):
        fbox(f, q, 3.75, 0.22, 2.4, 0.26, 0.1, "lit_p4clay")
    fbox(f, 0, 3.35, w, 0.16, 0, 0.75, W)
    fbox(f, 0, -1, w, 1.8, 0, 0.09, "lit_p4clay")
    for u in (-3.7, 3.7):
        fbox(f, u, 0.9, 2.3, 1.95, 0.02, 0.06, W)
        bars(f, u, 1.05, 2.0, 1.65, 0.08, W, 0.25)
    shutter(f, 0, 0, 3.0, 2.5, "sheet_shutter", 0.1)


def arteryang(s):
    """Red-and-gold front under a small tiled eave."""
    f, w = s.f, s.w
    R, G = "lit_p4red", "lit_p4gold"
    flat(s, 7.3, "lit_ivory")
    for v, reach in ((3.7, 1.5), (7.3, 1.1)):
        prism([(0, v), (reach, v - 0.45), (reach, v - 0.33), (reach * 0.45, v + 0.12), (0, v + 0.5)], w, "sheet_chinatile", lambda a, b, o: f(o - w / 2, b, a))
        for q in range(int(w / 0.75) + 1):
            fbox(f, (q / int(w / 0.75) - 0.5) * (w - 0.1), v - 0.5, 0.1, 0.12, 0, reach, R)
    for u in spread(3, w):
        fbox(f, u, 4.75, 2.1, 1.7, 0.02, 0.07, R)
        fbox(f, u, 4.87, 1.86, 1.46, 0.09, 0.03, "glass_amber")
        for q in (-0.62, 0, 0.62):
            fbox(f, u + q, 4.87, 0.06, 1.46, 0.12, 0.04, R)
        for q in (0.48, 0.97):
            fbox(f, u, 4.87 + q, 1.86, 0.06, 0.12, 0.04, R)
    for i in range(4):
        fbox(f, (i / 3 - 0.5) * (w - 0.45), -1, 0.42, 4.15, 0, 0.3, R)
        fbox(f, (i / 3 - 0.5) * (w - 0.45), 2.95, 0.46, 0.12, 0, 0.34, G)
    for i, u in enumerate(spread(3, w - 0.45)):
        fbox(f, u, 0.1, 2.35, 2.4, 0.02, 0.05, "roof_side" if i == 1 else "glass_pane")
    board(f, 0, 2.5, w - 0.7, 0.68, "LEO & ARTERYANG", R, G, 0.32)
    for u in (0.4 - w / 2, w / 2 - 0.4):  # lanterns under the eave
        x, y, _ = f(u, 0, 1.15)
        lathe(x, y, s.z + 2.4, [(0.1, 0), (0.24, 0.12), (0.27, 0.28), (0.24, 0.44), (0.1, 0.56), (0.02, 0.58), (0.02, 0.95)], R, 10)


def azteca(s):
    """Corner of Avenida 14: two storeys with an arcade of awnings on both streets."""
    C = "lit_p4clay"
    flat(s, 7.4, C)
    g, n = side(s, (157, -617))
    f, w = s.f, s.w
    for h, m, k in ((f, w, 5), (g, n, 5)):
        fbox(h, 0, 3.35, m, 0.24, 0, 0.5, "lit_ivory")
        fbox(h, 0, -1, m, 1.6, 0, 0.09, "lit_p4wine")
        for i, u in enumerate(spread(k, m)):
            fbox(h, u, 4.35, 1.75, 2.3, 0.02, 0.07, "lit_ivory")
            fbox(h, u, 4.5, 1.45, 2, 0.09, 0.04, "glass_pane")
            fbox(h, u, 4.5, 0.07, 2, 0.13, 0.04, "lit_ivory")
            fbox(h, u, 4.2, 2, 0.14, 0, 0.32, "lit_ivory")
            if i < k - 1:
                fbox(h, u + m / k / 2, 3.6, 0.14, 3.7, 0, 0.12, "lit_ivory")
    fbox(g, 0, 7.1, n, 1.0, -0.25, 0.4, C)
    fbox(g, 0, 8.1, n, 0.14, -0.3, 0.55, "lit_cement")
    us = spread(5, w)
    shutter(f, us[0], 0, 2.8, 2.5, "sheet_shutter", 0.1)
    shutter(f, us[1], 0, 2.8, 2.5, "sheet_p4green", 0.1)
    for u in us[2:]:
        fbox(f, u, 0.65, 2.9, 2, 0.1, 0.05, "glass_pane")
        fbox(f, u, 0.05, 1.0, 2.4, 0.15, 0.04, "roof_timberdoor")
    awning(f, (us[2] + us[3]) / 2 + 1.9, 3.3, 10.9, ("lit_p4leaf", W, "lit_p4red") * 3)
    board(f, us[2] + 0.2, 3.65, 4.2, 0.55, "EL CHAVO TICO", "lit_p4lemon", "lit_p4wine", 0.14)
    board(f, us[4] - 1.2, 3.65, 5.4, 0.55, "EL RINCONCITO AZTECA", "lit_p4leaf", W, 0.14)
    vs = spread(5, n)
    for i, u in enumerate(vs):
        if i in (1, 2):
            shutter(g, u, 0, 2.6, 2.5, "sheet_shutter", 0.1)
        else:
            fbox(g, u, 0.65, 2.6, 2, 0.1, 0.05, "glass_pane")
            fbox(g, u, 0.05, 1.0, 2.4, 0.15, 0.04, "roof_timberdoor")
    board(g, vs[0], 3.65, 3.2, 0.55, "BABELITRO", K, "lit_p4gold", 0.14)


def castillo(s):
    """Opposite corner of Avenida 14: battlemented for El Castillo 14, small shops along the avenue."""
    C, T = "lit_p4castle", "lit_p4stone"
    s.block(7.2, C)
    s.block(7.28, "roof_slab", 7.2)
    g, n = side(s, (148, -625))
    cut, m = next((q[0], q[1]) for q in s.walls(4) if 4 < q[1] < 5)
    f, w = s.f, s.w
    for h, ww, k in ((f, w, 3), (cut, m, 1), (g, n, 6)):
        fbox(h, 0, 6.9, ww, 0.75, -0.25, 0.4, C)
        fbox(h, 0, 6.75, ww, 0.16, 0, 0.3, T)
        fbox(h, 0, 3.4, ww, 0.2, 0, 0.55, T)
        teeth = round(ww / 1.3)
        for q in range(teeth):
            fbox(h, ((q + 0.5) / teeth - 0.5) * ww, 7.65, 0.7, 0.55, -0.25, 0.4, C)
        for u in spread(k, ww):
            prism(arch(1.5, 2.3, 6), 0.1, T, lambda a, b, o: h(u + a, 4.35 + b, o))
            prism(arch(1.2, 2.05, 6), 0.14, "glass_pane", lambda a, b, o: h(u + a, 4.45 + b, o))
            fbox(h, u, 4.45, 0.07, 2.0, 0.14, 0.04, T)
    prism(arch(2.2, 3.0), 0.12, T, lambda a, b, o: cut(a, b, o))
    prism(arch(1.7, 2.7), 0.17, "roof_timberdoor", lambda a, b, o: cut(a, b, o))
    board(cut, 0, 3.05, 3.7, 0.62, "EL CASTILLO 14", "lit_p4wine", "lit_p4gold", 0.56)
    fbox(f, 0, 0.1, w - 0.8, 2.6, 0.02, 0.05, "glass_pane")
    for q in range(5):
        fbox(f, (q / 4 - 0.5) * (w - 0.8), 0.1, 0.12, 2.6, 0.07, 0.06, "lit_p4leaf")
    fbox(f, 0, 0.1, w - 0.8, 0.8, 0.07, 0.04, "lit_p4leaf")
    awning(f, 0, 3.35, w - 0.3, ("lit_p4leaf", W, "lit_p4red", W) * 2 + ("lit_p4leaf",))
    board(f, 0, 3.62, 7.4, 0.62, "TAQUERÍA LA MEXICANA", "lit_p4leaf", W, 0.2)
    for u, text, fill, ink in zip(spread(5, n), ("IDEAS ÚNICAS", "DIMER AUTOS", "WINI STYLE", None, "LE CHATEAU"), ("lit_p4aqua", "lit_navy", "lit_kidpink", None, "lit_p4wine"), (W, W, W, None, "lit_p4gold")):
        if text:
            fbox(g, u, 0.1, 3.3, 2.5, 0.02, 0.05, "glass_pane")
            fbox(g, u + 0.9, 0.05, 1.0, 2.3, 0.07, 0.04, "roof_side")
            board(g, u, 2.7, 3.3, 0.6, text, fill, ink)
        else:
            shutter(g, u, 0, 3.2, 2.5)


def super88(s):
    f, w = s.f, s.w
    R, G = "lit_p4red", "lit_p4gold"
    flat(s, 5.6, "lit_ivory")
    fbox(f, 0, 3.4, w, 2.6, 0, 0.4, R)
    for v in (3.3, 6.0):
        fbox(f, 0, v, w, 0.16, 0, 0.52, G)
    lettering(f, "SÚPER 88", -2.6, 4.05, 0.41, 1.75, G)
    lettering(f, "\u8d85\u5e02", 6.2, 4.05, 0.41, 1.7, W)
    for i, u in enumerate(spread(6, w)):
        if i < 5:
            fbox(f, u + w / 12, -1, 0.4, 4.3, 0, 0.25, R)
        if i == 3:
            fbox(f, u, 0.05, 2.9, 3, 0.02, 0.05, "roof_side")
        elif i == 2:
            ribbon(f, u, 0.6, 2.9, 2.4, 3, W)
            for q in range(3):  # fruit crates by the door
                fbox(f, u - 0.95 + q * 0.95, 0, 0.85, 0.6, 0.08, 0.45, "lit_slatlight")
                fbox(f, u - 0.95 + q * 0.95, 0.6, 0.75, 0.12, 0.12, 0.36, ("lit_p4orange", "lit_p4leaf", "lit_p4lemon")[q])
        elif i == 5:
            shutter(f, u, 0, 2.9, 2.6)
        else:
            ribbon(f, u, 0.6, 2.9, 2.4, 3, W)
            fbox(f, u, 0.7, 2.7, 0.75, 0.15, 0.03, G if i % 2 else R)
    g, n = side(s, (137, -639))
    h, m = side(s, (135, -661))
    for a, b in ((g, n), (h, m)):
        for u in spread(8, b):
            bars(a, u, 2.6, 2.4, 1.1, step=0.4)
    for q in (-6, 0, 6):
        box(s.x + q, s.y + 16, s.z + 5.68, 2.2, 1.6, 1.1, "roof_rib")


def express(s):
    f, w = s.f, s.w
    A, B = "lit_p4orange", "lit_navy"
    flat(s, 7.8, "lit_p4bank")
    fbox(f, 0, 3.25, w, 1.3, 0, 0.5, A)
    lettering(f, "TODO EXPRESS", -2.6, 3.5, 0.51, 1.15, W)
    board(f, 6.3, 4.75, 5, 0.6, "FUNDACIÓN LABERINTO", "lit_p4leaf", W)
    ribbon(f, -2.7, 5.2, 12, 1.9, 9, B)
    ribbon(f, 6.3, 5.55, 5, 1.55, 4, B)
    for i, u in enumerate(spread(4, w)):
        if i == 1:
            shutter(f, u, 0, 3.7, 2.6)
        else:
            ribbon(f, u, 0.1, 3.7, 2.9, 3, B)
        if i < 3:
            fbox(f, u + w / 8, -1, 0.35, 4.2, 0, 0.3, B)
    blade(f, -w / 2 + 0.5, 4.8, 2.7, "TODO", A, W)
    for near in ((130, -661), (131, -680)):
        g, n = side(s, near)
        for u in spread(8, n):
            fbox(g, u, 5.2, 2.2, 1.5, 0.02, 0.05, "glass_pane")
            fbox(g, u, 5.9, 2.2, 0.07, 0.07, 0.04, B)
    cooler(f, 2.4 + 6, 7.15)


def rosa(s):
    balcon(s, "lit_p4rose", W, W)
    door(s.f, -1.7, 1.1)
    shutter(s.f, 0.95, 0, 2.9, 2.4)


def verde(s):
    balcon(s, "lit_p4leaf", "lit_ivory", "roof_iron")
    for u in (-2.1, 2.1):
        fbox(s.f, u, 0.75, 1.8, 1.9, 0.02, 0.06, "lit_ivory")
        bars(s.f, u, 0.9, 1.5, 1.6, 0.08)
    door(s.f, 0, 1.2, 2.4)


def east(row):
    for lot, front in zip(row, (bcr, fabrica, soda, dclub, rosa, cinco, beirute, el13, concejo)):
        front(lot)


def west(row):
    for lot, front in zip(row, (noya, azulejo, torre, deco, arteryang, verde, azteca, castillo, super88, express)):
        front(lot)


def build():
    for key, fronts in (("fila-4e", east), ("fila-4w", west)):
        fronts(lots(key))
        export(key)
