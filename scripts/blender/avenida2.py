"""Avenida 2 between Calles 9 and 13, looking east from the Barrio Chino gate: python scripts/blender/avenida2.py

From one December 2024 street photo. Evergreen, Centro Mueblero's shopfront and all rear walls are invented; so is everything the
photo's trees and buses hide.
"""
from barrios import COLORS, bars, box, disc, export, fbox, lettering, prism, shutter, spread
from paseo import lots
from paseo_1 import GLASS, IRON, RED, WHITE, awning, back, board, cooler, eave, faces, glazed, rail

COLORS.update({
    "lit_a2blue": 0x9DBAD2, "lit_a2tropical": 0x4F95C4, "lit_a2brown": 0x8F5A48, "lit_a2oxide": 0x874A45, "lit_a2beige": 0xCDBB98, "lit_a2tower": 0xB5AA9A, "lit_a2joint": 0x988E80,
    "lit_a2gold": 0xC9A04E, "lit_a2ande": 0xE6E8EA, "lit_a2andeblue": 0x44629C, "lit_a2orange": 0xDB8450, "lit_a2panel": 0xCBD6DE, "lit_a2pink": 0xD59AA2, "lit_a2grey": 0xA5A8AA,
    "lit_a2green": 0x5DA271, "glass_a2navy": 0x1E2A3E, "roof_a2screen": 0x2E3134, "lit_a2dark": 0x5C6064,
})


def shutters(f, u, w, n, h, mat="sheet_shutter"):
    for d in spread(n, w):
        shutter(f, u + d, 0, w / n - 0.35, h, mat)


def bbq(lot):
    f, w = lot.f, lot.w
    lot.block(7.4, "lit_a2grey")
    glazed(f, 0, 4.8, w - 1, 1.6, 6)
    shutters(f, 0, w - 0.4, 3, 2.7)
    board(f, 0, 3.35, w - 0.6, 0.95, "bb.q CHICKEN", "lit_a2dark", WHITE)
    fbox(f, 0, 7.1, w + 0.4, 0.3, 0, 0.7, "lit_a2dark")
    cooler(f, w / 2 - 1, 6.45)
    back(lot, 1.3, 4.8)


def teledolar(lot):
    """Small white money-transfer office with a green base."""
    f, w = lot.f, lot.w
    lot.block(4.9, WHITE)
    for g, n in faces(lot, 0, 1, -1, shortest=5):
        fbox(g, 0, -1, n + 0.1, 1.7, 0, 0.07, "lit_a2green")
        fbox(g, 0, 3.05, n + 0.2, 0.25, 0, 0.45, WHITE)
    lettering(f, "Tele", -1.75, 3.6, 0.06, 1.1, "lit_a2orange")
    lettering(f, "Dolar", 1, 3.6, 0.06, 1.1, "lit_a2green")
    for u in (-3, 3):
        glazed(f, u, 0.9, 2.4, 1.9, 2, WHITE)
    fbox(f, 0, 0, 1.5, 2.6, 0.07, 0.05, "roof_side")
    fbox(f, w / 2 - 0.65, 1, 0.8, 1.7, 0.08, 0.08, RED)


def azul(lot):
    """Pale blue corner shop: grey parking wall on the left, long advert fascia over the shutters, railed roof slab."""
    f, w = lot.f, lot.w
    lot.block(8.1, "lit_a2blue")
    p = -w / 2 + 2.4
    fbox(f, p, -1, 4.8, 5.4, 0, 0.06, "lit_a2grey")
    fbox(f, p + 0.6, 0.4, 2.1, 3, 0.06, 0.08, WHITE)
    fbox(f, p + 0.6, 2.3, 2.1, 1.1, 0.14, 0.03, "lit_a2andeblue")
    lettering(f, "PARQUEO", p + 0.6, 1.55, 0.14, 0.48, RED)
    lettering(f, "PÚBLICO", p + 0.6, 0.95, 0.14, 0.48, "lit_a2andeblue")
    lettering(f, "AQUÍ", p + 0.6, 2.65, 0.17, 0.6, "lit_a2gold")
    c, n = 2.4, w - 4.8
    shutters(f, c, n, 4, 2.75)
    x = c - n / 2
    for m, mat in ((0.3, "lit_a2tropical"), (0.4, "lit_a2brown"), (0.3, "lit_a2tropical")):
        fbox(f, x + m * n / 2, 3.45, m * n, 1, 0, 1.5, mat)
        x += m * n
    lettering(f, "Tropical", c - n * 0.35, 3.7, 1.5, 0.75, WHITE)
    glazed(f, c, 5, n - 0.8, 2.5, 8, IRON, 0.7)
    fbox(f, 0, 7.9, w, 0.5, 0, 1.5, "lit_a2dark")
    fbox(f, 0, 8.4, w, 0.05, 1.44, 0.05, IRON)
    rail(f, 0, 8.4, w, 1.45, 1.7)
    for g, k in faces(lot, 1, shortest=8):
        bars(g, -k / 2 + 3, 5, 2.4, 1.5)
        rail(g, -k / 4, 8.1, k / 2, 0, 2)
    for g, k in faces(lot, -1, shortest=8):
        fbox(g, 0, -1, k, 5.4, 0, 0.05, "lit_a2grey")
    back(lot, 1.3, 5)


def fortuna(lot):
    """La Gran Fortuna: white over oxide red, boxed red eave and a barred balcony."""
    f, w = lot.f, lot.w
    lot.block(7.8, "lit_offwhite")
    eave(lot, 7, 1.1, 1.1, "lit_a2oxide")
    glazed(f, 0, 4.5, w - 1.2, 1.7, 5, IRON, 1)
    fbox(f, 0, 4, w, 0.2, 0, 1, "lit_a2brown")
    rail(f, 0, 4.2, w - 0.1, 0.9, 1)
    awning(f, 0, 4, w, 1.3, "sheet_p1maroon", 0.3)
    shutters(f, 0, w - 0.4, 4, 2.4, "sheet_p1red")
    for g, k in faces(lot, 1, shortest=8):
        fbox(g, 0, -1, k, 4.2, 0, 0.05, "lit_a2oxide")
        board(g, -k / 2 + 4.6, 3.3, 7.6, 1, "LA GRAN FORTUNA", RED, "lit_p1gold")
        for u in spread(4, k):
            bars(g, u, 4.7, 1.8, 1.3)
    back(lot, 4.5)


def mutual(lot):
    """Grupo Mutual: beige, stepped parapet, tall slits, red tin canopy and red sign boxes."""
    f, w = lot.f, lot.w
    M = "lit_a2beige"
    lot.block(7.6, M)
    fbox(f, -w / 4, 7.6, w / 2, 0.8, -4, 4.05, M)
    for u in (-3.6, -0.6, 3.4):
        glazed(f, u, 4, 0.9, 2.6, 1, "lit_a2joint", 1)
    awning(f, 0, 3.5, w, 1.4, "sheet_p1maroon", 0.45)
    glazed(f, -2, 0.4, 5, 2.5, 4)
    fbox(f, 2.4, 0, 1.6, 2.7, 0.02, 0.06, "roof_side")
    fbox(f, w / 2 - 0.5, 0, 0.9, 3, 0, 0.12, RED)

    def logo(at):
        for a, b in ((0, 1), (0.55, 1), (0, -1), (0.55, -1)):
            prism([(-0.62 + a, -0.35), (-0.42 + a, -0.35), (-0.1 + a, 0.35), (-0.3 + a, 0.35)] if b > 0 else
                  [(-0.1 + a - 0.2, 0.35), (-0.1 + a, 0.35), (0.22 + a, -0.35), (0.02 + a, -0.35)], 0.03, WHITE, at)

    fbox(f, 1.5, 4.7, 1.9, 1.4, 0.05, 0.25, RED)
    logo(lambda a, b, o: f(1.5 + a, 5.4 + b, 0.3 + o))
    fbox(f, w / 2 - 0.4, 4.6, 0.35, 1.5, 0.05, 1.8, RED)
    for d in (-1, 1):
        logo(lambda a, b, o: f(w / 2 - 0.4 + d * (0.175 + o), 5.35 + b, 0.95 - d * a))
    back(lot, 1.3, 4.7)


def granadilla(lot):
    """White three-storey block of large pale panels with a pink edge; a black screen stands across the roof."""
    f, w = lot.f, lot.w
    lot.block(11.2, WHITE)
    fbox(f, -w / 2 + 0.5, 3.6, 1, 7.6, 0, 0.35, "lit_a2pink")
    for q in range(5):
        for v in (4.2, 7.7):
            fbox(f, -w / 2 + 3.2 + q * 3.55, v, 3.1, 3.1, 0.02, 0.06, "lit_a2panel" if (q + v) % 3 else GLASS)
    for v in (3.6, 7.35, 10.85):
        fbox(f, 0.5, v, w - 1, 0.3, 0, 0.3, "lit_a2grey")
    shutters(f, 0, w - 0.6, 5, 2.7)
    board(f, -2, 3.0, 9, 0.6, "TERMINAL GRANADILLA", "lit_a2dark", WHITE, 0.45, 0.1)
    u = w / 2 - 3
    fbox(f, u, 12.6, 0.35, 6.4, -10, 9.4, "roof_a2screen")
    for o in (-9.4, -5.4, -1.2):
        fbox(f, u, 11, 0.25, 1.7, o, 0.25, IRON)
        fbox(f, u - 0.6, 11, 0.15, 8.3, o, 0.15, IRON)
    fbox(f, u - 0.3, 19.2, 0.9, 0.1, -10, 9.4, IRON)
    for g, n in faces(lot, 1, shortest=8):
        fbox(g, n / 2 - 1, 11.2, 1.6, 1.4, -4, 3, WHITE)
    back(lot, 1.3, 4.8, 8.2)


def evergreen(lot):
    f, w = lot.f, lot.w
    lot.block(8.6, "lit_a2grey")
    for u in spread(5, w):
        glazed(f, u, 4.9, w / 5 - 0.9, 2.4, 3, WHITE)
        shutter(f, u, 0, w / 5 - 0.9, 2.8)
        fbox(f, u + w / 10, -1, 0.5, 9.6, 0, 0.25, WHITE)
    fbox(f, 0, 3.4, w, 0.3, 0, 1.4, "lit_a2dark")
    board(f, -4, 3.75, 8, 1, "EVERGREEN", "lit_a2green", WHITE)
    fbox(f, 0, 8.3, w, 0.5, 0, 0.6, "lit_a2dark")
    for g, n in faces(lot, -1, shortest=8):
        for u in spread(4, n):
            glazed(g, u, 4.9, 2.4, 1.9, 2, WHITE)
    back(lot, 1.3, 4.9)


def tower(lot):
    """Defensa Publica: eight beige floors, gold fins to the avenue under a flared canopy, blank panelled side carrying a billboard."""
    f, w = lot.f, lot.w
    T, J = "lit_a2tower", "lit_a2joint"
    lot.block(30, T)
    fbox(f, 0, 4, w - 1.4, 22, 0.02, 0.05, GLASS)
    for q in range(8):
        fbox(f, 0, 3.9 + q * 3.1, w - 1.4, 0.7, 0.07, 0.05, "lit_a2dark")
    for q in range(12):
        fbox(f, (q / 11 - 0.5) * (w - 1.2), 4, 0.22, 22.4, 0.05, 0.7, "lit_a2gold")
    prism([(0, 25.6), (0.8, 25.6), (2, 27.6), (2, 29.8), (0, 29.8)], w + 0.6, "lit_a2brown", lambda a, b, o: f(o - w / 2 - 0.3, b, a))
    glazed(f, 0, 0, w - 1.6, 3.4, 6, "lit_a2gold")
    lettering(f, "DEFENSA PÚBLICA", 0, 28.2, 2, 1, WHITE)
    for g, n in faces(lot, 1, -1, 2, shortest=5):
        for q in range(8):
            fbox(g, 0, 5.4 + q * 3.1, n, 0.08, 0, 0.03, J)
        for q in range(1, round(n / 4)):
            fbox(g, (q / round(n / 4) - 0.5) * n, -1, 0.08, 31, 0, 0.03, J)
    for g, n in faces(lot, 1, shortest=10):
        fbox(g, n / 2 - 6.2, 11.6, 11, 6.2, 0.05, 0.35, "lit_a2orange")
        fbox(g, n / 2 - 6.2, 11.2, 11.4, 0.4, 0.05, 0.6, WHITE)
        disc(g, n / 2 - 3.2, 15, 1.5, 0.4, 0.04, "lit_softcream", 20)
        disc(g, n / 2 - 9, 13.4, 1, 0.4, 0.04, "lit_a2andeblue", 20)
    x, y, _ = f(0.5, 0, -7)
    box(x, y, lot.z + 30, 6.5, 6, 2.8, J)


def mueblero(lot):
    f, w = lot.f, lot.w
    lot.block(10.4, WHITE)
    fbox(f, -w / 2 + 0.6, 0, 1.2, 10.4, 0, 0.5, "lit_a2andeblue")
    for v in (4.6, 7.6):
        glazed(f, 0.6, v, w - 2.4, 1.7, 5, "lit_a2dark", 1)
    glazed(f, 0.6, 0.1, w - 2, 2.9, 5)
    board(f, 0.6, 3.25, w - 1.6, 1, "CENTRO MUEBLERO", "lit_a2andeblue", WHITE)
    fbox(f, 0, 10.1, w, 0.4, 0, 0.4, "lit_a2grey")
    for g, n in faces(lot, 1, shortest=8):
        for u in spread(3, n):
            for v in (4.6, 7.6):
                glazed(g, u, v, 2, 1.6, 2, "lit_a2dark", 1)
    back(lot, 1.3, 4.6, 7.6)


def ande(lot):
    """Caja de ANDE headquarters: white slab with navy ribbon windows; the western end is a floor taller and carries the emblem."""
    f, w = lot.f, lot.w
    A, N = "lit_a2ande", "glass_a2navy"
    lot.block(19.4, A)
    fbox(f, -w / 2 + 19.5, 19.2, 38, 4.4, -30, 30, A)
    fbox(f, -w / 2 + 30, 23.4, 9, 2.4, -16, 9, "lit_a2grey")
    rows = [4.6 + q * 3.15 for q in range(5)]
    fbox(f, 0, 0.2, w - 2, 3.3, 0.02, 0.05, GLASS)
    for q in range(17):
        fbox(f, (q / 16 - 0.5) * (w - 1), -1.5, 0.8, 5.4, 0, 0.5, A)
    fbox(f, 0, 3.7, w, 0.5, 0, 0.6, A)
    # Avenue front: navy recesses between white slabs.
    for q in range(8):
        u = -w / 2 + 7.5 + q * 9.9
        for i, v in enumerate(rows):
            fbox(f, u, v, 6.6, 1.7, 0.02, 0.05, N)
            fbox(f, u, v - 0.25, 7, 0.2, 0, 0.3, A)
        fbox(f, u + 4.95, 4.2, 1.1, 15.4, 0.02, 0.05, "roof_side")
        fbox(f, u + 4.1, 4.2, 0.35, 15.4, 0, 0.8, A)
    for q in range(3):
        fbox(f, -w / 2 + 7.5 + q * 9.9, 20.6, 6.6, 1.6, 0.02, 0.05, N)
    fbox(f, -w / 2 + 14, 3.9, 9, 0.35, 0, 2, "lit_a2andeblue")
    for g, n in faces(lot, -1, shortest=28):
        for v in rows:
            fbox(g, n / 2 - 5, v, 8, 1.9, 0.02, 0.05, N)
            fbox(g, n / 2 - 12.5, v, 3.4, 1.9, 0.02, 0.05, N)
        for u, m in ((n / 2 - 5, 8), (n / 2 - 13, 6)):
            fbox(g, u, 20.4, m, 1.8, 0.02, 0.05, N)
        for q in range(8):
            fbox(g, (q / 7 - 0.5) * (n - 1), 0, 0.1, 19, 0, 0.03, "lit_a2panel")
        c = -n / 2 + 8.5
        at = lambda a, b, o: g(c + a, 17.2 + b, 0.05 + o)
        prism([(-3.4, 2.2), (-0.6, 4.6), (1.2, 4.6), (-1.6, 2.2)], 0.12, "lit_a2orange", at)
        prism([(-3.4, 1), (-2.2, 1), (-0.6, 2.4), (-1.7, 2.4)], 0.12, "lit_a2andeblue", at)
        prism([(-1.4, 1), (0.4, 1), (2, 2.4), (0.2, 2.4)], 0.12, "lit_a2andeblue", at)
        prism([(1.2, 3), (2.2, 3), (4.4, 1), (2.6, 1)], 0.12, "lit_a2andeblue", at)
        lettering(g, "CAJA DE ANDE", c + 0.4, 16.6, 0.05, 1.35, "lit_a2andeblue")
    for g, n in faces(lot, 1, 2, shortest=9):
        for v in rows:
            fbox(g, 0, v, n - 3, 1.6, 0.02, 0.05, N)


def build():
    for key, fronts in (("fila-av2n", (bbq, teledolar, azul, fortuna)), ("fila-av2s", (mutual, granadilla, evergreen)), ("fila-av2t", (mueblero, tower)), ("fila-ande", (ande,))):
        for lot, front in zip(lots(key), fronts, strict=True):
            front(lot)
        export(key)


if __name__ == "__main__":
    build()
