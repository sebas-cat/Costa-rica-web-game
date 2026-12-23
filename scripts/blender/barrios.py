"""Landmarks of Amon-Otoya, Escalante, La Sabana and the two historic schools: python scripts/blender/barrios.py

Same conventions as landmarks.py. Walls are raised from the mapped outlines in public/data/city.json, so run
scripts/build_city.py first. Facades follow photos; sides and backs nobody photographed are simplified.
"""
import json
import math
import re
from pathlib import Path

import bpy  # must come first: it provides bmesh
import bmesh

from landmarks import (COLORS, arch, around, box, column, dome, export, fbox, figure, hip_roof, lathe, lettering, new_object, pilaster,
                       prism, reset, spread, urn, wall_frame, window)

ROOT = Path(__file__).resolve().parents[2]
CITY = json.loads((ROOT / "public/data/city.json").read_text())["landmarks"]
FOOT = 7  # walls continue below sloping ground
COLORS.update({
    "lit_schoolyellow": 0xCDB07A, "lit_schooltrim": 0xDFC899, "lit_greystone": 0x827C71, "lit_greystonelight": 0x98928A, "sheet_teal": 0x3F8F7C, "roof_slab": 0xA9A69E,
    "lit_mustard": 0xCFAE66, "roof_patio": 0xC58E72, "lit_bluegrey": 0x64727A,
    "lit_straw": 0xE3CC8C, "lit_strawlight": 0xEFD890, "lit_paleyellow": 0xEBDDB2, "sheet_zinc": 0x9A9C98, "lit_basaltblock": 0x716F69,
    "lit_brick": 0xC59C82, "lit_brickdark": 0xB1846A, "roof_bluedoor": 0x3E7FA8, "roof_timber": 0x3A3430, "lit_cement": 0xB3AFA6,
    "lit_moorish": 0xE2C48C, "lit_moorishlight": 0xF0DDB0, "lit_rosestucco": 0xC6A48F, "roof_amber": 0x8A6A3A, "roof_lead": 0x55525A, "roof_rust": 0x8A4A2C,
    "lit_chalk": 0xF3F2EE, "lit_chalktrim": 0xFFFFFF, "roof_domered": 0x9A3C3C, "roof_darkglass": 0x23282B,
    "lit_slate": 0x6E6E6C, "lit_slatelight": 0x7D7D7A, "lit_slatedark": 0x626261, "roof_seam": 0x4A4A49, "roof_black": 0x222426, "lit_yellowframe": 0xE8C22E, "lit_timberlight": 0xC79C6B,
    "roof_smoke": 0x33475A, "lit_navy": 0x2B4A66, "roof_reddoor": 0xA33A2E,
    "lit_seatred": 0xB23330, "lit_seatwhite": 0xE6E6E4, "lit_seatblue": 0x2F4F94, "lit_roofwhite": 0xEDEEEE,
    "lit_butter": 0xF1E2B4, "lit_goldstone": 0xD2AC5E, "lit_goldlight": 0xE2C27A, "sheet_crimson": 0x93484A,
})


class Site:
    """Mapped outline of a landmark in the model's frame, taken from the facade line in landmarkModels.ts."""

    def __init__(self, key):
        models = (ROOT / "src/world/landmarkModels.ts").read_text()
        quoted = re.escape(key)
        a, b, c, d = map(float, re.search(rf"^  '?{quoted}'?: \{{ facade: \[\[(\S+), (\S+)\], \[(\S+), (\S+)\]\]", models, re.M).groups())
        self.w = math.hypot(c - a, d - b)
        ux, uy = (c - a) / self.w, (d - b) / self.w
        mx, my = (a + c) / 2, (b + d) / 2
        rings = CITY[key][0]
        self.rings = [[((x - mx) * ux + (y - my) * uy, -(x - mx) * uy + (y - my) * ux) for x, y in zip((v / 10 for v in r[::2]), (v / 10 for v in r[1::2]))] for r in rings]

    def block(self, top, mat, base=-FOOT):
        """Solid with the outline's courtyards left open."""
        bm = bmesh.new()
        edges = []
        for ring in self.rings:
            vs = [bm.verts.new((x, y, base)) for x, y in ring]
            edges += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        faces = [f for f in bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True)["geom"] if isinstance(f, bmesh.types.BMFace)]
        up = bmesh.ops.extrude_face_region(bm, geom=faces)["geom"]
        bmesh.ops.translate(bm, verts=[v for v in up if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, top - base))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return new_object(bm, mat)

    def walls(self, shortest=5.0, ring=None):
        """(frame, length, middle) for each outline edge, seen from outside (or from inside a courtyard)."""
        for k, r in enumerate(self.rings):
            if ring is not None and k != ring:
                continue
            for i, (ax, ay) in enumerate(r):
                bx, by = r[(i + 1) % len(r)]
                n = math.hypot(bx - ax, by - ay)
                if n >= shortest:
                    mid = ((ax + bx) / 2, (ay + by) / 2)
                    yield wall_frame(*mid, math.degrees(math.atan2(by - ay, bx - ax))), n, mid


def courses(f, length, v0, v1, h, mat, out=0.1, skip=()):
    """Stone blocks in staggered rows. skip: (centre, half width) gaps for doors and windows."""
    for k in range(int((v1 - v0) / h)):
        n = max(1, round(length / 1.3))
        for i in range(n):
            u = (i + 0.5 + (0.25 if k % 2 else -0.25)) * length / n - length / 2
            if abs(u) < length / 2 - 0.5 and not any(abs(u - c) < hw + 0.45 for c, hw in skip):
                fbox(f, u, v0 + k * h, length / n - 0.08, h - 0.07, 0, out, mat)


def quoins(f, u, v0, v1, mat):
    for k in range(int((v1 - v0) / 0.55)):
        fbox(f, u, v0 + k * 0.55, 1.15 if k % 2 else 0.8, 0.5, 0, 0.14, mat)


def fence(x0, x1, y, h, mat="roof_iron", step=0.3):
    for i in range(int((x1 - x0) / step) + 1):
        box(x0 + i * step, y, 0.6, 0.035, 0.035, h, mat)
    for z in (0.8, h + 0.35):
        box((x0 + x1) / 2, y, z, x1 - x0, 0.05, 0.06, mat)


def flag(x, y, h=9):
    lathe(x, y, 0, [(0.07, 0), (0.04, h)], "lit_white", 8)
    z = h - 0.1
    for t, mat in ((0.28, "roof_blue"), (0.28, "roof_white"), (0.56, "roof_flagred"), (0.28, "roof_white"), (0.28, "roof_blue")):
        z -= t
        box(x + 1.35, y, z, 2.6, 0.04, t, mat)


def disc(f, u, v, r, out, depth, mat, n=20):
    prism([(r * math.cos(t), r * math.sin(t)) for t in around(n)], depth, mat, lambda a, b, o: f(u + a, v + b, out + o))


def senoritas():
    """Two wings and a recessed centre behind a railed garden, dark stone trim, teal roofs; yellow arcaded courtyard with fountain."""
    reset()
    s = Site("senoritas")
    M, L, G = "lit_schoolyellow", "lit_schooltrim", "lit_greystone"
    # Everything behind the front range, simplified to a rectangle around the mapped courtyard.
    far = max(y for _, y in s.rings[0]) - 3
    s.rings = [[(-s.w / 2, 12), (s.w / 2, 12), (s.w / 2, far), (-s.w / 2, far)], s.rings[1]]
    s.block(8.6, "lit_mustard")
    s.block(8.62, "roof_slab", 8.5)
    w = s.w
    wing, deep, back = (w - 34) / 2, 14, 5
    for x, bw, y in ((-w / 2 + wing / 2, wing, 0), (w / 2 - wing / 2, wing, 0), (0, 34.4, back)):
        box(x, y + deep / 2, -FOOT, bw, deep, 12.4 + FOOT, M)
        for z, h, out, mat in ((-FOOT, FOOT + 1.2, 0.2, G), (5.9, 0.35, 0.25, G), (6.25, 0.2, 0.12, L), (11.5, 0.3, 0.2, L), (11.8, 0.55, 0.55, G)):
            box(x, y + deep / 2, z, bw + out * 2, deep + out * 2, h, mat, 0.03)
        hip_roof(x, y + deep / 2, 12.35, bw + 1.6, deep + 1.6, 2.9, "sheet_teal")

    def opening(f, u, crown):
        """Stone-framed windows, one per floor."""
        window(f, u, 1.7, 1.5, 2.9, G, arched=False, hood=crown)
        window(f, u, 7.2, 1.5, 2.9, G, arched=False)
        fbox(f, u, 10.35, 2.4, 0.25, 0, 0.35, G)

    for sx in (-1, 1):
        mid = sx * (w / 2 - wing / 2)
        front = wall_frame(mid, 0, 0)
        for i, u in enumerate(spread(5, wing - 3)):
            opening(front, u, i % 2 == 0)
        for u in (-wing / 2 + 0.6, wing / 2 - 0.6):
            quoins(front, u, 1.3, 11.4, G)
        outer = wall_frame(sx * w / 2, deep / 2, 90 if sx > 0 else 270)
        for u in spread(3, deep):
            opening(outer, u, True)
        inner = wall_frame(sx * 17, back / 2, 270 if sx > 0 else 90)
        opening(inner, 0, True)
    c = wall_frame(0, back, 0)
    for u in (-13.5, -9.6, 9.6, 13.5):
        opening(c, u, True)
    for u in (-4.6, 0, 4.6):
        window(c, u, 7, 2.1, 3.6, G)
        prism([(1.35 * math.cos(t), 1.35 * math.sin(t)) for t in (math.pi * i / 12 for i in range(13))], 0.12, L, lambda a, b, o: c(u + a, 9.6 + b, o))
        fbox(c, u, 6.3, 3.2, 0.12, 0, 0.7, G)
        for i in range(8):
            x, y, _ = c(u + (i - 3.5) * 0.38, 0, 0.55)
            lathe(x, y, 6.42, [(0.07, 0), (0.12, 0.25), (0.06, 0.5), (0.1, 0.72)], G, 6)
        fbox(c, u, 7.12, 3.2, 0.12, 0.4, 0.3, G)
        if u:
            window(c, u, 1.7, 2, 3.5, G)
    prism(arch(2.2, 4.6), 0.3, G, lambda a, b, o: c(a, 0.6 + b, o))
    prism(arch(1.6, 4.1), 0.34, "roof_side", lambda a, b, o: c(a, 0.6 + b, o))
    for u in (-6.9, -2.3, 2.3, 6.9):
        for v, h in ((1.2, 4.6), (6.4, 5)):
            pilaster(c, u, v, 0.7, h, L)
    disc(c, 0, 6.75, 0.62, 0.72, 0.1, "roof_blue")
    disc(c, 0, 6.75, 0.5, 0.78, 0.08, "lit_white")
    lathe(0, back - 0.8, 7.2, [(0.05, 0), (0.03, 5.2)], "roof_dark", 6)
    for i, mat in enumerate(("roof_blue", "roof_white", "roof_flagred", "roof_white", "roof_blue")):
        box(0.1 + i * 0.13, back - 0.85, 9.6, 0.13, 0.12, 1.9, mat)
    # Railed garden between the wings.
    for sx in (-1, 1):
        box(sx * 9.6, 0.2, -FOOT, 14, 0.5, FOOT + 1.1, L)
        box(sx * 9.6, 0.2, 0.25, 12.8, 0.6, 0.6, G)
        fence(sx * 9.6 - 6.8, sx * 9.6 + 6.8, 0.2, 2.6)
        for u in (3, 9.6, 16.2):
            box(sx * u, 0.2, -FOOT, 0.8, 0.8, FOOT + 1.7, L, 0.04)
            urn(sx * u, 0.2, 1.7, L, 0.6)
    for i in range(4):
        box(0, 2.6 - i * 0.02, -FOOT, 5 - i * 0.3, 5 - i * 0.7, FOOT + (i + 1) * 0.16, G)
    # Outer walls behind the front, then the courtyard: arcade, stair and star fountain.
    for f, n, (x, y) in s.walls(9, 0):
        if y > 13:
            for u in spread(max(2, int(n / 4)), n - 1.5):
                window(f, u, 4.2, 1.5, 2.8, G)
    for f, n, _ in s.walls(5, 1):
        fbox(f, 0, 0, n, 2.4, 0, 0.1, "lit_bluegrey")
        k = max(2, int(n / 3.4))
        for u in spread(k, n - 0.8):
            prism(arch(2, 3.6), 0.05, "roof_side", lambda a, b, o: f(u + a, 3.3 + b, o))
            fbox(f, u, 3.3, 2, 0.9, 0.05, 0.05, "roof_iron")
    xs, ys = [p[0] for p in s.rings[1]], [p[1] for p in s.rings[1]]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    prism([(x + (cx - x) * 0.02, y + (cy - y) * 0.02) for x, y in s.rings[1]], 0.06, "lit_white", lambda x, y, o: (x, y, o + 0.02))
    prism([(x + (cx - x) * 0.22, y + (cy - y) * 0.22) for x, y in s.rings[1]], 0.03, "roof_patio", lambda x, y, o: (x, y, o + 0.08))
    for q, h, mat in ((2.6, 0.25, "roof_dark"), (2.2, 0.3, "roof_hedge")):
        prism([((q if i % 2 else q * 0.72) * math.cos(t), (q if i % 2 else q * 0.72) * math.sin(t)) for i, t in enumerate(around(16))], h, mat, lambda x, y, o: (cx + x, cy + y, 0.1 + o))
    lathe(cx, cy, 0.3, [(0.5, 0), (0.25, 0.4), (0.22, 1.1), (1.2, 1.45), (1.25, 1.6), (0.2, 1.62), (0.14, 2.1), (0.55, 2.35), (0.1, 2.4), (0.08, 3)], "lit_white", 18)
    export("senoritas")


def liceo_block(key, portal):
    reset()
    s = Site(key)
    U, G = ("lit_straw" if key == "liceo" else "lit_paleyellow"), "lit_basaltblock"
    s.block(10.8, U)
    s.block(10.95, "lit_white", 10.55)
    s.block(11, "sheet_zinc", 10.95)
    for f, n, (x, y) in s.walls(5):
        street = y < 0.6
        k = max(1, int(n / 4.2))
        us = [u for u in spread(k, n) if not (portal and street and abs(u) < 3.2)]
        door = [(0, 1.9)] if portal and street else []
        stone = "lit_greystonelight" if portal else G
        if street:
            courses(f, n, 0.1, 4.9, 0.6, stone, 0.12, [(u, 0.75) for u in us] + door)
        else:  # plain courses are enough away from the front
            for i in range(8):
                fbox(f, 0, 0.1 + i * 0.6, n - 0.2, 0.53, 0, 0.1, stone)
        fbox(f, 0, -FOOT, n, FOOT + 0.6, 0, 0.16, G)
        fbox(f, 0, 4.95, n, 0.3, 0, 0.22, U)
        for u in us:
            window(f, u, 1.4, 1.2, 2.7, G)
            window(f, u, 6.4, 1.25, 2.7, U)
        for u in [(i / k - 0.5) * n for i in range(0, k + 1, 2)]:
            fbox(f, max(min(u, n / 2 - 0.35), -n / 2 + 0.35), 5.2, 0.7, 5.3, 0, 0.14, "lit_strawlight" if portal else "lit_white")
        for z, h, out in ((10.3, 0.3, 0.25), (10.6, 0.25, 0.55)):
            fbox(f, 0, z, n + out, h, 0, out, "lit_strawlight" if portal else "lit_white")
        if not (portal and street):
            continue
        # Banded stone portal, balcony and large arched window.
        for i in range(9):
            t0, t1 = math.pi * i / 9 + 0.02, math.pi * (i + 1) / 9 - 0.02
            prism([(1.35 * math.cos(t0), 1.35 * math.sin(t0)), (2.5 * math.cos(t0), 2.5 * math.sin(t0)), (2.5 * math.cos(t1), 2.5 * math.sin(t1)), (1.35 * math.cos(t1), 1.35 * math.sin(t1))],
                  0.35, G if i % 2 else "lit_greystonelight", lambda a, b, o: f(a, 2.9 + b, o))
        for sx in (-1, 1):
            for i in range(5):
                fbox(f, sx * 1.95, i * 0.58, 1.15, 0.54, 0, 0.35, "lit_greystonelight" if i % 2 else G)
        prism(arch(2.6, 4.2), 0.1, "roof_side", lambda a, b, o: f(a, b, o))
        fbox(f, 0, 5.4, 5, 0.3, 0, 1.3, "lit_strawlight", 0.05)
        for u in (-2.3, 0, 2.3):
            fbox(f, u, 5.7, 0.35, 1.2, 0.9, 0.35, "lit_strawlight", 0.03)
            fbox(f, u, 4.7, 0.35, 0.7, 0, 0.9, "lit_strawlight", 0.05)
        for i in range(12):
            disc(f, (i - 5.5) * 0.36, 6.2, 0.15, 1.05, 0.1, "lit_strawlight", 8)
        for z in (5.75, 6.55):
            fbox(f, 0, z, 4.8, 0.14, 1, 0.2, "lit_strawlight")
        window(f, 0, 6.8, 2.7, 3, U)
        # Street railing with yellow posts, open gate, flags.
        for sx in (-1, 1):
            x0, x1 = sorted((sx * 3, sx * n / 2))
            box((x0 + x1) / 2, -6, -FOOT, x1 - x0, 0.4, FOOT + 0.6, "lit_straw")
            fence(x0, x1, -6, 1.9)
            for q in (3, 3 + (n / 2 - 3) / 2, n / 2):
                box(sx * q, -6, -FOOT, 0.7, 0.7, FOOT + 2.9, "lit_straw", 0.05)
                urn(sx * q, -6, 2.9, "lit_strawlight", 0.7)
        flag(4.4, -3.5)
        flag(6.6, -3.5, 8)
    export(key)


def liceo():
    liceo_block("liceo", True)


def liceo_este():
    liceo_block("liceo-este", False)


def moro():
    """Castillo del Moro, 1930s: corner bay of arched lattice windows, horseshoe arches, stepped battlements, dark dome."""
    reset()
    s = Site("moro")
    M, L, R = "lit_moorish", "lit_moorishlight", "lit_rosestucco"
    s.block(3.4, R)
    s.block(9.4, M, 3.4)
    s.block(3.7, L, 3.35)
    s.block(9.5, "roof_slab", 9.4)
    w = s.w
    for f, n, (x, y) in s.walls(8, 0):
        # Bracketed frieze and battlements.
        fbox(f, 0, 8.5, n, 0.25, 0, 0.35, L)
        fbox(f, 0, 9.2, n, 0.5, 0, 0.5, L)
        for u in spread(int(n / 0.8), n):
            prism([(-0.22, 0), (0.22, 0), (0.22, 0.45), (0, 0.72), (-0.22, 0.45)][::1], 0.4, L, lambda a, b, o: f(u + a, 8.72 + b * 0.7, o))
            fbox(f, u, 9.7, 0.5, 0.55, -0.1, 0.4, M)
            fbox(f, u, 10.25, 0.24, 0.3, -0.1, 0.4, L)
        for i, u in enumerate(spread(3, n - 2)):
            fbox(f, u, 4.2, 2.4, 3.6, 0, 0.12, L)
            for o in (-0.55, 0.55):
                window(f, u + o, 4.5, 0.9, 2.9, L, mullion=True) if i != 1 else fbox(f, u + o, 4.5, 0.95, 2.9, 0.12, 0.06, "roof_amber")
                fbox(f, u + o, 4.5, 0.05, 2.7, 0.24, 0.05, L)
                for k in (0.7, 1.4, 2.1):
                    fbox(f, u + o, 4.5 + k, 0.9, 0.05, 0.24, 0.05, L)
            fbox(f, u, 3.9, 2.8, 0.25, 0, 0.5, L)
            fbox(f, u, 1, 1.4, 1.4, 0, 0.12, L)
            fbox(f, u, 1.1, 1.15, 1.2, 0.12, 0.04, "roof_iron")
    # Bay at the corner where both streets meet.
    bx, by, r = w / 2 - 0.3, 0.7, 2.6
    lathe(bx, by, -FOOT, [(r - 0.3, 0), (r - 0.3, FOOT + 3)], R, 8)
    lathe(bx, by, 3, [(r - 0.4, 0), (r + 0.3, 0.7), (r + 0.3, 1.1)], L, 8)
    lathe(bx, by, 4.1, [(r, 0), (r, 4)], M, 8)
    for t in around(8, math.pi / 8):
        g = wall_frame(bx + r * 0.924 * math.cos(t), by + r * 0.924 * math.sin(t), math.degrees(t) + 90)
        prism(arch(1.6, 3.2), 0.1, L, lambda a, b, o: g(a, 4.4 + b, o))
        prism(arch(1.35, 3), 0.14, "roof_amber", lambda a, b, o: g(a, 4.5 + b, o))
        for k in range(1, 7):
            fbox(g, 0, 4.5 + k * 0.4, 1.2, 0.04, 0.14, 0.04, L)
        for k in (-0.4, -0.13, 0.13, 0.4):
            fbox(g, k, 4.5, 0.04, 2.4, 0.14, 0.04, L)
    lathe(bx, by, 8.1, [(r + 0.55, 0), (r + 0.55, 0.15), (r - 0.4, 0.95)], "roof_rust", 8)
    # Rear tower, dome room and roof pavilion.
    d = max(y for _, y in s.rings[0])
    tx, ty = w / 2 - 3.2, d - 3.2
    box(tx, ty, 9, 5.6, 5.6, 4.6, M)
    for z, out in ((9.4, 0.12), (13, 0.35), (13.5, 0.2)):
        box(tx, ty, z, 5.6 + out * 2, 5.6 + out * 2, 0.4, L, 0.04)
    for ox, oy, turn in ((0, -2.8, 0), (2.8, 0, 90), (0, 2.8, 180), (-2.8, 0, 270)):
        g = wall_frame(tx + ox, ty + oy, turn)
        for u in (-0.6, 0.6):
            window(g, u, 10.4, 0.8, 1.9, L, mullion=False)
        for u in spread(6, 5.6):
            fbox(g, u, 13.9, 0.5, 0.5, -0.4, 0.45, M)
            fbox(g, u, 14.4, 0.24, 0.28, -0.4, 0.45, L)
    dx, dy = -w / 2 + 4, 4.6
    lathe(dx, dy, 9.4, [(3.1, 0), (3.1, 2.3), (3.3, 2.4), (3.3, 2.7)], M, 8)
    for t in around(16):
        g = wall_frame(dx + 2.95 * math.cos(t), dy + 2.95 * math.sin(t), math.degrees(t) + 90)
        window(g, 0, 10, 0.55, 1.3, L, mullion=False)
    lathe(dx, dy, 12.1, [(2.8 * math.cos(q), 2.3 * math.sin(q)) for q in (math.pi / 2 * i / 7 * 0.97 for i in range(8))], "roof_lead", flutes=16)
    lathe(dx, dy, 14.3, [(0.12, 0), (0.22, 0.25), (0.05, 0.5), (0.03, 1.3)], "roof_dark", 8)
    # Garden wall with a horseshoe gate.
    box(-w / 2 - 6.5, 0.3, -FOOT, 13, 0.4, FOOT + 2.2, M)
    box(-w / 2 - 6.5, 0.3, 2.2, 13.2, 0.6, 0.2, L)
    g = wall_frame(-w / 2 - 2.4, 0.1, 0)
    prism(arch(2, 3), 0.15, L, lambda a, b, o: g(a, b, o))
    prism(arch(1.5, 2.6), 0.2, "roof_rust", lambda a, b, o: g(a, b, o))
    export("moro")


def amarilla():
    """Casa Amarilla: low butter-yellow house, crimson hipped roof, carved gold-stone portal, wide steps behind a railing."""
    reset()
    s = Site("amarilla")
    M, W, G, L = "lit_butter", "lit_white", "lit_goldstone", "lit_goldlight"
    s.block(6.6, M)
    s.block(6.9, W, 6.45)
    xs, ys = [p[0] for p in s.rings[0]], [p[1] for p in s.rings[0]]
    front = [y for x, y in s.rings[0] if y < 25]
    hip_roof(0, max(front) / 2, 6.85, s.w + 2, max(front) + 2, 3.4, "sheet_crimson")
    if max(ys) > max(front) + 4:
        hip_roof((min(xs) + max(xs)) / 2, (max(front) + max(ys)) / 2, 6.85, (max(xs) - min(xs)) * 0.9, max(ys) - max(front) + 2, 3, "sheet_crimson")
    for f, n, (x, y) in s.walls(5, 0):
        fbox(f, 0, -FOOT, n, FOOT + 0.7, 0, 0.12, "lit_cement")
        for u in [u for u in spread(max(2, int(n / 4.2)), n) if not (y < 1 and abs(u) < 3)]:
            window(f, u, 1.3, 1.5, 3.2, W, arched=False)
            fbox(f, u, 4.75, 2.3, 0.35, 0, 0.3, W, 0.04)
        for u in (-n / 2 + 0.3, n / 2 - 0.3):
            fbox(f, u, 0.7, 0.6, 5.8, 0, 0.1, W)
    c = wall_frame(0, 0, 0)
    fbox(c, 0, 0, 6.2, 6.8, 0, 0.6, G, 0.05)
    prism(arch(2.8, 4.7), 0.75, L, lambda a, b, o: c(a, b, o))
    prism(arch(2.2, 4.3), 0.8, "roof_side", lambda a, b, o: c(a, b, o))
    for u in (-2.5, -1.85, 1.85, 2.5):
        x, y, _ = c(u, 0, 0.95)
        fbox(c, u, 0, 0.6, 1, 0.5, 0.8, L, 0.04)
        column(x, y, 1, 0.2, 4.2, L, 7)
    fbox(c, 0, 5.2, 6.6, 0.5, 0, 1.3, L, 0.06)
    prism([(-3.1, 0), (3.1, 0), (3.1, 0.9), (2.3, 1.2), (1.9, 2.3), (0.9, 2.7), (0, 3.4), (-0.9, 2.7), (-1.9, 2.3), (-2.3, 1.2), (-3.1, 0.9)], 0.9, G, lambda a, b, o: c(a, 5.7 + b, o - 0.1), 0.06)
    disc(c, 0, 7.4, 0.8, 0.8, 0.2, L)
    for sx in (-1, 1):
        for k, (q, v, r) in enumerate(((1.3, 6.5, 0.4), (1.9, 7.3, 0.35), (1.1, 8.2, 0.3), (2.5, 6.3, 0.3))):
            disc(c, sx * q, v, r, 0.8, 0.12 + 0.04 * (k % 2), L, 10)
        x, y, _ = c(sx * 2.8, 0, 0.5)
        urn(x, y, 6.6, L, 0.9)
    urn(*c(0, 0, 0.4)[:2], 9, L, 0.8)
    for i in range(7):
        box(0, -4 - (6 - i) * 0.45, -FOOT, 12.4, 5.4, FOOT - 1.2 + i * 0.2, "lit_marble")
    for sx in (-1, 1):
        for q in (2.2, 6.6):
            box(sx * q, -6.4, -FOOT, 0.7, 0.7, FOOT + 1.8, M, 0.05)
        x0, x1 = sorted((sx * 7.2, sx * (s.w / 2 + 6)))
        box((x0 + x1) / 2, -9.4, -FOOT, x1 - x0, 0.45, FOOT + 0.4, M)
        fence(x0, x1, -9.4, 1.5)
        for q in (7.2, s.w / 2 + 6):
            box(sx * q, -9.4, -FOOT, 1.1, 1.1, FOOT + 2.4, M, 0.06)
        dome(sx * 5, -2, 0, 0.8, 1.2, "roof_hedge", 10, 4)
    flag(-6.8, -1.6, 10)
    export("amarilla")


def teresita():
    """Santa Teresita: white temple front with clock, low side wings, columned porch, saint on the gable, red dome over the crossing."""
    reset()
    s = Site("teresita")
    M, L = "lit_chalk", "lit_chalktrim"
    s.block(9, M)
    s.block(1.3, "lit_cement", -FOOT)
    for f, n, (x, y) in s.walls(5, 0):
        for z, h, out in ((0, 1.2, 0.18), (7.7, 0.3, 0.2), (8.4, 0.3, 0.35), (8.7, 0.35, 0.75)):
            fbox(f, 0, z, n + out, h, 0, out, "lit_cement" if z == 0 else L)
        if y < 1.5:
            continue
        k = max(1, int(n / 5.2))
        for u in spread(k, n):
            window(f, u, 2.6, 1.6, 3.2, L, arched=False, hood=True)
        for i in range(k + 1):
            pilaster(f, max(min((i / k - 0.5) * n, n / 2 - 0.5), -n / 2 + 0.5), 1.4, 0.8, 6.3, L)
    w = 19
    c = wall_frame(0, 0, 0)
    for u in (-5.9, 5.9):
        window(c, u, 2.6, 1.8, 3.2, L, arched=False, hood=True)
    for u in (-9, -3.6, 3.6, 9):
        pilaster(c, u, 1.4, 1, 6.3, L)
    # Upper temple front with sloping shoulders.
    box(0, 2.4, 9, 10.4, 4.8, 5.6, M)
    for sx in (-1, 1):
        prism([(sx * 5.2, 0), (sx * 9.4, 0), (sx * 9.4, 0.7), (sx * 5.2, 3)], 1, M, lambda a, b, o: c(a, 9 + b, o - 1.2))
        prism([(sx * 5.2, 3), (sx * 9.6, 0.65), (sx * 9.6, 0.95), (sx * 5.2, 3.35)], 1.4, L, lambda a, b, o: c(a, 9 + b, o - 1.4))
        fbox(c, sx * 2.9, 10.3, 1.3, 2, 0, 0.08, L)
        fbox(c, sx * 2.9, 10.45, 1, 1.7, 0.08, 0.05, "roof_darkglass")
        for q in (4.8, 1.6):
            pilaster(c, sx * q, 9.3, 0.6, 4.6, L)
    disc(c, 0, 11.4, 1.35, 0, 0.2, L, 28)
    disc(c, 0, 11.4, 1.1, 0.2, 0.05, "roof_darkglass", 28)
    disc(c, 0, 11.4, 0.55, 0.25, 0.05, L)
    for t in around(12):
        fbox(c, 0.85 * math.cos(t), 11.33 + 0.85 * math.sin(t), 0.14, 0.14, 0.25, 0.04, L)
    for z, out in ((14, 0.25), (14.4, 0.6)):
        box(0, 2.4, z, 10.4 + out * 2, 4.8 + out * 2, 0.35, L, 0.04)
    prism([(-5.4, 0), (5.4, 0), (0, 2.5)], 4.8, M, lambda a, b, o: c(a, 14.7 + b, o - 4.8))
    for sx in (-1, 1):
        prism([(sx * 6, 0), (0, 2.75), (0, 3.1), (sx * 6, 0.35)], 5.6, L, lambda a, b, o: c(a, 14.65 + b, o - 5.1))
    box(0, 0.4, 17.4, 0.9, 0.9, 0.7, L)
    figure(0, 0.4, 18.1, 3, "lit_marble")
    # Porch.
    for i in range(5):
        box(0, -1.9 - (4 - i) * 0.17, -FOOT if i == 0 else i * 0.17, 8 - i * 0.35, 4.6 - i * 0.34, (FOOT + 0.17) if i == 0 else 0.17, "lit_marble")
    for u in (-2.9, -2.2, 2.2, 2.9):
        for y in (-3.2, -0.6):
            column(u, y, 0.85, 0.22, 4.3, L, 7)
    box(0, -1.8, 5.15, 7.4, 3.8, 0.6, L, 0.05)
    for i in range(18):
        lathe((i - 8.5) * 0.38, -3.5, 5.75, [(0.07, 0), (0.12, 0.25), (0.06, 0.5), (0.1, 0.72)], L, 7)
    box(0, -3.5, 6.47, 7, 0.24, 0.13, L)
    prism(arch(2.4, 3.9), 0.1, "roof_brown", lambda a, b, o: c(a, 0.85 + b, o))
    prism([(-3.2, 0), (3.2, 0), (0, 1.4)], 0.5, L, lambda a, b, o: c(a, 9 + b * 0.9, o))
    # Nave, transept roofs, dome.
    ys = [p[1] for p in s.rings[0]]
    end = max(ys)
    box(0, end / 2 + 2, 9, 10, end - 6, 2.4, M)
    hip_roof(0, end / 2 + 2, 11.4, 11, end - 5, 2.4, "sheet_crimson")
    cy = end - 13
    hip_roof(0, cy, 9.05, 26, 11, 2.6, "sheet_crimson")
    lathe(0, cy, 11, [(5, 0), (5, 1.8), (5.3, 1.9), (5.3, 2.2), (4.7, 2.3), (4.7, 5.2), (5.2, 5.4), (5.2, 5.8)], M, 32)
    for t in around(12):
        g = wall_frame(4.65 * math.cos(t), cy + 4.65 * math.sin(t), math.degrees(t) + 90)
        window(g, 0, 13.7, 0.95, 1.9, L, mullion=False)
    lathe(0, cy, 16.8, [(4.9 * math.cos(q), 5.4 * math.sin(q)) for q in (math.pi / 2 * i / 9 * 0.95 for i in range(10))], "roof_domered", flutes=20)
    lathe(0, cy, 22, [(0.95, 0), (0.95, 0.3), (0.7, 0.35), (0.7, 1.7), (1, 1.8), (0.1, 3), (0.05, 3.4)], L, 14)
    box(0, cy, 25.2, 0.08, 0.08, 1.3, "roof_dark")
    box(0, cy, 25.9, 0.7, 0.08, 0.08, "roof_dark")
    # Garden railing.
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 2.4, sx * 12))
        box((x0 + x1) / 2, -12, -FOOT, x1 - x0, 0.35, FOOT + 0.6, "lit_cement")
        fence(x0, x1, -12, 2)
        dome(sx * 6, -6, 0, 1.2, 2, "roof_hedge", 12, 5)
    export("teresita")


def aduana():
    """Antigua Aduana, 1890s: long brick warehouses, blind arches with round windows, blue doors, deep timber eaves."""
    reset()
    s = Site("aduana")
    B, D = "lit_brick", "lit_brickdark"
    s.block(7.2, B)
    s.block(1.1, "lit_cement", -FOOT)
    s.block(7.6, "sheet_zinc", 7.2)
    for f, n, _ in s.walls(4.5, 0):
        fbox(f, 0, 0, n, 1.05, 0, 0.12, "lit_cement")
        k = max(1, round(n / 5.6))
        bay = n / k
        for i, u in enumerate(spread(k, n)):
            # Blind arch: raised piers and ring, sunken panel with a round window over a door.
            for sx in (-1, 1):
                fbox(f, u + sx * (bay / 2 - 0.4), 1.05, 0.8, 5.6, 0, 0.18, D)
            r = bay / 2 - 0.8
            if r > 1:
                for j in range(6):
                    t0, t1 = math.pi * j / 6, math.pi * (j + 1) / 6
                    prism([(r * math.cos(t0), 0.75 * r * math.sin(t0)), ((r + 0.45) * math.cos(t0), 0.75 * (r + 0.45) * math.sin(t0)), ((r + 0.45) * math.cos(t1), 0.75 * (r + 0.45) * math.sin(t1)), (r * math.cos(t1), 0.75 * r * math.sin(t1))],
                          0.18, D, lambda a, b, o: f(u + a, 4.4 + b, o))
            # Tall oval window with leaded panes in a stone ring.
            oval = lambda rx, ry, n=14: [(rx * math.cos(t), ry * math.sin(t)) for t in around(n)]
            prism(oval(0.72, 0.98), 0.14, "lit_cement", lambda a, b, o: f(u + a, 5.05 + b, o))
            prism(oval(0.56, 0.8), 0.18, "glass_pane", lambda a, b, o: f(u + a, 5.05 + b, o))
            fbox(f, u, 4.28, 0.05, 1.54, 0.18, 0.03, "roof_timber")
            for v in (4.75, 5.3):
                fbox(f, u, v, 1.02, 0.05, 0.18, 0.03, "roof_timber")
            prism(arch(2.2, 3.7), 0.1, D, lambda a, b, o: f(u + a, b, o))
            prism(arch(1.8, 3.4), 0.14, "roof_side", lambda a, b, o: f(u + a, 0.05 + b, o))
            if i % 3:
                fbox(f, u + 0.42 * (-1) ** i, 0.05, 0.85, 2.5, 0.14, 0.08, "roof_bluedoor")
        # Eaves on timber brackets.
        fbox(f, 0, 7.15, n + 2.4, 0.16, -0.2, 1.9, "roof_timber")
        fbox(f, 0, 7.3, n + 2.6, 0.12, -0.4, 2.2, "sheet_zinc")
        for i in range(k + 1):
            u = max(min((i / k - 0.5) * n, n / 2 - 0.2), -n / 2 + 0.2)
            # Iron bracket: wall post, curved strut with a scroll, and a downpipe on every second pier.
            fbox(f, u, 5.5, 0.12, 1.65, 0.18, 0.1, "roof_timber")
            for j in range(5):
                q = lambda t, r: (1.75 - r * math.cos(t), 5.6 + r * math.sin(t))
                t0, t1 = math.pi / 2 * j / 5, math.pi / 2 * (j + 1) / 5
                prism([q(t0, 1.55), q(t1, 1.55), q(t1, 1.43), q(t0, 1.43)], 0.1, "roof_timber", lambda a, b, o: f(u - 0.05 + o, b, a))
            for t in around(7):
                fbox(f, u, 6.62 + 0.26 * math.sin(t), 0.08, 0.1, 0.62 + 0.26 * math.cos(t), 0.1, "roof_timber")
            if i % 2:
                fbox(f, u + 0.3, 0, 0.12, 7, 0.2, 0.12, "roof_timber")
    # Courtyard: clipped hedges and flowers in low stone beds that double as benches.
    for y, xs in ((29, (-58, -40, -22, -4)), (41, (-58, -40))):
        for x in xs:
            box(x, y, -FOOT, 13, 4.6, FOOT + 0.5, "lit_cement")
            box(x, y, 0.5, 13.5, 5.1, 0.14, "lit_greystone", 0.05)
            box(x, y, 0.6, 12.4, 3.9, 0.05, "roof_hedge")
            for sy in (-1, 1):
                box(x, y + sy * 1.65, 0.6, 12.2, 0.7, 0.85, "roof_hedge", 0.12)
            for k in range(9):
                dome(x - 5.2 + k * 1.3, y + ((k * 7) % 5 - 2) * 0.35, 0.6, 0.45, 0.8, "roof_flower" if k % 3 == 0 else "roof_hedge", 7, 3)
    export("aduana")



def jade():
    """Museo del Jade: overhanging monolith of dark stone panels cut by slanted seams, glass slot, pale concrete base."""
    reset()
    s = Site("jade")
    s.block(4.6, "lit_cement")
    s.block(30, "lit_slate", 4.4)
    s.block(30.1, "roof_slab", 30)
    for f, n, (x, y) in s.walls(12, 0):
        # Stone panels: thin joints, a few panels a shade lighter.
        for i in range(1, 21):
            fbox(f, 0, 4.4 + i * 1.22, n, 0.035, 0, 0.02, "roof_seam")
        for i in range(1, int(n / 2.4)):
            fbox(f, i * 2.4 - n / 2, 4.4, 0.035, 25.6, 0, 0.02, "roof_seam")
        for i in range(int(n * 1.6)):
            fbox(f, ((i * 37) % 97) / 97 * (n - 3) - n / 2 + 1.5, 4.45 + ((i * 53) % 20) * 1.22, 2.33, 1.16, 0, 0.015, "lit_slatelight" if i % 2 else "lit_slatedark")
        # Slanted seams, as cuts filled with shadow.
        for u0, u1 in ((-0.33, -0.12), (0.12, -0.1), (0.2, 0.27), (0.44, 0.38)):
            a, b = u0 * n, u1 * n
            prism([(a - 0.13, 4.4), (a + 0.13, 4.4), (b + 0.13, 30), (b - 0.13, 30)], 0.05, "roof_side", lambda q, v, o: f(q, v, o))
        fbox(f, 0, 1.2, n * 0.45, 2.6, 0, 0.08, "glass_pane")
        for i in range(8):
            fbox(f, (i - 3.5) * n * 0.056, 1.2, 0.08, 2.6, 0.08, 0.08, "roof_iron")
    # Glazed stair slot on the east side, low walls and steps on the street front.
    east = max(((f, n, p) for f, n, p in s.walls(12, 0)), key=lambda q: q[2][0])[0]
    fbox(east, -2, 2, 3.6, 28.6, 0.02, 0.35, "roof_smoke")
    for i in range(13):
        fbox(east, -2, 2 + i * 2.2, 3.6, 0.12, 0.35, 0.1, "roof_iron")
    for u in (-3.8, -0.2):
        fbox(east, u, 2, 0.4, 29, 0, 0.6, "roof_side")
    f = wall_frame(0, 0, 0)
    for u, w in ((-13, 14), (12, 16)):
        fbox(f, u, -FOOT, w, FOOT + 1.4, 2.6, 0.3, "lit_cement")
    for i in range(5):
        fbox(f, 0.5, -FOOT if i == 0 else i * 0.18, 9, FOOT + 0.18 if i == 0 else 0.18, 0, 3 - i * 0.4, "lit_step")
    lettering(f, "MUSEO DEL JADE", -13, 0.5, 2.92, 0.7, "roof_iron")
    export("jade")


def estacion(w=45.0, d=15.0):
    """Estacion al Atlantico, 1908: white walls with grey stone piers, wide red canopy on iron brackets, stone balustrade, two red pavilion roofs."""
    reset()
    W, G = "lit_marble", "lit_greystonelight"
    box(0, d / 2, -FOOT, w, d, 6.4 + FOOT, W)
    box(0, d / 2, -FOOT, w + 0.3, d + 0.3, FOOT + 0.9, G)
    for i in range(4):
        box(0, d / 2, -FOOT, w + 7 - i * 0.7, d + 7 - i * 0.7, FOOT - 0.55 + i * 0.17, "lit_step")
    sides = ((wall_frame(0, 0, 0), w), (wall_frame(w / 2, d / 2, 90), d), (wall_frame(0, d, 180), w), (wall_frame(-w / 2, d / 2, 270), d))
    for f, n in sides:
        k = round(n / 3.4)
        for i, u in enumerate(spread(k, n - 1)):
            door = i % 3 == 1
            v0, h = (0.1, 4.1) if door else (1.1, 3.1)
            fbox(f, u, v0, 1.75, h, 0, 0.16, G)
            fbox(f, u, v0 + 0.08, 1.4, h - 0.25, 0.16, 0.05, "roof_side")
            for o in (-0.36, 0.36):
                fbox(f, u + o, v0 + 0.9 if door else v0 + 0.15, 0.55, h - 1.25 if door else h - 0.45, 0.2, 0.04, "glass_pane")
            fbox(f, u, v0 + h - 0.95, 1.4, 0.07, 0.22, 0.05, "roof_timber")
        for i in range(k + 1):
            u = max(min((i / k - 0.5) * (n - 1), n / 2 - 0.35), -n / 2 + 0.35)
            fbox(f, u, 0.9, 0.62, 5, 0, 0.2, G, 0.03)
            # Scrolled iron bracket carrying the canopy.
            for j in range(6):
                t0, t1 = math.pi / 2 * j / 6, math.pi / 2 * (j + 1) / 6
                p = lambda t, r: (0.25 + 2.3 - r * math.cos(t), 2.75 + r * math.sin(t))
                prism([p(t0, 2.3), p(t1, 2.3), p(t1, 2.17), p(t0, 2.17)], 0.07, "roof_iron", lambda a, b, o: f(u - 0.035 + o, b, a))
            for q, r in ((0.75, 0.3), (1.35, 0.22), (1.85, 0.16)):
                for t in around(10):
                    fbox(f, u, 4.62 + r * math.sin(t) - 0.03, 0.05, 0.08, q + r * math.cos(t), 0.08, "roof_iron")
        # Canopy sloping out, red fascia.
        prism([(0, 5.5), (0, 5.75), (3.4, 5.1), (3.4, 4.85)], n + 6.6, "sheet_crimson", lambda a, b, o: f(o - n / 2 - 3.3, b, a) if n > 20 else f(max(min(o - n / 2 - 3.3, n / 2 + a), -n / 2 - a), b, a))
        fbox(f, 0, 4.72, n + 6.8, 0.3, 3.35, 0.1, "sheet_crimson")
        # Parapet with pierced balustrade.
        fbox(f, 0, 5.8, n + 0.3, 0.6, 0, 0.15, G)
        fbox(f, 0, 6.4, n + 0.5, 0.18, -0.3, 0.55, G)
        fbox(f, 0, 7.35, n + 0.5, 0.18, -0.25, 0.45, G)
        for i in range(int(n / 0.42)):
            u = (i + 0.5) * 0.42 - n / 2
            for sx in (-1, 1):
                prism([(-sx * 0.2, 0), (-sx * 0.12, 0), (sx * 0.2, 0.78), (sx * 0.12, 0.78)], 0.12, G, lambda a, b, o: f(u + a, 6.58 + b, o - 0.1))
        for i in range(0, k + 1, 3):
            u = max(min((i / k - 0.5) * n, n / 2 - 0.4), -n / 2 + 0.4)
            fbox(f, u, 6.4, 0.8, 1.35, -0.4, 0.75, G, 0.03)
            urn(*f(u, 0, -0.05)[:2], 7.75, G, 0.75)
    for sx in (-1, 1):
        x = sx * (w / 2 - d / 2)
        box(x, d / 2, 6.2, d - 1.6, d - 1.6, 1.1, "sheet_crimson")
        hip_roof(x, d / 2, 7.3, d - 1.6, d - 1.6, 4.4, "sheet_crimson", 0.42)
        box(x, d / 2, 11.6, 6.2, 6.2, 0.35, "sheet_crimson", 0.05)
        hip_roof(x, d / 2, 11.95, 5.8, 5.8, 0.9, "sheet_crimson", 0.1)
        lathe(x, d / 2, 12.7, [(0.09, 0), (0.03, 4.5)], "roof_timber", 6)
        for ox, oy, turn in ((0, -1, 0), (1, 0, 90), (0, 1, 180), (-1, 0, 270)):
            g = wall_frame(x + ox * 4.7, d / 2 + oy * 4.7, turn)
            prism(arch(2, 2.1), 1, "sheet_crimson", lambda a, b, o: g(a, 8.1 + b, o))
            disc(g, 0, 9.2, 0.62, 1, 0.1, "roof_timber")
            disc(g, 0, 9.2, 0.45, 1.1, 0.04, "glass_pane")
    # Crest with clock in the middle of the front.
    c = wall_frame(0, 0, 0)
    prism([(-2.6, 0), (2.6, 0), (2.4, 0.8), (1.6, 1.2), (1.2, 2.3), (0, 3), (-1.2, 2.3), (-1.6, 1.2), (-2.4, 0.8)], 0.45, W, lambda a, b, o: c(a, 7.3 + b, o - 0.3), 0.05)
    disc(c, 0, 8.7, 0.75, 0.15, 0.1, G)
    disc(c, 0, 8.7, 0.6, 0.25, 0.04, "lit_white")
    urn(*c(0, 0, -0.1)[:2], 10.2, W, 0.8)
    export("estacion")


def ser():
    """SER Escalante, from the developer's picture: black slabs, glass balconies, white and yellow frames, planted lower floors, slanted canopy."""
    reset()
    s = Site("ser")
    floors, fh, z0 = 17, 3.25, 5
    top = z0 + floors * fh
    s.block(top, "roof_black")
    fronts = sorted((n for _, n, q in s.walls(5, 0) if q[1] < 1.5), reverse=True)
    for f, n, (x, y) in s.walls(5, 0):
        fbox(f, 0, 0.3, n - 0.6, 4, 0.02, 0.06, "glass_pane")
        fbox(f, 0, 4.4, n + 1.4, 0.5, 0, 2.2, "roof_black")
        front = y < 1.5
        for k in range(floors):
            v = z0 + k * fh
            fbox(f, 0, v, n + 0.3, 0.28, 0, 1.5 if front else 0.5, "roof_black")
            bays = max(1, round(n / 3))
            for i, u in enumerate(spread(bays, n - 0.6)):
                fbox(f, u, v + 0.35, n / bays - 0.35, 2.6, 0.02, 0.05, "glass_pane" if (i * 5 + k * 3) % 4 == 0 else "roof_smoke")
                fbox(f, u, v + 0.3, 0.1, 2.9, 0.05, 0.12, "roof_black")
            if not front:
                continue
            for u, w in ((-n / 2 + n * 0.16, n * 0.3), (n * 0.12, n * 0.4), (n * 0.42, n * 0.16)):
                if k < 5:
                    fbox(f, u, v + 0.28, w, 1.15, 1.42, 0.08, "lit_marble")
                    fbox(f, u, v + 1.3, w, 0.45, 1.15, 0.5, "roof_hedge")
                else:
                    fbox(f, u, v + 0.28, w, 1.05, 1.44, 0.04, "roof_smoke")
        if front:
            def outline(u0, u1, v0, v1, mat, t=0.4):
                for u in (u0, u1):
                    fbox(f, u, v0, t, v1 - v0, 1.4, 0.45, mat)
                for v in (v0, v1 - t):
                    fbox(f, (u0 + u1) / 2, v, u1 - u0 + t, t, 1.4, 0.45, mat)
            if n < fronts[0]:
                continue
            outline(-n * 0.2, n * 0.04, z0 + fh * 5, top, "lit_white")
            fbox(f, -n * 0.08, z0 + fh * 11, n * 0.24, 0.35, 1.4, 0.45, "lit_white")
            outline(n * 0.16, n * 0.34, z0, top - fh, "lit_yellowframe")
    xs, ys = [p[0] for p in s.rings[0]], [p[1] for p in s.rings[0]]
    # Folded timber-lined canopy over the roof terrace.
    a, b, c, d = min(xs) - 2, max(xs) + 2, min(ys) - 3, max(ys) + 2
    for lift, mat in ((0, "lit_timberlight"), (0.12, "roof_black")):
        prism([(a, 5.6), (0, 4.2), (b, 3.4), (b, 3.52), (0, 4.32), (a, 5.72)], d - c, mat, lambda u, v, o: (u, c + o, top + v + lift))
    for x in (a + 5, 0, b - 5):
        for y in (2, max(ys) - 3):
            box(x, y, top, 0.3, 0.3, 4.1, "roof_black")
    box(0, max(ys) / 2 + 1, top, (max(xs) - min(xs)) * 0.55, max(ys) * 0.5, 3, "roof_smoke")
    export("ser")


def sasta():
    """Sasta Pub beside the railway: navy walls, white-framed windows, red doors, flower boxes, half-timbered cornice."""
    reset()
    s = Site("sasta")
    s.block(7, "lit_navy")
    f = wall_frame(0, 0, 0)
    n = s.w
    fbox(f, 0, 7, n + 0.5, 0.3, -0.4, 0.8, "roof_timber")
    for u in (-n / 2 + 0.3, n / 2 - 0.3):
        fbox(f, u, 0, 0.18, 7, 0, 0.06, "lit_white")
        for v in range(5):
            fbox(f, u, 0.8 + v * 1.4, 0.6, 0.12, 0, 0.05, "lit_white")

    def window(u, v, w, h):
        fbox(f, u, v, w + 0.5, h + 0.5, 0, 0.1, "lit_white")
        fbox(f, u, v + 0.25, w, h, 0.1, 0.03, "glass_pane")
        for i in range(1, 4):
            fbox(f, u - w / 2 + i * w / 4, v + 0.25, 0.05, h, 0.13, 0.03, "roof_iron")
        for i in range(1, 5):
            fbox(f, u, v + 0.25 + i * h / 5, w, 0.05, 0.13, 0.03, "roof_iron")

    for sx in (-1, 1):
        window(sx * 2.7, 4.1, 1.3, 1.7)
        window(sx * 2.7, 0.7, 1.4, 1.6)
        fbox(f, sx * 2.7, 3.35, 2.3, 0.4, 0.1, 0.4, "roof_timber")
        for i in range(9):
            x, y, _ = f(sx * 2.7 + (i - 4) * 0.27, 0, 0.32)
            dome(x, y, 3.7, 0.2, 0.34, "roof_flower" if i % 2 else "roof_hedge", 7, 3)
        # Low forecourt wall with white panels.
        fbox(f, sx * 3, -FOOT, 2.6, FOOT + 0.95, 1.7, 0.2, "lit_navy")
        for i in (-1, 0, 1):
            fbox(f, sx * 3 + i * 0.8, 0.3, 0.6, 0.45, 1.9, 0.02, "lit_white")
    window(0, 3.75, 1.5, 2.2)
    fbox(f, 0, 0, 2.2, 3, 0, 0.12, "lit_white")
    for sx in (-1, 1):
        fbox(f, sx * 0.43, 0, 0.82, 2.65, 0.12, 0.05, "roof_reddoor")
        for v in range(4):
            fbox(f, sx * 0.43, 0.5 + v * 0.52, 0.5, 0.36, 0.17, 0.02, "glass_pane")
    fbox(f, 0, 3.05, 2.6, 0.62, 0, 0.16, "roof_timber")
    lettering(f, "SASTA PUB", 0, 3.2, 0.17, 0.42, "lit_white")
    export("sasta")


def estadio():
    """Estadio Nacional, 2011: oval bowl with red seats, raking concrete frames, two crescent roofs of folded white sheet on lattice trusses.

    The model's x axis runs along the pitch (north-south).
    """
    reset()
    N = 96
    ts = [2 * math.pi * i / N for i in range(N + 1)]

    def ring(a, b, t, p=2.35):
        """Superellipse: straighter sides than an ellipse."""
        c, s = math.cos(t), math.sin(t)
        return a * math.copysign(abs(c) ** (2 / p), c), b * math.copysign(abs(s) ** (2 / p), s)

    side = lambda t: abs(math.sin(t)) ** 1.6  # 1 beside the pitch, 0 behind the goals

    def surf(rows, mat, both=False):
        bm = bmesh.new()
        vs = [[bm.verts.new(p) for p in row] for row in rows]
        for r0, r1 in zip(vs, vs[1:]):
            for i in range(len(r0) - 1):
                bm.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
        if both:
            for f in list(bm.faces):
                bm.faces.new([bm.verts.new(v.co) for v in reversed(f.verts)])
        return new_object(bm, mat)

    at = lambda a, b, z: [(*ring(a, b, t), z(t) if callable(z) else z) for t in ts]
    # Two tiers of stepped seating: riser, then tread.
    rows = 20
    for k in range(rows):
        tier = k >= 11
        q = k + (1.5 if tier else 0)
        a0, b0 = 100 + q * 2.0, 65 + q * 1.95
        z = lambda t, j: 1.8 + j * 0.78 + (2.4 if tier else 0) + (j - 11) * 0.55 * side(t) * tier
        colour = "lit_seatwhite" if k in (5, 15) else "lit_seatblue" if k in (6, 16) else "lit_seatred"
        surf([at(a0, b0, lambda t: z(t, k)), at(a0, b0, lambda t: z(t, k + 1))][::-1], colour)
        surf([at(a0, b0, lambda t: z(t, k + 1)), at(a0 + 2.0, b0 + 1.95, lambda t: z(t, k + 1))][::-1], "lit_cement")
    surf([at(100, 65, 0), at(100, 65, 1.9)][::-1], "lit_white")
    rim = lambda t: 20.5 + 5.2 * side(t)
    surf([at(148, 110, rim), at(141.5, 105, rim)], "lit_cement")
    # Outside: glazed lower storeys, red gallery, sloping concrete rim, raking frames.
    surf([at(143, 105.5, 0), at(143, 105.5, 9)], "roof_smoke")
    surf([at(143.3, 105.8, 4.3), at(143.3, 105.8, 4.9)], "lit_cement")
    surf([at(144.5, 107, 9), at(144.5, 107, 9.8), at(140, 103, 9.8)], "lit_cement")
    surf([at(140, 103, 9.8), at(142, 105, lambda t: rim(t) - 3.4)], "lit_seatred")
    surf([at(143, 106, lambda t: rim(t) - 3.6), at(149, 111, lambda t: rim(t) - 0.4), at(148, 110, rim)], "lit_cement")
    for i in range(56):
        t = 2 * math.pi * i / 56
        x0, y0 = ring(144.6, 107.1, t)
        x1, y1 = ring(148.4, 110.4, t)
        n = math.hypot(x0, y0)
        tx, ty = -y0 / n * 0.45, x0 / n * 0.45
        bm = bmesh.new()
        lo = [bm.verts.new(p) for p in ((x0 - tx, y0 - ty, 0), (x0 + tx, y0 + ty, 0), (x0 * 0.985 + tx, y0 * 0.985 + ty, 0), (x0 * 0.985 - tx, y0 * 0.985 - ty, 0))]
        hi = [bm.verts.new(p) for p in ((x1 - tx, y1 - ty, rim(t) - 0.8), (x1 + tx, y1 + ty, rim(t) - 0.8), (x1 * 0.97 + tx, y1 * 0.97 + ty, rim(t) - 2.6), (x1 * 0.97 - tx, y1 * 0.97 - ty, rim(t) - 2.6))]
        for k in range(4):
            bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        new_object(bm, "lit_cement")

    def tube(p, q, r=0.22):
        d = [q[i] - p[i] for i in range(3)]
        n = math.sqrt(sum(c * c for c in d))
        d = [c / n for c in d]
        u = (-d[1], d[0], 0) if abs(d[2]) < 0.95 else (1, 0, 0)
        m = math.hypot(*u)
        u = [c / m for c in u]
        w = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
        bm = bmesh.new()
        ends = [[bm.verts.new([e[i] + r * (math.cos(t) * u[i] + math.sin(t) * w[i]) for i in range(3)]) for t in around(4)] for e in (p, q)]
        for k in range(4):
            bm.faces.new((ends[0][k], ends[0][(k + 1) % 4], ends[1][(k + 1) % 4], ends[1][k]))
        new_object(bm, "lit_white")

    # Crescent roofs beside the pitch: folds run outward, deepest in the middle.
    folds = 15
    for s in (-1, 1):
        span = [s * (math.pi / 2 - 1.12 + 2.24 * i / (folds * 2)) for i in range(folds * 2 + 1)]
        arc = lambda t: 1 - (abs(abs(t) - math.pi / 2) / 1.12) ** 2
        inner, outer, under = [], [], []
        for i, t in enumerate(span):
            k = arc(t)
            fold = 2.6 if i % 2 else 0
            x, y = ring(146 - 44 * k, 108 - 44 * k, t)
            inner.append((x, y, 27 + 13 * k + fold * k))
            x, y = ring(150 + 3 * k, 112 + 5 * k, t)
            outer.append((x, y, 26 + 7.5 * k + fold * 1.5 * min(k + 0.35, 1)))
        order = [inner, outer] if s > 0 else [inner[::-1], outer[::-1]]
        surf(order, "lit_roofwhite", True)
        # Lattice truss below the outer edge, and the main arch along the inner edge.
        low = [(*ring(149, 111, t), 21.8 + 5.4 * arc(t)) for t in span]
        high = [(*ring(150, 112, t), 25.6 + 7 * arc(t)) for t in span]
        for i in range(len(span) - 1):
            tube(low[i], low[i + 1], 0.32)
            tube(high[i], high[i + 1], 0.32)
            tube(low[i], high[i + 1])
            tube(high[i], low[i + 1])
            tube((*ring(147.5, 109.5, span[i]), rim(span[i]) - 0.5), low[i], 0.25)
            tube(inner[i], inner[i + 1], 0.45)
    # Entrance block and ramp on the west side.
    f = wall_frame(0, -108, 0)
    fbox(f, 20, 0, 70, 11, -4, 9, "lit_bluegrey")
    for i in range(35):
        fbox(f, -14 + i * 2, 0.5, 0.25, 10, 5, 0.4, "roof_iron")
    for v in (1.2, 4.6, 8):
        fbox(f, 20, v, 68, 2.1, 5, 0.12, "roof_smoke")
    prism([(-60, 0), (-14, 8), (-14, 9.2), (-60, 1.2)], 7, "lit_white", lambda a, b, o: f(a, b, 4 + o))
    export("estadio")


if __name__ == "__main__":
    for build in (senoritas, liceo, liceo_este, moro, amarilla, teresita, aduana, jade, estacion, ser, sasta, estadio):
        build()
