"""Landmarks of Amon-Otoya, Escalante, Paseo Colon, La Sabana and the two historic schools: python scripts/blender/barrios.py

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
DATA = json.loads((ROOT / "public/data/city.json").read_text())
CITY = DATA["landmarks"]
FOOT = 7  # walls continue below sloping ground
COLORS.update({
    "lit_schoolyellow": 0xCDB07A, "lit_schooltrim": 0xDFC899, "lit_greystone": 0x827C71, "lit_greystonelight": 0x98928A, "sheet_teal": 0x3F8F7C, "roof_slab": 0xA9A69E,
    "lit_mustard": 0xCFAE66, "roof_patio": 0xC58E72, "lit_bluegrey": 0x64727A,
    "lit_straw": 0xE3CC8C, "lit_strawlight": 0xEFD890, "lit_paleyellow": 0xEBDDB2, "sheet_zinc": 0x9A9C98, "lit_basaltblock": 0x716F69,
    "lit_brick": 0xC59C82, "lit_brickdark": 0xB1846A, "roof_bluedoor": 0x3E7FA8, "roof_timber": 0x3A3430, "lit_cement": 0xB3AFA6,
    "lit_moorish": 0xE2C48C, "lit_moorishlight": 0xF0DDB0, "lit_rosestucco": 0xC6A48F, "roof_amber": 0x8A6A3A, "roof_lead": 0x55525A, "roof_rust": 0x8A4A2C,
    "lit_chalk": 0xF3F2EE, "lit_chalktrim": 0xFFFFFF, "roof_domered": 0x9A3C3C, "roof_darkglass": 0x23282B,
    "lit_slate": 0x6E6E6C, "lit_slatelight": 0x7D7D7A, "lit_slatedark": 0x626261, "roof_seam": 0x4A4A49, "roof_black": 0x222426, "lit_yellowframe": 0xE8C22E, "lit_timberlight": 0xC79C6B,
    "lit_peach": 0xE3CBB8, "lit_peachlight": 0xEDDCCB, "lit_ochrestone": 0xC6BA98, "glass_blue": 0x4A6FA0, "glass_amber": 0xB98A3E, "glass_rose": 0x8A4550,
    "lit_bronzedark": 0x63503F, "lit_benchgreen": 0x2F7A55, "lit_softcream": 0xE0D9CC, "roof_goldurn": 0xB08D4A, "lit_softyellow": 0xE6D7A6, "lit_brickmaroon": 0x9A5048, "lit_ochrecream": 0xDDC398, "sheet_orange": 0xC77B4E, "lit_lilacgrey": 0xB1B0BA,
    "lit_busblue": 0x2F62A8, "lit_hotelblue": 0x3556A6, "lit_warmcream": 0xD8CBB2, "lit_panelgrey": 0x8E979F, "lit_warmtaupe": 0x8C837A, "lit_mosaicmint": 0xB4CDBF, "lit_orangebrick": 0xC07A50, "lit_salmon": 0xDDB09B, "lit_stonegrey": 0xA2A4A3,
    "lit_villayellow": 0xDDBB62, "lit_eave": 0xC9BFAC, "lit_neongold": 0xD9A93A, "lit_gunmetal": 0x565A60, "lit_kidpink": 0xC8607C, "lit_vividgreen": 0x4FA35A, "lit_rawconcrete": 0xA39C90, "lit_rawshade": 0x7B756B,
    "lit_chinared": 0x9A3432, "lit_chinapost": 0x3C4546, "sheet_chinatile": 0x8A9596, "lit_chinatilelight": 0xA5B0B2, "lit_chinastone": 0x747C7C, "lit_ballstone": 0xA7A298,
    "lit_basaltdark": 0x625E5A, "lit_basaltmid": 0x807B76, "lit_basaltgrey": 0x928D87, "lit_basaltbrown": 0x786F66, "lit_shuttershade": 0x6E7373, "roof_shutterbox": 0x3A3D42,
    "lit_wire": 0x8D9294, "lit_aggregate": 0x6B6259, "lit_aggregatelight": 0x7A7067, "lit_goldframe": 0xB69A52, "lit_muralgold": 0xB9A048, "lit_palewall": 0xD6D3CD, "lit_taupe": 0x9A8C7F, "lit_bluetower": 0x4C93BC,
    "lit_tagpeach": 0xE0906A, "lit_tagpurple": 0x4A3560, "lit_tagpink": 0xD08AA2, "lit_tagnavy": 0x2C4766, "lit_greentile": 0x3FBF92, "lit_greenjoint": 0x319B76, "lit_greyhouse": 0x9EA4AA, "lit_blackpaint": 0x33353A,
    "lit_slateblue": 0x4B515E, "lit_tan": 0xCDA66C, "lit_goatblue": 0x5B7396, "lit_faded": 0xAF6C66, "lit_pubred": 0xA5403A, "lit_plankbrown": 0x5E3F30, "lit_oldyellow": 0xC9B88A, "lit_awningblue": 0x4A5C85,
    "lit_greentrim": 0x5E8A72, "lit_muralblue": 0x3E86A8, "lit_muralsky": 0x9CC3D4, "lit_greenmural": 0x57A255, "lit_ochrewall": 0x92704A, "lit_ochredark": 0x7A5C3E, "lit_carvedstone": 0x9A8B76, "lit_carvedlight": 0xB3977F,
    "lit_whitestone": 0xE6E3DB, "lit_plazastone": 0xA59B8E, "lit_bluestep": 0x9FA8B0, "lit_bronzebrown": 0x8A6450,
    "lit_darkconcrete": 0x7F7F7B, "lit_railyellow": 0xE5C21F, "lit_slat": 0xC08A48, "lit_slatlight": 0xD2A05C, "lit_slatdark": 0xA47238, "roof_frost": 0xC9CDCB,
    "lit_plum": 0x50475A, "lit_teal": 0x1F8C78, "lit_tealdark": 0x16695A, "lit_mastblue": 0x76808F, "lit_bingreen": 0x2F9A4A,
    "lit_kidyellow": 0xE8B23A, "lit_kidgreen": 0x8DBB45, "lit_kidblue": 0x2F86C4, "lit_kidorange": 0xD97B3A, "lit_kidred": 0xB8403C, "lit_kidindigo": 0x45459F, "lit_kidteal": 0x23808A, "lit_kidsky": 0x5FB4DA,
    "lit_blockwhite": 0xDCE0E2, "lit_blockgrey": 0xB4BABD, "lit_pinktower": 0xD98C86, "lit_plank": 0xA79C8B, "sheet_rust": 0x86796E, "sheet_shutter": 0x9A9F9F,
    "lit_mauve": 0xBFA091, "lit_concrete": 0xB9AFA3, "lit_bluerim": 0x4666A6, "sheet_clay": 0xAB6A50, "roof_timberdoor": 0x4E2F22, "roof_maroon": 0x7A3A3A,
    "roof_smoke": 0x33475A, "lit_navy": 0x2B4A66, "roof_reddoor": 0xA33A2E,
    "lit_seatred": 0xB23330, "lit_seatwhite": 0xE6E6E4, "lit_seatblue": 0x2F4F94, "lit_roofwhite": 0xEDEEEE,
    "lit_butter": 0xF1E2B4, "lit_goldstone": 0xD2AC5E, "lit_goldlight": 0xE2C27A, "sheet_crimson": 0x834B49,
})


def ground(e, n):
    """Terrain height at a map position, on the same triangles as src/world/terrain.ts."""
    t = DATA["terrain"]
    x, y = (e - t["x0"]) / t["step"], (n - t["y0"]) / t["step"]
    i, j = int(x), int(y)
    u, v = x - i, y - j
    at = lambda a, b: t["h"][(j + b) * t["nx"] + i + a] / 10
    if u >= v:
        return at(0, 0) + (at(1, 0) - at(0, 0)) * u + (at(1, 1) - at(1, 0)) * v
    return at(0, 0) + (at(1, 1) - at(0, 1)) * u + (at(0, 1) - at(0, 0)) * v


class Site:
    """Mapped outline of a landmark in the model's frame, taken from the facade line in landmarkModels.ts."""

    def __init__(self, key):
        models = (ROOT / "src/world/landmarkModels.ts").read_text()
        quoted = re.escape(key)
        a, b, c, d = map(float, re.search(rf"^  '?{quoted}'?: \{{ facade: \[\[(\S+), (\S+)\], \[(\S+), (\S+)\]\]", models, re.M).groups())
        self.w = math.hypot(c - a, d - b)
        ux, uy = (c - a) / self.w, (d - b) / self.w
        mx, my = (a + c) / 2, (b + d) / 2
        self.loc = lambda x, y: ((x - mx) * ux + (y - my) * uy, -(x - mx) * uy + (y - my) * ux)
        self.world = lambda x, y: (mx + x * ux - y * uy, my + x * uy + y * ux)
        self.level = ground(mx, my)
        rings = CITY[key][0]
        self.rings = [[((x - mx) * ux + (y - my) * uy, -(x - mx) * uy + (y - my) * ux) for x, y in zip((v / 10 for v in r[::2]), (v / 10 for v in r[1::2]))] for r in rings]

    def rise(self, x, y):
        """Street level at a model position, relative to the model's base."""
        return ground(*self.world(x, y)) - self.level

    def edge(self, left, right):
        """Frame and length of a wall between two map points, given left to right as seen from outside."""
        (ax, ay), (bx, by) = self.loc(*left), self.loc(*right)
        return wall_frame((ax + bx) / 2, (ay + by) / 2, math.degrees(math.atan2(by - ay, bx - ax))), math.dist((ax, ay), (bx, by))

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



def lancet(w, h, n=6):
    """Pointed Gothic arch."""
    r = w * 0.9
    top = math.sqrt(r * r - (r - w / 2) ** 2)
    end = math.atan2(top, r - w / 2)
    curve = [(w / 2 - r + r * math.cos(end * i / n), h - top + r * math.sin(end * i / n)) for i in range(n + 1)]
    return [(-w / 2, 0), (w / 2, 0)] + curve + [(-u, v) for u, v in curve[-2::-1]]


def merced():
    """Iglesia de La Merced, 1907: pink-cream Gothic Revival, stepped buttresses, a tapering tower and a red spire, stained glass in lozenges."""
    reset()
    P, L, G, R = "lit_peach", "lit_peachlight", "lit_ochrestone", "sheet_crimson"
    at = lambda f, u, v, out=0.0: (lambda a, b, o: f(u + a, v + b, out + o))

    def gothic(f, u, v, w, h, stained=True):
        prism(lancet(w + 0.9, h + 0.6), 0.2, G, at(f, u, v - 0.1))
        prism(lancet(w, h), 0.26, "glass_pane", at(f, u, v))
        step = 0.62
        for k in range(int(h * 0.72 / step)):
            for j in range(int(w / step)):
                if stained:
                    c = ("glass_blue", "glass_amber", "glass_rose")[(k * 2 + j) % 3]
                    prism([(0, -0.26), (0.26, 0), (0, 0.26), (-0.26, 0)], 0.3, c, at(f, u + (j + 0.5) * step - w / 2 + 0.02, v + (k + 0.6) * step))
        if not stained:
            fbox(f, u, v, 0.08, h * 0.95, 0.26, 0.04, "roof_iron")

    def buttress(f, u, w, steps):
        """Steps: (height, how far it stands out)."""
        v = -FOOT
        for top, out in steps:
            fbox(f, u, v, w, top - v, 0, out, P)
            prism([(0, top), (out + 0.15, top), (0, top + out * 0.8 + 0.2)], w + 0.2, L, lambda a, b, o: f(u - w / 2 - 0.1 + o, b, a))
            v = top

    def gable(x, y0, y1, w, z, h, mat, turn=0):
        """Pitched roof along y (turn 0) or x (turn 90)."""
        f = wall_frame(x, y1, 0) if not turn else wall_frame(y1, x, 90)
        prism([(-w / 2, z), (w / 2, z), (0, z + h)], y1 - y0, mat, lambda a, b, o: f(a, b, o))

    # Nave with its aisles under one spreading roof, transept, apse.
    box(0, 30, -FOOT, 19, 58, 10 + FOOT, P)
    gable(0, 1, 59, 18.6, 10, 7.2, P)
    gable(0, 1.3, 58.7, 20, 9.9, 7.9, R)
    box(0, 37, -FOOT, 40, 17, 10 + FOOT, P)
    for sx in (-1, 1):
        f = wall_frame(sx * 20, 37, 90 * sx)
        prism([(-8.5, 10), (8.5, 10), (0, 17)], 0.6, P, lambda a, b, o: f(a, b, o - 0.6))
        g = wall_frame(0, 37, 90 * sx)
        prism([(-9.1, 9.9), (9.1, 9.9), (0, 17.7)], 19.6, R, lambda a, b, o: g(a, b, o))
        gothic(f, 0, 3.5, 4.4, 9.5)
        for u in (-7.8, 7.8):
            buttress(f, u, 1.3, ((4.5, 1.5), (8.6, 0.9)))
        w = wall_frame(sx * 9.5, 15, 90 * sx)
        for u in (-9, -3, 3, 9):
            gothic(w, u, 3, 2.6, 6)
        for u in (-12, -6, 0, 6, 12):
            buttress(w, u, 1.1, ((4.5, 1.4), (8.4, 0.8)))
        fbox(w, 0, 9.6, 28, 0.5, 0, 0.35, L)
    lathe(0, 59, -FOOT, [(7.6, 0), (7.6, 9 + FOOT)], P, 8)
    lathe(0, 59, 9, [(8.1, 0), (0.1, 6)], R, 8)
    # West front: aisle walls with raking tops either side of the tower.
    f = wall_frame(0, 1, 0)
    prism([(-9.5, 0), (9.5, 0), (9.5, 9.4), (4, 12.6), (-4, 12.6), (-9.5, 9.4)], 0.8, P, lambda a, b, o: f(a, b, o))
    for sx in (-1, 1):
        prism([(sx * 9.8, 9.3), (sx * 4, 12.7), (sx * 4, 13.2), (sx * 9.8, 9.8)], 1.1, R, lambda a, b, o: f(a, b, o - 0.1))
        gothic(wall_frame(0, 0.2, 0), sx * 6.6, 2.6, 2, 6)
        buttress(wall_frame(0, 0.2, 0), sx * 9.1, 1.4, ((5.4, 1.7), (9.3, 1)))
        # Stair turrets behind the tower.
        x, y = sx * 5.2, 2.6
        lathe(x, y, -FOOT, [(1.7, 0), (1.7, 16.6 + FOOT)], P, 8)
        for z in (6, 11, 16.4):
            lathe(x, y, z, [(1.9, 0), (1.9, 0.35)], L, 8)
        for t in around(8, 0.39):
            box(x + 1.45 * math.cos(t), y + 1.45 * math.sin(t), 16.6, 0.3, 0.3, 1.9, L)
        lathe(x, y, 16.6, [(1.05, 0), (1.05, 1.9)], "roof_side", 8)
        lathe(x, y, 18.5, [(1.95, 0), (0.05, 4.6)], R, 8)
    # Tower in shrinking stages.
    cy, z = 0, -FOOT
    for w, top in ((8.4, 12.4), (7.7, 17.6), (7.0, 22.4), (6.4, 27)):
        box(0, cy, z, w, w, top - z, P)
        box(0, cy, top - 0.2, w + 0.5, w + 0.5, 0.4, L, 0.05)
        z = top
    for turn in (0, 90, 180, 270):
        side = lambda w: wall_frame(math.sin(math.radians(turn)) * w / 2, cy - math.cos(math.radians(turn)) * w / 2, turn)
        for w, v in ((7.7, 13.2), (7.0, 18.3)):
            for u in (-1.35, 1.35):
                gothic(side(w), u, v, 1.5, 3.4, False)
        gothic(side(6.4), 0, 23, 2.2, 3.3, False)
        t = side(6.4)
        prism([(-3.2, 27.2), (3.2, 27.2), (0, 31.4)], 0.5, P, lambda a, b, o: t(a, b, o - 0.4))
        for sx in (-1, 1):
            prism([(sx * 3.4, 27.1), (0, 31.6), (0, 32), (sx * 3.7, 27.2)], 0.75, L, lambda a, b, o: t(a, b, o - 0.45))
        disc(t, 0, 28.7, 0.72, 0.1, 0.08, G)
        disc(t, 0, 28.7, 0.58, 0.18, 0.04, "lit_white")
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(3):
                lathe(sx * 3.1, cy + sy * 3.1, 22.7 + k * 1.45, [(0.5, 0), (0.42, 0.15), (0.42, 1.2), (0.55, 1.4)], G, 8)
            dome(sx * 3.1, cy + sy * 3.1, 27.05, 0.5, 0.9, G, 8, 4)
        b = wall_frame(0, cy - 4.2, 0)
        buttress(b, sx * 3.6, 1.5, ((6.4, 2), (11.4, 1.3), (15.4, 0.7)))
        b = wall_frame(sx * 4.2, cy, 90 * sx)
        buttress(b, -3.4, 1.4, ((6.4, 1.6), (11.4, 1), (15.4, 0.6)))
    lathe(0, cy, 27.2, [(3.5, 0), (0.12, 14)], R, 8)
    box(0, cy, 41, 0.14, 0.14, 1.8, "roof_iron")
    box(0, cy, 42, 0.9, 0.14, 0.14, "roof_iron")
    # Portal: gable, nested pointed arches, fan of rough stones, glazed tympanum.
    d = wall_frame(0, cy - 4.2, 0)
    prism([(-3.3, 0), (3.3, 0), (3.3, 7), (0, 11.6), (-3.3, 7)], 1.5, P, lambda a, b, o: d(a, b, o))
    for sx in (-1, 1):
        prism([(sx * 3.6, 6.9), (0, 11.8), (0, 12.3), (sx * 3.6, 7.4)], 1.8, L, lambda a, b, o: d(a, b, o))
    for k in range(15):
        t = math.pi * (k + 0.5) / 15
        fbox(d, 2.45 * math.cos(t), 4.6 + 2.6 * math.sin(t), 0.62, 0.62, 1.5, 0.1 + 0.05 * (k % 3), G)
    for k, (w, h) in enumerate(((4.6, 7.2), (4.1, 6.8), (3.6, 6.4))):
        prism(lancet(w, h), 0.06, "lit_ochrestone" if k % 2 else "lit_greystone", at(d, 0, 0, 1.5 + k * 0.05))
    prism(lancet(3.1, 6), 0.06, "glass_pane", at(d, 0, 0, 1.66))
    fbox(d, 0, 0, 3.1, 3.3, 1.7, 0.06, "roof_timber")
    fbox(d, 0, 3.3, 3.2, 0.25, 1.7, 0.12, "roof_reddoor")
    for u in (-1, 0, 1):
        disc(d, u, 4.2, 0.4, 1.7, 0.05, "glass_amber" if u else "glass_blue")
    disc(d, 0, 9.4, 0.75, 1.5, 0.1, G)
    for t in around(3, math.pi / 2):
        disc(d, 0.3 * math.cos(t), 9.4 + 0.3 * math.sin(t), 0.28, 1.6, 0.03, "roof_side", 10)
    # Terrace with a quatrefoil stone railing.
    box(0, -7, -FOOT, 21, 14, FOOT + 0.05, "lit_step")
    e = wall_frame(0, -13.6, 0)
    for u in range(-9, 10, 2):
        if abs(u) < 3:
            continue
        fbox(e, u, 0, 1.9, 1.35, 0, 0.3, G)
        disc(e, u, 0.68, 0.58, 0.3, 0.05, "lit_greystone")
        for t in around(4, 0.785):
            disc(e, u + 0.24 * math.cos(t), 0.68 + 0.24 * math.sin(t), 0.2, 0.35, 0.02, "roof_side", 8)
        fbox(e, u, 1.35, 2, 0.18, -0.1, 0.5, "lit_greystone")
    export("merced")


def hospital():
    """Hospital San Juan de Dios, east front: tall centre with three arched bays over a wide porch, long wings with mauve pilasters."""
    reset()
    s = Site("hospital")
    M, W = "lit_mauve", "lit_offwhite"
    s.block(12.6, W)
    s.block(13, "roof_slab", 12.6)
    for f, n, (x, y) in s.walls(6):
        front = y < 3
        bays = round(n / (3.9 if front else 5.6))
        fbox(f, 0, 0, n, 0.9, 0, 0.12, M)
        fbox(f, 0, 8.2, n, 0.5, 0, 0.2, M)
        fbox(f, 0, 11.7, n, 0.95, 0, 0.12, M)
        for i, u in enumerate(spread(bays, n)):
            if front and abs(u) < 8.6:
                continue
            w = 1.9 if front else 2.6
            for v, h in ((1.7, 1.9), (5, 2.2), (9.1, 2)):
                ww = n / bays - 0.35 if v > 9 else w
                fbox(f, u, v, ww, h, 0.02, 0.05, "glass_pane")
                if front:
                    fbox(f, u, v - 0.16, ww + 0.3, 0.16, 0, 0.3, M)
                    fbox(f, u, v, 0.07, h, 0.07, 0.04, "roof_iron")
                    fbox(f, u, v + h * 0.6, ww, 0.06, 0.07, 0.04, "roof_iron")
            if front:
                fbox(f, u - n / bays / 2, 0.9, 0.75, 7.3, 0, 0.16, M)
    # Centre: porch, tall windows with white panels, arched heads.
    f = wall_frame(0, 0, 0)
    fbox(f, 0, -FOOT, 15, FOOT + 15.4, -4, 5.8, M)
    fbox(f, 0, 15.4, 15.4, 0.3, -4.1, 6.1, W)
    front = 1.8
    prism([(-5.4, 0.3), (5.4, 0.3), (5.4, 4), (4.6, 4.7), (-4.6, 4.7), (-5.4, 4)], 0.05, "lit_cream", lambda a, b, o: f(a, b, front + o))
    for u, w, h in ((-3.7, 1.3, 2.7), (0, 2.4, 3.8), (3.7, 1.3, 2.7)):
        prism(arch(w + 0.3, h + 0.15), 0.08, "roof_timber", lambda a, b, o: f(u + a, 0.5 + b, front + o))
        prism(arch(w, h), 0.12, "glass_pane", lambda a, b, o: f(u + a, 0.5 + b, front + o))
    fbox(f, 0, 0.3, 1.7, 2.6, front, 0.16, "roof_side")
    fbox(f, 0, 7, 10.4, 0.3, front, 0.5, W)
    for u in (-3.3, 0, 3.3):
        fbox(f, u, 7.3, 2.5, 6.2, front, 0.05, W)
        fbox(f, u, 7.4, 2.3, 2.3, front, 0.1, "glass_pane")
        prism(arch(2.3, 3.6), 0.1, "glass_pane", lambda a, b, o: f(u + a, 11 + b, front + o))
        for v, h in ((7.4, 2.3), (11, 3.5)):
            for du in (-0.4, 0.4):
                fbox(f, u + du, v, 0.06, h - (0.3 if h > 3 else 0), front + 0.1, 0.04, "roof_iron")
            fbox(f, u, v + 1.1, 2.3, 0.06, front + 0.1, 0.04, "roof_iron")
    lettering(f, "HOSPITAL SAN JUAN DE DIOS", 0, 6.05, front, 0.62, "roof_iron")
    lettering(f, "1845", 0, 5.2, front, 0.62, "roof_iron")
    for i in range(3):
        fbox(f, 0, -0.5, 11, 0.5 + i * 0.14, front, 1.3 - i * 0.35, "lit_step")
    for sx in (-1, 1):
        fence(min(sx * 9, sx * 60), max(sx * 9, sx * 60), -3.2, 1.3, step=0.5)
        box(sx * 34.5, -3.2, -FOOT, 51, 0.3, FOOT + 0.65, "lit_cement")
    # Edificio de Especialidades at the far south-west: bands of concrete and glass, and the pink stair tower.
    box(-107, 223, -FOOT, 76, 43, FOOT + 27, "lit_concrete")
    box(-107, 223, 27, 76.4, 43.4, 0.4, "roof_slab")
    for g, m in ((wall_frame(-107, 201.5, 0), 76), (wall_frame(-69, 223, 90), 43), (wall_frame(-107, 244.5, 180), 76), (wall_frame(-145, 223, 270), 43)):
        for k in range(1, 7):
            fbox(g, 0, k * 4 - 0.6, m - 3, 1.7, 0.02, 0.05, "glass_pane")
            for u in spread(round(m / 2.6), m - 3):
                fbox(g, u, k * 4 - 0.6, 0.1, 1.7, 0.07, 0.04, "roof_iron")
            fbox(g, 0, k * 4 - 0.8, m, 0.12, 0, 0.12, "lit_cement")
    box(-64, 238, -FOOT, 9.5, 9.5, FOOT + 34, "lit_pinktower")
    box(-64, 238, 31.2, 10.3, 10.3, 2.6, "lit_pinktower", 0.4)
    for turn, (x, y) in ((90, (-59.25, 238)), (180, (-64, 242.75)), (0, (-64, 233.25))):
        g = wall_frame(x, y, turn)
        fbox(g, 0, 17, 3.6, 9.5, 0.02, 0.06, "glass_pane")
        for q in range(1, 9):
            fbox(g, q * 0.4 - 1.8, 17, 0.05, 9.5, 0.08, 0.03, "lit_white")
        for q in range(1, 24):
            fbox(g, 0, 17 + q * 0.4, 3.6, 0.05, 0.08, 0.03, "lit_white")
        disc(g, 0, 28.6, 0.95, 0.05, 0.08, "lit_white")
        disc(g, 0, 28.6, 0.8, 0.13, 0.03, "roof_iron")
        for q in range(9):
            fbox(g, q - 4, 30.6, 0.35, 0.6, 0.02, 0.05, "roof_side")
        lettering(g, "EDIFICIO DE ESPECIALIDADES", 0, 32.9, 0.42, 0.55, "lit_white")
        lettering(g, "C.C.S.S.", 0, 32, 0.42, 0.6, "lit_white")
    export("hospital")


def centro_colon():
    """Edificio Centro Colon, 1976: stacked bands of ribbed concrete over a tall glazed ground floor, blue rim at the top, low block behind."""
    reset()
    s = Site("centro-colon")
    w, d, y = s.w - 3, 40, 21.5
    box(0, 64, -FOOT, s.w, 45, FOOT + 8.5, "lit_cement")
    box(0, 64, 8.5, s.w, 45, 0.4, "roof_slab")
    box(0, y, -FOOT, w + 1, d + 1, FOOT + 0.05, "lit_step")
    floors, z0, fh = 11, 6.4, 3.45
    top = z0 + floors * fh
    box(0, y, 0, w - 3, d - 3, top + 1.5, "roof_smoke")
    for f, n in ((wall_frame(0, y - d / 2, 0), w), (wall_frame(w / 2, y, 90), d), (wall_frame(0, y + d / 2, 180), w), (wall_frame(-w / 2, y, 270), d)):
        for i, u in enumerate(spread(round(n / 3.4), n - 3)):
            for k in range(floors):
                fbox(f, u, z0 + k * fh + 1.6, 3.1, fh - 1.6, -1.5, 0.05, "glass_pane" if (i * 5 + k * 3) % 4 else "roof_curtain")
            fbox(f, u, 0.9, 3.1, 4.9, -1.5, 0.06, "glass_pane")
            fbox(f, u + 1.6, 0, 0.5, 6.4, -1.5, 0.6, "lit_cement")
        fbox(f, 0, 3.2, n - 3, 0.35, -1.45, 0.3, "lit_cement")
    for k in range(floors):
        z = z0 + k * fh
        out = 1.4 if k == 0 else 0
        box(0, y, z, w + out, d + out, 1.65, "lit_concrete")
        box(0, y, z + 1.4, w + out + 0.25, d + out + 0.25, 0.25, "lit_cement")
        box(0, y, z - 0.02, w + out - 0.4, d + out - 0.4, 0.1, "roof_side")
    # The flared blue rim.
    bm = bmesh.new()
    ring = lambda g, z: [bm.verts.new((sx * (w / 2 + g), y + sy * (d / 2 + g), z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    rs = [ring(-1.5, top + 0.4), ring(0.9, top + 0.4), ring(1.7, top + 2.6), ring(-1.5, top + 2.6)]
    for a, b in zip(rs, rs[1:]):
        for i in range(4):
            bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    bm.faces.new(rs[3])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    new_object(bm, "lit_bluerim")
    box(6, y, top + 2.6, 12, 9, 3.4, "lit_cement")
    # Steps, ramp rail and shop signs along the pavement.
    f = wall_frame(0, 1.2, 0)
    for i in range(4):
        fbox(f, 14, -0.6, 9, 0.75 + i * 0.16, 0, 2 - i * 0.4, "lit_step")
    for u, m in ((-18, "roof_flagred"), (-10, "roof_blue"), (3, "lit_yellowframe"), (22, "roof_flagred")):
        fbox(f, u, 3.5, 5, 1, -1.6, 0.3, m)
    export("centro-colon")


def arte():
    """Museo de Arte Costarricense, the 1940 airport terminal: white walls, clay tile roofs, control tower, round terrace, arched timber windows."""
    reset()
    s = Site("arte")
    W, T, D = "lit_white", "sheet_clay", "roof_timberdoor"

    def pane(f, u, v, w, h, rail=False):
        prism(arch(w + 0.16, h + 0.08), 0.05, D, lambda a, b, o: f(u + a, v + b, o))
        prism(arch(w - 0.14, h - 0.1), 0.09, "glass_pane", lambda a, b, o: f(u + a, v + 0.08 + b, o))
        fbox(f, u, v, 0.08, h - 0.1, 0.09, 0.04, D)
        for k in range(1, int(h / 0.45)):
            fbox(f, u, v + k * 0.45, w - 0.1, 0.05, 0.09, 0.04, D)
        if rail:
            fbox(f, u, v - 0.2, w + 0.9, 0.2, 0, 0.75, W)
            for i in range(8):
                fbox(f, u - w / 2 - 0.35 + i * (w + 0.7) / 7, v, 0.04, 0.95, 0.65, 0.04, "roof_iron")
            fbox(f, u, v + 0.95, w + 0.8, 0.06, 0.64, 0.06, "roof_iron")

    def rounded(x0, x1, y0, y1, r, z, h, mat):
        """Box with round corners, seen from above."""
        pts = [(cx + r * math.cos(t), cy + r * math.sin(t)) for cx, cy, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 1), (x0 + r, y0 + r, 2), (x1 - r, y0 + r, 3)) for t in (math.pi / 2 * (a + i / 5) for i in range(6))]
        prism(pts, h, mat, lambda a, b, o: (a, b, z + o))

    # Long hall, front gallery with the name, entrance under a railed terrace.
    box(1, 11, -FOOT, 28, 12, FOOT + 7.6, W)
    hip_roof(1, 11, 7.6, 29.4, 13.4, 2.6, T)
    f = wall_frame(8, 5, 0)
    for u in (-1.5, 0, 1.5):
        pane(f, u, 5, 1.1, 2)
    fbox(f, 0, 4.75, 5, 0.2, 0, 0.4, W)
    box(-7.7, 3, -FOOT, 13.6, 6.6, FOOT + 4.4, W)
    hip_roof(-7.7, 3, 4.4, 14.8, 7.8, 2, T)
    f = wall_frame(-7.7, -0.3, 0)
    lettering(f, "MUSEO", -2.4, 3, 0, 0.85, "roof_iron")
    lettering(f, "DE ARTE COSTARRICENSE", 0, 2, 0, 0.75, "roof_iron")
    box(6.8, 3.4, -FOOT, 15.4, 5.2, FOOT + 4.1, W)
    box(6.8, 3.2, 4.1, 15.4, 5.6, 0.12, "roof_maroon")
    f = wall_frame(6.8, 0.8, 0)
    curve = [(6 * math.cos(math.pi * i / 14), 1.9 + 1.5 * math.sin(math.pi * i / 14)) for i in range(15)]
    prism([(-6, 0.1), (6, 0.1), *curve], 0.05, "roof_side", lambda a, b, o: f(a, b, o))
    for i in range(6):
        fbox(f, (i - 2.5) * 1.9, 0.1, 1.7, 2.5, 0.05, 0.04, "glass_pane")
    for i in range(40):
        fbox(f, (i - 19.5) * 0.38, 4.2, 0.05, 0.9, -0.1, 0.05, "roof_maroon")
    fbox(f, 0, 5.1, 15.2, 0.09, -0.12, 0.09, "roof_maroon")
    # Two-storey pavilion.
    x0, x1, y0, y1 = 14.4, 27, -7, 8
    rounded(x0, x1, y0, y1, 1.6, -FOOT, FOOT + 8.4, W)
    rounded(x0 - 0.5, x1 + 0.5, y0 - 0.5, y1 + 0.5, 1.6, 8.4, 0.35, W)
    hip_roof((x0 + x1) / 2, (y0 + y1) / 2, 8.7, x1 - x0 + 1.8, y1 - y0 + 1.8, 2.9, T)
    f = wall_frame((x0 + x1) / 2, y0, 0)
    for sx in (-1, 1):
        for du in (-0.62, 0.62):
            pane(f, sx * 3.5 + du, 5, 1, 2.2)
            pane(f, sx * 3.5 + du, 1.3, 1, 2.5)
        fbox(f, sx * 3.5, 1, 2.6, 0.25, 0, 0.35, W)
        for t in around(12):
            if math.sin(t) > -0.1:
                fbox(f, sx * 3.5 + 1.45 * math.cos(t), 3.55 + 0.9 * math.sin(t), 0.12, 0.08, 0, 0.12, "roof_iron")
    pane(f, 0, 4.7, 1.4, 2.9, True)
    fbox(f, 0, 0, 1.7, 3.1, 0, 0.1, D)
    for v in range(4):
        for du in (-0.4, 0.4):
            fbox(f, du, 0.25 + v * 0.7, 0.6, 0.5, 0.1, 0.05, "roof_reddoor")
    for turn, x in ((90, x1), (270, x0)):
        g = wall_frame(x, 0.5, turn)
        for u in (-4, 0, 4):
            pane(g, u, 5, 1, 2.2)
            if turn == 90:
                pane(g, u, 1.3, 1, 2.5)
    # Round terraces at the south end.
    for x, y, r, z in ((-20, 7, 8.5, 3.6), (-17.5, 12, 4.5, 4.6)):
        lathe(x, y, -FOOT, [(r, 0), (r, FOOT + z), (r + 0.25, FOOT + z), (r + 0.25, FOOT + z + 0.9), (r, FOOT + z + 0.9), (r, FOOT + z + 0.12)], W, 40)
        lathe(x, y, z + 0.12, [(r, 0), (r, 0.05)], "roof_maroon", 40)
    f = wall_frame(-18, -1.55, 0)
    prism(arch(1.3, 2.7), 0.35, "roof_side", lambda a, b, o: f(a, b, o - 0.1))
    # Control tower.
    x, y = 7, 21
    box(x, y, -FOOT, 5.4, 5.4, FOOT + 12.4, W)
    box(x, y, 12.2, 6.8, 6.8, 0.3, W, 0.05)
    box(x, y, 12.4, 4.9, 4.9, 3.1, W)
    hip_roof(x, y, 15.5, 6.6, 6.6, 1.5, T)
    for turn in (0, 90, 180, 270):
        a = math.radians(turn)
        g = lambda r: wall_frame(x + math.sin(a) * r, y - math.cos(a) * r, turn)
        for v in (5, 8.6):
            pane(g(2.7), 0, v, 0.95, 2, True)
        fbox(g(2.45), 0, 12.5, 1, 2.5, 0, 0.08, D)
        for u in (-1.75, -1.1, 1.1, 1.75):
            pane(g(2.45), u, 13.1, 0.45, 1.6)
        for i in range(15):
            fbox(g(3.3), (i - 7) * 0.46, 12.5, 0.04, 0.9, 0, 0.04, "roof_iron")
        fbox(g(3.3), 0, 13.4, 6.6, 0.07, -0.02, 0.07, "roof_iron")
    for sx in (-1, 1):
        for sy in (-1, 1):
            lathe(x + sx * 2.7, y + sy * 2.7, 9.9, [(0.35, 0), (0.85, 0.7), (0.85, 0.95), (0.2, 1.4)], W, 14)
    export("arte")



def ninos():
    """Hospital Nacional de Ninos: north front of coloured frames, balconies and blue glass bays; emergency wing with rainbow window hoods on Calle 20."""
    reset()
    s = Site("ninos")
    s.rings[0] = [q for q in s.rings[0] if q[1] > -3]  # the outline includes the entrance canopy, built below
    W = "lit_white"
    top, z0, fh = 14.2, 3.7, 3.5
    s.block(top, W)
    s.block(top + 0.3, "roof_slab", top)
    f = wall_frame(0, 0, 0)
    n = s.w
    for g, m, (x, y) in s.walls(8):
        if y < 6:
            continue
        for u in spread(round(m / 4.4), m):
            for k in range(4):
                fbox(g, u, 1.2 + k * 3.5, 2.9, 1.7, 0.02, 0.05, "glass_pane")
                fbox(g, u, 1.05 + k * 3.5, 3.1, 0.15, 0, 0.2, "lit_cement")
    # North front, 25 bays: B blue glass, W balcony, P screen of pierced blocks.
    bays = "BWWPPWWBPPWWPPWWBPPWWBPPW"
    b = n / len(bays)
    Y, G, B = "lit_kidyellow", "lit_kidgreen", "lit_kidblue"
    for i, kind in enumerate(bays):
        u = (i + 0.5) * b - n / 2
        frame = Y if (i // 5) % 2 == 0 else G
        fbox(f, u, 1, b - 0.9, 1.9, 0.02, 0.06, "glass_pane")
        fbox(f, u - b / 2, 0, 0.45, z0, 0, 1.3, B if i % 3 else W)
        for k in range(3):
            v = z0 + k * fh
            edge = B if kind == "B" else (Y if (k + i // 5) % 2 else G)
            fbox(f, u, v, b, 0.4, 0, 1.55, edge)
            fbox(f, u - b / 2, v, 0.4, fh, 0, 1.55, B if kind == "B" or bays[i - 1] == "B" else frame)
            if kind == "B":
                fbox(f, u, v + 0.4, b - 0.4, fh - 0.4, 0, 1.45, "roof_smoke")
                for q in range(2):
                    for du in (-0.25, 0.25):
                        fbox(f, u + du * b, v + 0.55 + q * 1.5, b * 0.44, 1.35, 1.45, 0.04, "glass_pane" if (i + k + q) % 2 else "roof_curtain")
            elif kind == "W":
                fbox(f, u, v + 0.45, b - 1.3, 2.4, 0.02, 0.05, "glass_pane")
                for du in (-0.25, 0, 0.25):
                    fbox(f, u + du * b, v + 0.45, 0.09, 2.4, 0.07, 0.04, W)
                fbox(f, u, v + 1.4, b - 0.4, 0.07, 1.4, 0.06, W)
                for q in range(14):
                    fbox(f, u + (q - 6.5) * (b - 0.5) / 14, v + 0.4, 0.04, 1, 1.41, 0.04, W)
            else:
                fbox(f, u, v + 0.4, b - 0.4, fh - 0.4, 0, 1.35, "lit_blockwhite")
                for q in range(8):
                    fbox(f, u, v + 0.6 + q * 0.37, b - 0.5, 0.05, 1.35, 0.015, "lit_blockgrey")
                for q in range(11):
                    fbox(f, u + (q - 5) * 0.4, v + 0.4, 0.04, fh - 0.4, 1.35, 0.015, "lit_blockgrey")
        fbox(f, u, z0 + 3 * fh, b, 0.4, 0, 1.6, Y if i < 13 else G)
    # Heartbeat on the first screen.
    beat = [(-15, 0), (-13.6, 0), (-13.1, 0.9), (-12.4, -1), (-11.8, 0.5), (-11.4, 0), (-10.2, 0)]
    beat = [(u - 0.0 - n / 2 + 4 * b + 12.6, v + z0 + 2 * fh + 2) for u, v in beat]
    for (a, c), (d, e) in zip(beat, beat[1:]):
        prism([(a, c - 0.05), (d, e - 0.05), (d, e + 0.05), (a, c + 0.05)], 0.05, B, lambda p, q, o: f(p, q, 1.38 + o))
    # Set-back top floor under a green slab, and plant on the roof.
    box(28, 12, top, 58, 17, 3.1, W)
    t = wall_frame(28, 3.5, 0)
    for u in spread(18, 57):
        fbox(t, u, top + 1, 2.8, 1.5, 0.02, 0.05, "glass_pane")
    box(28, 12, top + 3.1, 61, 20, 0.6, G)
    box(-6, 5, top, 5, 3, 3.2, "lit_cement")
    lathe(-6, 5, top + 3.2, [(1, 0), (1, 1.4)], "lit_cement", 14)
    # Entrance canopy, forecourt sign, clipped bushes.
    box(16, -7, 3.1, 24, 11, 0.45, W)
    for x in (6, 16, 26):
        box(x, -11.6, -FOOT, 0.35, 0.35, FOOT + 3.1, B)
    fbox(f, 16, 0.1, 6, 2.8, 0.1, 0.06, "glass_pane")
    box(-22, -19, -FOOT, 7, 0.5, FOOT + 2.1, "lit_cement")
    g = wall_frame(-22, -19.25, 0)
    lettering(g, "HOSPITAL NACIONAL DE NI\u00d1OS", 0, 1.35, 0, 0.42, "roof_iron")
    lettering(g, "DR. CARLOS S\u00c1ENZ HERRERA", 0, 0.75, 0, 0.42, "roof_iron")
    for x in range(-50, 0, 3):
        if x % 4:
            dome(x, -3.6, 0, 1.2, 1.1, "roof_hedge", 10, 4)
    # Emergency wing on Calle 20: white upper floor over an ambulance bay.
    # Calle 20 lies higher than Paseo Colon.
    flat = wall_frame(58.9, 72, 90)
    e = lambda u, v, o: flat(u, v + 1.35 if v > -FOOT else v, o)
    out = 4.4
    fbox(e, 0, 3.7, 46, 5, 0, out, W)
    fbox(e, 0, 8.7, 46.3, 0.2, 0, out + 0.15, "roof_maroon")
    fbox(e, -17.5, -FOOT, 11, FOOT + 3.7, 0, out - 0.4, W)
    fbox(e, 21, -FOOT, 4, FOOT + 3.7, 0, out - 0.4, "lit_kidyellow")
    fbox(e, 3.5, -FOOT, 31, FOOT + 0.06, 0, out, "lit_step")
    fbox(e, 3.5, 0, 31, 3.7, 0.02, 0.05, "lit_cream")
    fbox(e, 3.5, 0, 31, 1.3, 0.07, 0.03, "lit_kidyellow")
    fbox(e, -17.5, 2.5, 10.4, 1, out - 0.4, 0.05, "glass_pane")
    for u, v, w, h, m in ((-22, 0, 1.2, 1.4, "lit_kidorange"), (-20, 0.5, 1.8, 1.7, "lit_kidred"), (-17.6, 0, 1.6, 0.6, "lit_kidorange"), (-15.4, 0.7, 1.6, 0.8, "lit_kidred"), (-12.5, 0, 1, 3.6, "lit_kidred")):
        fbox(e, u, v, w, h, out - 0.4, 0.04, m)
    fbox(e, 0, 3.05, 9, 0.35, out - 0.2, 0.1, "roof_flagred")
    colours = ["lit_kidindigo"] * 2 + ["lit_kidteal"] * 2 + ["lit_kidsky"] * 2 + ["lit_kidyellow"] * 2 + ["lit_kidorange"] * 2 + ["lit_kidred"]
    for i, m in enumerate(colours):
        u = -10.5 + i * 3.05
        fbox(e, u, 5.5, 0.85, 0.95, out, 0.04, "glass_pane")
        fbox(e, u, 6.5, 1.5, 0.28, out, 0.8, m)
        for sx in (-1, 1):
            prism([(0, 5.35), (0.8, 4.7), (0.8, 6.5), (0, 6.5)], 0.26, m, lambda a, c, o: e(u + sx * 0.62 - 0.13 + o, c, out + a))
    # The hospital's logo: heartbeat, two eyes and a smile.
    line = [(-3, 0.3), (-2.7, 0.7), (-2.45, -0.3), (-2.15, 1.1), (-1.8, -0.8), (-1.5, 0.9), (-1.25, 0.1), (-1, 0.4)]
    smile = [(-1 + 1.1 - 1.1 * math.cos(math.pi * q / 10), 0.4 - 1.2 * math.sin(math.pi * q / 10)) for q in range(11)]
    tail = [(1.2, 0.4), (1.5, -0.7), (1.75, 0.3), (2, -0.7), (2.4, 1.5)]
    for pts, m in ((line, "lit_kidteal"), (smile, "lit_kidyellow"), (tail, "lit_kidred")):
        for (a, c), (d, h) in zip(pts, pts[1:]):
            k = 0.13 / math.hypot(d - a, h - c)
            ox, oy = -(h - c) * k, (d - a) * k
            prism([(a - ox, c - oy), (d - ox, h - oy), (d + ox, h + oy), (a + ox, c + oy)], 0.06, m, lambda p, q, o: e(-18.4 + p * 0.8, 7.3 + q * 0.8, out + o))
    for du in (-0.25, 0.4):
        disc(e, -18.3 + du, 7.75, 0.11, out, 0.06, "lit_kidred", 10)
    lettering(e, "HOSPITAL NACIONAL DE NI\u00d1OS", -18, 5.6, out, 0.5, "roof_iron")
    lettering(e, "Dr. Carlos S\u00e1enz Herrera", -18, 4.95, out, 0.45, "roof_iron")
    # Ambulance in the bay.
    a = 7.0
    e = lambda u, v, o: flat(u, v + 1.65, o)
    fbox(e, 5, 0.45, 4.9, 1.75, a - 1.9, 1.8, W, 0.12)
    fbox(e, 7.6, 0.45, 0.9, 1, a - 1.85, 1.7, W, 0.1)
    for o in (a - 1.93, a - 0.1):
        fbox(e, 4.4, 1.35, 3.3, 0.6, o, 0.03, "roof_side")
        fbox(e, 5, 0.95, 4.8, 0.18, o, 0.03, "lit_kidorange")
        for u in (3.4, 6.8):
            disc(e, u, 0.42, 0.36, o - 0.02, 0.1, "roof_side", 12)
    fbox(e, 6, 2.2, 0.3, 0.14, a - 1.7, 1.4, "roof_flagred")
    export("ninos")


def coca(d=55.0):
    """Mercado de la Coca-Cola: three long tin-roofed sheds with deep eaves on struts over a row of stalls, plank walls above."""
    reset()
    w = math.dist((-1031.8, 251.0), (-945.7, 241.7))
    eave, bay = 6.2, d / 3
    box(0, d / 2, -FOOT, w, d, FOOT + eave, "lit_plank")
    box(0, d / 2, -FOOT, w + 7, d + 7, FOOT + 0.12, "lit_step")
    e = wall_frame(-w / 2, d / 2, 270)
    for k in range(3):
        y0 = k * bay
        front, back = (3.4 if k == 0 else 0), (3.4 if k == 2 else 0)
        # Seen from the west end, depth runs right to left.
        roof = [(-(y0 - front - d / 2), eave - front * 0.18), (-(y0 + bay / 2 - d / 2), eave + 2.1), (-(y0 + bay + back - d / 2), eave - back * 0.18)]
        prism([*roof, *[(u, v + 0.14) for u, v in roof[::-1]]], w + 5, "sheet_rust", lambda a, b, o: e(a, b, 2.5 - o))
        prism([(-(y0 - d / 2), eave - 0.1), (-(y0 + bay / 2 - d / 2), eave + 2.05), (-(y0 + bay - d / 2), eave - 0.1)], w, "lit_plank", lambda a, b, o: e(a, b, -o))
        box(0, y0 + bay / 2, eave + 2, w * 0.9, 2.2, 0.9, "sheet_rust")
    goods = ("lit_kidorange", "lit_kidgreen", "lit_kidyellow", "lit_kidred", "roof_hedge")
    awnings = ("lit_kidred", "lit_kidblue", "lit_kidgreen", "lit_kidyellow")
    for f, n in ((wall_frame(0, 0, 0), w), (wall_frame(w / 2, d / 2, 90), d), (wall_frame(0, d, 180), w), (e, d)):
        long = n > 60
        for i, u in enumerate(spread(round(n / 3.5), n)):
            r = (i * 7919 + round(n)) % 11
            if r < 4:
                fbox(f, u, 0.12, 3, 2.7, 0.02, 0.05, "sheet_shutter")
            else:
                fbox(f, u, 0.12, 3, 2.7, 0.02, 0.04, "roof_side")
                fbox(f, u, 0.12, 2.8, 0.85, 0.05, 0.8, "lit_plank")
                for q in range(6):
                    fbox(f, u - 1.15 + q * 0.46, 0.97, 0.42, 0.22 + 0.06 * (q % 3), 0.1, 0.7, goods[(q + r) % 5], 0.05)
                fbox(f, u, 2.35, 2.7, 0.07, 0.5, 0.07, "glass_globe")
            fbox(f, u - 1.7, 0, 0.3, eave - 0.6, 0, 0.2, "lit_cement")
            if r % 3:
                a = awnings[(i + r) % 4]
                for q in range(6):
                    prism([(0, 3.35), (1.5, 2.75), (1.5, 2.82), (0, 3.42)], 0.5, a if q % 2 else "lit_white", lambda p, v, o: f(u - 1.5 + q * 0.5 + o, v, p))
            else:
                fbox(f, u, 3, 3, 0.7, 0.05, 0.12, awnings[(i * 3 + r) % 4])
            for q in range(7):
                fbox(f, u - 1.5 + q * 0.5, 3.8, 0.04, eave - 4.2, 0, 0.03, "roof_timber")
            if i % 3 == 1:
                fbox(f, u, 4.3, 1.3, 0.8, 0.02, 0.05, "glass_pane")
            if long and i % 2:
                prism([(0, 4), (0.15, 4), (3.1, eave - 0.75), (3.1, eave - 0.6), (2.9, eave - 0.6)], 0.14, "roof_timber", lambda p, v, o: f(u - 1.75 + o, v, p))
    f = wall_frame(0, 0, 0)
    fbox(f, 0, eave - 1.7, 17, 1.4, 3.1, 0.15, "lit_kidred")
    lettering(f, "MERCADO DE LA COCA-COLA", 0, eave - 1.25, 3.25, 0.95, "lit_white")
    for u, text in ((-30, "SODA"), (-19, "VERDURAS"), (20, "FRUTAS"), (32, "SODA")):
        fbox(f, u, 3.5, 3.2, 0.7, 1.6, 0.1, "lit_white")
        lettering(f, text, u, 3.68, 1.7, 0.42, "roof_flagred")
    export("coca")



def amor(d=13.6):
    """Amor de Barrio: dark concrete, open ground floor, yellow-railed terrace, a hung box of timber slats, two stair towers."""
    reset()
    w = math.dist((828.9, 85.4), (863.3, 81.8))
    C, K, Y = "lit_darkconcrete", "roof_black", "lit_railyellow"
    front, side = wall_frame(0, 0, 0), wall_frame(w / 2, d / 2, 90)
    back, left = wall_frame(0, d, 180), wall_frame(-w / 2, d / 2, 270)
    box(0, d / 2 + 0.6, -FOOT, w - 1.2, d - 1.2, FOOT + 12, "roof_side")
    for f, n in ((back, w), (left, d)):
        fbox(f, 0, -FOOT, n, FOOT + 12, -0.6, 0.6, C)
        for u in spread(round(n / 4), n):
            for v in (5.6, 9):
                fbox(f, u, v, 1.6, 1.3, 0.02, 0.05, "glass_pane")
    # Ground floor: piers, dark bays with an orange counter, glazing with black bars, chamfered corner entrance.
    for f, n, solid in ((front, w, (0, 7)), (side, d, (3,))):
        k = round(n / 4.3)
        for i, u in enumerate(spread(k, n)):
            fbox(f, u - n / k / 2 + 0.4, -FOOT, 0.8, FOOT + 4.2, -0.5, 0.6, C)
            if i in solid:
                fbox(f, u, -FOOT, n / k, FOOT + 4.2, -0.5, 0.52, C)
                continue
            fbox(f, u + 0.4, 0, n / k - 0.8, 3.7, -0.55, 0.05, "glass_pane" if f is side or i % 3 == 2 else "roof_side")
            if f is front:
                fbox(f, u + 0.4, -FOOT, n / k - 0.8, FOOT + 0.75, -0.5, 0.35, "lit_kidorange")
                fbox(f, u + 0.4, 0.95, n / k - 0.8, 0.09, -0.3, 0.1, Y)
                for q in (-1, 1):
                    fbox(f, u + 0.4 + q, 2.2, 0.5, 1.2, -0.48, 0.1, "lit_slat")
            for q in range(5):
                fbox(f, u + 0.4 + (q - 2) * (n / k - 0.9) / 5, 0, 0.06, 3.7, -0.49, 0.05, "roof_iron")
            for v in (1.3, 2.6):
                fbox(f, u + 0.4, v, n / k - 0.8, 0.06, -0.49, 0.05, "roof_iron")
        fbox(f, 0, 3.7, n, 0.5, -0.5, 0.55, C)
    # Terrace slab with a cut corner, its louvres and yellow railing.
    o = 1.7
    plan = [(-w / 2, 0.5), (-w / 2, -o), (w / 2 - 1, -o), (w / 2 + o, 1), (w / 2 + o, d), (w / 2 - 1, d), (w / 2 - 1, 0.5)]
    prism(plan, 0.95, C, lambda a, b, z: (a, b, 4.2 + z))
    edges = [((-w / 2, -o), (w / 2 - 1, -o)), ((w / 2 - 1, -o), (w / 2 + o, 1)), ((w / 2 + o, 1), (w / 2 + o, d))]
    for (ax, ay), (bx, by) in edges:
        n = math.dist((ax, ay), (bx, by))
        e = wall_frame((ax + bx) / 2, (ay + by) / 2, math.degrees(math.atan2(by - ay, bx - ax)))
        for v in (5.45, 5.75, 6.15):
            fbox(e, 0, v, n, 0.08 if v < 6 else 0.12, -0.12, 0.1, Y)
        k = max(2, round(n / 1.7))
        for i in range(k + 1):
            fbox(e, (i / k - 0.5) * (n - 0.1), 5.1, 0.1, 1.1, -0.12, 0.1, Y)
        if n > 6:
            for u in spread(round(n / 4.3), n):
                fbox(e, u, 4.4, 3.5, 0.5, 0, 0.03, "roof_side")
                for q in range(16):
                    fbox(e, u + (q - 7.5) * 0.21, 4.42, 0.07, 0.46, 0.03, 0.03, "lit_cement")
    # Letters on the cut corner.
    c = wall_frame(w / 2 + 0.35, -o / 2 + 0.5, 45)
    for text, v in (("AMOR DE", 6.05), ("BARRIO", 4.95)):
        lettering(c, text, 0, v, 0.7, 1.35, "lit_white")
    # Hung box of slats: three broken rows, uneven gaps and tones.
    x0, z0, z1, deep = -w / 2 + 6.2, 7.3, 12.1, 8.4
    bx, bw = (x0 + w / 2 + 0.9) / 2, w / 2 + 0.9 - x0
    box(bx, deep / 2 - 0.45, z0, bw - 0.3, deep + 0.6, z1 - z0 - 0.4, "roof_side")
    for f, n in ((wall_frame(bx, -0.9, 0), bw), (wall_frame(w / 2 + 0.9, deep / 2 - 0.45, 90), deep + 0.9)):
        fbox(f, 0, z0 - 0.15, n, 0.15, -0.3, 0.35, K)
        for q in range(int(n / 0.27)):
            u = (q + 0.5) * 0.27 - n / 2
            for row in range(3):
                r = (q * 7919 + row * 104729) % 23
                if r == 5:
                    continue
                v = z0 + row * 1.62 + ((q * 31 + row * 17) % 5) * 0.05
                fbox(f, u, v, 0.245, 1.55 - (0.35 if r % 6 == 0 else 0), 0.02 + 0.05 * (r % 3), 0.05, ("lit_slat", "lit_slatlight", "lit_slatdark")[r % 3])
        for u in (-n / 2 + 0.06, n / 2 - 0.06):
            fbox(f, u, z0, 0.14, z1 - z0 + 0.1, -0.05, 0.2, "lit_white")
    # Glazed steel canopy rising toward the corner.
    for q in range(12):
        x = x0 + (q + 0.5) * bw / 12
        box(x, deep / 2 - 0.6, 13.3, 0.12, deep + 1.4, 0.22, "roof_iron")
    for y in (-1.2, 1.6, 4.6, 7.6):
        box(bx, y, 13.25, bw + 0.4, 0.14, 0.24, "roof_iron")
    box(bx, deep / 2 - 0.6, 13.5, bw + 0.4, deep + 1.4, 0.07, "roof_frost")
    for x in (x0 + 0.4, bx, w / 2 + 0.5):
        for y in (-0.6, deep - 0.8):
            box(x, y, z1 - 0.4, 0.18, 0.18, 1.7, "roof_iron")
    # West stair tower, and the glazed one on Calle 21 with a concrete fin and yellow edge.
    box(-w / 2 + 2.9, 4, -FOOT, 5.8, 9.4, FOOT + 13.6, C)
    f = wall_frame(-w / 2 + 2.9, -0.7, 0)
    for q in range(1, 5):
        fbox(f, q * 1.16 - 2.9, 0, 0.05, 13.6, 0, 0.03, K)
    fbox(f, 0.5, 6.9, 4.4, 1, 0.02, 0.06, "glass_pane")
    for q in range(5):
        fbox(f, -1.7 + q * 1.1, 6.9, 0.08, 1, 0.08, 0.05, K)
    prism([(0, 4.15), (1.9, 4.5), (1.9, 5.1), (0, 5.3)], 5.9, C, lambda a, b, z: f(-2.95 + z, b, a))
    shutter(f, 0.5, 0, 4.2, 3, "lit_blackpaint")
    box(w / 2 - 2, d - 2.6, -FOOT, 6, 5.2, FOOT + 14.2, C)
    f = wall_frame(w / 2 + 1, d - 2.6, 90)
    fbox(f, 0.9, 5.2, 3.2, 8.6, 0.02, 0.05, "glass_pane")
    for q in range(5):
        fbox(f, 0.9 + (q - 2) * 0.78, 5.2, 0.08, 8.6, 0.07, 0.07, "roof_iron")
    for q in range(9):
        fbox(f, 0.9, 5.2 + q * 1.06, 3.2, 0.08, 0.07, 0.07, "roof_iron")
    fbox(f, 2.62, 5.1, 0.14, 8.8, 0.02, 0.2, Y)
    fbox(f, 1.6, 0.1, 1.5, 3.4, 0.02, 0.08, Y)
    fbox(f, 1.6, 0.2, 1.2, 3.1, 0.1, 0.03, "roof_side")
    export("amor")


def casafelix():
    """Purple house with teal trim on Avenida Central: garage block, set-back house with a porch, white geometric railings."""
    reset()
    w, d = math.dist((807.5, -9.4), (823.7, -11.1)), 32.8
    P, T, W = "lit_plum", "lit_teal", "lit_white"
    f = wall_frame(0, 0, 0)
    gx, gw = -w / 2 + 3.1, 6.2

    def grille(e, u, v, a, h, ornate):
        """White frame, glass and wrought-iron bars."""
        fbox(e, u, v, a + 0.24, h + 0.24, 0, 0.08, W)
        fbox(e, u, v + 0.12, a, h, 0.08, 0.03, "glass_pane")
        n = round(a / 0.32)
        for i in range(1, n):
            fbox(e, u - a / 2 + i * a / n, v + 0.12, 0.035, h, 0.2, 0.03, W)
        for i in range(0, 5):
            fbox(e, u, v + 0.12 + i * h / 4 - 0.02, a, 0.04, 0.2, 0.03, W)
        if ornate:
            for i in range(n):
                for t in around(8):
                    fbox(e, u - a / 2 + (i + 0.5) * a / n + 0.12 * math.cos(t), v + 0.12 + h * 0.875 + 0.12 * math.sin(t), 0.05, 0.05, 0.2, 0.04, W)

    # Garage block.
    box(gx, d / 2, -FOOT, gw, d, FOOT + 6.6, P)
    for v, h, o in ((6.35, 0.35, 0.16), (5.35, 0.14, 0.12)):
        fbox(f, gx, v, gw + 0.2, h, 0, o, T)
    fbox(f, gx, 5.22, gw + 0.2, 0.13, 0, 0.22, W)
    grille(f, gx + 0.3, 3.45, 3.3, 1.6, False)
    fbox(f, gx + 0.3, 3.05, 4.1, 0.36, 0, 0.22, T)
    fbox(f, gx + 0.3, 2.35, 4.7, 0.16, 0, 0.18, T)
    fbox(f, gx + 0.3, -0.3, 4, 2.55, -0.05, 0.08, T)
    for q in range(1, 5):
        fbox(f, gx + 0.3, -0.3 + q * 0.51, 4, 0.04, 0.03, 0.01, "lit_tealdark")
    fbox(f, gx + gw / 2 - 0.25, 0, 0.09, 5, 0, 0.12, T)
    # House behind the garden, floor a metre above the street.
    hx0, hx1 = gx + gw / 2, w / 2
    box((hx0 + hx1) / 2, (d + 4.6) / 2, -FOOT, hx1 - hx0, d - 4.6, FOOT + 4.9, P)
    bay, r = 3.9, 1.1
    pts = [(hx1 - bay, 6), (hx1 - bay, 3), (hx1 - r, 3)] + [(hx1 - r + r * math.sin(t), 3 + r - r * math.cos(t)) for t in (math.pi / 2 * k / 6 for k in range(1, 7))] + [(hx1, 6)]
    for z, h, g, m in ((-FOOT, FOOT + 4.9, 0, P), (4.75, 0.32, 0.12, T)):
        prism([(x + (g if x > hx1 - 1.2 else -g if x < hx1 - bay + 0.1 else 0), y - (g if y < 5 else 0)) for x, y in pts], h, m, lambda a, b, o: (a, b, z + o))
    e = wall_frame((hx0 + hx1 - bay) / 2, 4.6, 0)
    run = hx1 - bay - hx0
    fbox(e, 0, 4.75, run, 0.32, 0, 0.14, T)
    fbox(e, 0, 3.45, run, 0.16, 0, 1.7, T)
    fbox(e, 0, 3.33, run, 0.12, 0, 1.6, W)
    grille(e, -run / 2 + 1.35, 1.15, 1.7, 1.9, True)
    fbox(e, run / 2 - 1.3, 0.75, 1.1, 2.35, 0, 0.1, T)
    fbox(e, run / 2 - 1.3, 0.85, 0.85, 2.1, 0.1, 0.04, "glass_pane")
    for u in (-0.4, run / 2 - 0.35):
        x, y, _ = e(u, 0, 1.45)
        lathe(x, y, 0.7, [(0.15, 0), (0.15, 2.7)], T, 12)
    b = wall_frame(hx1 - bay / 2 - 0.4, 3, 0)
    grille(b, 0.35, 1.15, 1.5, 1.9, True)
    prism([(0.17 * math.cos(t), 0.27 * math.sin(t)) for t in around(14)], 0.07, W, lambda a, c, o: b(-1.15 + a, 2.6 + c, o))
    prism([(0.11 * math.cos(t), 0.2 * math.sin(t)) for t in around(14)], 0.1, "glass_pane", lambda a, c, o: b(-1.15 + a, 2.6 + c, o))
    # Garden: terrace, wall with teal cap, railing of nested rectangles, steps with a sloping rail.
    gate = 1.7
    sx = hx1 - bay - gate / 2 - 0.1
    box((hx0 + hx1) / 2, 3.4, -FOOT, hx1 - hx0, 3.2, FOOT + 0.7, "lit_cement")
    box((hx0 + hx1) / 2, 1.2, -FOOT, hx1 - hx0, 2.2, FOOT + 0.3, "roof_hedge")
    for a, c in ((hx0, sx - gate / 2), (sx + gate / 2, hx1)):
        n, m = c - a, (a + c) / 2
        box(m, 0.12, -FOOT, n, 0.24, FOOT + 0.95, P)
        box(m, 0.12, 0.95, n + 0.04, 0.3, 0.09, T)
        k = max(1, round(n / 1.25))
        for i in range(k):
            u, a2 = a + (i + 0.5) * n / k, n / k - 0.08
            for g, h0 in ((0, 0), (0.17, 0.15), (0.34, 0.3)):
                ww, hh = a2 - 2 * g, 0.92 - 2 * h0
                for q in (-1, 1):
                    fbox(f, u + q * (ww / 2 - 0.02), 1.06 + h0, 0.04, hh, -0.16, 0.04, W)
                    fbox(f, u, 1.04 + h0 + (hh if q > 0 else 0), ww, 0.04, -0.16, 0.04, W)
            fbox(f, u, 1.06, 0.04, 0.92, -0.16, 0.04, W)
        for u in (a + 0.18, c - 0.18):
            box(u, 0.12, -FOOT, 0.36, 0.36, FOOT + 1.12, P)
    for q in range(5):
        box(sx, 0.3 + q * 0.35, -FOOT, gate, 0.36, FOOT + 0.05 + q * 0.14, "lit_step")
    for q in (-1, 1):
        for k in range(7):
            box(sx + q * (gate / 2 - 0.05), 0.3 + k * 0.28, 0.1 + k * 0.1, 0.04, 0.04, 0.95, W)
        for h in (0.4, 0.98):
            prism([(0.2, h + 0.05), (2.1, h + 0.72), (2.1, h + 0.77), (0.2, h + 0.1)], 0.05, W, lambda a, c, o: (sx + q * (gate / 2 - 0.05) + o, a, c))
    for x, y, r, m in ((hx0 + 1, 1.3, 0.8, "roof_hedge"), (hx0 + 2.4, 1.2, 0.65, "roof_flower"), (hx0 + 3.6, 1.4, 0.95, "roof_hedge"), (hx1 - 1.8, 1.3, 0.7, "roof_hedge")):
        dome(x, y, 0.3, r, r * 1.3, m, 10, 4)
    # Lattice mast of the building next door, and a street sweeper's bin.
    mx = -w / 2 - 0.55
    box(mx, 0.1, -FOOT, 0.75, 0.6, FOOT + 3.9, "lit_mastblue")
    for q in (-1, 1):
        box(mx + q * 0.33, 0.1, 3.9, 0.09, 0.09, 5.2, "lit_mastblue")
    for k in range(9):
        prism([(-0.33, 0), (-0.25, 0), (0.33, 0.55), (0.25, 0.55)][:: 1 if k % 2 else -1], 0.05, "lit_mastblue", lambda a, c, o: (mx + (a if k % 2 else -a), 0.1 + o, 3.9 + k * 0.57 + c))
    box(gx - 0.6, -2.1, -0.4, 0.62, 0.72, 1.05, "lit_bingreen", 0.03)
    box(gx - 0.6, -2.1, 0.65, 0.68, 0.78, 0.09, "lit_bingreen", 0.02)
    # Orange blossoms in the street trees, which the map places in front.
    for k in range(40):
        t, h = k * 2.4, 4.2 + (k * 7 % 6) * 0.42
        r = 2.35 * math.sqrt(1 - ((h - 5) / 2.1) ** 2)
        dome((1.5 if k % 2 else 8.6) + r * math.cos(t), -2 + r * math.sin(t), h, 0.13, 0.2, "lit_kidorange", 6, 2)
    export("casafelix")



def rubble(f, n, v0, v1, seed=0):
    """Dark volcanic stone wall: irregular lighter and darker stones."""
    fbox(f, 0, v0, n, v1 - v0, 0, 0.05, "lit_basaltdark")
    cols, rows = max(1, round(n / 1.35)), max(1, round((v1 - v0) / 0.85))
    for i in range(cols):
        for j in range(rows):
            k = (i * 7919 + j * 104729 + seed) % 97
            a, c = n / cols, (v1 - v0) / rows
            u, v = (i + 0.5) * a - n / 2 + (k % 5 - 2) * 0.04, v0 + (j + 0.5) * c
            pts = [((a * 0.47 - 0.05 * ((k >> q) % 3)) * math.cos(t), (c * 0.52 - 0.04 * ((k >> q) % 2)) * math.sin(t)) for q, t in enumerate(around(6, 0.3 + k % 4 * 0.2))]
            prism(pts, 0.03 + 0.012 * (k % 4), ("lit_basaltmid", "lit_basaltgrey", "lit_basaltmid", "lit_basaltbrown")[k % 4], lambda p, q, o: f(max(-n / 2, min(n / 2, u + p)), max(v0, min(v1, v + q)), 0.05 + o))


def shutter(f, u, v, w, h, mat="sheet_shutter", out=0.02):
    """Roller shutter with its box."""
    fbox(f, u, v, w, h, out, 0.05, mat)
    for q in range(1, int(h / 0.28)):
        fbox(f, u, v + q * 0.28, w, 0.03, out + 0.05, 0.02, "lit_shuttershade")
    fbox(f, u, v + h, w + 0.2, 0.42, out, 0.4, "roof_shutterbox", 0.04)


def bars(f, u, v, w, h, out=0.02, mat="roof_iron", step=0.2):
    """Dark window behind security bars."""
    fbox(f, u, v, w, h, out, 0.05, "glass_pane")
    for q in range(max(2, round(w / step))):
        fbox(f, u + ((q + 0.5) / max(2, round(w / step)) - 0.5) * w, v, 0.035, h, out + 0.1, 0.04, mat)
    for q in (0, 0.5, 1):
        fbox(f, u, v + q * h - 0.02, w + 0.06, 0.05, out + 0.1, 0.05, mat)


def tag(f, u, v, w, h, fill, line, out=0.03, seed=1):
    """Spray-painted lettering: a fat outline, a fill leaning over it, and a highlight. The words are invented."""
    text = ("SOL", "RIO", "SJO", "PURA", "NOVA", "CALI")[seed % 6]
    size = h * 1.3
    lean = lambda k, dy: (lambda a, b, o: f(u + (a - u) * min(1.25, w / (len(text) * size * 0.62)) * k + (b - v) * 0.22, b + dy, o))
    for du, dv in ((-0.05, 0), (0.05, 0), (0, 0.05), (0, -0.05), (0.09, -0.08)):
        lettering(lean(1, dv * h), text, u + du * h, v + h * 0.03, out, size, line)
    lettering(lean(1, 0), text, u, v + h * 0.03, out + 0.03, size, fill)


def mesh_fence(f, n, h, v=0.0, mat="lit_wire"):
    for i in range(round(n / 2.4) + 1):
        fbox(f, (i / round(n / 2.4) - 0.5) * n, v - 1, 0.07, h + 1, 0, 0.07, mat)
    for q in (0.05, h / 2, h):
        fbox(f, 0, v + q, n, 0.05, 0.01, 0.05, mat)
    for i in range(int(n / 0.6)):
        for d in (-1, 1):
            u = (i + 0.5) * 0.6 - n / 2
            prism([(u - d * 0.5, v), (u - d * 0.5 + 0.03, v), (u + d * 0.5 + 0.03, v + h), (u + d * 0.5, v + h)][::d], 0.015, mat, lambda a, b, o: f(max(-n / 2, min(n / 2, a)), b, 0.03 + o))


def parked(x, y, turn, paint):
    """Plain car for private yards."""
    f = wall_frame(x, y, turn)
    fbox(f, 0, 0.3, 4.1, 0.6, -0.85, 1.7, paint, 0.1)
    prism([(-1.4, 0.88), (1.1, 0.88), (0.7, 1.42), (-1.1, 1.42)], 1.5, "roof_side", lambda a, b, o: f(a, b, o - 0.75))
    fbox(f, -0.2, 1.4, 1.75, 0.06, -0.72, 1.44, paint)
    for u in (-1.25, 1.25):
        for o in (-0.88, 0.74):
            disc(f, u, 0.32, 0.32, o, 0.14, "roof_side", 12)


def biblioteca():
    """Biblioteca Nacional, 1971: volcanic stone base with iron railing, gold-framed glass behind dark lattice screens, two ribbed concrete floors overhanging."""
    reset()
    s = Site("biblioteca")
    w, d, T = s.w, 34.2, 2.4
    A, Au = "lit_aggregate", "lit_goldframe"
    s.block(T, "lit_basaltdark")
    front, west, east = wall_frame(0, 0, 0), wall_frame(-w / 2, d / 2, 270), wall_frame(w / 2, d / 2, 90)
    rubble(front, w, -2.6, T)
    rubble(west, d, -3.4, T, 5)
    for f, n in ((front, w), (west, d), (east, d)):
        fbox(f, 0, T, n, 0.12, -0.35, 0.45, "lit_basaltgrey")
        for i in range(int(n / 0.28)):
            u = (i + 0.5) * 0.28 - n / 2
            if f is not east and (f is not front or abs(u) > 5.4):
                fbox(f, u, T, 0.035, 1.05, -0.15, 0.035, "roof_iron")
        for q in (0.15, 0.75, 1.05):
            for sx in (-1, 1):
                fbox(f, sx * (n / 4 + 2.7) if f is front else sx * n / 4, T + q, n / 2 - 5.4 if f is front else n / 2, 0.05, -0.16, 0.05, "roof_iron")
    # Ground floor: gold frame, glass and lattice screens.
    box(0, d / 2 + 1.4, T, w - 5, d - 5, 6.1, "roof_side")
    for f, n in ((wall_frame(0, 3.9, 0), w - 5), (wall_frame(-w / 2 + 2.5, d / 2 + 1.4, 270), d - 5)):
        k = round(n / 5.8)
        fbox(f, 0, T, n, 0.7, 0, 0.12, Au)
        for i, u in enumerate(spread(k, n)):
            if n > 40 and abs(u) < 4.5:
                continue
            fbox(f, u, T + 0.7, n / k - 0.3, 5, 0.02, 0.05, "glass_pane")
            fbox(f, u - n / k / 2, T, 0.55, 6.1, 0, 0.5, Au if i % 2 else "roof_side")
            for q in (-0.25, 0.25):
                fbox(f, u + q * n / k, T + 0.7, 0.07, 5, 0.07, 0.07, Au)
            for v in (1.9, 3.4, 4.8):
                fbox(f, u, T + v, n / k - 0.4, 0.07, 0.07, 0.07, Au)
            # Screen hung in front.
            sw, sh, v0 = n / k - 1, 2.6, T + 1.9
            for q in (0, 1):
                fbox(f, u, v0 + q * sh, sw, 0.1, 1.5, 0.1, "roof_iron")
                fbox(f, u + (q - 0.5) * sw, v0, 0.1, sh + 0.05, 1.5, 0.1, "roof_iron")
            for q in (-0.28, 0.28):
                fbox(f, u + q * sw, v0 + sh, 0.13, 1.7, 1.5, 0.1, "roof_iron")
            cols, rows = 7, 5
            for a in range(cols):
                for c in range(rows):
                    x, y = u + ((a + 0.5) / cols - 0.5) * sw, v0 + (c + 0.5) * sh / rows
                    for m in (-1, 1):
                        ax, ay = sw / cols / 2 * m, sh / rows / 2
                        prism([(x - ax, y - ay - 0.05), (x + ax, y + ay - 0.05), (x + ax, y + ay + 0.05), (x - ax, y - ay + 0.05)][::m], 0.05, "roof_iron", lambda p, q, o: f(p, q, 1.52 + o))
    # Two upper floors in halves either side of the entrance, over a white soffit.
    z0, z1 = 8.75, 14.6
    halves = [(-1, -w / 2 - 1.4, -5), (1, 5, w / 2 + 1.4)]
    box(0, 9 + d / 2, z0, 12, d - 18, z1 - z0 - 0.3, A)
    for sx, x0, x1 in halves:
        cx, hw = (x0 + x1) / 2, x1 - x0
        box(cx, d / 2 - 0.3, z0, hw, d + 2, z1 - z0, A)
        box(cx, d / 2 - 0.3, z0 - 0.28, hw - 0.9, d + 1.1, 0.3, "lit_white")
        box(cx, d / 2 - 0.3, z1, hw + 0.5, d + 2.5, 0.14, "roof_slab")
        y0, y1 = -1.3, d + 0.7
        sides = [(wall_frame(cx, y0, 0), hw), (wall_frame(cx, y1, 180), hw)]
        sides.append((wall_frame(x0, d / 2 - 0.3, 270) if sx < 0 else wall_frame(x1, d / 2 - 0.3, 90), d + 2))
        sides.append((wall_frame(x1, 4, 90) if sx < 0 else wall_frame(x0, 4, 270), 10.6))
        for f, n in sides:
            k = round(n / 1.55)
            for i in range(k + 1):
                u = (i / k - 0.5) * (n - 0.2)
                fbox(f, u, z0 - 0.4, 0.2, z1 - z0 + 0.4, 0, 0.36, A)
                if i < k:
                    m = u + n / k / 2
                    for v in (z0 - 0.02, z0 + 2.85, z1 - 0.16):
                        fbox(f, m, v, n / k, 0.16, 0, 0.24, "lit_aggregatelight")
                    # Scalloped lower edge.
                    prism([(-0.6, 0), (0.6, 0), (0.42, -0.24), (-0.42, -0.24)], 0.22, A, lambda a, b, o: f(m + a, z0 + b, o))
                    for v in (z0 + 0.75, z0 + 3.6):
                        fbox(f, m, v, 0.52, 1.6, 0, 0.1, Au)
                        fbox(f, m, v + 0.08, 0.36, 1.44, 0.1, 0.03, "glass_pane")
    # Entrance: tall glass between gold pillars, burst mural, white beam.
    f = wall_frame(0, 3.4, 0)
    fbox(f, 0, T, 9.6, 11.6, 0, 0.1, "glass_pane")
    for u in (-4.8, -2.4, 0, 2.4, 4.8):
        fbox(f, u, T, 0.1, 11.6, 0.1, 0.1, Au)
    for v in range(1, 8):
        fbox(f, 0, T + v * 1.5, 9.6, 0.09, 0.1, 0.1, Au)
    for u in (-3.6, 3.6):
        fbox(f, u, T, 0.9, 12.2, 2.6, 0.9, Au)
    fbox(f, 0, 8.3, 10, 0.9, 0.2, 0.4, "lit_white")
    fbox(f, 0, 14, 10.4, 0.5, 0, 3.6, "lit_white")
    fbox(f, 0, 7.5, 3.6, 4.2, 2.9, 0.15, "lit_cement")
    fbox(f, 0, 7.65, 3.3, 3.9, 3.05, 0.03, "lit_muralgold")
    for i, t in enumerate(around(22)):
        l = 1.1 + 0.55 * ((i * 7) % 4) / 3
        prism([(0.16 * math.cos(t + 1.5), 0.16 * math.sin(t + 1.5)), (l * math.cos(t), l * math.sin(t)), (0.16 * math.cos(t - 1.5), 0.16 * math.sin(t - 1.5))], 0.03, "lit_white" if i % 2 else "lit_cement", lambda a, b, o: f(a, 9.6 + b, 3.08 + o))
    # Wide white steps with gold handrails.
    steps = 13
    for i in range(steps):
        box(0, -2.6 + i * 0.4 - 0.2, -FOOT, 17 - i * 0.55, 5.4 - i * 0.4 + 0.4, FOOT + (i + 1) * T / steps, "lit_step")
    for sx in (-1, 1):
        prism([(-5, 1), (0, T + 1), (0, T + 1.12), (-5, 1.12)], 0.14, Au, lambda a, b, o: (sx * 2.9 + o, a, b))
        for y in (-4.6, -2.4, -0.3):
            box(sx * 2.95, y, 0, 0.07, 0.07, 1 + T * (y + 5) / 5, "roof_iron")
    # Calle 15 side: little yellow canopies over red grilles in the stone.
    for u in spread(6, d - 4):
        fbox(west, u, 0.4, 2, 0.22, 0.1, 0.9, "lit_goldframe")
        fbox(west, u, -1.5, 1.3, 1.7, 0.1, 0.05, "lit_cement")
        for q in range(4):
            prism([(0.12, -1.3 + q * 0.28), (0.6, -1.5 + q * 0.28), (0.6, -1.42 + q * 0.28), (0.12, -1.22 + q * 0.28)], 1.2, "lit_kidred", lambda a, b, o: west(u - 0.6 + o, b, a))
    flag(6.5, -1.2, 6)
    export("biblioteca")


def sinabi():
    """Library offices beside it: pale walls, wide brown parapet, barred strip windows, blue stair tower; painted panel on the pavement."""
    reset()
    s = Site("sinabi")
    s.block(9.4, "lit_palewall")
    s.block(9.5, "roof_slab", 9.4)
    for f, n, (x, y) in s.walls(6):
        fbox(f, 0, 7.9, n + 1, 1.9, 0, 0.75, "lit_taupe")
        k = max(1, round(n / 6))
        for u in spread(k, n):
            for v in (3, 6.2):
                bars(f, u, v, n / k - 1.4, 1.3)
            fbox(f, u, 0.3, n / k - 1.4, 1.3, 0.02, 0.05, "glass_pane")
            fbox(f, u - n / k / 2 + 0.1, 0, 0.12, 7.9, 0, 0.04, "lit_cement")
    box(-4.5, 0.6, -FOOT, 4.2, 4.4, FOOT + 11.9, "lit_bluetower")
    f = wall_frame(-2.4, 0.6, 90)
    for v in (3.4, 7.2):
        bars(f, -1, v, 1, 1.3)
    f = wall_frame(0, 0, 0)
    fbox(f, -9, 2.7, 4.6, 0.9, 0, 1.6, "lit_taupe")
    fbox(f, -9, 0, 3.4, 2.7, 0.1, 0.05, "roof_side")
    # Low stone wall and iron fence to the corner of Calle 17.
    g = wall_frame(6, -2.6, 0)
    fbox(g, 0, -FOOT, 16, FOOT + 0.7, -0.35, 0.35, "lit_basaltdark")
    rubble(g, 16, -0.4, 0.7, 3)
    for i in range(80):
        fbox(g, (i - 39.5) * 0.2, 0.7, 0.03, 1.5, -0.2, 0.03, "roof_iron")
    for v in (0.95, 1.9):
        fbox(g, 0, v, 16, 0.05, -0.21, 0.05, "roof_iron")
    # Advertising panel, painted orange, with a tag.
    p = wall_frame(3, -5.6, 14)
    fbox(p, 0, 0.8, 3.3, 3.6, -0.2, 0.4, "lit_cement")
    fbox(p, 0, 0.95, 3, 3.3, 0.2, 0.02, "lit_kidorange")
    prism([(0.1, 0), (1.5, 0), (1.5, 3.3), (1.25, 2.3), (0.6, 1.3)], 0.02, "lit_cream", lambda a, b, o: p(a, 0.95 + b, 0.22 + o))
    tag(p, 0, 1.15, 2.6, 1, "lit_tagpeach", "lit_tagpurple", 0.24)
    for u in (-1.1, 1.1):
        fbox(p, u, -1, 0.8, 1.8, -0.2, 0.4, "lit_cement")
    export("sinabi")


def sasso():
    """Edificio Sasso, corner of Calle 21: white slab block with grouped windows; corner shop in green tile over a red band."""
    reset()
    s = Site("sasso")
    w, d = s.w, 16.5
    W = "lit_offwhite"
    shop = 13.5
    x0 = -w / 2 + 11
    box((x0 + w / 2) / 2, d / 2, -FOOT, w / 2 - x0, d, FOOT + 19.6, W)
    box((x0 + w / 2) / 2, d / 2, 19.6, w / 2 - x0 + 1, d + 1, 0.4, W)
    for f, n in ((wall_frame((x0 + w / 2) / 2, 0, 0), w / 2 - x0), (wall_frame((x0 + w / 2) / 2, d, 180), w / 2 - x0), (wall_frame(x0, d / 2, 270), d), (wall_frame(w / 2, d / 2, 90), d)):
        k = round(n / 8.2)
        for u in spread(k, n):
            for q in range(4):
                v = 7.2 + q * 3.1
                fbox(f, u, v - 0.25, n / k, 0.22, 0, 0.16, W)
                for du, ww in ((-0.27, 2.6), (0.23, 2.6)):
                    fbox(f, u + du * n / k, v, ww, 1.7, 0.01, 0.05, "glass_pane")
                    for m in (-1, 0, 1):
                        fbox(f, u + du * n / k + m * ww / 3, v, 0.07, 1.7, 0.06, 0.05, "lit_white")
                for du in (-0.02, 0.45):
                    fbox(f, u + du * n / k, v, 1.3, 1.65, 0.01, 0.05, "lit_cement")
            if f is not None:
                shutter(f, u - 1.9, 0, 3.2, 2.7)
                fbox(f, u + 1.9, 0, 3.2, 2.7, 0.02, 0.05, "glass_pane")
        fbox(f, 0, 3.7, n, 0.5, 0, 0.9, "lit_cement")
        fbox(f, 0, 4.7, n, 1.2, 0.01, 0.05, "glass_pane")
    # Corner shop.
    cx = -w / 2 + shop / 2
    box(cx - 0.3, d / 2 - 0.2, -FOOT, shop + 0.6, d + 1.2, FOOT + 2.9, "roof_side")
    box(cx - 0.4, d / 2 - 0.2, 2.9, shop + 1.2, d + 1.8, 0.35, "lit_kidred")
    box(cx - 0.3, d / 2 - 0.2, 3.25, shop + 0.6, d + 1.2, 3.1, "lit_greentile")
    for f, n in ((wall_frame(cx - 0.3, -0.8, 0), shop + 0.6), (wall_frame(-w / 2 - 0.6, d / 2 - 0.2, 270), d + 1.2)):
        for q in range(1, 10):
            fbox(f, 0, 3.25 + q * 0.31, n, 0.025, 0, 0.012, "lit_greenjoint")
        for q in range(int(n / 0.62)):
            fbox(f, (q + 0.5) * 0.62 - n / 2, 3.25, 0.025, 3.1, 0, 0.012, "lit_greenjoint")
        for i, u in enumerate(spread(round(n / 2.7), n)):
            fbox(f, u, 0.75, 2.3, 1.95, 0.01, 0.05, "glass_pane")
            fbox(f, u, 0.85, 1.9, 1.7, 0.06, 0.02, "lit_kidyellow" if i % 3 != 2 else "lit_cement")
            disc(f, u - 0.35, 1.9, 0.5, 0.08, 0.02, "lit_kidblue" if i % 2 else "lit_kidred", 14)
            for q in range(6):
                fbox(f, u, 0.9 + q * 0.32, 2.2, 0.05, 0.11, 0.02, "lit_white")
    export("sasso")


def drinkordie():
    """South side of Avenida 1, from Calle 21: Drink or Die, the grey Vintage Archive house with its red fascia, a corrugated lock-up."""
    reset()
    s = Site("av1-bares")
    w, d = s.w, 25.4
    f = wall_frame(0, 0, 0)
    G, K = "lit_greyhouse", "lit_blackpaint"
    # Drink or Die.
    a, b = -w / 2, -w / 2 + 8.2
    m = (a + b) / 2
    box(m, d / 2, -FOOT, b - a, d, FOOT + 5.4, "lit_slateblue")
    fbox(f, m, 5.2, b - a, 0.35, 0, 0.7, "lit_cement")
    fbox(f, m, 3.1, b - a, 0.35, 0, 1.3, "roof_shutterbox")
    fbox(f, m, -1, b - a, 4.1, 0, 0.1, K)
    for i, u in enumerate(m + q for q in spread(3, b - a)):
        ww = (b - a) / 3 - 0.35
        v0 = 0 if i == 1 else 0.6
        shutter(f, u, v0, ww, 2.05 - v0, K, 0.1)
        fbox(f, u, 2.2, ww, 0.7, 0.11, 0.05, K)
        if i != 1:
            for k in range(3):
                disc(f, u - 0.5 + k * 0.5, 1.75 - 0.1 * k, 0.28, 0.17, 0.02, "lit_tan", 12)
            prism([(-0.55, 1.5), (0.55, 1.5), (0.08, 0.75), (-0.08, 0.75)], 0.02, "lit_tan", lambda p, q, o: f(u + p, q, 0.18 + o))
            for k in range(4):
                prism([(-0.9, 0.7 + k * 0.1), (0.9, 0.95 - k * 0.06), (0.9, 0.98 - k * 0.06), (-0.9, 0.73 + k * 0.1)], 0.02, "lit_tan", lambda p, q, o: f(u + p, q, 0.17 + o))
        else:
            prism([(-0.5, 0.75), (0.1, 0.55), (0.75, 1.1), (0.4, 1.65), (-0.45, 1.6)], 0.02, "lit_goatblue", lambda p, q, o: f(u + p, q, 0.18 + o))
            prism([(-0.6, 1.55), (0.45, 1.6), (0.2, 2), (-0.35, 2.02)], 0.02, "lit_cement", lambda p, q, o: f(u + p, q, 0.2 + o))
            prism([(0, 0.7), (0.3, 0.75), (0.25, 1.05), (-0.05, 0.95)], 0.02, "lit_kidred", lambda p, q, o: f(u + p, q, 0.2 + o))
            for text, du, v in (("OR", -0.75, 1.1), ("DIE", -0.7, 0.35), ("13", 0.75, 1.6)):
                lettering(f, text, u + du, v, 0.17, 0.35, "lit_kidorange")
    lettering(f, "DRINK", m, 2.28, 0.17, 0.72, "lit_tan")
    g = wall_frame(b - 1.2, -0.75, 20)
    fbox(g, 0, 3.75, 2.2, 1.45, 0, 0.18, "lit_white")
    fbox(g, 0, 3.82, 2.06, 1.31, 0.18, 0.02, "lit_slateblue")
    lettering(g, "DRINK", 0, 4.68, 0.19, 0.42, "lit_kidorange")
    lettering(g, "OR DIE", 0, 4.42, 0.19, 0.18, "lit_kidorange")
    disc(g, 0, 4.2, 0.2, 0.19, 0.03, "lit_goatblue", 10)
    lettering(g, "FOOD & DRINKS", 0, 3.87, 0.19, 0.17, "lit_kidorange")
    # Grey house: two bays and a deep recess under a slanted red fascia.
    a, b = b, b + 13.2
    m = (a + b) / 2
    r0, r1 = a + 6, a + 9.8
    box((a + r0) / 2, d / 2, -FOOT, r0 - a, d, FOOT + 7.6, G)
    box((r1 + b) / 2, d / 2, -FOOT, b - r1, d, FOOT + 7.6, G)
    box((r0 + r1) / 2, d / 2 + 1.9, -FOOT, r1 - r0, d - 3.8, FOOT + 7.6, G)
    lathe(r0 - 0.2, 0.95, 0, [(0.95, 0), (0.95, 7.5)], G, 16)
    fbox(f, m, 7.4, b - a + 0.3, 0.25, -4.2, 4.5, "roof_maroon")
    prism([(0.1, 7.4), (0.75, 7.55), (0.35, 8.5), (-0.4, 8.5)], b - a + 0.3, "lit_faded", lambda p, q, o: f(a - 0.15 + o, q, p))
    fbox(f, m, 3.5, b - a, 0.14, 0, 0.16, G)
    fbox(f, a + 3.1, 4.35, 3.7, 2.7, 0.01, 0.06, "glass_pane")
    for q in range(5):
        fbox(f, a + 3.1 + (q - 2) * 0.92, 4.35, 0.08, 2.7, 0.07, 0.06, "roof_iron")
    for v in (4.35, 5.7, 7):
        fbox(f, a + 3.1, v, 3.76, 0.09, 0.07, 0.06, "roof_iron")
    for du in (-1.4, 1.4):
        for q in range(7):
            fbox(f, a + 3.1 + du, 4.42 + q * 0.18, 0.8, 0.11, 0.08, 0.08, "lit_white")
    fbox(f, a + 3.1, 3.72, 1.7, 0.5, 0, 0.35, K)
    lettering(f, "VINTAGE ARCHIVE", a + 3.1, 3.9, 0.36, 0.17, "lit_white")
    fbox(f, a + 3.2, 0.95, 2.9, 1.8, 0.01, 0.05, "glass_pane")
    for q in range(12):
        fbox(f, a + 2 + q * 0.21, 1.05, 0.17, 0.75, 0.07, 0.03, ("lit_kidteal", "lit_blackpaint", "lit_kidgreen", "lit_cement", "lit_slateblue")[q % 5])
    fbox(f, a + 3.2, 2.75, 3.1, 0.55, 0.01, 0.45, "roof_shutterbox", 0.04)
    tag(f, a + 0.95, 1.5, 1.1, 0.42, "lit_white", "lit_greyhouse")
    e = wall_frame((r0 + r1) / 2, 3.8, 0)
    for u in (-0.9, -0.15):
        bars(e, u, 4.4, 0.55, 2.5)
    bars(e, -0.6, 0.3, 1.5, 2.6)
    e = wall_frame(r1, 1.9, 270)
    fbox(e, 0, 0.3, 2.9, 1.9, 0.01, 0.02, "lit_white")
    for q in range(20):
        fbox(e, -1.25 + (q % 5) * 0.6, 0.4 + (q // 5) * 0.45, 0.42, 0.34, 0.03, 0.01, "lit_blackpaint" if (q * 7) % 3 else "lit_cement")
    n = 26
    c = wall_frame(r0 - 0.3, -0.05, 12)
    prism([(1.15 * math.cos(t), 0.36 * math.sin(t)) for t in around(n)], 0.1, K, lambda p, q, o: c(p, 3.95 + q, 0.05 + o))
    lettering(c, "CLEAROOM", 0, 3.85, 0.16, 0.32, "lit_white")
    fbox(f, (r0 + r1) / 2, 0, r1 - r0, 0.95, -0.2, 0.2, G)
    tag(f, (r0 + r1) / 2 - 0.6, 0.2, 1.5, 0.55, "lit_greyhouse", "lit_blackpaint", 0.02, 3)
    u = (r1 + b) / 2
    fbox(f, u, 4.3, 2.5, 2.4, 0.01, 0.05, "glass_pane")
    for q in (-1, -0.33, 0.33, 1):
        fbox(f, u + q * 1.2, 4.3, 0.08, 2.4, 0.06, 0.06, "roof_iron")
    fbox(f, u, 5.5, 2.5, 0.08, 0.06, 0.06, "roof_iron")
    fbox(f, u, 2.75, 1.5, 0.75, 0, 0.3, K)
    lettering(f, "NINETY FOUR P", u, 2.92, 0.31, 0.16, "lit_white")
    fbox(f, u, 0, 1.7, 2.3, 0.01, 0.05, "glass_pane")
    for sx in (-1, 1):
        fbox(f, u + sx * 1.1, 0, 0.5, 2.3, 0.01, 0.25, K)
        tag(f, u + sx * 1.1, 0.4, 0.45, 0.7, "lit_kidred", "lit_kidgreen", 0.27, 2)
        tag(f, u + sx * 1.1, 1.3, 0.45, 0.6, "lit_tagpurple", "lit_white", 0.27, 4)
        lathe(b if sx > 0 else r1, -0.1, 0, [(0.07, 0), (0.07, 7.4)], G, 8)
    # Corrugated lock-up and the brick entrance beside it.
    a, b = b, w / 2
    m = (a + b) / 2
    box(m, d / 2, -FOOT, b - a, d, FOOT + 3.2, "lit_cement")
    prism([(a, 3.2), (b, 3.2), (b, 4.9), (a, 6)], 0.12, "sheet_shutter", lambda p, q, o: f(p, q, o))
    for q in range(int((b - a) / 0.24)):
        fbox(f, a + q * 0.24, 3.2, 0.05, 1.8, 0.12, 0.04, "lit_shuttershade")
    fbox(f, m, 3, b - a, 0.16, 0, 0.9, "lit_white")
    shutter(f, a + 1.85, 0, 3.3, 2.5)
    fbox(f, b - 0.95, 0, 1.4, 1.1, 0.01, 0.06, "lit_brickdark")
    bars(f, b - 0.95, 1.1, 1.3, 1.6, 0.02, "lit_kidred")
    export("av1-bares")


def housepub():
    """Avenida 1, further west: House Pub, Butt's, the little yellow soda, then a fenced car park."""
    reset()
    s = Site("av1-pubs")
    w, d = s.w, 25.3
    f = wall_frame(0, 0, 0)
    K, R = "lit_blackpaint", "lit_pubred"
    a, b = -w / 2, -w / 2 + 8.6
    m = (a + b) / 2
    box(m, d / 2 + 0.6, -FOOT, b - a, d - 1.2, FOOT + 6.6, "lit_cream")
    prism([(1.7, 6.5), (1.7, 6.75), (-d / 2, 8.3), (-d / 2, 6.5)], b - a + 0.5, "sheet_rust", lambda p, q, o: f(a - 0.25 + o, q, p))
    fbox(f, m, 6.1, b - a, 0.45, 0, 1.6, K)
    for u in (a + 0.25, a + 4.4, b - 0.25):
        fbox(f, u, -1, 0.45, 7.3, 0, 0.7, R)
    for u in (a + 2.3, a + 6.2):
        fbox(f, u, 3.1, 3.4, 3, -0.6, 0.05, "lit_white")
        fbox(f, u, 3.1, 3.4, 0.15, -0.6, 1, K)
    shutter(f, a + 2.3, 0, 3.4, 2.5)
    shutter(f, a + 5.75, 0, 2.6, 2.5)
    fbox(f, b - 0.95, 0, 0.95, 2.9, 0.02, 0.05, K)
    for q in range(4):
        for k in range(5):
            fbox(f, b - 1.28 + q * 0.22, 0.2 + k * 0.52 + (q % 2) * 0.2, 0.1, 0.34, 0.07, 0.02, "lit_white")
    # Hanging board of planks.
    for u, ww, v in ((a + 4.4, 2.1, 3.4), (b - 1.1, 1.3, 3)):
        for q in range(7):
            fbox(f, u, v + q * 0.37, ww, 0.35, 0.72, 0.14, "lit_slatdark" if q % 2 else "lit_plankbrown")
        disc(f, u, v + 2.05, 0.3, 0.87, 0.03, "lit_kidorange", 14)
        for text, dv in (("HOUSE", 1.45), ("PUB", 1.15), ("LA CALI", 0.87)):
            lettering(f, text, u, v + dv, 0.87, 0.34 if ww > 2 else 0.24, "lit_white")
        fbox(f, u, v + 0.05, ww + 0.05, 0.7, 0.87, 0.03, R)
        lettering(f, "PILSEN", u, v + 0.25, 0.91, 0.36 if ww > 2 else 0.24, "lit_white")
    # Butt's.
    a, b = b, b + 8.4
    m = (a + b) / 2
    box(m, d / 2, -FOOT, b - a, d, FOOT + 3.3, "lit_slateblue")
    prism([(1.4, 3), (1.4, 3.15), (-1, 3.75), (-1, 3.3)], b - a, "roof_shutterbox", lambda p, q, o: f(a + o, q, p))
    fbox(f, a + 0.95, 0, 1.5, 2.6, 0.02, 0.06, K)
    prism([(-0.6, 1.2), (0.6, 1.2), (0.5, 2.2), (0.15, 1.9), (0, 2.5), (-0.25, 1.95), (-0.5, 2.4)], 0.02, "lit_kidorange", lambda p, q, o: f(a + 0.95 + p, q, 0.08 + o))
    prism([(-0.35, 1.2), (0.35, 1.2), (0.25, 1.8), (0, 1.6), (-0.2, 2)], 0.02, "lit_kidyellow", lambda p, q, o: f(a + 0.95 + p, q, 0.1 + o))
    fbox(f, a + 0.95, 0.25, 0.75, 0.75, 0.08, 0.02, "lit_white")
    for p, q in ((-0.2, 0.42), (0.2, 0.82), (0, 0.62)):
        disc(f, a + 0.95 + p, q, 0.08, 0.1, 0.02, K, 10)
    shutter(f, a + 2.5, 0, 1.2, 2.3, K)
    for q in range(6):
        prism([(-0.3, 0), (0.3, 0.18), (0.05, 0.32), (-0.2, 0.3)][::1 if q % 2 else 1], 0.02, "lit_kidred" if q % 2 else "lit_white", lambda p, v, o: f(a + 2.5 + p, 0.25 + q * 0.32 + v, 0.09 + o))
    bars(f, a + 4.1, 1, 1.3, 1.6)
    fbox(f, a + 5.25, 0, 0.8, 2.6, 0.02, 0.08, K)
    bars(f, a + 6.3, 0, 0.8, 2.6, 0.02, "lit_kidorange", 0.14)
    bars(f, a + 7.5, 0.9, 0.9, 1.7, 0.02, "lit_kidred")
    for u, ww, tilt in ((a + 1.7, 1.6, 0), (a + 3.8, 2.5, 0), (a + 5.9, 1.5, 0)):
        fbox(f, u, 3.75, ww, 2.1 if ww > 2 else 1.7, 0.4, 0.2, K, 0.03)
        fbox(f, u, 3.95, ww - 0.3, 1.7 if ww > 2 else 0.7, 0.6, 0.03, "lit_slateblue")
    lettering(f, "BUTTS", a + 3.8, 4.55, 0.64, 0.95, "lit_kidred")
    prism([(-1, 0), (0.7, 0.12), (1.05, 0.45), (0.65, 0.02), (-1, -0.12)], 0.04, "lit_kidred", lambda p, q, o: f(a + 3.8 + p, 4.35 + q, 0.64 + o))
    for u in (a + 1.7, a + 5.9):
        lettering(f, "Pilsen", u, 4.15, 0.64, 0.36, "lit_white")
    # Soda.
    a, b = b, b + 3.6
    m = (a + b) / 2
    box(m, 4, -FOOT, b - a, 8, FOOT + 3.4, "lit_kidyellow")
    fbox(f, m, 3, b - a, 1.1, 0, 0.6, "lit_cement")
    fbox(f, b - 1, 3.05, 2, 1, 0.6, 0.06, "lit_kidyellow")
    for text, v in (("SODA CAFETERÍA", 3.62), ("LA FUENTE DE VIDA", 3.25)):
        lettering(f, text, b - 1, v, 0.67, 0.2, "lit_plankbrown")
    shutter(f, a + 0.8, 0, 1.1, 2.3, "lit_kidorange")
    fbox(f, a + 2.3, 0, 1.3, 2.4, 0.02, 0.05, "roof_side")
    fbox(f, a + 2.3, 0.3, 1.1, 0.9, 0.07, 0.05, "lit_kidred")
    # Car park.
    a, b = b, w / 2
    box((a + b) / 2, d / 2, -FOOT, b - a, d, FOOT + 0.05, "roof_slab")
    mesh_fence(wall_frame((a + b) / 2, 0, 0), b - a, 2.3)
    mesh_fence(wall_frame(w / 2, d / 2, 90), d, 2.3)
    for k, m in enumerate(("lit_white", "lit_cement", "lit_blackpaint", "lit_kidred")):
        parked((a + b) / 2, 4 + k * 5.4, 90, m)
    fbox(f, (a + b) / 2, 2.5, 1.7, 1.2, 0, 0.08, "lit_white")
    lettering(f, "Parqueo", (a + b) / 2, 3.15, 0.09, 0.36, "lit_kidred")
    lettering(f, "Público", (a + b) / 2, 2.7, 0.09, 0.36, "lit_kidred")
    export("av1-pubs")


def angosto():
    """Narrow weathered building beside Amor de Barrio: yellowed plaster, lattice window, tagged shutter."""
    reset()
    s = Site("av1-angosto")
    w = s.w
    s.block(9.8, "lit_oldyellow")
    f = wall_frame(0, 0, 0)
    fbox(f, 0, 7.6, w, 0.22, 0, 0.1, "lit_cement")
    fbox(f, 0, 3.9, w, 1.7, 0.01, 0.03, "lit_cement")
    fbox(f, 0, 5.55, w, 0.12, 0, 0.1, "lit_mastblue")
    fbox(f, -0.6, 5.7, 4.4, 1.8, 0.02, 0.05, "glass_pane")
    for q in range(14):
        for m in (-1, 1):
            u = -2.6 + q * 0.31
            prism([(u, 5.7), (u + 0.03, 5.7), (u + 0.03 + m * 0.6, 7.5), (u + m * 0.6, 7.5)][::m], 0.03, "lit_brickdark", lambda a, b, o: f(max(-2.8, min(1.6, a)), b, 0.08 + o))
    for q in range(5):
        fbox(f, -2.8 + q * 1.1, 5.7, 0.09, 1.8, 0.08, 0.06, "lit_brickdark")
    tag(f, -0.4, 4.05, 3.6, 1.4, "lit_tagpeach", "lit_tagpurple", 0.05, 2)
    for u in (-2, 0, 2):
        bars(f, u, 3, 1.5, 0.7, 0.02, "lit_brickdark")
    fbox(f, 0, 2.7, w, 0.26, 0, 0.8, "lit_mastblue")
    fbox(f, -w / 2 + 0.75, 0, 1.1, 2.6, 0.02, 0.08, "lit_mastblue")
    for q in range(4):
        fbox(f, -w / 2 + 0.75, 0.2 + q * 0.6, 0.85, 0.45, 0.1, 0.03, "lit_oldyellow")
    shutter(f, 0.75, 0, 4, 2.3, "lit_brickdark")
    tag(f, 0.75, 0.2, 3.7, 1.9, "lit_tagpink", "lit_tagnavy", 0.1, 5)
    export("av1-angosto")


def carport(cars=("lit_blackpaint", "lit_cement", "lit_white", "lit_slateblue", "lit_kidred")):
    """Assembly's car park on Avenida 1: open steel sheds behind a mesh fence."""
    reset()
    s = Site("av1-parqueo")
    w, d = s.w, 30.5
    s.block(0.06, "roof_slab")
    f = wall_frame(0, 0, 0)
    fbox(f, 0, -FOOT, w, FOOT + 0.5, -0.2, 0.2, "lit_cement")
    fbox(f, w / 2 - 6, 0.5, 11, 0.8, -0.1, 0.06, "sheet_rust")
    mesh_fence(f, w, 2.4, 0.4, "lit_brickdark")
    mesh_fence(wall_frame(-w / 2, d / 2, 270), d, 2.4, 0.2, "lit_brickdark")
    for y in (7, 23):
        prism([(-5, 3.1), (5, 3.7), (5, 3.82), (-5, 3.22)], w - 2, "sheet_rust", lambda a, b, o: (-w / 2 + 1 + o, y + a, b))
        for i in range(7):
            for q in (-4, 4):
                box((i / 6 - 0.5) * (w - 3), y + q, 0, 0.14, 0.14, 3.2 + q * 0.05, "lit_brickdark")
        for i in range(11):
            if (i * 5 + int(y)) % 7:
                parked((i - 5) * 2.9, y, 90, cars[(i * 3 + int(y)) % 5])
    export("av1-parqueo")


def scrolls(f, n, v, h, mat="lit_white"):
    """Cast-iron railing with paired scrolls."""
    fbox(f, 0, v, n, 0.06, 0, 0.06, mat)
    fbox(f, 0, v + h, n, 0.08, 0, 0.08, mat)
    k = max(1, round(n / 1.15))
    for i in range(k):
        u, r = ((i + 0.5) / k - 0.5) * n, h * 0.23
        for sx in (-1, 1):
            for sv in (0.27, 0.73):
                for t in around(9):
                    fbox(f, u + sx * r * 1.05 + r * math.cos(t), v + h * sv + r * math.sin(t) - 0.03, 0.07, 0.07, 0.01, 0.04, mat)
        fbox(f, u - n / k / 2, v, 0.05, h, 0.01, 0.05, mat)


def mocapan():
    """Casa Josefino on Calle 19: cafe under a blue awning with white arches, stone garden wall with scrolled railing, white house behind, public car park sign."""
    reset()
    s = Site("mocapan")
    w = s.w
    W, B = "lit_white", "lit_awningblue"
    f = wall_frame(0, 0, 0)
    # House behind, green-trimmed.
    back = max(y for _, y in s.rings[0])
    s.rings[0] = [(x, max(y, 5.2)) for x, y in s.rings[0]]
    s.block(7.2, W)
    for g, n, (x, y) in s.walls(5):
        fbox(g, 0, 7, n + 0.6, 0.35, 0, 0.6, "lit_greentrim")
        for u in spread(max(1, round(n / 3.6)), n):
            fbox(g, u, 4.6, 1.7, 1.4, 0.02, 0.05, "glass_pane")
            fbox(g, u, 1, 1.5, 1.8, 0.02, 0.05, "glass_pane")
    hip_roof(0, 5.2 + (back - 5.2) * 0.32, 7.3, w * 0.8, (back - 5.2) * 0.5, 2, "sheet_clay")
    box(-3, 12, 7.2, 6, 5, 2.6, "lit_greentrim")
    # Cafe on the right half.
    a, b = -0.5, w / 2 - 0.3
    m = (a + b) / 2
    box(m, 2.9, -FOOT, b - a, 5, FOOT + 0.45, "lit_cement")
    box(m, 4.6, 0.4, b - a, 1.2, 3.2, W)
    box(m, 3.3, 3.35, b - a, 4.2, 0.2, W)
    prism([(0, 3), (0.12, 3), (-0.9, 4.05), (-1, 3.95)], b - a + 0.4, B, lambda p, q, o: f(a - 0.2 + o, q, p))
    lettering(f, "mocapan", m - 1.6, 3.3, 0.05, 0.75, W)
    n = 4
    for i in range(n + 1):
        u = a + 0.15 + (b - a - 0.3) * i / n
        fbox(f, u, 0.4, 0.24, 2.9, -0.35, 0.24, W)
        if i < n:
            c, r = u + (b - a - 0.3) / n / 2, (b - a - 0.3) / n / 2 - 0.12
            if i == n - 1:
                for t in (math.pi * (q + 0.5) / 12 for q in range(12)):
                    for rr in (r, r - 0.25):
                        fbox(f, c + rr * math.cos(t), 1.85 + rr * math.sin(t), 0.16, 0.16, -0.3, 0.1, W)
                for q in range(3):
                    fbox(f, c, -0.4, 2 - q * 0.1, 0.55 + q * 0.14, -0.1 - q * 0.3, 0.4, "lit_step")
            else:
                fbox(f, c, 0.45, 2 * r, 0.12, -0.33, 0.2, W)
                scrolls(wall_frame(c, 0.3, 0), 2 * r, 0.55, 0.62)
                fbox(f, c, 1.35, 2 * r, 1.9, -0.32, 0.04, "glass_pane")
                for q in (-0.5, 0, 0.5):
                    fbox(f, c + q * 2 * r, 1.35, 0.08, 1.9, -0.28, 0.06, B)
    rubble(wall_frame(m - 1.2, -0.02, 0), b - a - 2.6, -0.6, 0.45)
    for u in (m, m + 1.5, b - 1.2):
        lathe(u, 1.6, 2.45, [(0.05, 0.9), (0.06, 0.45), (0.32, 0.4), (0.38, 0.15), (0.2, 0)][::-1], "roof_maroon", 12)
    # Garden and railing on the left half, with the JOSEFINO banner.
    a, b = -w / 2, -0.7
    m, n = (a + b) / 2, b - a
    box(m, 2.7, -FOOT, n, 5, FOOT + 0.3, "roof_hedge")
    fbox(f, m, -FOOT, n, FOOT + 0.8, -0.3, 0.3, "lit_basaltdark")
    rubble(wall_frame(m, 0, 0), n, -0.6, 0.8, 9)
    scrolls(wall_frame(m, 0.1, 0), n, 0.85, 0.8)
    for i in range(round(n / 0.45)):
        fbox(f, a + 0.2 + i * 0.45, 1.65, 0.09, 1.4, -0.2, 0.05, W)
    fbox(f, m, 2.9, n, 0.06, -0.2, 0.06, "lit_kidyellow")
    fbox(f, m + 0.8, 1.35, 4.9, 1.7, 0.1, 0.04, "lit_plankbrown")
    lettering(f, "JOSEFINO", m + 0.8, 2, 0.15, 0.9, W)
    lettering(f, "GASTRONOMÍA, ARTE, MODA, SALUD Y ENTRETENIMIENTO", m + 0.8, 1.72, 0.15, 0.15, W)
    for x in (a + 1.2, a + 4, b - 1):
        dome(x, 2.4, 0.3, 0.9, 1.5, "roof_hedge", 10, 4)
    # Sign of the car park next door.
    g = wall_frame(w / 2 + 2.4, -0.1, 0)
    for u in (-1.2, 1.2):
        fbox(g, u, -1, 0.08, 5, -0.05, 0.08, "lit_brickdark")
    fbox(g, 0, 3.2, 3.3, 2, 0.04, 0.1, "lit_slateblue")
    for text, v, m in (("PARQUEO", 4.55, "lit_tan"), ("PÚBLICO", 3.95, "lit_tan"), ("SA-RE", 3.35, W)):
        lettering(g, text, 0, v, 0.15, 0.58, m)
    mesh_fence(wall_frame(w / 2 + 5.6, 0.1, 0), 10, 2.4)
    export("mocapan")


def esquina():
    """Corner of Calle 19 and Paseo de las Damas: rounded two-storey corner covered in a geometric mural, columned porch, white fence."""
    reset()
    s = Site("esquina-mural")
    w = s.w
    W = "lit_white"
    s.block(7, W)
    s.block(7.15, "roof_slab", 7)
    paints = ("lit_muralblue", "lit_kidred", "lit_muralsky", "lit_greenmural", "lit_cement", "lit_blackpaint", "lit_kidorange")
    edges = [(f, n) for f, n, (x, y) in s.walls(1.5) if x < 1.5 and y < 8]
    k = 0
    for f, n in edges:
        for i in range(max(5, round(n * 4.5))):
            k += 1
            u, v, m = ((k * 37) % 89 / 89 - 0.5) * (n - 1.2), 0.3 + (k * 53) % 97 / 97 * 5.7, paints[(k * 5) % 7]
            if k % 4 == 0:
                for t in around(4, 0.6 * k):
                    prism([(0, 0), (0.5 * math.cos(t - 0.3), 0.5 * math.sin(t - 0.3)), (0.75 * math.cos(t), 0.75 * math.sin(t)), (0.5 * math.cos(t + 0.3), 0.5 * math.sin(t + 0.3))], 0.02, m, lambda a, b, o: f(max(-n / 2, min(n / 2, u + a)), max(0, v + b), 0.03 + o))
            elif k % 4 == 1:
                for q in range(5):
                    fbox(f, max(-n / 2 + 0.5, min(n / 2 - 0.5, u)), v + q * 0.16, 0.9, 0.07, 0.03, 0.02, "lit_blackpaint" if k % 8 == 1 else m)
            else:
                a = 0.7 + (k % 4) * 0.4
                prism([(-a, 0), (a * 0.3, 0), (a, a), (-a * 0.3, a)], 0.015 + 0.004 * (k % 3), m, lambda p, q, o: f(max(-n / 2, min(n / 2, u + p)), v + q, 0.02 + o))
        fbox(f, 0, 7, n, 0.3, 0, 0.12, "lit_cement")
    # Porch side toward the cafe: columns, balcony slab, fence.
    f = wall_frame(w / 4 + 0.6, 0, 0)
    n = w / 2 - 1.4
    fbox(f, 0, 0, n, 3.3, 0.01, 0.04, "roof_side")
    for u in spread(3, n):
        fbox(f, u, 0.2, 1.1, 2.5, 0.05, 0.05, "glass_pane")
        fbox(f, u, 4.4, 1.5, 1.5, 0.02, 0.05, "glass_pane")
    fbox(f, 0, 3.3, n + 0.4, 0.4, 0, 1.8, W)
    for i in range(4):
        x, y, _ = f((i / 3 - 0.5) * n, 0, 1.6)
        lathe(x, y, -1, [(0.17, 0), (0.17, 4.3)], W, 12)
    g = wall_frame(w / 4 + 0.6, -2.4, 0)
    fbox(g, 0, -FOOT, n + 1, FOOT + 0.8, -0.2, 0.2, W)
    for i in range(6):
        fbox(g, (i / 5 - 0.5) * (n + 1), 0, 0.35, 2, -0.25, 0.35, W)
    for i in range(int(n / 0.18)):
        fbox(g, (i + 0.5) * 0.18 - n / 2, 0.8, 0.03, 1.5, -0.12, 0.03, "roof_iron")
    # Red bus-lane sign on the pavement.
    p = wall_frame(w / 2 - 1, -5, 0)
    fbox(p, 0, -1, 0.08, 4.2, -0.05, 0.08, "lit_cement")
    fbox(p, 0, 1.6, 0.85, 1.75, 0.03, 0.04, "lit_white")
    fbox(p, 0, 2.7, 0.85, 0.65, 0.07, 0.01, "lit_kidred")
    for text, v, sz, m in (("VÍA", 3.05, 0.2, W), ("EXCLUSIVA", 2.8, 0.14, W), ("SOLO", 2.4, 0.2, "lit_kidred"), ("INGRESO A", 2.2, 0.13, "lit_kidred"), ("HOSPITAL", 2.02, 0.13, "lit_kidred")):
        lettering(p, text, 0, v, 0.08, sz, m)
    export("esquina-mural")


def almacen():
    """Hospital warehouse behind the railway yard: concrete panels with green squares, orange loading bays under a canopy."""
    reset()
    s = Site("almacen")
    s.block(9, "lit_concrete")
    s.block(9.1, "roof_slab", 9)
    for f, n, (x, y) in s.walls(10):
        for i in range(round(n / 2.6)):
            fbox(f, (i + 0.5) * 2.6 - n / 2, 0, 0.09, 9, 0, 0.06, "lit_cement")
        for u, v, a, h in ((-0.33, 5, 2.2, 1.9), (-0.18, 4.6, 2.2, 1.9), (0.06, 3.9, 5, 5), (0.24, 5.2, 1.9, 1.7), (0.38, 4.4, 2.4, 2.4)):
            fbox(f, u * n, v, a, h, 0.02, 0.12, "lit_greenmural")
        if n > 30:
            for u in spread(4, n - 4):
                shutter(f, u, 0, 5, 2.6, "lit_kidorange")
            fbox(f, 0, 3.1, n - 2, 0.16, 0, 3, "sheet_rust")
            for i in range(6):
                fbox(f, (i / 5 - 0.5) * (n - 3), 0, 0.16, 3.1, 2.8, 0.16, "lit_railyellow")
    export("almacen")


def cenacgate():
    """CENAC, the old liquor factory of 1887: carved stone gateway, ochre walls with sundial, battered stone buttress along Calle 15."""
    reset()
    s = Site("cenac-portal")
    w = s.w
    O, G, C = "lit_ochrewall", "lit_carvedstone", "lit_cream"
    f = wall_frame(0, 0, 0)

    def wall(g, n, h, a=None):
        fbox(g, 0, -FOOT, n, FOOT + h, -0.5, 0.5, O)
        fbox(g, 0, h, n + 0.1, 0.35, -0.6, 0.72, C, 0.04)
        fbox(g, 0, -1, n, 1.5, 0, 0.08, "lit_ochredark")

    # Either side of the gate.
    gx = -4.6
    wall(wall_frame((-w / 2 + gx - 2.9) / 2, 0, 0), gx - 2.9 + w / 2, 4.6)
    wall(wall_frame((gx + 2.9 + w / 2) / 2, 0, 0), w / 2 - gx - 2.9, 5.4)
    for u, m in ((gx - 4.1, "lit_cement"), (gx + 4, "lit_tagpink")):
        fbox(f, u, 1.1, 1.3, 3, 0.05, 0.04, m)
        fbox(f, u, 1.5, 0.8, 1.2, 0.09, 0.02, "lit_white")
    # Gateway.
    g = wall_frame(gx, 0, 0)
    opening = [(1.55 * math.cos(math.pi * q / 14), 2.9 + 1.0 * math.sin(math.pi * q / 14)) for q in range(15)]
    prism([(-2.9, 0), (-1.55, 0)] + opening[::-1] + [(1.55, 0), (2.9, 0), (2.9, 5), (-2.9, 5)], 1.3, G, lambda a, b, o: g(a, b, o - 0.6))
    for sx in (-1, 1):
        for q in range(8):
            fbox(g, sx * 2.25, 0.1 + q * 0.6, 1.4 if q % 2 else 1.15, 0.55, 0.7, 0.12, G, 0.03)
        fbox(g, sx * 2.35, -0.6, 1.5, 0.9, 0.6, 0.35, G)
        fbox(g, sx * 2.45, 5.35, 0.85, 1.9, -0.4, 0.95, G)
        fbox(g, sx * 2.45, 7.2, 1.1, 0.25, -0.5, 1.15, G)
        x, y, _ = g(sx * 2.45, 0, 0.07)
        dome(x, y, 7.45, 0.45, 0.5, G, 8, 4)
        x, y, _ = g(sx * 1.95, 0, 1.1)
        lathe(x, y, 3.3, [(0.05, 0), (0.17, 0.15), (0.2, 0.5), (0.05, 0.75)], "glass_globe", 6)
    fbox(g, 0, 5, 6.3, 0.4, -0.7, 1.6, G, 0.05)
    crest = [(-2, 0), (2, 0), (1.85, 1), (1.25, 1.5), (1.1, 2.2)] + [(1.1 * math.cos(math.pi * q / 10), 2.2 + 0.6 * math.sin(math.pi * q / 10)) for q in range(1, 10)] + [(-1.1, 2.2), (-1.25, 1.5), (-1.85, 1)]
    prism(crest, 0.8, G, lambda a, b, o: g(a, 5.4 + b, o - 0.3), 0.04)
    disc(g, 0, 7, 0.62, 0.5, 0.14, "lit_ochredark", 16)
    disc(g, 0, 7, 0.42, 0.62, 0.08, G, 12)
    for sx in (-1, 1):
        disc(g, sx * 1.2, 6.1, 0.34, 0.5, 0.12, G, 12)
    x, y, _ = g(0, 0, 0.1)
    urn(x, y, 8.2, G, 0.9)
    for q in range(12):
        fbox(g, (q - 5.5) * 0.26, 0, 0.045, 3.2, -0.2, 0.045, "roof_iron")
    for v in (0.3, 1.6, 2.9):
        fbox(g, 0, v, 3.1, 0.06, -0.21, 0.06, "roof_iron")
    # Plaque and sundial.
    fbox(f, 3.4, 2.4, 1.9, 1.6, 0.05, 0.05, "lit_ochredark")
    for text, v in (("CENTRO", 3.5), ("NACIONAL", 3.2), ("DE LA", 2.9), ("CULTURA", 2.6)):
        lettering(f, text, 3.4, v, 0.11, 0.28, "lit_kidorange")
    prism([(-1.35, 0), (1.35, 0), (1.35, 2.7), (0.9, 3), (0, 3.15), (-0.9, 3), (-1.35, 2.7)], 0.14, "lit_carvedlight", lambda a, b, o: f(7 + a, 1.75 + b, o))
    fbox(f, 7, 2.05, 1.9, 2.35, 0.14, 0.03, "lit_cement")
    for q in range(9):
        t = math.pi * (1.1 + 0.8 * q / 8)
        prism([(0, 0), (1.5 * math.cos(t - 0.03), 1.5 * math.sin(t - 0.03)), (1.5 * math.cos(t + 0.03), 1.5 * math.sin(t + 0.03))], 0.02, "lit_white", lambda a, b, o: f(7 + max(-0.95, min(0.95, a)), 4 + max(-1.95, b), 0.17 + o))
    fbox(f, 7, 0.7, 1.9, 0.95, 0, 0.12, "lit_cement")
    # Calle 15: stone buttress leaning in, then ochre wall.
    e, n = s.edge((570.8, 244.5), (573.6, 298.8))
    wall(e, n, 6)
    a = -n / 2 + 8
    prism([(2, -FOOT), (1.7, 0), (0.35, 6.2), (0, 6.2), (0, -FOOT)], 16, "lit_basaltmid", lambda p, q, o: e(a - 8 + o, q, p))
    fbox(e, a, 6.2, 16.2, 0.35, -0.1, 0.65, C)
    for i in range(16):
        for j in range(9):
            k = (i * 31 + j * 17) % 7
            v = 0.1 + j * 0.68
            prism([(1.72 - v * 0.2178, v), (1.77 - v * 0.2178, v), (1.77 - (v + 0.6) * 0.2178, v + 0.6), (1.72 - (v + 0.6) * 0.2178, v + 0.6)], 0.92, ("lit_basaltgrey", "lit_basaltmid", "lit_basaltbrown")[k % 3], lambda p, q, o: e(a - 7.95 + i + o, q, p))
    for q in range(4):
        x, y, _ = e(-n / 2 + 1 + q * 1.3, 0, 3.4)
        lathe(x, y, -1, [(0.05, 0), (0.04, 7.5)], "lit_cement", 6)
    # Avenida 3: lower ochre wall, red sheet roofs behind.
    e, n = s.edge((530, 234.3), (557.2, 231.2))
    wall(e, n, 4.4)
    for u in spread(4, n):
        fbox(e, u, 1.2, 1.6, 2, 0.02, 0.05, "lit_ochredark")
    x, y, _ = e(0, 0, -3)
    export("cenac-portal")


def columnata():
    """Plaza de la Libertad Electoral: curved white colonnade, broad steps between ramps, bronze-brown monument, flags."""
    reset()
    W = "lit_whitestone"
    R, n = 13.5, 7
    mid = 7.5  # the arc is deepest here, its ends reach toward the street
    at = lambda t, r: (r * math.sin(t), mid + 4.6 - r * math.cos(t) * -1 - R)
    span = [(-0.92 + 1.84 * i / (n - 1)) for i in range(n)]
    for i, t in enumerate(span):
        x, y = at(t, R)
        lathe(x, y, 1, [(0.52, 0), (0.52, 0.2), (0.44, 0.25), (0.42, 5.3), (0.55, 5.4), (0.55, 5.6)], W, 18)
    # Entablature following the curve.
    m = 36
    ts = [-1.02 + 2.04 * i / m for i in range(m + 1)]
    for r0, r1, z, h in ((R - 0.5, R + 0.5, 6.6, 0.55), (R - 0.72, R + 0.72, 7.15, 0.4), (R - 0.95, R + 0.95, 7.55, 0.22)):
        pts = [at(t, r1) for t in ts] + [at(t, r0) for t in reversed(ts)]
        prism(pts, h, W, lambda a, b, o: (a, b, z + o))
    # Stage, steps and side walls with slanted ramps.
    prism([at(t, R + 1.6) for t in ts] + [at(1.02, 3), at(-1.02, 3)], FOOT + 1, "lit_plazastone", lambda a, b, o: (a, b, -FOOT + o))
    for i in range(6):
        box(0, 2.6 + i * 0.36, -FOOT, 9.5 - i * 0.2, 1, FOOT + 0.16 + i * 0.16, "lit_bluestep")
    lettering(wall_frame(0, 2.4, 0), "PLAZA DE LA LIBERTAD ELECTORAL", 0, 0.62, 0.05, 0.3, "roof_iron")
    for sx in (-1, 1):
        box(sx * 9.5, 4, -FOOT, 7.4, 1.2, FOOT + 1.9, "lit_taupe")
        box(sx * 9.5, 4, 1.9, 7.6, 1.4, 0.16, W)
        for q in range(4):
            prism([(0, 0.2 + q * 0.42), (2.6, 0.7 + q * 0.42), (2.6, 0.86 + q * 0.42), (0, 0.36 + q * 0.42)], 1.5, W, lambda a, b, o: (sx * (5.2 + a), 2.1 + o, b))
        box(sx * 6.4, 2.6, -FOOT, 3, 1.7, FOOT + 0.35, "lit_taupe")
        for q in range(4):
            x, y = sx * (14.5 + q * 1.2), 4.5 + q * 0.4
            lathe(x, y, -1, [(0.05, 0), (0.035, 7.4)], "lit_cement", 6)
            z = 6.3
            for t, c in ((0.22, "roof_blue"), (0.22, "roof_white"), (0.44, "roof_flagred"), (0.22, "roof_white"), (0.22, "roof_blue")):
                z -= t
                prism([(0, 0), (1.5, -0.55), (1.5, -0.55 + t), (0, t)], 0.03, c, lambda a, b, o: (x + a, y + o, z + b))
        # Leaning tablets.
        for q in range(3):
            box(sx * (14 + q * 1.5), 1.6 + q * 0.5, -1, 0.5, 0.3, 2 - q * 0.25, W)
    # Monument: folded brown form on a white block.
    box(0, 8.6, 1, 2.6, 2, 1.2, W)
    for k, (dx, r, h) in enumerate(((-0.25, 0.95, 3.5), (0.45, 0.7, 2.7))):
        lathe(dx, 8.6 + k * 0.15, 2.2, [(r * 0.75, 0), (r, h * 0.25), (r * 0.62, h * 0.55), (r * 0.72, h * 0.78), (r * 0.25, h)], "lit_bronzebrown", 7)
    export("columnata")



def anden():
    """Railway yard on Paseo de las Damas: planted stone bank, yellow steps up to the platform, long ramp with red railings."""
    reset()
    s = Site("anden")
    w = s.w
    bank = lambda x: s.rise(x, 0) + 0.95
    n = 34
    for i in range(n):
        x, ww = (i + 0.5) * w / n - w / 2, w / n + 0.02
        z = bank(x)
        box(x, 0.25, z - 3, ww, 0.5, 3, "lit_basaltmid")
        box(x, 0.25, z, ww, 0.62, 0.12, "lit_basaltgrey")
        box(x, 5, z - 3, ww, 9, 2.97, "roof_hedge")
        box(x, 9.4, z - 2, ww, 0.3, 2.6, "lit_basaltmid")
    # Yellow steps in pairs.
    for x0 in (-39, -31, -23, -4, 30):
        z = s.rise(x0, -1.8)
        for q in range(8):
            box(x0, -1.6 + q * 0.32, z - 2, 2.6, 0.34, 2.12 + q * 0.13, "lit_railyellow")
        for sx in (-1, 1):
            for q in (0, 1):
                prism([(-1.7, z + 0.5 + q * 0.42), (1, z + 1.55 + q * 0.42), (1, z + 1.61 + q * 0.42), (-1.7, z + 0.56 + q * 0.42)], 0.06, "lit_railyellow", lambda a, b, o: (x0 + sx * 1.35 - 0.03 + o, a, b))
            for y, h in ((-1.6, 1), (-0.3, 1.5), (0.9, 2)):
                box(x0 + sx * 1.35, y, z - 0.3, 0.07, 0.07, h + 0.35, "lit_railyellow")
    # Ramp climbing east with red railings on both sides, and one along the top.
    a, b = -18, 14
    k = 16
    for i in range(k):
        x, t = a + (i + 0.5) * (b - a) / k, (i + 0.5) / k
        z = s.rise(x, -2.2)
        top = z + 0.1 + t * 0.95
        if not -5.6 < x < -2.4:
            box(x, -1.2, z - 2, (b - a) / k + 0.02, 1.7, top - z + 2, "lit_cement")
            for y in (-2, -0.4):
                box(x, y, top, 0.07, 0.07, 1.05, "lit_pubred")
                for h in (0.5, 1.02):
                    box(x, y, top + h, (b - a) / k + 0.03, 0.06, 0.06, "lit_pubred")
    for i in range(round(w / 2.2)):
        x = (i + 0.5) * 2.2 - w / 2
        if x > -20 and not 28 < x < 32:
            z = bank(x)
            box(x, 0.3, z, 0.07, 0.07, 1.05, "lit_pubred")
            for h in (0.5, 1.02):
                box(x, 0.3, z + h, 2.22, 0.06, 0.06, "lit_pubred")
    for x in (-35, -27, 20, 37):
        box(x, -1.4, s.rise(x, -1.4) - 1, 3, 1.1, 1.85, "roof_hedge", 0.15)
    # Platform shelter with the railway's name.
    z = bank(-31) + 0.1
    for x in (-40, -34, -28, -22):
        for y in (11, 15):
            box(x, y, z - 1.5, 0.18, 0.18, 4.6, "lit_railyellow")
    prism([(9.6, 3.0), (13, 3.6), (16.4, 3.0), (16.4, 3.12), (13, 3.74), (9.6, 3.12)], 20.5, "sheet_rust", lambda a, b, o: (-41.2 + o, a, z + b))
    f = wall_frame(-31, 15.2, 0)
    fbox(f, 0, z - 1.5, 18, 3.6, 0, 0.1, "lit_kidorange")
    lettering(f, "INCOFER", -4, z + 1.1, 0.12, 0.85, "roof_iron")
    export("anden")


def calle17():
    """Calle 17 under the railway: painted stone banks, steel bridge, height sign, old brick gatepost, billboard, bus shelter on the Paseo."""
    reset()
    s = Site("calle17")
    (ax, ay), (bx, by) = s.loc(694.9, 253), s.loc(708.3, 249)
    road = s.rise(*s.loc(700.5, 249))
    top = road + 4.4
    turn = math.degrees(math.atan2(by - ay, bx - ax))
    f = wall_frame((ax + bx) / 2, (ay + by) / 2, turn)
    half = math.dist((ax, ay), (bx, by)) / 2
    # Banks either side, grass on top, falling away along the track.
    for sx in (-1, 1):
        prism([(sx * (half - 1.6), top - 0.6), (sx * (half + 9), top - 0.6), (sx * (half + 19), road + 0.6), (sx * (half + 19), road - 3), (sx * (half - 1.6), road - 3)], 6.4, "lit_basaltdark", lambda a, b, o: f(a, b, o - 3.2))
        prism([(sx * (half - 1.6), top - 0.6), (sx * (half + 9), top - 0.6), (sx * (half + 19), road + 0.6), (sx * (half + 19), road + 0.85), (sx * (half + 9), top - 0.35), (sx * (half - 1.6), top - 0.35)], 6.4, "roof_hedge", lambda a, b, o: f(a, b, o - 3.2))
        for q in range(4):
            x, y, _ = f(sx * (half + 1 + q * 2.6), 0, 1.6 - q)
            dome(x, y, top - 0.5, 0.8, 1.3 - q * 0.15, "roof_hedge", 8, 4)
    for o in (-1.9, 1.7):
        fbox(f, 0, top - 0.75, half * 2 - 1, 0.85, o, 0.2, "lit_brickdark")
        for q in range(9):
            fbox(f, (q - 4) * 1.35, top - 0.75, 0.1, 0.85, o - 0.06, 0.32, "lit_brickdark")
    fbox(f, 0, top - 0.3, half * 2 - 1, 0.18, -1.8, 3.6, "roof_timberdoor")
    for q in range(30):
        fbox(f, (q - 14.5) * 1.1, top - 0.12, 0.24, 0.1, -1.1, 2.2, "roof_timberdoor")
    for o in (-0.58, 0.52):
        fbox(f, 0, top - 0.02, 33, 0.12, o, 0.07, "lit_cement")
    # Graffiti on the west bank, facing the avenue.
    tag(f, -half - 5.2, road + 0.9, 7.5, 2.1, "lit_kidgreen", "lit_kidteal", 3.24, 3)
    tag(f, half + 3.6, road + 0.9, 4, 1.7, "lit_kidred", "lit_blackpaint", 3.24, 1)
    # Brick gatepost with plants on top and a painted cat.
    x, y = s.loc(701.6, 216.6)
    z = s.rise(x, y)
    box(x, y, z - 1, 1.05, 1, 6, "lit_brick")
    g = wall_frame(x, y - 0.5, 0)
    for q in range(1, 25):
        fbox(g, 0, z - 0.1 + q * 0.2, 1.05, 0.025, 0, 0.012, "lit_cement")
    for q, (dx, r) in enumerate(((-0.3, 0.35), (0.1, 0.45), (0.35, 0.3))):
        dome(x + dx, y, z + 4.95, r, r * 1.2, "roof_hedge", 8, 3)
    disc(g, 0, z + 1.35, 0.33, 0.015, 0.02, "lit_kidyellow", 14)
    for sx in (-1, 1):
        prism([(sx * 0.32, 1.4), (sx * 0.1, 1.6), (sx * 0.28, 1.95)], 0.02, "lit_kidyellow", lambda a, b, o: g(a, z + b, 0.02 + o))
        disc(g, sx * 0.13, z + 1.42, 0.07, 0.04, 0.01, "lit_white", 8)
        for q in (-0.05, 0.05):
            fbox(g, sx * 0.4, z + 1.25 + q, 0.26, 0.02, 0.03, 0.01, "lit_blackpaint")
    disc(g, 0, z + 1.28, 0.06, 0.045, 0.01, "lit_kidblue", 8)
    fbox(g, 0, z + 0.55, 0.24, 0.45, 0.015, 0.02, "lit_kidyellow")
    # Blank billboard on one post.
    x, y = s.loc(703.2, 226)
    z = s.rise(x, y)
    box(x, y, z - 1, 0.3, 0.3, 4.2, "lit_brickdark")
    g = wall_frame(x + 0.8, y, -8)
    fbox(g, 0, z + 3, 4.6, 2.4, -0.12, 0.24, "lit_palewall")
    fbox(g, 0, z + 2.95, 4.75, 0.1, -0.16, 0.32, "lit_cement")
    # Height limit sign.
    x, y = s.loc(690.6, 236)
    z = s.rise(x, y)
    box(x, y, z - 1, 0.07, 0.07, 3.6, "lit_greentrim")
    g = wall_frame(x, y - 0.05, 0)
    fbox(g, 0, z + 1.6, 0.75, 1.25, 0, 0.03, "lit_white")
    disc(g, 0, z + 2.45, 0.31, 0.03, 0.01, "lit_kidred", 18)
    disc(g, 0, z + 2.45, 0.24, 0.045, 0.01, "lit_white", 18)
    lettering(g, "3 m", 0, z + 2.36, 0.06, 0.24, "roof_iron")
    lettering(g, "ALTURA MÁXIMA", 0, z + 1.78, 0.04, 0.09, "roof_iron")
    # Bus shelter for Parada Parque Nacional.
    (ax, ay), (bx, by) = s.loc(741, 207.2), s.loc(748.5, 204.4)
    g = wall_frame((ax + bx) / 2, (ay + by) / 2, math.degrees(math.atan2(by - ay, bx - ax)))
    z = s.rise((ax + bx) / 2, (ay + by) / 2)
    fbox(g, 0, z - 0.5, 6.6, 0.6, -0.4, 2, "lit_cement")
    fbox(g, 0, z + 2.6, 6.8, 0.12, -0.5, 2.4, "lit_palewall")
    fbox(g, 0, z + 0.3, 5, 2.1, -0.3, 0.04, "roof_frost")
    fbox(g, 0, z + 0.5, 4.6, 0.1, -0.1, 0.45, "lit_cement")
    for u, m in ((-3.1, "lit_kidgreen"), (3.1, "lit_kidred")):
        fbox(g, u, z + 0.1, 0.18, 2.5, -0.4, 1.4, "roof_iron")
        fbox(g, u, z + 0.5, 0.24, 1.8, -0.25, 1.1, m)
    export("calle17")


def bus(f, u, o, z=0.0, number="51-53"):
    """City bus of the 51-53 route: white over blue, dark windows. Its rear is at the left end."""
    fbox(f, u, z + 0.35, 10.6, 1.0, o, 2.45, "lit_busblue", 0.08)
    fbox(f, u, z + 1.0, 10.64, 0.35, o - 0.01, 2.47, "lit_kidsky")
    fbox(f, u, z + 1.35, 10.6, 1.7, o, 2.45, "lit_white", 0.14)
    for side in (o - 0.02, o + 2.43):
        fbox(f, u - 0.2, z + 1.55, 9.2, 0.95, side, 0.04, "roof_side")
        for q in range(7):
            fbox(f, u - 4.5 + q * 1.5, z + 1.55, 0.09, 0.95, side - 0.01, 0.06, "lit_white")
        for q in (-3, 3.4):
            disc(f, u + q, z + 0.48, 0.48, side - 0.03, 0.1, "roof_side", 14)
            disc(f, u + q, z + 0.48, 0.24, side - 0.05, 0.14, "lit_cement", 10)
    for end in (-1, 1):
        x, y, _ = f(u + end * 5.31, 0, o + 1.22)
        ax, ay, _ = f(0, 0, 0)
        bx, by, _ = f(1, 0, 0)
        g = wall_frame(x, y, math.degrees(math.atan2(by - ay, bx - ax)) + 90 * end)
        fbox(g, 0, z + 1.75, 2.1, 0.95, -0.01, 0.04, "roof_side" if end > 0 else "lit_white")
        if end < 0:
            lettering(g, "RUTA " + number, 0, z + 2.05, 0.04, 0.42, "lit_navy")
            fbox(g, 0, z + 1.68, 1.9, 0.06, 0, 0.05, "lit_kidred")
            for q in (-0.95, 0.95):
                fbox(g, q, z + 0.8, 0.22, 0.75, 0, 0.05, "lit_kidred")
        fbox(g, 0, z + 0.4, 2.3, 0.16, 0, 0.12, "roof_side")


def fanal():
    """Paseo de las Damas 11: cream former warehouse of the liquor factory, paired Gothic lights over steel windows, garlanded cornice, gabled hall."""
    reset()
    s = Site("ifed")
    w = s.w
    C, L = "lit_warmcream", "lit_peachlight"
    s.block(6.6, C)
    s.block(6.7, "roof_slab", 6.6)
    f = wall_frame(0, 0, 0)
    fbox(f, 0, 6.6, w, 1.5, -0.4, 0.5, C)
    fbox(f, 0, 8.05, w + 0.3, 0.18, -0.5, 0.7, L)
    fbox(f, 0, 6.3, w + 0.2, 0.3, 0, 0.45, L)
    for q in range(int(w / 0.5)):
        fbox(f, (q + 0.5) * 0.5 - w / 2, 6.08, 0.2, 0.22, 0, 0.35, L)
    k = 9
    b = w / k
    for i in range(k + 1):
        u = (i / k - 0.5) * (w - 0.5)
        fbox(f, u, -FOOT, 0.55, FOOT + 5.9, 0, 0.28, L, 0.03)
        fbox(f, u, 0.1, 0.72, 0.75, 0, 0.36, "lit_taupe")
        fbox(f, u, 5.55, 0.75, 0.35, 0, 0.4, L)
        fbox(f, u, 6.7, 0.5, 1.3, 0.1, 0.12, L)
    for i, u in enumerate(spread(k, w)):
        # Garland.
        for q in range(9):
            t = math.pi * q / 8
            fbox(f, u - 1.1 * math.cos(t), 5.85 - 0.28 * math.sin(t), 0.26, 0.13, 0.02, 0.07, L)
        for du in (-0.68, 0.68):
            prism(arch(1.15, 1.75), 0.05, L, lambda a, c, o: f(u + du + a, 3.75 + c, o))
            prism(arch(0.95, 1.6), 0.07, "glass_pane", lambda a, c, o: f(u + du + a, 3.8 + c, o))
            for m in (-1, 1):
                prism([(m * 0.44, 0.6), (m * 0.38, 0.6), (0, 1.5), (m * 0.05, 1.56)][::m], 0.09, L, lambda a, c, o: f(u + du + a, 3.8 + c, o))
            fbox(f, u + du, 3.8, 0.05, 1.5, 0.07, 0.04, L)
        fbox(f, u, 3.45, b - 0.6, 0.18, 0, 0.12, L)
        if i == 4:
            fbox(f, u, 0, 2, 3.4, 0.02, 0.05, "sheet_shutter")
            continue
        fbox(f, u, 0.1, b - 0.65, 1, 0.02, 0.05, "sheet_shutter")
        fbox(f, u, 1.15, b - 0.65, 2.2, 0.02, 0.05, "glass_pane")
        for q in range(5):
            fbox(f, u + (q / 4 - 0.5) * (b - 0.7), 1.15, 0.06, 2.2, 0.07, 0.04, L)
        for q in range(4):
            fbox(f, u, 1.15 + q * 0.72, b - 0.65, 0.06, 0.07, 0.04, L)
    # Gabled hall behind; its end shows from the TSE side.
    for y0 in (6, 27):
        prism([(-9.5, 6.5), (9.5, 6.5), (0, 9.4)], w - 1.5, "sheet_shutter", lambda a, c, o: (-w / 2 + 0.7 + o, y0 + 9.5 + a, c))
    e = wall_frame(-w / 2, 12, 270)
    for u in (-6, -3.4, 3.4, 6):
        prism(arch(1.7, 2.4), 0.06, "lit_white", lambda a, c, o: e(u + a, 2.6 + c, o))
        for q in range(6):
            fbox(e, u, 2.8 + q * 0.32, 1.3, 0.05, 0.06, 0.03, "lit_cement")
    # Whitewashed garden wall with tags toward the TSE.
    g = wall_frame(-w / 2 - 9, -0.6, 0)
    fbox(g, 0, -FOOT, 18, FOOT + 1.3, -0.3, 0.3, "lit_palewall")
    fbox(g, 0, 0, 18, 0.5, 0, 0.35, "lit_cement")
    fbox(g, 7, 1.3, 4, 1.2, -0.25, 0.2, "lit_white")
    tag(g, 7, 1.45, 2.8, 0.8, "lit_white", "lit_blackpaint", -0.03, 1)
    export("ifed")


def usam():
    """Universidad San Marcos: grey panel front under a sweeping curve, coloured nodes joined by lines, orange banner, painted block wall."""
    reset()
    s = Site("usam")
    w = s.w
    s.block(9.2, "lit_white")
    s.block(9.3, "sheet_crimson", 9.2)
    f = wall_frame(0, 0, 0)
    G = "lit_panelgrey"
    curve = [(w / 2 * math.cos(t), 8.2 + 5 * math.sin(t)) for t in (math.pi * (q / 16) for q in range(17))]
    prism([(-w / 2, 3.3), (w / 2, 3.3), *curve], 0.5, G, lambda a, b, o: f(a, b, o - 0.2))
    for q in range(1, 9):
        u = q * w / 9 - w / 2
        h = 8.2 + 5 * math.sqrt(max(0, 1 - (2 * u / w) ** 2))
        fbox(f, u, 3.3, 0.04, h - 3.4, 0.3, 0.02, "lit_cement")
    nodes = [(-5.6, 5.4), (-5.2, 10), (-3, 9), (-1.6, 3.9), (0.6, 7), (2.4, 9.8), (4.4, 6.3), (5.4, 9), (3, 4.2), (0, 12.2)]
    for i, (x0, y0) in enumerate(nodes):
        for j in (i + 1, i + 2, i + 3):
            if j < len(nodes):
                x1, y1 = nodes[j]
                k = 0.035 / math.hypot(x1 - x0, y1 - y0)
                ox, oy = -(y1 - y0) * k, (x1 - x0) * k
                prism([(x0 - ox, y0 - oy), (x1 - ox, y1 - oy), (x1 + ox, y1 + oy), (x0 + ox, y0 + oy)], 0.02, "lit_white", lambda a, b, o: f(a, b, 0.31 + o))
        disc(f, x0, y0, 0.27, 0.32, 0.03, "lit_kidorange" if i % 2 else "lit_kidblue", 14)
    for u, v in ((-3.3, 6), (-3.3, 9.3 - 0.2), (3.4, 7.2)):
        fbox(f, u, v, 2.2, 2, 0.3, 0.05, "glass_pane")
        for q in (-1, 0, 1):
            fbox(f, u + q * 1.08, v, 0.07, 2, 0.35, 0.04, "lit_cement")
    fbox(f, 0, -0.2, w - 0.6, 3.4, 0.02, 0.04, "roof_side")
    for q in range(int(w / 0.17)):
        fbox(f, (q + 0.5) * 0.17 - w / 2, 0, 0.035, 2.9 + 0.35 * abs(math.sin(q * 0.27)), 0.35, 0.035, "roof_iron")
    for v in (0.2, 1.5, 2.8):
        fbox(f, 0, v, w, 0.06, 0.34, 0.06, "roof_iron")
    # Banner on the side wall and the painted wall next to it, toward the east.
    e = wall_frame(-w / 2, 5.5, 270)
    fbox(e, 0, 4, 7.4, 5, 0.02, 0.1, "lit_kidorange")
    fbox(e, 0, 4.1, 6.6, 1, 0.12, 0.02, "lit_white")
    lettering(e, "CARRERAS", 0, 6.8, 0.13, 0.8, "lit_white")
    fbox(e, 0, 5.75, 5, 0.7, 0.12, 0.02, "lit_busblue")
    lettering(e, "UNIVERSITARIAS", 0, 5.9, 0.15, 0.42, "lit_white")
    g = wall_frame(-w / 2 - 8.5, -0.3, 0)
    fbox(g, 0, -FOOT, 17, FOOT + 3, -0.25, 0.25, "lit_palewall")
    for q in range(1, 13):
        fbox(g, 0, q * 0.24, 17, 0.02, 0, 0.01, "lit_cement")
    paint = ("lit_kidblue", "lit_muralsky", "lit_kidorange", "lit_slateblue", "lit_greentrim", "lit_tagnavy", "lit_kidorange")
    for q in range(34):
        u, v, m = ((q * 37) % 34) / 34 * 15 - 7.2, 0.5 + (q * 13 % 17) / 17 * 1.9, paint[q % 7]
        if q % 3:
            pts = [(0.75 * math.cos(t) * (1 + 0.3 * math.sin(2 * t + q)), 0.4 * math.sin(t)) for t in around(10)]
            prism(pts, 0.012 + 0.004 * (q % 4), m, lambda a, b, o: g(u + a, v + b, 0.012 + o))
        else:
            fbox(g, u, v, 1.4, 0.06, 0.03, 0.015, m)
            fbox(g, u + 0.7, v - 0.2, 0.22, 0.4, 0.03, 0.02, m)
    export("usam")


def damashotel():
    """Hotel Paseo Las Damas: three pale floors with taupe window strips, blue entrance arch, iron fence; mosaic panel at the corner."""
    reset()
    s = Site("hotel-damas")
    W, T, B = "lit_offwhite", "lit_warmtaupe", "lit_hotelblue"
    s.block(10.2, W)
    for f, n, (x, y) in s.walls(1.2):
        fbox(f, 0, 9.6, n + 0.5, 0.4, 0, 0.35, T)
        fbox(f, 0, 10, n + 0.7, 0.3, -0.1, 0.55, "lit_slateblue")
        fbox(f, 0, 6.75, n, 0.22, 0, 0.1, "lit_white")
        if n < 6:
            continue
        for u in spread(round(n / 4.2), n):
            fbox(f, u, 0, 2.3, 9.4, 0.01, 0.1, T)
            for v in (0.6, 3.9, 7.1):
                fbox(f, u, v, 1.7, 1.75, 0.11, 0.04, "glass_pane")
                fbox(f, u, v - 0.5, 1.3, 0.35, 0.11, 0.03, "lit_slateblue")
    f = wall_frame(3, -3.4, 0)
    fbox(f, 0, 4.4, 10.4, 0.3, -3.6, 3, W)
    for sx in (-1, 1):
        fbox(f, sx * 4.6, -FOOT, 1.1, FOOT + 3.1, -0.8, 1.5, T)
        fbox(f, sx * 4.6, -0.2, 1.4, 0.9, -0.9, 1.8, T)
    pts = [(-5.2, 3)] + [(5.2 * (q / 6 - 1), 3 + 0.75 * math.sin(math.pi * q / 12)) for q in range(1, 12)] + [(5.2, 3), (5.2, 4.7), (-5.2, 4.7)]
    prism(pts, 1.7, B, lambda a, b, o: f(a, b, o - 0.9))
    fbox(f, 0, 4.7, 10.8, 0.28, -1, 1.95, B)
    lettering(f, "Hotel Paseo Las Damas", 0.9, 3.95, 0.82, 0.62, "lit_goldlight")
    fbox(f, -4.1, 3.55, 1, 1.05, 0.82, 0.05, "lit_busblue")
    lettering(f, "SLEEP INN", -4.1, 3.95, 0.88, 0.17, "lit_white")
    fbox(f, 0, 0, 8.2, 3, -1.2, 0.05, "glass_pane")
    for q in range(17):
        fbox(f, (q / 16 - 0.5) * 8.2, 0, 0.05, 3, -1.14, 0.05, "lit_white")
    for q in range(5):
        fbox(f, 0, q * 0.72, 8.2, 0.05, -1.14, 0.05, "lit_white")
    for sx in (-1, 1):
        x, y, _ = f(sx * 3, 0, -0.5)
        lathe(x, y, 0, [(0.2, 0), (0.34, 0.95)], "lit_slateblue", 8)
        dome(x, y, 0.95, 0.5, 0.85, "roof_hedge", 8, 4)
    for u, n in ((-16.3, 27), (18.9, 20)):
        g = wall_frame(u, -2.3, 0)
        fbox(g, 0, -FOOT, n, FOOT + 0.75, -0.25, 0.25, T)
        for q in range(int(n / 0.24)):
            fbox(g, (q + 0.5) * 0.24 - n / 2, 0.75, 0.04, 1.35, -0.15, 0.04, "roof_iron")
        for v in (0.95, 1.8):
            fbox(g, 0, v, n, 0.05, -0.16, 0.06, "roof_iron")
    # Mosaic panel at the east corner.
    m = wall_frame(-s.w / 2 + 2, -4.6, -12)
    for sx in (-1, 1):
        fbox(m, sx * 1.3, -1, 0.8, 1.9, -0.22, 0.44, "lit_cement")
    fbox(m, 0, 0.8, 3.4, 3.2, -0.22, 0.44, "lit_cement")
    fbox(m, 0, 1.05, 3, 2.75, 0.22, 0.02, "lit_mosaicmint")
    for u, v, a, b, c in ((-0.7, 3.2, 0.35, 0.35, "lit_kidred"), (-0.75, 2.5, 0.75, 0.7, "lit_greenmural"), (-0.2, 2.65, 0.38, 0.38, "lit_kidred"), (-0.2, 2.28, 0.38, 0.38, "lit_kidyellow"), (-0.2, 1.9, 0.38, 0.38, "lit_kidred"),
                          (-0.55, 2.1, 0.36, 0.4, "lit_blackpaint"), (0.15, 2.85, 0.36, 0.36, "lit_blackpaint"), (0.4, 2.15, 0.75, 0.72, "lit_kidblue"), (-0.6, 1.75, 0.36, 0.34, "lit_kidblue"), (0.55, 1.8, 1.1, 0.34, "lit_greentrim"), (-0.2, 1.52, 0.38, 0.36, "lit_blackpaint"), (0.2, 1.35, 0.36, 0.36, "lit_kidred")):
        fbox(m, u, v, a, b, 0.24, 0.015, c)
    export("hotel-damas")


def ins(d=20.0):
    """Instituto Nacional de Seguros: white grid front between blue edges, glass flank, beige lift core, masts and logo on the roof, low wings around."""
    reset()
    s = Site("ins")
    s.block(9, "lit_offwhite")
    s.block(9.2, "roof_slab", 9)
    for f, n, (x, y) in s.walls(8):
        for v in (1, 4.6):
            fbox(f, 0, v, n - 1.5, 2.2, 0.02, 0.05, "glass_pane")
            for q in range(round(n / 1.8)):
                fbox(f, ((q + 0.5) / round(n / 1.8) - 0.5) * (n - 1.5), v, 0.22, 2.2, 0.07, 0.12, "lit_offwhite")
        fbox(f, 0, 8, n + 0.3, 1.1, 0, 0.3, "lit_hotelblue")
    W, z0, floors, fh = 46, 9, 13, 3.45
    top = z0 + floors * fh
    x, y = -3, 6
    box(x, y + d / 2, z0, W, d, top - z0, "roof_curtain")
    for f, n in ((wall_frame(x, y, 0), W), (wall_frame(x, y + d, 180), W)):
        fbox(f, 0, z0, n, top - z0, 0.01, 0.05, "glass_pane")
        for k in range(floors + 1):
            fbox(f, 0, z0 + k * fh - 0.55, n, 0.75, 0.05, 0.55, "lit_offwhite")
            fbox(f, 0, z0 + k * fh + 1.35, n, 0.16, 0.05, 0.5, "lit_offwhite")
        for q in range(29):
            fbox(f, (q / 28 - 0.5) * (n - 1.6), z0, 0.34, top - z0, 0.05, 0.6, "lit_offwhite")
        for sx in (-1, 1):
            fbox(f, sx * (n / 2 - 0.35), z0, 0.9, top - z0 + 1.6, -0.6, 1.4, "lit_hotelblue")
        fbox(f, 0, top, n, 1.5, -0.4, 0.9, "lit_hotelblue")
        for q in range(28):
            fbox(f, ((q + 0.5) / 28 - 0.5) * (n - 1.6), top + 0.2, 0.9, 1, 0.5, 0.06, "lit_offwhite")
    for f in (wall_frame(x + W / 2, y + d / 2, 90), wall_frame(x - W / 2, y + d / 2, 270)):
        for k in range(floors + 1):
            fbox(f, 0, z0 + k * fh - 0.1, d - 1, 0.2, 0, 0.08, "lit_slateblue")
        for q in range(9):
            fbox(f, (q / 8 - 0.5) * (d - 1.2), z0, 0.1, top - z0, 0, 0.1, "lit_slateblue")
    # Lift core on the east flank.
    box(x + W / 2 + 3.2, y + d - 6, 0, 7, 12, top + 3.4, "lit_warmcream")
    e = wall_frame(x + W / 2 + 6.7, y + d - 6, 90)
    fbox(e, 1.2, 0, 0.3, top + 3.4, 0, 0.05, "lit_taupe")
    for k in range(floors):
        fbox(e, 3, z0 + k * fh, 0.8, 0.8, 0.02, 0.04, "glass_pane")
    # Roof: letters on a frame, dishes, mast.
    g = wall_frame(x - 9, y + 4, 0)
    for q in range(5):
        fbox(g, (q - 2) * 2, top + 1.4, 0.12, 3.6, -0.3, 0.12, "lit_cement")
    lettering(g, "INS", 0, top + 2.4, 0, 3, "lit_hotelblue")
    for u, m in ((-2, "lit_kidred"), (0, "lit_kidyellow"), (2, "lit_kidgreen")):
        fbox(g, u, top + 4.8, 1.3, 1, -0.1, 0.12, m)
    lathe(x + 15, y + 8, top + 1.4, [(0.35, 0), (0.08, 12)], "lit_cement", 6)
    for q in range(5):
        dome(x - 16 + q * 5, y + 13, top + 1.4, 1.1, 0.9, "lit_white", 10, 3)
    export("ins")


def cenac():
    """CENAC, old liquor factory: long ochre halls along Calle 11 and Avenida 3 under clay tile, small arched windows, stone gate; plain wall on to Calle 15."""
    reset()
    s = Site("cenac")
    O, C = "lit_ochrewall", "lit_white"
    s.block(5.6, O)
    west, n1 = s.edge((409, 320.7), (404.3, 240.1))
    south, n2 = s.edge((404.3, 240.1), (452.4, 237.3))
    # The mapped walls bow outward a little, so trim stands clear of them.
    west, south = [(lambda f: lambda u, v, o: f(u, v, o + 0.28 if o > -0.5 else o))(f) for f in (west, south)]
    for f, n in ((west, n1), (south, n2)):
        fbox(f, 0, 5.35, n + 0.6, 0.3, 0, 0.6, C)
        fbox(f, 0, -1, n, 1.6, 0, 0.08, "lit_ochredark")
        k = round(n / 4.4)
        for i, u in enumerate(spread(k, n)):
            if f is west and i == k // 2:
                # Stone gateway to the old yard.
                fbox(f, u, 0, 4.6, 5.8, 0, 0.7, "lit_basaltmid")
                for q in range(9):
                    for sx in (-1, 1):
                        fbox(f, u + sx * 1.85, 0.1 + q * 0.62, 0.9 if q % 2 else 0.75, 0.56, 0.7, 0.12, "lit_basaltgrey", 0.03)
                prism(arch(2.5, 4.2), 0.06, "roof_side", lambda a, b, o: f(u + a, b, 0.7 + o))
                prism([(-2.6, 5.8), (2.6, 5.8), (0, 7.2)], 0.8, "lit_basaltmid", lambda a, b, o: f(u + a, b, o))
                continue
            prism(arch(1.25, 2.35), 0.09, C, lambda a, b, o: f(u + a, 1.75 + b, o))
            prism(arch(0.85, 1.95), 0.12, "roof_side", lambda a, b, o: f(u + a, 1.95 + b, o))
            for q in (-0.2, 0, 0.2):
                fbox(f, u + q, 1.95, 0.03, 1.7, 0.12, 0.03, "roof_iron")
            fbox(f, u - n / k / 2, 5, 0.12, 0.3, 0, 0.1, C)

    def tiles(f, n, depth):
        """Clay tile roof over a wing, gabled, seen from its street wall."""
        prism([(0.75, 5.55), (0.75, 5.7), (-depth / 2, 8.3), (-depth - 0.7, 5.7), (-depth - 0.7, 5.55), (-depth / 2, 8.1)], n + 1, "sheet_clay", lambda a, b, o: f(o - n / 2 - 0.5, b, a))
        prism([(0, 5.5), (-depth / 2, 8.1), (-depth, 5.5)], n, O, lambda a, b, o: f(o - n / 2, b, a))

    tiles(west, n1, 8.8)
    tiles(south, n2, 7.6)
    # Avenida 3 beyond the halls: plain ochre wall stepping up with the street.
    f, n = s.edge((452.8, 237.2), (531, 234.2))
    ax, ay = s.loc(452.8, 237.2)
    bx, by = s.loc(531, 234.2)
    parts = 7
    for i in range(parts):
        t = (i + 0.5) / parts
        z = s.rise(ax + (bx - ax) * t, ay + (by - ay) * t)
        u = (t - 0.5) * n
        fbox(f, u, z - 4, n / parts + 0.02, 7.9, 0.1, 0.6, O)
        fbox(f, u, z + 3.9, n / parts + 0.1, 0.22, 0.02, 0.76, "lit_ochredark", 0.05)
    export("cenac")


def social():
    """El Social, corner of Parque Morazan: orange brick with blue and red painted panels."""
    reset()
    s = Site("social")
    B = "lit_orangebrick"
    s.block(4.5, B)
    s.block(4.6, "roof_slab", 4.5)
    for f, n, (x, y) in s.walls(3):
        fbox(f, 0, 4.2, n + 0.2, 0.35, 0, 0.18, "lit_kidorange")
        fbox(f, 0, 1.05, n, 0.12, 0, 0.1, "lit_kidorange")
        for q in range(1, 6):
            fbox(f, 0, q * 0.18, n, 0.02, 0, 0.01, "lit_brickdark")
        k = max(1, round(n / 3.4))
        for i, u in enumerate(spread(k, n)):
            if i % 2:
                shutter(f, u, 0, 2, 2.6, "lit_taupe")
                continue
            m = "lit_hotelblue" if i % 4 == 0 else "lit_kidred"
            fbox(f, u, 1.3, n / k - 0.5, 2.6, 0.01, 0.05, m)
            if i % 4 == 0:
                lettering(f, "el Social", u, 2.5, 0.07, 0.62, "lit_white")
            else:
                for q in range(5):
                    disc(f, u - 0.9 + q * 0.45, 2 + (q * 3 % 4) * 0.35, 0.3, 0.06, 0.02 + q * 0.003, ("lit_cream", "lit_kidorange", "lit_navy")[q % 3], 12)
    x, y = s.loc(253, 236.6)
    lathe(x, y, 0, [(0.12, 0), (0.1, 4)], "lit_hotelblue", 10)
    disc(wall_frame(x, y - 0.1, -30), 0, 4.1, 0.55, 0, 0.12, "lit_hotelblue", 18)
    export("social")


def delmar():
    """Restaurante del Mar, the old corner house by Parque Morazan: yellow walls, red sheet roof with dormers, glazed bay, garden fence; stone median of Calle 9."""
    reset()
    s = Site("del-mar")
    Y, R = "lit_butter", "sheet_crimson"
    s.block(4.4, Y)
    xs, ys = [p[0] for p in s.rings[0]], [p[1] for p in s.rings[0]]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    for f, n, (x, y) in s.walls(2.6):
        fbox(f, 0, 4.15, n + 0.3, 0.3, 0, 0.25, "lit_peachlight")
        fbox(f, 0, 0, n, 0.7, 0, 0.12, "lit_taupe")
        for u in spread(max(1, round(n / 2.9)), n):
            fbox(f, u, 0.9, 1.15, 2.6, 0.01, 0.1, "roof_timberdoor")
            fbox(f, u, 1.1, 0.85, 2.2, 0.11, 0.03, "glass_pane")
            fbox(f, u, 1.1, 0.06, 2.2, 0.14, 0.03, "roof_timberdoor")
    w, d = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hip_roof(cx, cy, 4.3, w + 3, d + 3, 3.3, R, 0.25)
    box(cx, cy, 4.16, w + 3, d + 3, 0.16, "lit_white")
    box(cx - 6, cy, 4.3, 3.2, 3.2, 4.1, R)
    hip_roof(cx - 6, cy, 8.4, 3.6, 3.6, 0.6, R, 0.5)
    # Porch posts, dormers and the glazed bay toward the park.
    for y, turn in ((y0 - 1.2, 0),):
        f = wall_frame(cx, y, turn)
        for u in spread(8, w):
            fbox(f, u, 0, 0.14, 4.2, -0.1, 0.14, "lit_white")
        fbox(f, 0, 3.8, w, 0.35, -0.12, 0.08, "lit_white")
    for u in (-7, 7):
        g = wall_frame(cx + u, y0 + 1.6, 0)
        prism([(-0.8, 4.4), (0.8, 4.4), (0.8, 6.3), (0, 7), (-0.8, 6.3)], 1.6, Y, lambda a, b, o: g(a, b, o - 1))
        disc(g, 0, 6.1, 0.33, 0.62, 0.05, "glass_pane", 12)
    e = wall_frame(cx, y0, 0)
    fbox(e, 0, 0.7, 4.4, 0.8, 0, 1.4, Y)
    fbox(e, 0, 1.5, 4.4, 2.4, 0, 1.35, "roof_curtain")
    for q in range(8):
        fbox(e, (q / 7 - 0.5) * 4.4, 1.5, 0.05, 2.4, 1.35, 0.05, "roof_iron")
    for q in range(6):
        fbox(e, 0, 1.5 + q * 0.48, 4.4, 0.05, 1.35, 0.05, "roof_iron")
    # Garden wall and fence on Calle 9 and the park side.
    for a, b in (((240, 151), (242.3, 198.5)), ((242.3, 198.5), (192, 201))):
        f, n = s.edge(a, b)
        fbox(f, 0, -FOOT, n, FOOT + 0.9, -0.15, 0.3, "lit_peach")
        for q in range(int(n / 0.3)):
            fbox(f, (q + 0.5) * 0.3 - n / 2, 0.9, 0.035, 1.3, -0.02, 0.035, "roof_iron")
        for v in (1.05, 2):
            fbox(f, 0, v, n, 0.05, -0.03, 0.05, "roof_iron")
        for q in range(round(n / 3)):
            x, y, _ = f((q + 0.5) * 3 - n / 2, 0, -1.3)
            dome(x, y, 0.2, 0.9, 1.2 + 0.5 * (q % 3), "roof_hedge", 8, 4)
    # Stone median between the two halves of Calle 9, with scrolled iron.
    f, n = s.edge((246.6, 206), (247.4, 229))
    z = s.rise(*s.loc(247, 217))
    fbox(f, 0, z - 2, n, 3, -0.35, 0.7, "lit_basaltmid")
    fbox(f, 0, z + 1, n + 0.1, 0.12, -0.42, 0.84, "lit_basaltgrey")
    for q in range(int(n / 0.32)):
        fbox(f, (q + 0.5) * 0.32 - n / 2, z + 1.1, 0.03, 0.9, -0.015, 0.03, "lit_greentrim")
    scrolls(wall_frame(*f(0, 0, 0)[:2], math.degrees(math.atan2(f(1, 0, 0)[1] - f(0, 0, 0)[1], f(1, 0, 0)[0] - f(0, 0, 0)[0]))), n, z + 1.15, 0.75, "lit_greentrim")
    export("del-mar")


def keylargo():
    """Key Largo: two-storey peach house with red hipped roofs and a one-storey front, set back in its garden."""
    reset()
    s = Site("key-largo")
    P, R = "lit_peach", "sheet_crimson"
    s.block(4, P)
    xs, ys = [q[0] for q in s.rings[0]], [q[1] for q in s.rings[0]]
    cx, x0, x1, y0, y1 = (min(xs) + max(xs)) / 2, min(xs), max(xs), min(ys), max(ys)
    hip_roof(cx, y0 + 5, 4, x1 - x0 + 1.6, 11.5, 2, R)
    box(cx, y0 + 5, 3.86, x1 - x0 + 1.6, 11.5, 0.16, "lit_white")
    my, d = (y0 + 9 + y1) / 2, y1 - y0 - 9
    box(cx - 1, my, 0, x1 - x0 - 5, d, 7.6, P)
    hip_roof(cx - 1, my, 7.6, x1 - x0 - 3, d + 2, 2.3, R, 0.15)
    box(cx - 1, my, 7.46, x1 - x0 - 3, d + 2, 0.16, "lit_white")
    for f, n, v in ((wall_frame(cx, y0, 0), x1 - x0, 1), (wall_frame(cx - 1, my - d / 2, 0), x1 - x0 - 5, 5.1), (wall_frame(cx - 1 - (x1 - x0 - 5) / 2, my, 270), d, 5.1), (wall_frame(cx - 1 + (x1 - x0 - 5) / 2, my, 90), d, 5.1)):
        for u in spread(max(2, round(n / 3)), n):
            fbox(f, u, v, 1.2, 1.9, 0.01, 0.08, "lit_white")
            fbox(f, u, v + 0.1, 0.95, 1.7, 0.09, 0.03, "glass_pane")
            fbox(f, u, v + 0.9, 0.95, 0.06, 0.12, 0.03, "lit_white")
        fbox(f, 0, v + 2.35, n + 0.2, 0.2, 0, 0.18, "lit_white")
    export("key-largo")


def delrey():
    """Hotel del Rey, 1900s block on Calle 9: white arcaded ground floor, five salmon floors, ornate white bay with balcony, bracketed cornice."""
    reset()
    s = Site("hotel-del-rey")
    P, W, G = "lit_salmon", "lit_white", "lit_stonegrey"
    top = 21.2
    s.block(5, W)
    s.block(top, P, 5)
    s.block(top + 0.2, "roof_slab", top)
    for f, n, (x, y) in s.walls(8):
        fbox(f, 0, 4.7, n + 0.4, 0.55, 0, 0.5, G, 0.06)
        fbox(f, 0, 17.6, n + 0.2, 0.3, 0, 0.3, G)
        fbox(f, 0, top - 0.2, n + 1, 0.4, 0, 0.9, G)
        for q in range(int(n / 1.1)):
            fbox(f, (q + 0.5) * 1.1 - n / 2, top - 0.75, 0.3, 0.55, 0, 0.7, G)
        street = y < 1 or x < -n / 2 or n > 25
        k = round(n / 3.3)
        for i, u in enumerate(spread(k, n)):
            if y < 1 and abs(u) < 2.6:
                continue
            for q in range(5):
                v = 6 + q * 3.05
                fbox(f, u, v, 1.35, 1.9, 0.01, 0.06, "glass_pane")
                fbox(f, u, v - 0.1, 1.55, 0.12, 0, 0.18, P)
                fbox(f, u, v + 0.9, 1.35, 0.06, 0.07, 0.04, W)
                if (i * 3 + q) % 3:
                    fbox(f, u + 0.2, v - 0.72, 0.75, 0.5, 0, 0.42, "lit_cement")
            if i % 2 == 0:
                prism(arch(2.5, 3.5), 0.05, "roof_side", lambda a, b, o: f(u + a, 0.05 + b, o))
                prism([(-1.1, 2.3), (1.1, 2.3), *[(1.1 * math.cos(t), 2.3 + 1.1 * math.sin(t)) for t in (math.pi * j / 8 for j in range(1, 8))]], 0.06, "lit_brickdark", lambda a, b, o: f(u + a, 0.05 + b, 0.04 + o))
            else:
                prism(arch(1, 1.8), 0.05, "glass_pane", lambda a, b, o: f(u + a, 1.6 + b, o))
    # Ornate bay over the door.
    f = wall_frame(0, 0, 0)
    fbox(f, 0, 5, 4.6, top - 5, 0, 0.45, P)
    fbox(f, 0, 0, 4.8, 4.8, 0, 0.35, G)
    prism(lancet(2.3, 4), 0.06, "glass_pane", lambda a, b, o: f(a, 0.05 + b, 0.35 + o))
    for q in range(5):
        fbox(f, (q - 2) * 0.55, 0.05, 0.05, 3, 0.41, 0.03, W)
    fbox(f, 0, 5.1, 5.4, 0.25, 0.4, 1.3, W)
    for q in range(12):
        x, y, _ = f((q - 5.5) * 0.44, 0, 1.55)
        lathe(x, y, 5.35, [(0.07, 0), (0.11, 0.25), (0.05, 0.55), (0.08, 0.75)], W, 7)
    fbox(f, 0, 6.1, 5.4, 0.16, 1.4, 0.3, W)
    for sx in (-1, 1):
        prism([(0.35, 3.6), (0.5, 3.6), (1.6, 5.1), (0.35, 5.1)], 0.35, W, lambda a, b, o: f(sx * 1.9 - 0.17 + o, b, a))
    for q in range(5):
        v = 6.1 + q * 3.05
        for u in (-1.05, 1.05):
            prism(arch(1.35, 2.35), 0.14, W, lambda a, b, o: f(u + a, v + b, 0.45 + o))
            prism(arch(0.95, 2.05), 0.18, "glass_pane", lambda a, b, o: f(u + a, v + 0.08 + b, 0.45 + o))
        fbox(f, 0, v - 0.28, 4.3, 0.2, 0.45, 0.4, W)
        for u in (-2, 0, 2):
            x, y, _ = f(u, 0, 0.7)
            lathe(x, y, v, [(0.12, 0), (0.09, 1.7), (0.17, 1.85)], W, 8)
        fbox(f, 0, v + 2.4, 4.4, 0.14, 0.45, 0.35, W)
    # Buses waiting along Calle 9.
    x, y = s.loc(249.6, 150)
    bus(wall_frame(0, y - 4.6, 0), 6, 0, s.rise(6, y - 5))
    export("hotel-del-rey")


def horseshoe():
    """Horseshoe Casino: ochre-yellow Spanish villa with a round corner tower, tall arched slits, tiled eaves and the neon horseshoe drum."""
    reset()
    s = Site("horseshoe")
    w = s.w
    Y, T = "lit_villayellow", "lit_eave"
    s.block(7.4, Y)
    s.block(7.5, "roof_slab", 7.4)
    for f, n, (x, y) in s.walls(8):
        fbox(f, 0, 7.2, n + 0.8, 0.25, 0, 0.95, T)
        for q in range(int(n / 0.8)):
            fbox(f, (q + 0.5) * 0.8 - n / 2, 6.85, 0.16, 0.35, 0, 0.8, T)
        prism([(0, 7.45), (1, 7.42), (0, 8)], n + 0.8, "sheet_clay", lambda a, b, o: f(o - n / 2 - 0.4, b, a))
        fbox(f, 0, -1, n, 1.9, 0, 0.12, "lit_basaltmid")
        for u in spread(max(1, round(n / 5)), n):
            bars(f, u, 4.4, 1.7, 1.6, 0.02, "roof_iron", 0.16)
            for sx in (-1, 1):
                for t in around(8):
                    fbox(f, u + sx * 0.95 + 0.13 * math.cos(t), 4.3 + 0.13 * math.sin(t), 0.06, 0.06, 0.1, 0.04, "roof_iron")
            prism(arch(2, 2.7), 0.06, "lit_white", lambda a, b, o: f(u + a, 0.9 + b, o))
            prism(arch(1.6, 2.4), 0.1, "roof_side", lambda a, b, o: f(u + a, 0.95 + b, o))
    f = wall_frame(3, 0, 0)
    lettering(f, "HORSESHOE", 0, 3.65, 0.05, 0.85, "lit_neongold")
    e = wall_frame(-w / 2, 12, 270)
    lettering(e, "HORSESHOE", 0, 3.65, 0.05, 0.95, "lit_neongold")
    # Corner tower.
    x, y, r = -w / 2 + 2.2, 2.2, 3
    lathe(x, y, -FOOT, [(r, 0), (r, FOOT + 8.6)], Y, 28)
    lathe(x, y, 0, [(r + 0.12, 0), (r + 0.12, 0.95)], "lit_basaltmid", 28)
    lathe(x, y, 8.4, [(r, 0), (r + 0.9, 0.35), (r + 0.9, 0.6), (r - 0.2, 0.9)], T, 28)
    for q in range(5):
        a = -45 + (q - 2) * 24
        g = wall_frame(x + (r - 0.03) * math.sin(math.radians(a)), y - (r - 0.03) * math.cos(math.radians(a)), a)
        prism(arch(0.62, 5), 0.08, "roof_side", lambda u, v, o: g(u, 1.6 + v, o))
    # Drum sign and horseshoe.
    for q in range(6):
        t = q * math.pi / 3
        box(x + 1.7 * math.cos(t), y + 1.7 * math.sin(t), 9.1, 0.1, 0.1, 0.9, "roof_iron")
    lathe(x, y, 9.8, [(2.7, 0), (2.7, 3)], "lit_white", 28)
    for z in (9.75, 12.7):
        lathe(x, y, z, [(2.8, 0), (2.8, 0.16)], "roof_iron", 28)
    for q, ch in enumerate("HORSESHOE"):
        a = math.radians(-45 + (q - 4) * 15)
        lettering(wall_frame(x + 2.72 * math.sin(a), y - 2.72 * math.cos(a), math.degrees(a)), ch, 0, 10.95, 0.02, 0.95, "lit_neongold")
    for q, ch in enumerate("CASINO"):
        a = math.radians(-45 + (q - 2.5) * 11)
        lettering(wall_frame(x + 2.72 * math.sin(a), y - 2.72 * math.cos(a), math.degrees(a)), ch, 0, 10.15, 0.02, 0.6, "lit_pubred")
    g = wall_frame(x + 2.5 * math.sin(math.radians(-45)), y - 2.5 * math.cos(math.radians(-45)), -45)
    for q in range(23):
        t = math.radians(-62 + q * 304 / 22 - 0)
        u, v = 1.25 * math.sin(t + math.pi) * -1, 13.7 - 1.45 * math.cos(t + math.pi) * -1
        fbox(g, u * 1.0, 27.4 - v - 0.2, 0.46, 0.46, 0.1, 0.35, "lit_cement", 0.05)
    lettering(g, "H", 0, 12.9, 0.3, 1.9, "lit_neongold")
    # Bus on Calle 9 beside it.
    bx, by = s.loc(249.2, 104)
    k = wall_frame(bx + 1.2, by, 270)
    bus(k, 0, 0, s.rise(bx, by))
    export("horseshoe")


def tico():
    """South-east corner of Calle 9 and Avenida 1: white 1960s block with vertical fins, Tico Burguesas on the corner."""
    reset()
    s = Site("tico")
    W = "lit_offwhite"
    s.block(9.6, W)
    s.block(9.7, "roof_slab", 9.6)
    for f, n, (x, y) in s.walls(8):
        for q in range(round(n / 1.5) + 1):
            u = (q / round(n / 1.5) - 0.5) * (n - 0.4)
            fbox(f, u, 3.7, 0.32, 6.5, 0, 0.55 if q % 2 else 0.35, W)
        for u in spread(round(n / 3), n):
            for v in (4.3, 7):
                fbox(f, u, v, 1.1, 1.7, 0.02, 0.05, "glass_pane")
        fbox(f, 0, 3.1, n + 1.4, 0.35, 0, 1.5, "lit_cement")
        for i, u in enumerate(spread(round(n / 3.2), n)):
            fbox(f, u, 0, 2.7, 2.9, 0.02, 0.05, "glass_pane" if i % 2 else "roof_side")
            fbox(f, u, 0.2, 1, 2, 0.08, 0.03, ("lit_kidred", "lit_kidyellow", "lit_kidorange")[i % 3])
    f = wall_frame(s.w / 2 - 2.6, 0, 0)
    for g in (f, wall_frame(s.w / 2, 4, 90)):
        fbox(g, 0, 3.5, 4.8, 1.6, 0.6, 0.16, "lit_kidorange")
        lettering(g, "Tico", -1, 4.3, 0.78, 0.75, "lit_busblue")
        lettering(g, "Burguesas", -0.6, 3.75, 0.78, 0.42, "lit_white")
        disc(g, 1.5, 4.3, 0.55, 0.77, 0.06, "lit_plankbrown", 14)
        fbox(g, 1.5, 4.22, 1.1, 0.14, 0.8, 0.05, "lit_kidgreen")
    export("tico")


def pdm():
    """Punto de Moda and the disco next door on Calle 9: three belts of perforated dark metal with triangular holes over glass; black front and awning."""
    reset()
    s = Site("pdm")
    w = s.w
    s.block(12.2, "lit_offwhite")
    s.block(12.3, "roof_slab", 12.2)
    f = wall_frame(0, 0, 0)
    M = "lit_gunmetal"
    fbox(f, 0, 0, w, 3.5, 0.02, 0.1, "lit_blackpaint")
    for u, a in ((-3.2, 4), (0.6, 1.4), (3.4, 2.4)):
        fbox(f, u, 0.2, a, 2.6, 0.12, 0.04, "glass_pane")
    lettering(f, "PDM", -3.4, 3.7, 0.95, 1.1, "lit_kidpink")
    lettering(f, "PUNTO DE MODA", -3.4, 3.3, 0.2, 0.28, "lit_kidpink")
    for k in range(3):
        v = 3.6 + k * 2.9
        fbox(f, 0, v + 1.5, w - 0.4, 1.35, 0.02, 0.05, "glass_pane")
        fbox(f, 0, v, w, 1.6, 0.45, 0.35, M)
        n = int(w / 0.62)
        for i in range(n):
            for j in range(2):
                u, y = (i + 0.5) * 0.62 - w / 2, v + 0.42 + j * 0.75
                t = ((i * 7 + j * 3 + k) % 4) * math.pi / 2
                for h in (0, math.pi):
                    prism([(0.05 * math.cos(t + h), 0.05 * math.sin(t + h)), (0.3 * math.cos(t + h - 0.45), 0.3 * math.sin(t + h - 0.45)), (0.3 * math.cos(t + h + 0.45), 0.3 * math.sin(t + h + 0.45))], 0.012, "lit_cement" if (i + j) % 3 else "roof_side", lambda a, b, o: f(u + a, y + b, 0.8 + o))
    # Neighbours to the south, drawn on from the photo.
    g = wall_frame(w / 2 + 4.7, 0.05, 0)
    fbox(g, 0, -1, 9.2, 7.6, 0, 0.12, "lit_blackpaint")
    fbox(g, 0, 6.5, 9.4, 0.5, 0, 0.2, "lit_kidyellow")
    lettering(g, "Palace", -1.5, 4.6, 0.14, 0.9, "lit_white")
    prism([(0.1, 3.6), (1.8, 2.5), (1.8, 2.3), (0.1, 3.3)], 7.4, "lit_slateblue", lambda a, b, o: g(o - 3.7, b, a))
    for u in (-2.6, 0, 2.6):
        bars(g, u, 0, 2, 2.3, 0.12)
    export("pdm")


def paifang():
    """Gate of the Barrio Chino on Avenida 2: three grey-tiled roofs with upswept fins on red bracket sets, dark posts on drums with stone balls, blue and gold name board."""
    reset()
    s = Site("barrio-chino")
    R, K, T, S = "lit_chinared", "lit_chinapost", "sheet_chinatile", "lit_chinastone"
    f = wall_frame(0, 0, 0)
    posts = (-5.7, -3, 3, 5.7)
    for u in posts:
        inner = abs(u) < 4
        h = 6.9 if inner else 4.6
        fbox(f, u, -1, 0.5, h + 1, -0.25, 0.5, K)
        # Pedestal with carved panel, and a stone ball in front.
        for o, r in ((0.95, 0.52 if inner else 0.42), (-0.95, 0.4)):
            fbox(f, u, -1, 1.35 if inner else 1.1, 1.75, o - 0.55, 1.1, S, 0.03)
            fbox(f, u, 0.72, 1.5 if inner else 1.25, 0.12, o - 0.62, 1.24, K)
            x, y, _ = f(u, 0, o)
            lathe(x, y, 0.82, [(0.05, 0)] + [(r * math.sin(math.pi * q / 10), r - r * math.cos(math.pi * q / 10)) for q in range(1, 10)] + [(0.05, 2 * r)], "lit_ballstone", 18)
        for t in around(8):
            fbox(f, u + 0.3 * math.cos(t), 0.33 + 0.14 * math.sin(t), 0.12, 0.05, 1.5, 0.03, "lit_white")
    # Lintels and painted boards.
    for u0, u1, v in ((-3, 3, 5.15), (-5.7, -3, 3.7), (3, 5.7, 3.7)):
        m, n = (u0 + u1) / 2, u1 - u0
        fbox(f, m, v, n, 1.15, -0.2, 0.4, K)
        for o in (0.2, -0.24):
            if n > 4:
                for du in (-2.05, 2.05):
                    fbox(f, m + du, v + 0.3, 1.2, 0.55, o, 0.04, R)
                    for q in range(5):
                        disc(f, m + du + (q - 2) * 0.2, v + 0.57 + 0.06 * (q % 2), 0.09, o + (0.04 if o > 0 else -0.02), 0.02, "lit_white", 8)
            else:
                fbox(f, m, v + 0.3, 1.9, 0.55, o, 0.04, R)
                for q in range(7):
                    disc(f, m + (q - 3) * 0.22, v + 0.57 + 0.06 * (q % 2), 0.09, o + (0.04 if o > 0 else -0.02), 0.02, "lit_white", 8)
    b = wall_frame(0, 0, 180)
    for g in (f, b):
        fbox(g, 0, 5, 2.7, 1.35, 0.2, 0.14, "lit_neongold")
        fbox(g, 0, 5.1, 2.5, 1.15, 0.34, 0.02, "lit_hotelblue")
        for q, ch in enumerate("\u8857\u56fd\u4e2d"):
            lettering(g, ch, (q - 1) * 0.8, 5.38, 0.37, 0.78, "lit_neongold")
        lettering(g, "BARRIO", -2.1, 6.42, 0.22, 0.42, "lit_neongold")
        lettering(g, "CHINO", 2.1, 6.42, 0.22, 0.42, "lit_neongold")
    fbox(f, 0, 6.3, 6.4, 0.65, -0.18, 0.36, K)

    def brackets(u, v, n):
        """Stacked arms spreading under the eaves."""
        for q in range(n):
            a = 0.55 + q * 0.42
            fbox(f, u, v + q * 0.27, a * 1.35, 0.17, -0.13, 0.26, R)
            fbox(f, u, v + q * 0.27, 0.26, 0.17, -a * 0.95, a * 1.9, R)
            for e in (-1, 1):
                fbox(f, u + e * a * 0.62, v + q * 0.27 + 0.17, 0.2, 0.1, -0.12, 0.24, R)
                fbox(f, u, v + q * 0.27 + 0.17, 0.2, 0.1, e * a * 0.85 - 0.1, 0.2, R)

    def roof(m, half, v, depth, rise):
        """Tiled gable roof, eaves turned up at the ends, ridge with fish-tail fins."""
        n = 14
        lift = lambda u: 0.42 * (abs(u) / half) ** 3
        for sy in (-1, 1):
            for i in range(n):
                a, c = (i / n * 2 - 1) * half, ((i + 1) / n * 2 - 1) * half
                bm = bmesh.new()
                pts = []
                for u in (a, c):
                    for t in (0, 0.5, 1):
                        pts.append((u, depth * (1 - t * 0.93) * sy, v + rise * (t ** 1.35) + lift(u) * (1 - t)))
                vs = [bm.verts.new(f(m + u, z, o)) for u, o, z in pts] + [bm.verts.new(f(m + u, z - 0.16, o)) for u, o, z in pts]
                for q in (0, 1):
                    bm.faces.new((vs[q], vs[q + 1], vs[q + 4], vs[q + 3]))
                    bm.faces.new((vs[q + 6], vs[q + 9], vs[q + 10], vs[q + 7]))
                bm.faces.new((vs[0], vs[3], vs[9], vs[6]))
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                new_object(bm, T)
                # Round tiles down the slope.
                for k in (0.25, 0.75):
                    u = a + (c - a) * k
                    for t0, t1 in ((0, 0.5), (0.5, 1)):
                        q0 = (depth * (1 - t0 * 0.93) * sy, v + rise * (t0 ** 1.35) + lift(u) * (1 - t0))
                        q1 = (depth * (1 - t1 * 0.93) * sy, v + rise * (t1 ** 1.35) + lift(u) * (1 - t1))
                        prism([(q0[0], q0[1] - 0.02), (q1[0], q1[1] - 0.02), (q1[0], q1[1] + 0.1), (q0[0], q0[1] + 0.1)], 0.14, "lit_chinatilelight", lambda o, z, k2: f(m + u - 0.07 + k2, z, o))
            fbox(f, m, v - 0.3, half * 2 - 0.5, 0.16, sy * depth * 0.72 - 0.08, 0.16, R)
            for q in range(int(half * 2 / 0.4)):
                fbox(f, m + (q + 0.5) * 0.4 - half, v - 0.14, 0.12, 0.12, min(0, sy * depth * 0.95), depth * 0.95, R)
        fbox(f, m, v + rise - 0.05, half * 2 - 0.5, 0.42, -0.16, 0.32, "lit_chinatilelight")
        for e in (-1, 1):
            fin = [(0, 0), (0.75, 0), (0.9, 0.55), (0.72, 1.1), (0.95, 1.5), (0.45, 1.35), (0.3, 0.8), (0, 0.45)]
            prism([(m + e * (half - 0.9 + a), v + rise + c) for a, c in fin][::e], 0.26, "lit_chinatilelight", lambda a, c, o: f(a, c, o - 0.13))

    for u in (-3, 3):
        brackets(u, 6.95, 4)
    for u in (-1, 1):
        brackets(u, 7.2, 3)
    fbox(f, 0, 7.95, 7.4, 0.2, -0.15, 0.3, R)
    roof(0, 4.5, 8.35, 1.9, 1.25)
    for m in (-4.6, 4.6):
        for u in (m - 1.1, m + 1.1):
            brackets(u, 4.9, 3)
        fbox(f, m, 5.65, 3.6, 0.18, -0.15, 0.3, R)
        roof(m, 2.1, 6.05, 1.6, 0.95)
    export("barrio-chino")


def shopfront(f, u, w, text, fill, ink, v=3.2, h=1.5, size=None):
    """Glass shop with a sign board."""
    fbox(f, u, 0, w - 0.4, 3, 0.02, 0.05, "glass_pane")
    fbox(f, u, 0.1, w * 0.3, 2.3, 0.07, 0.03, "roof_side")
    fbox(f, u, v, w - 0.15, h, 0.1, 0.18, fill)
    lettering(f, text, u, v + h * 0.33, 0.29, size or min(h * 0.62, (w - 0.6) / len(text) * 1.45), ink)


def esquite():
    """Corner beside the gate: grey 1950s shop row with a ribbon of steel windows, named signs, flowered panels and yellow awning; billboard on the roof."""
    reset()
    s = Site("esquitelandia")
    w = s.w
    G = "lit_stonegrey"
    s.block(8.6, G)
    s.block(8.7, "roof_slab", 8.6)
    f = wall_frame(0, 0, 0)
    west = max(s.walls(8), key=lambda q: q[2][0])[0:2]
    for g, n in ((f, w), west):
        fbox(g, 0, 8.3, n + 0.8, 0.4, 0, 0.7, "lit_cement")
        fbox(g, 0, 6.3, n - 0.6, 1.7, 0.02, 0.05, "glass_pane")
        for q in range(round(n / 1.3) + 1):
            fbox(g, (q / round(n / 1.3) - 0.5) * (n - 0.6), 6.3, 0.09, 1.7, 0.07, 0.05, "lit_cement")
        fbox(g, 0, 7.1, n - 0.6, 0.07, 0.07, 0.05, "lit_cement")
        k = round(n / 5.5)
        for q in range(k + 1):
            fbox(g, (q / k - 0.5) * (n - 0.6), -1, 0.7, 7.3, 0, 0.35, G)
    signs = [("Bio-Sana", "lit_white", "lit_greenmural"), ("MINI SUPER", "lit_kidred", "lit_white"), ("READY PIZZA", "lit_blackpaint", "lit_white"), ("BRANDS 4 LESS", "lit_kidorange", "lit_white"), ("AirPak", "lit_cement", "lit_busblue"), ("ESQUITELANDIA", "lit_kidyellow", "lit_greenmural")]
    for (text, fill, ink), u in zip(signs, spread(6, w)):
        shopfront(f, u, w / 6 - 0.5, text, fill, ink, 4.2)
        fbox(f, u, 3.1, w / 6 - 1, 1, 0.02, 0.06, "roof_side")
    flowers = ("lit_kidpink", "lit_kidyellow", "lit_kidgreen", "lit_kidorange")
    u0 = spread(6, w)[5]
    for q in range(26):
        disc(f, u0 - 2 + (q * 7 % 26) / 26 * 4, 3.25 + (q * 11 % 7) * 0.12, 0.13, 0.08, 0.02, flowers[q % 4], 7)
    g, n = west
    fbox(g, -n / 2 + 4, 4.3, 5, 1.1, 0.1, 0.15, "lit_stonegrey")
    lettering(g, "La Mexicana", -n / 2 + 4, 4.55, 0.27, 0.72, "lit_neongold")
    prism([(0.1, 3.6), (2.6, 2.9), (2.6, 2.7), (0.1, 3.4)], 9, "lit_kidyellow", lambda a, b, o: g(o - n / 2 + 1, b, a))
    for q in range(3):
        fbox(g, -n / 2 + 2.6 + q * 3, 0, 2.6, 2.8, 0.02, 0.05, "glass_pane")
        fbox(g, -n / 2 + 1.2 + q * 4, 0, 0.09, 2.9, 2.4, 0.09, "lit_kidyellow")
    # Billboard with an invented advert.
    b = wall_frame(w / 2 - 5.5, 1.5, 0)
    for q in range(6):
        fbox(b, (q - 2.5) * 1.7, 8.6, 0.12, 2.4, -1.4, 0.12, "lit_white")
        prism([(-1.4, 8.7), (-1.3, 8.7), (-0.1, 10.8), (-0.2, 10.8)], 0.1, "lit_white", lambda a, c, o: b((q - 2.5) * 1.7 + o, c, a))
    fbox(b, 0, 10.6, 10.4, 6.2, -0.2, 0.3, "lit_white")
    fbox(b, 0, 12.4, 10.1, 4.2, 0.1, 0.03, "lit_kidred")
    prism([(-4.4, 12.8), (0.6, 13.4), (0.6, 15.6), (-4.4, 15)], 0.04, "lit_busblue", lambda a, c, o: b(a, c, 0.13 + o))
    lettering(b, "CAFÉ TICO", -1.9, 13.8, 0.18, 0.95, "lit_white")
    lettering(b, "PURA VIDA", 0, 11.1, 0.12, 0.95, "lit_busblue")
    export("esquitelandia")


def tiquicia():
    """West corner of the gate: low shops with Panaderia Tiquicia, then the finned building with its yellow side."""
    reset()
    s = Site("tiquicia")
    w = s.w
    s.block(4.7, "lit_cement")
    s.block(4.8, "sheet_rust", 4.7)
    f = wall_frame(0, 0, 0)
    fbox(f, 0, 2.95, w + 0.4, 1.7, 0.1, 0.35, "lit_kidorange")
    lettering(f, "PANADERÍA", -1.2, 3.9, 0.46, 0.55, "lit_white")
    lettering(f, "TIQUICIA", -1.2, 3.2, 0.46, 0.68, "lit_kidyellow")
    fbox(f, w / 2 - 2, 2.95, 4.2, 1.7, 0.45, 0.04, "lit_busblue")
    lettering(f, "CELULARES", w / 2 - 2, 3.55, 0.5, 0.5, "lit_white")
    for q in range(5):
        disc(f, -5.6 + q * 0.45, 3.5 + (q % 2) * 0.35, 0.3, 0.46, 0.03, ("lit_kidyellow", "lit_kidgreen", "lit_kidred")[q % 3], 12)
    for u in spread(4, w):
        fbox(f, u, 0, 2.7, 2.7, 0.02, 0.05, "glass_pane")
        fbox(f, u, 0, 2.4, 1.1, 0.07, 0.5, "lit_cream")
    e = wall_frame(-w / 2, 6.5, 270)
    fbox(e, 0, 2.95, 13, 1.7, 0.1, 0.3, "lit_kidorange")
    lettering(e, "TIQUICIA", 2, 3.4, 0.41, 0.8, "lit_kidyellow")
    for u in (-4, 0, 4):
        shutter(e, u, 0, 3.4, 2.4)
    # Building next door.
    m, n, d = w / 2 + 6.9, 13.9, 13.2
    box(m, d / 2 - 0.15, -FOOT, n, d, FOOT + 10.3, "lit_villayellow")
    g = wall_frame(m, -0.25, 0)
    fbox(g, 0, 3.4, n, 6, 0.01, 0.06, "roof_side")
    for q in range(9):
        u = (q / 8 - 0.5) * (n - 0.3)
        fbox(g, u, 3.3, 0.34, 6.4, 0, 0.75, "lit_white")
        if q < 8:
            for v in (4, 6.9):
                fbox(g, u + n / 16, v, 1.15, 1.9, 0.07, 0.04, "glass_pane")
    fbox(g, 0, 9.5, n + 0.4, 0.3, 0, 0.8, "lit_cement")
    prism([(0.1, 3.4), (1.5, 2.9), (1.5, 2.7), (0.1, 3.2)], n, "lit_faded", lambda a, b, o: g(o - n / 2, b, a))
    for i, u in enumerate(spread(4, n)):
        fbox(g, u, 0, 2.9, 2.6, 0.02, 0.05, "glass_pane" if i % 2 else "roof_side")
        fbox(g, u, 0.4, 0.9, 1.6, 0.07, 0.04, ("lit_kidred", "lit_white")[i % 2])
    export("tiquicia")


def montecillos():
    """North-west corner of Avenida 2 and Calle 9: green sloping concrete belts between dark ribbon windows, white butcher's sign."""
    reset()
    s = Site("montecillos")
    s.block(14.8, "lit_offwhite")
    s.block(14.9, "roof_slab", 14.8)
    for f, n, (x, y) in s.walls(8):
        for k in range(4):
            v = 4.6 + k * 2.7
            fbox(f, 0, v + 0.9, n, 1.5, 0.02, 0.05, "glass_pane")
            for q in range(round(n / 1.6)):
                fbox(f, ((q + 0.5) / round(n / 1.6) - 0.5) * n, v + 0.9, 0.12, 1.5, 0.07, 0.08, "roof_iron")
            prism([(0, v - 0.5), (1.5, v + 0.15), (1.5, v + 1), (0, v + 0.85)], n + 1.2, "lit_vividgreen", lambda a, b, o: f(o - n / 2 - 0.6, b, a))
        fbox(f, 0, 2.9, n + 0.8, 1.5, 0, 1.1, "lit_white")
        lettering(f, "Montecillos", 0, 3.5, 1.12, 0.8, "lit_greenmural")
        lettering(f, "CENTRO DE CARNES", 0, 3.08, 1.12, 0.34, "lit_kidorange")
        for i, u in enumerate(spread(round(n / 3.4), n)):
            shutter(f, u, 0, 2.7, 2.2) if i % 3 == 0 else fbox(f, u, 0, 2.8, 2.7, 0.02, 0.05, "glass_pane")
    for q in range(4):
        box(-3 + q * 2, 5, 14.9, 1.2, 1, 1.1, "lit_cement")
    export("montecillos")


def ccsstowers():
    """CCSS head offices on Avenida 2: pale slab with a dark tiled strip and one projecting floor, over a low podium."""
    reset()
    s = Site("ccss-laureano")
    s.block(8, "lit_concrete")
    s.block(8.2, "roof_slab", 8)
    C = "lit_warmcream"
    for f, n, (x, y) in s.walls(8):
        for v in (1, 4.8):
            fbox(f, 0, v, n - 1, 2.2, 0.02, 0.05, "glass_pane")
        for q in range(round(n / 2.4)):
            fbox(f, ((q + 0.5) / round(n / 2.4) - 0.5) * n, 0, 0.35, 8, 0, 0.4, "lit_offwhite")
    x0, x1, y0, y1 = -21, 21, 8, 24
    cx, cy, w, d, top = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, 52
    box(cx, cy, 0, w, d, top, C)
    for f, n in ((wall_frame(cx, y0, 0), w), (wall_frame(cx, y1, 180), w), (wall_frame(x1, cy, 90), d), (wall_frame(x0, cy, 270), d)):
        if n > 20:
            for k in range(13):
                v = 9.6 + k * 3.25
                for u in spread(14, n):
                    fbox(f, u, v, 1.9, 1.6, 0.02, 0.05, "glass_pane")
                    fbox(f, u - n / 28, v - 0.8, 0.3, 3.25, 0, 0.35, C)
                fbox(f, 0, v - 0.75, n, 0.3, 0, 0.3, C)
        else:
            fbox(f, 0, 8, 5, top - 7, 0, 0.3, "lit_slateblue")
            for k in range(28):
                fbox(f, 0, 9 + k * 1.55, 5, 0.05, 0.3, 0.02, "lit_mastblue")
        fbox(f, 0, 35, n + 2.6, 3.4, 0, 1.3, C)
        fbox(f, 0, 35.8, n + 1.4, 1.6, 1.3, 0.05, "glass_pane")
        fbox(f, 0, top, n + 2, 0.7, 0, 1, C)
        fbox(f, 0, top - 2.2, n - 1, 1.5, 0.02, 0.05, "glass_pane")
    export("ccss-laureano")


def ccssjenaro():
    """Edificio Jenaro Valverde: raw concrete tower of stacked, shifted blocks with deep voids and small square windows."""
    reset()
    s = Site("ccss-jenaro")
    w, d = s.w, 22
    C, D = "lit_rawconcrete", "lit_rawshade"
    box(0, d / 2, -FOOT, w - 8, d - 3, FOOT + 50, D)
    z = 0
    for i, (dx, dy, bw, bd, h) in enumerate(((0, 0, w, d, 9), (0, 1, w - 7, d - 2, 9), (1.5, -1, w - 4, d + 1, 8), (-1, 0.5, w - 8, d - 1, 5), (0, -1.5, w - 1, d + 3, 12), (1, 0, w - 6, d, 7))):
        for sx in (-1, 1):
            ww = bw * 0.36
            box(dx + sx * (bw / 2 - ww / 2), d / 2 + dy, z, ww, bd, h, C)
        box(dx, d / 2 + dy + 1, z + h * 0.6, bw - 1, bd - 3.4, h * 0.4, C)
        for f, n, off in ((wall_frame(dx, dy, 0), bw, True), (wall_frame(dx, d + dy, 180), bw, True), (wall_frame(dx + bw / 2, d / 2 + dy, 90), bd, False), (wall_frame(dx - bw / 2, d / 2 + dy, 270), bd, False)):
            for k in range(int(h / 3.1)):
                for q in range(round(n / 3)):
                    u = ((q + 0.5) / round(n / 3) - 0.5) * n
                    if off and abs(u) < n * 0.16:
                        continue
                    fbox(f, u, z + 0.9 + k * 3.1, 1.2, 1.3, 0.02, 0.04, "glass_pane")
                    fbox(f, u, z + 0.7 + k * 3.1, 1.6, 0.14, 0, 0.2, D)
            fbox(f, 0, z + h - 0.35, n * (0.36 if off else 1), 0.3, 0, 0.12, D) if not off else None
        z += h
    for q in range(4):
        lathe(-10 + q * 6, d / 2, z, [(0.12, 0), (0.05, 5 + q % 2 * 3)], "lit_cement", 6)
        dome(-8 + q * 6, d / 2 + 3, z, 0.9, 0.7, "lit_white", 10, 3)
    export("ccss-jenaro")



def soledad():
    """Iglesia de La Soledad: twin bell towers with clock stages and urns, columned porch between them, long nave; steps, bell monument and statue in front."""
    reset()
    s = Site("soledad")
    W, C, G = "lit_whitestone", "lit_softcream", "roof_goldurn"
    P = 2.0  # floor above the street
    s.block(P, "lit_cement")
    # Nave and rear buildings.
    box(0, 25, 0, 17, 44, P + 11, C)
    for sx in (-1, 1):
        f = wall_frame(sx * 8.5, 26, 90 * sx)
        fbox(f, 0, P + 10.6, 42, 0.5, 0, 0.5, W)
        for u in spread(9, 41):
            prism(arch(1.1, 2), 0.06, W, lambda a, b, o: f(u + a, P + 7.4 + b, o))
            prism(arch(0.75, 1.65), 0.1, "roof_side", lambda a, b, o: f(u + a, P + 7.55 + b, o))
            fbox(f, u, P + 1.6, 1.3, 2.6, 0.02, 0.05, "glass_pane")
            fbox(f, u + 2.27, 0, 0.55, P + 10.6, 0, 0.22, W)
            x, y, _ = f(u + 2.27, 0, 0.1)
            urn(x, y, P + 11.1, G, 0.55)
    prism([(-8.8, P + 11), (8.8, P + 11), (0, P + 13.6)], 43, "sheet_crimson", lambda a, b, o: (a, 4 + o, b))
    box(0, 56, 0, 38, 20, P + 5.5, "lit_offwhite")
    hip_roof(0, 56, P + 5.5, 39.5, 21.5, 2.4, "sheet_rust")
    tw, half = 6.5, s.w / 2
    for sx in (-1, 1):
        cx, cy = sx * (half - tw / 2), tw / 2
        box(cx, cy, 0, tw, tw, P + 10, C)
        box(cx, cy, 0, tw + 0.4, tw + 0.4, P + 1.4, W)
        for z, g, h in ((P + 9.4, 0.5, 0.45), (P + 9.85, 1.1, 0.4), (P + 10.25, 0.7, 0.3)):
            box(cx, cy, z, tw + g, tw + g, h, W, 0.04)
        # Plinth stage with a round opening, then balustrade, belfry, cornice, clock stage, cap.
        w2 = tw - 0.5
        box(cx, cy, P + 10.5, w2, w2, 3.4, C)
        box(cx, cy, P + 13.7, w2 + 0.5, w2 + 0.5, 0.35, W, 0.04)
        box(cx, cy, P + 14, w2 - 0.3, w2 - 0.3, 5.4, C)
        for z, g, h in ((P + 19.2, 0.3, 0.3), (P + 19.5, 1, 0.35), (P + 19.85, 0.5, 0.25)):
            box(cx, cy, z, w2 + g, w2 + g, h, W, 0.04)
        box(cx, cy, P + 20, 4.2, 4.2, 2.5, C)
        prism([(-2.5, 0), (2.5, 0), (2.5, 0.3), (1.75, 0.9), (1.3, 2), (1.2, 2.6), (-1.2, 2.6), (-1.3, 2), (-1.75, 0.9), (-2.5, 0.3)], 2.6, W, lambda a, b, o: (cx + a, cy - 1.3 + o, P + 22.4 + b))
        prism([(-2.5, 0), (2.5, 0), (2.5, 0.3), (1.75, 0.9), (1.3, 2), (1.2, 2.6), (-1.2, 2.6), (-1.3, 2), (-1.75, 0.9), (-2.5, 0.3)], 2.6, W, lambda a, b, o: (cx - 1.3 + o, cy + a, P + 22.4 + b))
        box(cx, cy, P + 25, 2.8, 2.8, 0.25, W)
        urn(cx, cy, P + 25.2, G, 1.5)
        for ax in (-1, 1):
            for ay in (-1, 1):
                urn(cx + ax * 2.6, cy + ay * 2.6, P + 20.1, G, 0.85)
        for turn in (0, 90, 180, 270):
            a = math.radians(turn)
            face = lambda r: wall_frame(cx + math.sin(a) * r, cy - math.cos(a) * r, turn)
            f = face(tw / 2)
            for u in (-2.75, 2.75):
                fbox(f, u, P + 1.4, 0.65, 8, 0, 0.22, W)
            if turn == 0:
                prism(arch(2.4, 4.8), 0.12, W, lambda q, b, o: f(q, P + 2.4 + b, o))
                prism(arch(1.6, 3.9), 0.14, "lit_basaltgrey", lambda q, b, o: f(q, P + 2.8 + b, o))
                fbox(f, 0, P + 2.2, 2.9, 0.35, 0, 0.6, W)
                x, y, _ = f(0, 0, 0.35)
                figure(x, y, P + 2.8, 2.1, "lit_white")
                for u in (-1, 1):
                    fbox(f, u * 1.75, P + 2, 0.12, 6, 0, 0.1, W)
                fbox(f, 0, P + 7.9, 3.6, 0.12, 0, 0.1, W)
            f = face(w2 / 2)
            disc(f, 0, P + 12.1, 0.85, 0, 0.12, W)
            disc(f, 0, P + 12.1, 0.6, 0.12, 0.03, "roof_side")
            for u in (-1.9, 1.9):
                fbox(f, u, P + 11.2, 0.14, 1.9, 0, 0.08, W)
            f = face(w2 / 2 - 0.15)
            for q in range(11):
                x, y, _ = f((q - 5) * 0.46, 0, 0.12)
                lathe(x, y, P + 14.05, [(0.06, 0), (0.1, 0.2), (0.05, 0.5), (0.08, 0.6)], W, 6)
            fbox(f, 0, P + 14.65, 5.4, 0.14, 0, 0.25, W)
            prism(arch(2.5, 4), 0.14, W, lambda q, b, o: f(q, P + 14.8 + b, o))
            prism(arch(1.75, 3.55), 0.18, "roof_side", lambda q, b, o: f(q, P + 14.9 + b, o))
            for q in range(5):
                fbox(f, (q - 2) * 0.35, P + 14.9, 0.04, 1.1, 0.19, 0.03, "lit_white")
            for u in (-2.35, 2.35):
                fbox(f, u, P + 14.8, 0.7, 4.4, 0, 0.18, W)
            f = face(2.1)
            disc(f, 0, P + 21.4, 1.15, 0, 0.12, W, 24)
            disc(f, 0, P + 21.4, 0.9, 0.12, 0.03, "lit_cream", 24)
            fbox(f, 0, P + 21.4, 0.06, 0.65, 0.15, 0.02, "roof_iron")
            fbox(f, 0.22, P + 21.37, 0.45, 0.06, 0.15, 0.02, "roof_iron")
    # Porch: two columns, entablature, balustrade, set-back upper wall with ovals and curved pediment.
    mid = s.w - 2 * tw
    box(0, 4.6, 0, mid, 3, P + 10, C)
    box(0, 1.6, P + 9.3, mid + 0.4, 3.6, 0.9, W)
    f = wall_frame(0, -0.2, 0)
    fbox(f, 0, P + 8.6, mid, 0.75, 0, 0.35, C)
    fbox(f, 0, P + 10.2, mid + 0.4, 0.3, -0.3, 0.9, W)
    for u in (-1.75, 1.75):
        x, y, _ = f(u, 0, -0.35)
        box(x, y, P - 0.2, 1, 1, 1.7, "lit_basaltgrey")
        lathe(x, y, P + 1.5, [(0.45, 0), (0.4, 0.2), (0.34, 6.6), (0.5, 6.8), (0.5, 7.1)], W, 18)
    for q in range(20):
        lathe((q - 9.5) * 0.45, -0.3, P + 10.5, [(0.06, 0), (0.1, 0.25), (0.05, 0.6), (0.08, 0.75)], W, 6)
    fbox(f, 0, P + 11.25, mid, 0.14, 0, 0.25, W)
    w = wall_frame(0, 3.1, 0)
    prism(arch(3.4, 6.6), 0.12, W, lambda a, b, o: w(a, P + b, o))
    prism(arch(2.8, 6.2), 0.16, "roof_side", lambda a, b, o: w(a, P + b, o))
    fbox(w, 0, P, 2.7, 4.6, 0.17, 0.05, "roof_timberdoor")
    for u in (-3.2, 3.2):
        fbox(w, u, P + 2.4, 1.7, 4.6, 0, 0.1, "lit_goldstone")
        fbox(w, u, P + 2.6, 1.4, 4.2, 0.1, 0.02, "lit_kidteal" if u < 0 else "lit_faded")
    box(0, 4.6, P + 10, mid, 3, 5, C)
    box(0, 4.6, P + 14.9, mid + 0.2, 3.5, 0.35, W)
    for u, a in ((-3.3, 1.15), (0, 1.35), (3.3, 1.15)):
        for k, m in ((1, W), (0.8, C)):
            prism([(a * k * math.cos(t), 0.95 * k * math.sin(t)) for t in around(22)], 0.1 if k == 1 else 0.13, m, lambda q, b, o: w(u + q, P + 13 + b, o))
    prism([(-2.8, 0), (2.8, 0)] + [(2.5 * math.cos(t), 1 + 1.3 * math.sin(t)) for t in (math.pi * q / 12 for q in range(13))], 0.9, W, lambda a, b, o: w(a, P + 15.2 + b, o - 0.8))
    prism([(-2, 0)] + [(2 * math.cos(t), 0.95 * math.sin(t)) for t in (math.pi * q / 12 for q in range(12))], 0.05, C, lambda a, b, o: w(a, P + 16.2 + b, 0.1 + o))
    box(0, 3.3, P + 17.4, 0.16, 0.16, 1.7, "lit_white")
    box(0, 3.3, P + 18.3, 0.9, 0.16, 0.16, "lit_white")
    for u in (-2.6, 2.6):
        urn(u, 3.3, P + 16.2, G, 0.8)
    # Forecourt: broad dark steps between white walls with iron railings.
    n = 12
    for q in range(n):
        box(0, -5.3 + q * 0.42 + 1, -2, 15, 2.4, 2 + (q + 1) * P / n, "lit_basaltgrey")
    box(0, 0.2, -2, 22, 1.4, 2 + P, "lit_basaltgrey")
    for sx in (-1, 1):
        box(sx * 11.2, -3, -2, 7.3, 7, 2 + P * 0.82, "lit_palewall")
        box(sx * 11.2, -3, P * 0.82, 6.6, 6.3, 0.1, "roof_hedge")
        f = wall_frame(sx * 11.2, -6.4, 0)
        for q in range(25):
            fbox(f, (q - 12) * 0.29, P * 0.82, 0.04, 1.3, 0, 0.04, "roof_iron")
        for v in (0.15, 1.1):
            fbox(f, 0, P * 0.82 + v, 7.2, 0.05, 0, 0.05, "roof_iron")
    # Bell monument to the north, statue on a tall post to the south.
    x, y = -11, -3
    for sx in (-1, 1):
        box(x + sx * 1.15, y, P * 0.8, 0.45, 1.2, 7, "lit_concrete")
    f = wall_frame(x, y - 0.6, 0)
    prism([(-1.4, 0), (1.4, 0)] + [(1.4 * math.cos(math.pi * q / 12), 1.4 * math.sin(math.pi * q / 12)) for q in range(13)], 1.2, "lit_concrete", lambda a, b, o: f(a, P * 0.8 + 7 + b, -o))
    lathe(x, y, P * 0.8 + 4.6, [(0.75, 0), (0.55, 0.35), (0.42, 1.0), (0.2, 1.3), (0.05, 1.4)], "roof_smoke", 16)
    x = 11.6
    box(x, y, P * 0.8, 1.5, 1.5, 1.6, "lit_palewall")
    box(x, y + 0.35, P * 0.8 + 1.6, 0.7, 0.4, 7.6, "lit_concrete")
    figure(x, y - 0.1, P * 0.8 + 4.3, 3.6, "lit_bronzebrown")
    export("soledad")


def casapaseo():
    """Yellow corner house opposite the plaza: red hipped roof, grey shutters, maroon base, bank door on the cut corner."""
    reset()
    s = Site("casa-paseo")
    Y = "lit_softyellow"
    s.block(5, Y)
    for f, n, (x, y) in s.walls(3):
        fbox(f, 0, -1, n, 2, 0, 0.08, "lit_brickmaroon")
        fbox(f, 0, 4.6, n + 0.2, 0.4, 0, 0.25, "lit_cream")
        k = max(1, round(n / 3.2))
        for i, u in enumerate(spread(k, n)):
            if n < 4.5:
                fbox(f, u, 0, 1.7, 3.6, 0.02, 0.1, "lit_mastblue")
                fbox(f, u, 0, 1.2, 2.8, 0.12, 0.03, "glass_pane")
                fbox(f, u, 3.4, 2.4, 0.8, 0.1, 0.3, "lit_vividgreen")
                lettering(f, "BANCO", u, 3.6, 0.41, 0.4, "lit_white")
                continue
            fbox(f, u, 1.1, 1.7, 2.7, 0.01, 0.08, "lit_mastblue")
            fbox(f, u, 1.3, 1.1, 2.2, 0.09, 0.03, "glass_pane")
            for q in (-0.36, -0.12, 0.12, 0.36):
                fbox(f, u + q, 1.3, 0.04, 2.2, 0.12, 0.03, "lit_white")
    xs, ys = [q[0] for q in s.rings[0]], [q[1] for q in s.rings[0]]
    cx, cy, w, d = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys)
    box(cx, cy, 4.95, w + 1.6, d + 1.6, 0.14, "lit_white")
    hip_roof(cx, cy, 5.08, w + 1.6, d + 1.6, 2.9, "sheet_crimson")
    export("casa-paseo")


def centroplaza():
    """Centro Plaza Paseo de los Estudiantes: cream two-storey shopping block, ribbon windows, orange tiled hip roof."""
    reset()
    s = Site("centro-plaza")
    C = "lit_ochrecream"
    s.block(8.4, C)
    for f, n, (x, y) in s.walls(1.8):
        fbox(f, 0, 3.6, n + 1, 1.1, 0, 1.2, "lit_eave")
        fbox(f, 0, 7.4, n + 0.6, 0.9, 0, 0.5, C)
        if n < 6:
            continue
        fbox(f, 0, 5, n - 0.8, 2.2, 0.02, 0.05, "glass_pane")
        k = round(n / 3.3)
        for i in range(k + 1):
            u = (i / k - 0.5) * (n - 0.6)
            fbox(f, u, 0, 0.45, 7.5, 0, 0.3, C)
        for i, u in enumerate(spread(k, n)):
            if i % 3 == 1:
                shutter(f, u, 0, n / k - 0.7, 2.6)
            else:
                fbox(f, u, 0, n / k - 0.6, 3.3, 0.02, 0.05, "glass_pane")
        lettering(f, "CENTRO PLAZA", 0, 7.6, 0.52, 0.55, "lit_plankbrown")
        lettering(f, "PASEO DE LOS ESTUDIANTES", 0, 3.95, 1.22, 0.45, "lit_plankbrown")
    xs, ys = [q[0] for q in s.rings[0]], [q[1] for q in s.rings[0]]
    cx, cy, w, d = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys)
    box(cx, cy, 8.3, w + 1.8, d + 1.8, 0.14, "lit_cream")
    hip_roof(cx, cy, 8.43, w + 1.8, d + 1.8, 2.6, "sheet_orange")
    export("centro-plaza")


def pasteleria():
    """Low white shop on the plaza with royal-blue bands and posts, red sheet roof, awning over the counter."""
    reset()
    s = Site("pasteleria")
    B = "lit_hotelblue"
    s.block(4.2, "lit_white")
    s.block(4.3, "sheet_crimson", 4.2)
    for f, n, (x, y) in s.walls(6):
        fbox(f, 0, 3.4, n + 0.4, 0.9, 0, 0.3, B)
        fbox(f, 0, -1, n, 1.6, 0, 0.08, B)
        prism([(0.7, 4.3), (0.7, 4.42), (-3, 5.7), (-3, 4.3)], n + 1, "sheet_crimson", lambda a, b, o: f(o - n / 2 - 0.5, b, a))
        k = round(n / 2.7)
        for i in range(k + 1):
            fbox(f, (i / k - 0.5) * (n - 0.3), 0, 0.32, 3.4, 0, 0.12, B)
        for i, u in enumerate(spread(k, n)):
            if i == k // 2:
                fbox(f, u, 0, 1.2, 2.7, 0.02, 0.06, "roof_timberdoor")
            elif i > k // 2:
                prism(arch(1.1, 2.4), 0.08, "roof_side", lambda a, b, o: f(u + a, 0.7 + b, o))
            else:
                bars(f, u, 1, 1.2, 1.9)
    f = wall_frame(-2, 0, 0)
    prism([(0.1, 3.3), (1.5, 2.8), (1.5, 2.55), (0.1, 3)], 3.8, "lit_kidteal", lambda a, b, o: f(o - 1.9, b, a))
    fbox(f, 5.2, 3.45, 3.2, 0.75, 0.31, 0.06, "lit_greenmural")
    lettering(f, "PASTELERÍA", 5.2, 3.65, 0.38, 0.42, "lit_white")
    export("pasteleria")


def bodega():
    """Behind the playground: grey two-storey corner with a rounded edge on Avenida 4 and a long blank pale wall."""
    reset()
    s = Site("bodega")
    s.block(7.6, "lit_palewall")
    s.block(7.7, "roof_slab", 7.6)
    f = wall_frame(0, 0, 0)
    n = s.w
    fbox(f, 0, 7.3, n, 0.5, 0, 0.15, "lit_cement")
    fbox(f, 0, 0, n, 1.1, 0, 0.08, "lit_cement")
    for u in spread(8, n):
        fbox(f, u, 0, 0.35, 7.3, 0, 0.1, "lit_cement")
    for g, m, (x, y) in s.walls(4):
        if x < n / 2 - 1.5 or m > 26 and y < 1:
            continue
        fbox(g, 0, 3.7, m + 0.3, 5, 0, 0.12, "lit_greyhouse")
        fbox(g, 0, 3.5, m + 1.6, 0.4, 0, 1.6, "lit_cement")
        for u in spread(max(1, round(m / 4)), m):
            fbox(g, u, 5.4, 2.6, 1.8, 0.13, 0.05, "glass_pane")
            shutter(g, u, 0, 2.7, 2.6)
    export("bodega")


def rojo():
    """Tall red corner at the plaza's north end, with the Tea Garden below."""
    reset()
    s = Site("esquina-roja")
    R = "lit_brickmaroon"
    s.block(10.6, R)
    s.block(10.7, "sheet_rust", 10.6)
    for f, n, (x, y) in s.walls(8):
        for v in (3.5, 6.9, 10.2):
            fbox(f, 0, v, n + 0.2, 0.3, 0, 0.18, "lit_brickdark")
        k = max(2, round(n / 4.2))
        for i, u in enumerate(spread(k, n)):
            for v in (4.4, 7.7):
                fbox(f, u, v, 1.5, 2, 0.02, 0.06, "glass_pane")
                fbox(f, u, v + 1.2, 1.5, 0.08, 0.08, 0.04, "lit_white")
                fbox(f, u, v, 0.08, 2, 0.08, 0.04, "lit_white")
            shutter(f, u, 0, n / k - 1, 2.6)
    f = wall_frame(0, 0, 0)
    fbox(f, 0, 3.05, 7.5, 1, 0.42, 0.12, "lit_greenmural")
    lettering(f, "TEA GARDEN \u8336\u9999\u5712", 0, 3.35, 0.55, 0.62, "lit_white")
    export("esquina-roja")


def gris():
    """Opposite corner: grey-lilac upper floors with a round-cornered balcony over a blue shop with a striped awning."""
    reset()
    s = Site("esquina-gris")
    s.block(3.7, "lit_muralblue")
    s.block(11.6, "lit_lilacgrey", 3.7)
    s.block(11.7, "roof_slab", 11.6)
    for f, n, (x, y) in s.walls(8):
        fbox(f, 0, 3.6, n + 1.8, 0.25, 0, 1.3, "lit_cement")
        for q in range(int((n + 1.6) / 0.25)):
            fbox(f, (q + 0.5) * 0.25 - n / 2 - 0.8, 3.85, 0.03, 0.95, 1.2, 0.03, "roof_iron")
        fbox(f, 0, 4.8, n + 1.8, 0.06, 1.18, 0.06, "roof_iron")
        k = max(2, round(n / 3.6))
        for u in spread(k, n):
            for v in (4.3, 7.8):
                fbox(f, u, v, 1.9, 2.3, 0.02, 0.05, "glass_pane")
                for q in (-0.95, 0, 0.95):
                    fbox(f, u + q, v, 0.08, 2.3, 0.07, 0.05, "roof_iron")
            prism(arch(2.2, 2.9), 0.06, "roof_side", lambda a, b, o: f(u + a, b, o))
        for q in range(int(n / 0.5)):
            prism([(0.1, 3.3), (1.7, 2.7), (1.7, 2.45), (0.1, 3.1)], 0.5, "lit_white" if q % 2 else "lit_blackpaint", lambda a, b, o: f(q * 0.5 - n / 2 + o, b, a))
    export("esquina-gris")


def aros():
    """Red ring sculpture on the Plaza de las Artes: four lattice hoops standing one behind another."""
    reset()
    Site("aros")
    R = "lit_pubred"
    r = 2.15
    for k in range(4):
        y0 = 0.8 + k * 3.6
        n = 26
        for d, rr in ((0, r), (0.7, r), (0, r - 0.42), (0.7, r - 0.42)):
            for q in range(n):
                t0, t1 = 2 * math.pi * q / n, 2 * math.pi * (q + 1) / n
                p = lambda t, e: ((rr + e) * math.sin(t), r + 0.12 - (rr + e) * math.cos(t))
                prism([p(t0, 0), p(t0, 0.09), p(t1, 0.09), p(t1, 0)], 0.09, R, lambda a, b, o: (a, y0 + d + o, b))
        for q in range(n):
            t = 2 * math.pi * q / n
            for d in (0, 0.7):
                prism([((r - 0.4) * math.sin(t), r + 0.12 - (r - 0.4) * math.cos(t)), ((r - 0.4) * math.sin(t) + 0.05, r + 0.12 - (r - 0.4) * math.cos(t)), (r * math.sin(t + 0.12) + 0.05, r + 0.12 - r * math.cos(t + 0.12)), (r * math.sin(t + 0.12), r + 0.12 - r * math.cos(t + 0.12))], 0.05, R, lambda a, b, o: (a, y0 + d + o, b))
            box((r + 0.04) * math.sin(t), y0 + 0.4, r + 0.09 - (r + 0.04) * math.cos(t), 0.06, 0.7, 0.06, R)
        box(0, y0 + 0.4, -0.6, 1.8, 1.1, 0.75, "lit_cement")
    export("aros")


def ball(p, r, mat, h=1.0, n=10):
    x, y, z = p
    lathe(x, y, z - r * h, [(r * math.sin(math.pi * q / 7) + 0.001, r * h * (1 - math.cos(math.pi * q / 7))) for q in range(8)], mat, n)


def limb(points, radii, mat, n=9):
    """Round, tapering limb through 3D points, with rounded joints."""
    for (p, r0), (q, r1) in zip(zip(points, radii), list(zip(points, radii))[1:]):
        d = [b - a for a, b in zip(p, q)]
        side = (-d[1], d[0], 0) if abs(d[0]) + abs(d[1]) > 1e-6 else (1, 0, 0)
        m = math.hypot(*side)
        u = [c / m for c in side]
        w = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
        m = math.hypot(*w)
        w = [c / m for c in w]
        bm = bmesh.new()
        rings = [[bm.verts.new([e[i] + r * (math.cos(t) * u[i] + math.sin(t) * w[i]) for i in range(3)]) for t in around(n)] for e, r in ((p, r0), (q, r1))]
        for i in range(n):
            bm.faces.new((rings[0][i], rings[0][(i + 1) % n], rings[1][(i + 1) % n], rings[1][i])).smooth = True
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        new_object(bm, mat)
    for p, r in zip(points, radii):
        ball(p, r, mat, n=n)


def tubebench(f, z=0.0, w=2.4):
    """The plaza's bench: black steel tubes on green tapered supports."""
    for o in (-0.18, -0.04, 0.1, 0.24):
        limb([f(-w / 2, z + 0.45, o), f(w / 2, z + 0.45, o)], [0.045, 0.045], "roof_iron", 8)
    limb([f(-w / 2, z + 0.85, -0.3), f(w / 2, z + 0.85, -0.3)], [0.05, 0.05], "roof_iron", 8)
    for u in (-w * 0.32, w * 0.32):
        prism([(-0.3, -0.5), (0.3, -0.5), (0.2, 0.41), (-0.2, 0.41)], 0.12, "lit_benchgreen", lambda a, b, o: f(u - 0.06 + o, z + b, a))
        limb([f(u, z + 0.4, -0.2), f(u, z + 0.85, -0.3)], [0.03, 0.03], "roof_iron", 6)


def lennon(f, u, z=0.0):
    """John Lennon after Villa Soberon's Havana bronze: legs crossed, one arm along the backrest, long hair and round glasses."""
    B = "lit_bronzedark"
    p = lambda a, b, o: f(u + a, z + b, o)
    limb([p(0, 0.6, -0.06), p(0, 0.85, -0.12), p(0.02, 1.08, -0.12), p(0.02, 1.2, -0.08)], [0.17, 0.16, 0.18, 0.075], B)
    limb([p(-0.19, 1.1, -0.1), p(0.22, 1.1, -0.12)], [0.085, 0.085], B)
    limb([p(-0.09, 0.57, 0), p(-0.08, 0.56, 0.46), p(-0.03, 0.12, 0.6)], [0.1, 0.075, 0.055], B)
    limb([p(-0.03, 0.05, 0.56), p(-0.05, 0.04, 0.82)], [0.055, 0.035], B)
    limb([p(0.1, 0.6, 0), p(0.0, 0.74, 0.48), p(-0.28, 0.4, 0.62)], [0.1, 0.075, 0.055], B)
    limb([p(-0.3, 0.34, 0.63), p(-0.46, 0.3, 0.76)], [0.055, 0.035], B)
    limb([p(0.22, 1.1, -0.12), p(0.54, 0.94, -0.26), p(0.36, 0.84, -0.02)], [0.075, 0.06, 0.04], B)
    limb([p(-0.2, 1.08, -0.1), p(-0.29, 0.84, 0.02), p(-0.06, 0.72, 0.26)], [0.075, 0.06, 0.04], B)
    ball(p(0.02, 1.37, -0.05), 0.1, B, 1.28, 14)
    limb([p(0.02, 1.36, 0.05), p(0.02, 1.33, 0.08)], [0.018, 0.02], B, 6)
    for a in (-0.115, 0.115):
        limb([p(0.02 + a * 0.5, 1.5, -0.08), p(0.02 + a, 1.38, -0.09), p(0.02 + a * 1.05, 1.2, -0.08)], [0.06, 0.055, 0.035], B, 7)
    limb([p(0.02, 1.49, -0.11), p(0.02, 1.34, -0.17), p(0.02, 1.18, -0.17)], [0.075, 0.09, 0.06], B)
    for a in (-0.043, 0.043):
        for t in around(9):
            fbox(f, u + 0.02 + a + 0.033 * math.cos(t), z + 1.392 + 0.033 * math.sin(t), 0.014, 0.014, 0.055, 0.012, "roof_iron")


def cerati(f, z):
    """"Siempre es hoy" by Martin Di Girolamo: white, 2.3 m, curly hair, scarf, guitar neck raised, left boot on a block."""
    W, k = "lit_white", 2.3 / 1.8
    p = lambda a, b, o: f(a * k, z + b * k, o * k)
    c = lambda points, radii, n=9: limb([p(*q) for q in points], [r * k for r in radii], W, n)
    c([(-0.09, 0.92, 0), (-0.13, 0.5, 0.05), (-0.14, 0.1, -0.02)], [0.095, 0.068, 0.058])
    c([(0.09, 0.92, 0), (0.2, 0.53, 0.13), (0.2, 0.18, 0.14)], [0.095, 0.068, 0.058])
    c([(-0.14, 0.05, 0), (-0.16, 0.04, 0.2)], [0.058, 0.04])
    c([(0.2, 0.13, 0.16), (0.24, 0.1, 0.36)], [0.058, 0.04])
    fbox(f, 0.24 * k, z, 0.16 * k, 0.06 * k, 0.2 * k, 0.2 * k, W)
    c([(0, 0.88, 0), (0, 1.08, 0), (0, 1.32, 0), (0, 1.5, 0.01)], [0.155, 0.14, 0.18, 0.08], 12)
    c([(-0.2, 1.42, 0), (0.2, 1.42, 0)], [0.08, 0.08])
    c([(-0.22, 1.42, 0), (-0.35, 1.14, -0.02), (-0.02, 1.04, 0.24)], [0.078, 0.062, 0.042])
    c([(0.22, 1.42, 0), (0.39, 1.18, 0.1), (0.34, 1.25, 0.3)], [0.078, 0.06, 0.042])
    # Scarf: two loops and a tail over the right shoulder.
    for h, r, tilt in ((1.47, 0.13, 0.02), (1.53, 0.105, -0.02)):
        ts = around(9)
        c([(r * math.cos(t), h - 0.03 * math.sin(t) + tilt * math.cos(t), r * math.sin(t)) for t in [*ts, ts[0]]], [0.045] * 10, 6)
    c([(-0.1, 1.5, -0.08), (-0.25, 1.48, -0.16), (-0.31, 1.3, -0.2)], [0.05, 0.06, 0.04], 6)
    # Head turned down to the guitar, with a mass of curls.
    ball(p(0.03, 1.69, 0.04), 0.095 * k, W, 1.28, 14)
    c([(0.05, 1.68, 0.13), (0.055, 1.65, 0.155)], [0.016, 0.018], 6)
    for q in range(34):
        t, h = q * 2.4, 0.02 + (q % 9) / 8 * 0.98
        ring = math.sqrt(max(0.0, 1 - (h * 0.95) ** 2))
        a, b, o = 0.03 + 0.115 * ring * math.cos(t), 1.7 + 0.125 * h, 0.02 + 0.115 * ring * math.sin(t)
        if o < 0.07 or b > 1.79:
            ball(p(a, b, o), 0.036 * k, W, 1, 6)
    # Guitar held high: two-horned body, neck, head and tuners.
    a = math.radians(33)
    at = lambda x, y, o: p(-0.04 + x * math.cos(a) - y * math.sin(a), 0.98 + x * math.sin(a) + y * math.cos(a), 0.22 + o)
    body = [(-0.24, 0), (-0.21, 0.13), (-0.08, 0.155), (0.02, 0.115), (0.12, 0.17), (0.2, 0.15), (0.13, 0.06), (0.13, -0.05), (0.19, -0.13), (0.1, -0.15), (0.01, -0.115), (-0.09, -0.16), (-0.21, -0.13)]
    prism(body, 0.055 * k, W, lambda x, y, o: at(x, y, o / k))
    prism([(0.1, -0.026), (0.62, -0.02), (0.62, 0.02), (0.1, 0.026)], 0.035 * k, W, lambda x, y, o: at(x, y, 0.045 + o / k))
    prism([(0.61, -0.025), (0.77, -0.035), (0.8, 0.02), (0.62, 0.05)], 0.03 * k, W, lambda x, y, o: at(x, y, 0.04 + o / k))
    for q in range(6):
        ball(at(0.64 + q * 0.025, 0.06, 0.055), 0.012 * k, W, 1, 5)
    for x in (-0.12, -0.04, 0.04):
        prism([(x, -0.04), (x + 0.03, -0.04), (x + 0.03, 0.04), (x, 0.04)], 0.012 * k, "lit_cement", lambda q, y, o: at(q, y, 0.055 + o / k))


def plazaartes():
    """Plaza de las Artes: seated Lennon, Artigas, Gardel and Cerati, curved benches round the big tree, playground, white bollards."""
    reset()
    s = Site("plaza-artes")
    Z, J = "lit_bronzebrown", "lit_ochrecream"
    # Lennon sits with La Soledad behind him, at the north end of the bench.
    f = wall_frame(0, 0.6, 250)
    tubebench(f)
    lennon(f, -0.62)
    # Standing statues and a bust.
    x, y = s.loc(205.3, -173.5)
    z = s.rise(x, y)
    box(x, y, z - 0.5, 1.2, 1.2, 1.1, "lit_basaltgrey")
    figure(x, y, z + 0.6, 1.9, Z)
    lettering(wall_frame(x, y - 0.61, 0), "GARDEL", 0, z + 0.25, 0, 0.2, "lit_neongold")
    x, y = s.loc(205.7, -182.4)
    z = s.rise(x, y)
    g = wall_frame(x, y, 70)
    fbox(g, 0, z - 0.5, 1.7, 1.15, -0.85, 1.7, "lit_basaltgrey", 0.03)
    fbox(g, 0, z + 0.65, 1.2, 0.05, -0.6, 1.2, "lit_white")
    cerati(g, z + 0.7)
    lettering(g, "GUSTAVO CERATI", 0, z + 0.36, 0.85, 0.17, "lit_neongold")
    lettering(g, "SIEMPRE ES HOY", 0, z + 0.12, 0.85, 0.11, "lit_white")
    x, y = s.loc(213, -161)
    z = s.rise(x, y)
    box(x, y, z - 0.5, 0.8, 0.8, 2.1, "lit_whitestone")
    lathe(x, y, z + 1.6, [(0.3, 0), (0.34, 0.2), (0.1, 0.35), (0.16, 0.5), (0.16, 0.7), (0.08, 0.82)], Z, 14)
    lettering(wall_frame(x, y - 0.41, 0), "ARTIGAS", 0, z + 1.1, 0, 0.16, "roof_iron")
    # Low curved bench wall and planter round the guanacaste.
    cx, cy = s.loc(199, -157)
    z = s.rise(cx, cy)
    lathe(cx, cy, z - 0.6, [(3.6, 0), (3.6, 1.05), (3.3, 1.05), (3.3, 0.95)], J, 30)
    lathe(cx, cy, z + 0.3, [(3.3, 0), (0.4, 0.25)], "roof_hedge", 20)
    # Small amphitheatre: three curved steps behind the tree, open to the plaza.
    for r, h in ((6.4, 0.42), (7.15, 0.84), (7.9, 1.26)):
        n = 22
        for q in range(n):
            t = 1.95 + 2.5 * (q + 0.5) / n
            g = wall_frame(cx + r * math.cos(t), cy + r * math.sin(t), math.degrees(t) + 90)
            fbox(g, 0, z - 0.6, 2.5 * (r + 0.4) / n + 0.03, 0.6 + h, -0.38, 0.76, J)
    # Circles of curved benches round planters, cream blocks by the playground, steel benches facing the church.
    for e, n in ((209, -153), (207.5, -164), (211.5, -169.5)):
        x, y = s.loc(e, n)
        z = s.rise(x, y)
        lathe(x, y, z - 0.6, [(1.15, 0), (1.15, 1.05), (0.95, 1.05), (0.95, 0.95)], J, 20)
        for q in range(5):
            t = q * 1.26
            dome(x + 0.45 * math.cos(t), y + 0.45 * math.sin(t), z + 0.35, 0.42, 0.55, "roof_hedge", 7, 3)
        for q in range(20):
            if q % 5 == 4:
                continue
            t = 2 * math.pi * q / 20
            g = wall_frame(x + 2.7 * math.cos(t), y + 2.7 * math.sin(t), math.degrees(t) + 90)
            fbox(g, 0, z - 0.5, 0.95, 0.95, -0.24, 0.48, J)
    for e, n, turn in ((197, -176, 10), (194, -175, 10), (186.5, -178, 100), (199.5, -179.5, 100)):
        x, y = s.loc(e, n)
        fbox(wall_frame(x, y, turn), 0, s.rise(x, y) - 0.5, 1.7, 0.95, -0.27, 0.54, J, 0.04)
    for e, n in ((216.2, -149.5), (214.8, -157), (212.2, -176), (211, -184)):
        x, y = s.loc(e, n)
        tubebench(wall_frame(x, y, 98), s.rise(x, y))
    # Playground.
    x, y = s.loc(191, -183)
    z = s.rise(x, y)
    for dx, m in ((-1.6, "lit_kidyellow"), (1.6, "lit_kidred")):
        for ax in (-0.7, 0.7):
            for ay in (-0.7, 0.7):
                box(x + dx + ax, y + ay, z - 0.3, 0.12, 0.12, 2.9, m)
        box(x + dx, y, z + 1.2, 1.5, 1.5, 0.12, "lit_kidblue")
        box(x + dx, y + 0.7, z + 1.3, 1.4, 0.08, 0.8, m)
        hip_roof(x + dx, y, z + 2.6, 1.9, 1.9, 0.8, "lit_busblue")
    box(x, y, z + 1.2, 1.8, 0.9, 0.1, "lit_kidred")
    prism([(0, 1.3), (0, 1.15), (2.6, 0.05), (2.6, 0.25)], 0.7, "lit_kidorange", lambda a, b, o: (x - 2 + o, y - 0.75 - a, z + b))
    # White bollards on the church side.
    for q in range(17):
        t = q / 16
        x, y = s.loc(234.5 - 10.8 * t * 0.8, -139 - 50 * t)
        z = s.rise(x, y)
        box(x, y, z - 0.3, 0.32, 0.32, 1.35, "lit_white", 0.03)
        for d in (-1, 1):
            box(x + d * 0.17, y, z + 0.8, 0.01, 0.12, 0.12, "roof_side")
    export("plaza-artes")


# Shops on the boulevard at their mapped positions: [name, east, north]. Boards and colours are invented.
SHOPS = [["Mr. Li \u9910\u9986", 237, -115], ["Samuelito", 211, -102], ["Super Fiestas", 187, -240], ["Banco Cathay", 220, -236], ["Hot Pot \u706b\u9505", 217, -255], ["Mini S\u00faper El Bosque", 217, -270],
         ["Super Le", 200, -262], ["Almac\u00e9n Jerusal\u00e9n", 187, -282], ["Licha Caf\u00e9", 215, -286], ["Cinema 2000", 215, -300], ["Bai Ji \u767e\u5409", 198, -314], ["Restaurante Oriental", 193, -342], ["Bar Victoria", 208, -346],
         ["Lucky Store", 205, -357], ["House of Dumplings", 204, -370], ["Plaza Wong", 190, -361], ["Excelente", 204, -382], ["Pal\u00ed", 188, -385], ["Super Dachang \u5927\u660c", 201, -398], ["Tang Dian Xuan", 188, -397.5], ["Laye", 187, -406],
         ["The Viper Bar", 197, -432], ["Paradise Latino", 193, -449], ["Hobby Center", 192, -470], ["AyA", 180, -435], ["Igo Ramen", 178, -457], ["Fit Club Barrio Chino", 177, -473], ["Patronato de Construcciones", 176, -486], ["Pague Menos", 175, -511],
         ["Holiday Hot Pot", 188, -506], ["El Saludable", 187, -519], ["BCR", 183, -540], ["F\u00e1brica de Dise\u00f1o", 182, -553], ["Impresos Noya", 170, -556], ["Bar D'Club", 180, -572], ["Beirute", 177, -597], ["S\u00faper 88", 159, -652], ["Todo Express", 157, -671]]


def boulevard(key, north, south):
    """Shop boards between two latitudes, each hung on the wall the map puts behind it."""
    reset()
    s = Site(key)
    axis = [(233.5, -88.1), (227.3, -131.2), (217.3, -195.9), (212.1, -228.2), (200.4, -331.1), (191, -417.1), (182.8, -505), (180.1, -528.3), (169.9, -624.1), (162.8, -689)]
    boards = (("lit_pubred", "lit_neongold"), ("lit_white", "lit_pubred"), ("lit_neongold", "lit_pubred"), ("lit_hotelblue", "lit_white"), ("lit_greenmural", "lit_white"), ("lit_blackpaint", "lit_neongold"))
    placed = 0
    for i, (text, e, n) in enumerate(SHOPS):
        if not south < n <= north:
            continue
        a, b = next((p, q) for p, q in zip(axis, axis[1:]) if q[1] <= n <= p[1])
        t = (n - a[1]) / (b[1] - a[1])
        px, py = a[0] + (b[0] - a[0]) * t, n
        side = 1 if e > px else -1
        # First wall crossed walking from the middle of the street toward the shop.
        best = None
        for _, *rings in DATA["buildings"]:
            r = rings[0]
            if abs(r[0] / 10 - px) > 70 or abs(r[1] / 10 - py) > 70:
                continue
            pts = list(zip(r[::2], r[1::2]))
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                x0, y0, x1, y1 = x0 / 10, y0 / 10, x1 / 10, y1 / 10
                if (y0 > py) != (y1 > py):
                    d = (x0 + (x1 - x0) * (py - y0) / (y1 - y0) - px) * side
                    if 2 < d < 16 and (best is None or d < best[0]):
                        best = (d, (x0, y0), (x1, y1))
        if best is None:
            print("no wall for", text)
            continue
        placed += 1
        _, p, q = best
        # Left to right as seen from the street: north to south on the east side, south to north on the west.
        if (p[1] > q[1]) != (side > 0):
            p, q = q, p
        f, m = s.edge(p, q)
        u = (py - (p[1] + q[1]) / 2) / (q[1] - p[1]) * m
        w = min(m - 0.6, max(3.2, len(text) * 0.46 + 0.8))
        u = max(-m / 2 + w / 2 + 0.2, min(m / 2 - w / 2 - 0.2, u))
        ex, ey = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        z = ground(ex, ey) - s.level
        fill, ink = boards[i % 6]
        fbox(f, u, z + 2.75, w, 1.0, 0.02, 0.22, fill)
        fbox(f, u, z + 2.7, w + 0.12, 0.07, 0.02, 0.27, "roof_iron")
        lettering(f, text, u, z + 3.03, 0.25, min(0.62, (w - 0.5) / len(text) * 1.75), ink)
        if i % 3 == 0:
            for k in range(int(w / 0.5)):
                prism([(0.1, 2.72), (1.3, 2.4), (1.3, 2.22), (0.1, 2.55)], 0.5, fill if k % 2 else "lit_white", lambda a2, b2, o: f(u - w / 2 + k * 0.5 + o, z + b2, a2))
    print(key, placed, "boards")
    assert placed > 10
    export(key)


def bulevarnorte():
    boulevard("bulevar-norte", -90, -345.5)


def bulevarsur():
    boulevard("bulevar-sur", -345.5, -690)


if __name__ == "__main__":
    for build in (senoritas, liceo, liceo_este, moro, amarilla, teresita, aduana, jade, estacion, ser, sasta, estadio, merced, hospital, centro_colon, arte, ninos, coca, amor, casafelix, biblioteca, sinabi, sasso, drinkordie, housepub, angosto, carport, mocapan, esquina, almacen, cenacgate, columnata, anden, calle17, fanal, usam, damashotel, ins, cenac, social, delmar, keylargo, delrey, horseshoe, tico, pdm, paifang, esquite, tiquicia, montecillos, ccsstowers, ccssjenaro, soledad, casapaseo, centroplaza, pasteleria, bodega, rojo, gris, aros, plazaartes, bulevarnorte, bulevarsur):
        build()
