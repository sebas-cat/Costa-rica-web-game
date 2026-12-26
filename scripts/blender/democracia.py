"""Plaza de la Democracia and Avenida 2 from Calle 13 to Calle 15: python scripts/blender/democracia.py

The plaza, sphere and Figueres monument follow photos by the Museo Nacional (museocostarica.go.cr) and micostaricadeantano.com.
Its flat pieces come from city.json, where build_city.py lays them out. The fronts on Avenida 2 are invented around mapped names.
"""
import math

from barrios import CITY, COLORS, DATA, Site, around, ball, bars, box, disc, export, fbox, lathe, lettering, limb, new_object, prism, reset, shutter, spread, wall_frame
from paseo import lots
from paseo_1 import GLASS, RED, WHITE, awning, back, board, cooler, eave, faces, glazed

import bmesh  # only importable once barrios has loaded bpy

COLORS.update({
    "lit_d4pave": 0xB3A693, "lit_d4edge": 0x8C8172, "roof_d4bed": 0x6B5641, "roof_d4green": 0x5F8244, "roof_d4lime": 0x8FA64C, "roof_d4wine": 0x8C4048, "lit_d4brick": 0x957A68,
    "lit_d4gravel": 0x8A6250, "lit_d4rail": 0xA5504A, "lit_d4steel": 0xB6B9BC, "lit_d4verdigris": 0x6E8F84, "lit_d4concrete": 0x99938A, "lit_d4tactile": 0xCDA776,
    "lit_d4wolf": 0xB9A5B8, "lit_d4coop": 0x5B8FA8, "lit_d4sand": 0xD8C7A0, "sheet_d4tile": 0xA0604A, "lit_d4wood": 0x86604A, "lit_d4olive": 0x9CA68A, "lit_d4blue": 0x6B86A8,
})
BRONZE = "lit_d4verdigris"


def slab(outer, holes, bottom, top, mat):
    """Flat-topped piece with holes, open underneath."""
    bm = bmesh.new()
    edges = []
    for ring in (outer, *holes):
        verts = [bm.verts.new((x, y, top)) for x, y in ring]
        edges += [bm.edges.new((a, b)) for a, b in zip(verts, verts[1:] + verts[:1])]
        low = [bm.verts.new((x, y, bottom)) for x, y in ring]
        for i in range(len(ring)):
            j = (i + 1) % len(ring)
            bm.faces.new((verts[i], low[i], low[j], verts[j]))
    bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if abs(f.normal.z) > 0.9 and f.normal.z < 0:
            f.normal_flip()
    new_object(bm, mat)


def bush(x, y, z, r, mat):
    lathe(x, y, z - 0.1, [(r * 0.8, 0), (r, r * 0.5), (r * 0.8, r), (0.05, r * 1.3)], mat, 7)


def plaza():
    reset()
    s = Site("plaza-democracia")
    colour = {"pave": "lit_d4pave", "brick": "lit_d4brick", "gravel": "lit_d4gravel", "bed": "roof_d4bed"}
    beds = []
    for kind, level, *rings in DATA["terraces"]:
        rings = [[s.loc(x / 10, y / 10) for x, y in zip(r[::2], r[1::2])] for r in rings]
        z = level / 100 - s.level
        slab(rings[0], rings[1:], -5, z, colour[kind])
        if kind == "bed":
            beds.append((rings[0], z))
    # Edge wall holding back the ground wherever the plaza lies lower.
    edge = [s.loc(x / 10, y / 10) for x, y in zip(CITY["plaza-democracia"][0][0][::2], CITY["plaza-democracia"][0][0][1::2])]
    for (ax, ay), (bx, by) in zip(edge, edge[1:] + edge[:1]):
        n = max(1, round(math.dist((ax, ay), (bx, by)) / 6))
        for q in range(n):
            (px, py), (qx, qy) = ((ax + (bx - ax) * t, ay + (by - ay) * t) for t in (q / n, (q + 1) / n))
            m, turn = math.dist((px, py), (qx, qy)), math.degrees(math.atan2(qy - py, qx - px))
            f = wall_frame((px + qx) / 2, (py + qy) / 2, turn)
            prism([(-m / 2, -5), (m / 2, -5), (m / 2, s.rise(qx, qy) + 0.03), (-m / 2, s.rise(px, py) + 0.03)], 0.3, "lit_d4concrete", lambda a, b, o: f(a, b, o - 0.3))
    # Low walls and planting round the beds.
    for i, (ring, z) in enumerate(beds):
        for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
            m = math.dist((ax, ay), (bx, by))
            f = wall_frame((ax + bx) / 2, (ay + by) / 2, math.degrees(math.atan2(by - ay, bx - ax)))
            fbox(f, 0, z - 1.5, m + 0.06, 1.85, -0.25, 0.28, "lit_d4concrete")
            for q in range(int(m / 1.5)):
                x, y, _ = f((q + 0.5) * 1.5 - m / 2, 0, -0.95)
                bush(x, y, z, 0.55 + (q * 7 % 5) * 0.06, ("roof_d4green", "roof_d4lime", "roof_d4wine", "roof_d4green")[(q // 3 + i) % 4])
    at = lambda e, n, level: (*s.loc(e, n), level - s.level)
    # Red handrails down the three flights, and along the ramp by the bed.
    foot, top = -2.6, 0.4
    for n in (-52, -53.6):
        for k, x in enumerate((517.5, 525, 532.5)):
            a, b = foot + k, foot + k + 1
            for h in (0.5, 0.95):
                limb([at(x - 0.4, n, a + h), at(x + 4.8, n, b + h)], [0.03, 0.03], "lit_d4rail", 6)
            for q in range(4):
                t = q / 3
                limb([at(x - 0.4 + 5.2 * t, n, a + t - 0.15), at(x - 0.4 + 5.2 * t, n, a + t + 0.95)], [0.03, 0.03], "lit_d4rail", 6)
    # Stone seats on the platforms and round the play area; tactile strip across the foot of the steps.
    for e, n, level in ((516, -13, -1.27), (519.5, -9, -0.93), (524, -7.5, -0.6), (528, -6.5, -0.27), (546, -9, 0.4), (549.5, -18, 0.4), (509, -78, foot), (513.5, -78.4, foot), (518, -79, foot), (525, -84, foot)):
        x, y, z = at(e, n, level)
        box(x, y, z - 0.3, 1.5, 0.6, 0.75, "lit_d4edge", 0.06)
    for q in range(16):
        x, y, z = at(515.8, -44 - q * 1.5, foot)
        box(x, y, z, 0.4, 1.3, 0.015, "lit_d4tactile")
    # Joints of the large slabs on the lower esplanade.
    for q in range(6):
        x, y, z = at(501.5 + q * 2.6, -60.5, foot)
        box(x, y, z, 32, 0.07, 0.015, "lit_d4edge")
    for q in range(13):
        x, y, z = at(508, -45 - q * 2.6, foot)
        box(x, y, z, 0.07, 14.6, 0.015, "lit_d4edge")
    x, y, z = at(512, -62, foot)
    box(x, y, z - 0.2, 0.5, 0.5, 0.9, "lit_d4concrete")
    export("plaza-democracia")


def hoop(f, u0, r0, u1, r1, v, mat, n=32):
    """Surface of revolution round a horizontal axis along the frame's outward direction."""
    bm = bmesh.new()
    rings = [[bm.verts.new(f(r * math.cos(t), v + r * math.sin(t), -u)) for t in around(n)] for u, r in ((u0, r0), (u1, r1))]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    new_object(bm, mat)


def esfera():
    """Stepped steel and glass sphere holding a pre-Columbian stone sphere, with the concrete gate to the museum behind it."""
    reset()
    s = Site("esfera")
    x, y = s.loc(547, -81)
    z = 0.4 - s.level
    f = wall_frame(x, y, 0)
    R, v, k = 3.9, z + 3.3, 9
    steps = [-3.5 + q * 0.68 for q in range(k + 1)]
    radius = [math.sqrt(R * R - u * u) for u in steps]
    for q in range(k):
        r = radius[q] if steps[q] < 0 else radius[q + 1]
        hoop(f, steps[q], r, steps[q] + 0.5, r, v, "lit_d4steel")
        after = radius[q + 1] if q + 2 <= k and steps[q + 1] < 0 else radius[min(q + 2, k)]
        hoop(f, steps[q] + 0.5, r, steps[q + 1], after, v, GLASS)
    # Glazed west end with a hub and spokes, the stone sphere showing in front of its dark interior.
    r = radius[0]
    disc(f, 0, v, r, -steps[0] - 0.02, 0.02, "roof_side", 28)
    for q in range(12):
        t = q * math.pi / 6
        limb([f(0.75 * math.cos(t), v + 0.75 * math.sin(t), -steps[0] + 0.05), f(r * math.cos(t), v + r * math.sin(t), -steps[0] + 0.05)], [0.04, 0.04], "lit_d4steel", 5)
    hoop(f, steps[0] - 0.12, 0.75, steps[0] + 0.05, 0.75, v, "lit_d4steel", 20)
    disc(f, 0, v, 0.6, -steps[0], 0.05, GLASS, 20)
    ball(f(0, z + 1.1, -steps[0] + 0.45), 0.62, "lit_basaltgrey", 1, 14)
    box(x, y, z - 0.3, 5, 6.6, 0.75, "lit_d4concrete", 0.05)
    # Gate and the entrance block against the museum wall.
    for d in (-1.7, 1.7):
        fbox(f, d, z, 0.45, 3.4, -5.2, 2.2, "lit_d4concrete")
    fbox(f, 0, z + 3.4, 3.85, 0.4, -5.2, 2.2, "lit_d4concrete")
    fbox(f, 0, z, 4.2, 3.9, -14, 4.2, "lit_d4concrete")
    fbox(f, 0, z, 2.6, 3, -9.78, 0.04, "roof_side")
    board(f, 0.9, z + 1.7, 0.9, 0.6, "Entrada", RED, WHITE, -9.72, 0.06)
    export("esfera")


def statue(p, h, turn, mat, robe=False):
    """Standing bronze figure with its arms at its sides."""
    k = h / 1.8
    f0 = wall_frame(p[0], p[1], turn)
    f = lambda a, b, o: f0(a * k, p[2] + b * k, o * k)
    if robe:
        lathe(*p, [(0.2 * k, 0), (0.24 * k, 0.3 * k), (0.15 * k, 0.95 * k), (0.2 * k, 1.35 * k), (0.07 * k, 1.5 * k)], mat, 10)
    else:
        for d in (-1, 1):
            limb([f(d * 0.13, 0.04, 0.02), f(d * 0.13, 0.5, 0.02), f(d * 0.12, 0.9, 0)], [0.115 * k, 0.12 * k, 0.14 * k], mat, 9)
            fbox(f, d * 0.13, 0, 0.13, 0.08, -0.08, 0.3, mat)
        lathe(p[0], p[1], p[2] + 0.72 * k, [(0.25 * k, 0), (0.26 * k, 0.12 * k), (0.225 * k, 0.32 * k), (0.25 * k, 0.55 * k), (0.23 * k, 0.7 * k), (0.12 * k, 0.8 * k), (0.07 * k, 0.86 * k)], mat, 16)
    for d in (-1, 1):
        limb([f(d * 0.22, 1.4, 0), f(d * 0.28, 1.13, -0.02), f(d * 0.27, 0.82, 0.07)], [0.1 * k, 0.085 * k, 0.05 * k], mat, 8)
    limb([f(0, 1.42, 0), f(0, 1.58, 0.01)], [0.09 * k, 0.065 * k], mat, 8)
    ball(f(0, 1.68, 0.02), 0.115 * k, mat, 1.18, 12)
    ball(f(0, 1.72, -0.02), 0.12 * k, mat, 1, 10)
    limb([f(0, 1.69, 0.12), f(0, 1.64, 0.155)], [0.012 * k, 0.022 * k], mat, 6)
    return f


def figueres():
    """Don Pepe, three metres tall, with the girl and the seated boy, on three white battered plinths in a flower bed."""
    reset()
    s = Site("figueres")
    f = wall_frame(0, 0, 0)
    fbox(f, 0, -0.3, 13, 0.65, -4.2, 4.6, "lit_d4concrete")
    fbox(f, 0, 0.35, 12.6, 0.06, -4, 4.2, "roof_d4bed")

    def plinth(u, w, o, d, h):
        ring = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
        bm = bmesh.new()
        low, high = ([bm.verts.new(f(u + a * m, b, o + c * m)) for a, c in ring] for m, b in ((1.28, 0.38), (1, 0.38 + h)))
        bm.faces.new(high)
        for i in range(4):
            bm.faces.new((low[i], low[(i + 1) % 4], high[(i + 1) % 4], high[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        new_object(bm, "lit_whitestone")
        return f(u, 0.38 + h, o)

    x, y, z = plinth(-3.6, 2.6, -1.8, 2, 1.3)
    statue((x, y, z), 3, 0, BRONZE)
    prism([(-0.65, 0.35), (0.65, 0.35), (0.65, 1.15), (-0.65, 1.15)], 0.05, "roof_iron", lambda a, b, o: f(-3.6 + a, 0.38 + b, -0.44 - (b - 0.35) * 0.215 + o))
    x, y, z = plinth(0, 2.4, -2.4, 1.6, 1)
    statue((x, y, z), 1.82, -20, BRONZE, True)
    x, y, z = plinth(3.4, 3, -1.6, 1.9, 0.8)
    g = wall_frame(x, y, 15)
    ball(g(0, z + 0.2, 0), 0.2, BRONZE, 0.9, 9)
    limb([g(0, z + 0.2, 0), g(0, z + 0.62, 0.06)], [0.17, 0.15], BRONZE, 9)
    ball(g(0, z + 0.84, 0.1), 0.12, BRONZE, 1.15, 10)
    for d in (-1, 1):
        limb([g(d * 0.1, z + 0.15, 0.05), g(d * 0.22, z + 0.48, 0.38), g(d * 0.2, z + 0.06, 0.62)], [0.09, 0.075, 0.05], BRONZE, 8)
        limb([g(d * 0.16, z + 0.6, 0.06), g(d * 0.4, z + 0.5, 0.2), g(d * 0.24, z + 0.5, 0.42)], [0.06, 0.05, 0.04], BRONZE, 8)
    for q in range(46):
        u, o = -6 + (q * 37 % 46) / 46 * 12, -3.8 + (q * 17 % 13) / 13 * 3.9
        if abs(u + 3.6) < 1.9 and abs(o + 1.8) < 1.5 or abs(u) < 1.8 and abs(o + 2.4) < 1.2 or abs(u - 3.4) < 2.1 and abs(o + 1.6) < 1.4:
            continue
        bush(*f(u, 0.42, o), 0.28 + q % 3 * 0.05, ("roof_d4green", "roof_d4lime", "roof_flower")[q % 3])
    export("figueres")


def lobo(l):
    """Taiwan association over El Lobo Estepario, on the corner of Calle 13."""
    f, w = l.f, l.w
    l.block(7.8, "lit_d4wolf")
    eave(l, 7.5, 0.35, 0.5, "lit_d4concrete")
    for g, n in faces(l, 0, 1, shortest=6):
        for u in spread(max(2, round(n / 3.4)), n):
            glazed(g, u, 4.8, 1.7, 1.8, 2, WHITE)
            glazed(g, u, 0.5, 2, 2.4, 2, "lit_d4wood")
        fbox(g, 0, 3.9, n, 0.18, 0, 0.2, WHITE)
    fbox(f, 0, 0, 1.4, 2.7, 0.09, 0.06, "roof_side")
    board(f, -w / 4, 3.05, 7, 0.8, "EL LOBO ESTEPARIO", "lit_d4wood", WHITE)
    board(f, w / 4, 3.05, 6, 0.8, "EL LOBO MESTIZO", "lit_d4wood", WHITE)
    board(f, 0, 4.1, 7.5, 0.6, "ASOCIACIÓN DE TAIWÁN", WHITE, RED)
    back(l, 1.3, 4.8)


def coopealianza(l):
    f, w = l.f, l.w
    l.block(7.6, WHITE)
    for g, n in faces(l, 0, -1, 1, shortest=6):
        glazed(g, 0, 4.3, n - 1.2, 2.3, max(3, round(n / 1.6)), "lit_d4concrete", 1)
        fbox(g, 0, 3.05, n + 0.1, 0.95, 0, 0.2, "lit_d4coop")
    glazed(f, -2, 0, w - 5.5, 2.95, 6, "lit_d4concrete")
    fbox(f, w / 2 - 1.5, 0, 1.9, 2.8, 0.02, 0.06, "roof_side")
    lettering(f, "COOPEALIANZA", 0, 3.27, 0.2, 0.68, WHITE)
    cooler(f, w / 2 - 1, 6.75)
    back(l, 1.3, 4.6)


def casa(l):
    """Nothing mapped: shuttered two-storey house."""
    f, w = l.f, l.w
    l.block(6.6, "lit_d4olive")
    l.gable(6.6, 1.5, "sheet_d4tile", 0.5)
    for u in spread(4, w):
        bars(f, u, 4, 1.4, 1.5)
        shutter(f, u, 0, w / 4 - 0.6, 2.5)
    fbox(f, 0, 3.2, w, 0.2, 0, 0.2, WHITE)
    for g, n in faces(l, 1, -1, shortest=8):
        for u in spread(5, n):
            bars(g, u, 4, 1.3, 1.4)
        fbox(g, 0, -1, n, 2, 0, 0.05, "lit_d4concrete")
    back(l, 1.3, 4)


def tierra(l):
    """Restaurante Nuestra Tierra: open rustic corner under a tiled eave on timber posts."""
    f, w = l.f, l.w
    l.block(4.6, "lit_d4sand")
    l.gable(4.6, 2, "sheet_d4tile", 0.7)
    for g, n in faces(l, 0, -1, shortest=5):
        awning(g, 0, 3.7, n, 1.7, "sheet_d4tile", 0.75)
        fbox(g, 0, 0, n - 0.6, 2.8, 0.02, 0.04, "roof_side")
        fbox(g, 0, 0, n - 0.6, 0.95, 0.06, 0.12, "lit_d4wood")
        for q in range(round(n / 2.6) + 1):
            u = (q / round(n / 2.6) - 0.5) * (n - 0.5)
            fbox(g, u, 0, 0.24, 3.6, 0.02, 0.24, "lit_d4wood")
        for q in range(round(n / 3)):
            x, y, z = g((q + 0.5) * 3 - n / 2, 2.35, 0.5)
            lathe(x, y, z, [(0.05, 0), (0.2, 0.05), (0.06, 0.3), (0.02, 0.5)], "glass_globe", 8)
    board(f, 0, 3.75, min(w - 1, 9), 0.8, "NUESTRA TIERRA", "lit_d4wood", "lit_p1gold", 0.05, 0.12)
    back(l, 1.3)


def sapore(l):
    f, w = l.f, l.w
    l.block(7.2, "lit_p1coral")
    eave(l, 6.9, 0.35, 0.4, WHITE)
    for u in spread(3, w):
        glazed(f, u, 4.2, 1.5, 1.8, 2, WHITE)
    glazed(f, -1.6, 0.6, w - 5.5, 2, 3, "lit_d4wood")
    fbox(f, w / 2 - 1.8, 0, 1.4, 2.6, 0.02, 0.06, "roof_side")
    awning(f, 0, 3, w - 0.6, 1.4, "sheet_p1green", 0.4)
    board(f, 0, 3.15, 6.5, 0.7, "SAPORE TRATTORIA", WHITE, "sheet_p1green")
    back(l, 1.3, 4.2)


def arias(l):
    f, w = l.f, l.w
    l.block(4.2, WHITE)
    l.gable(4.2, 1.2, "sheet_d4tile", 0.4)
    bars(f, -w / 4, 1, 1.6, 1.5)
    fbox(f, w / 4, 0, 1.1, 2.4, 0.02, 0.06, "lit_d4wood")
    board(f, 0, 2.95, w - 0.8, 0.55, "FUNDACIÓN ARIAS", "lit_d4blue", WHITE)


def build():
    plaza()
    esfera()
    figueres()
    for key, fronts in (("fila-av2e", (lobo, coopealianza, casa, tierra)), ("fila-av2f", (sapore, arias))):
        for lot, front in zip(lots(key), fronts, strict=True):
            front(lot)
        export(key)


if __name__ == "__main__":
    build()
