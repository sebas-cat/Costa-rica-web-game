"""Parked vehicles for the web map: python scripts/blender/vehicles.py

Generic shapes, no real make. Pointing along +x, wheels on z = 0, metres. "lit_paint" is white so the app can tint it.
"""
import math

import bpy  # must come first: it provides bmesh
import bmesh

from landmarks import COLORS, box, export, new_object, reset

COLORS.update({"lit_paint": 0xFFFFFF, "roof_window": 0x14191D, "roof_tyre": 0x121314, "roof_hub": 0x8D9196, "roof_lamp": 0xE8ECEE,
               "roof_tail": 0x8E1414, "roof_trim": 0x202326, "roof_plate": 0xD9DDE2})


def loft(rings, mat, smooth=True):
    """Skin through cross-sections, each a list of (x, y, z)."""
    bm = bmesh.new()
    rows = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rows[0])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = smooth
    bm.normal_update()
    ob = new_object(bm, mat)
    if smooth:
        mod = ob.modifiers.new("split", "EDGE_SPLIT")
        mod.split_angle = math.radians(38)


def body(stations):
    """(x, half width, underside, beltline) from nose to tail."""
    loft([[(x, -w * 0.9, lo), (x, -w, lo + 0.14), (x, -w, hi - 0.16), (x, -w * 0.93, hi), (x, w * 0.93, hi), (x, w, hi - 0.16), (x, w, lo + 0.14), (x, w * 0.9, lo)]
          for x, w, lo, hi in stations], "lit_paint")


def cabin(stations, roof, pillars):
    """Glasshouse (x, half width below, half width above, base z, top z), painted roof skin and pillars."""
    loft([[(x, -b, lo), (x, -t, hi), (x, t, hi), (x, b, lo)] for x, b, t, lo, hi in stations], "roof_window", False)
    loft([[(x, -w, z - 0.05), (x, -w * 0.9, z + 0.035), (x, w * 0.9, z + 0.035), (x, w, z - 0.05)] for x, w, z in roof], "lit_paint")
    for x0, x1, b, t, lo, hi in pillars:
        for s in (-1, 1):
            loft([[(x0 - 0.05, s * b, lo), (x0 + 0.05, s * b, lo), (x0 + 0.05, s * (b - 0.05), lo), (x0 - 0.05, s * (b - 0.05), lo)],
                  [(x1 - 0.05, s * t, hi), (x1 + 0.05, s * t, hi), (x1 + 0.05, s * (t - 0.05), hi), (x1 - 0.05, s * (t - 0.05), hi)]], "lit_paint", False)


def disc(x, y, z, r, depth, mat, n=10):
    loft([[(x + r * math.cos(2 * math.pi * i / n), y + o, z + r * math.sin(2 * math.pi * i / n)) for i in range(n)] for o in (-depth / 2, depth / 2)], mat, False)


def details(nose, tail, w, axles, r, lamp_z, tail_z):
    for x in axles:
        for s in (-1, 1):
            disc(x, s * (w - 0.1), r, r + 0.05, 0.215, "roof_trim")  # dark arch
            disc(x, s * (w - 0.09), r, r, 0.22, "roof_tyre")
            disc(x, s * (w - 0.08), r, r * 0.6, 0.225, "roof_hub", 7)
    for s in (-1, 1):
        box(nose - 0.12, s * (w - 0.26), lamp_z, 0.2, 0.34, 0.14, "roof_lamp")
        box(tail + 0.08, s * (w - 0.2), tail_z, 0.16, 0.24, 0.26, "roof_tail")
        box(nose - 1.32, s * (w + 0.07), lamp_z + 0.38, 0.12, 0.16, 0.12, "lit_paint")
    box(nose - 0.03, 0, lamp_z - 0.2, 0.1, w * 1.1, 0.16, "roof_trim")
    box(nose + 0.02, 0, lamp_z - 0.33, 0.03, 0.32, 0.12, "roof_plate")
    box(tail - 0.01, 0, tail_z - 0.12, 0.03, 0.32, 0.12, "roof_plate")


def hatch():
    reset()
    body([(1.93, 0.6, 0.36, 0.66), (1.82, 0.77, 0.24, 0.76), (1.35, 0.83, 0.2, 0.9), (0.8, 0.84, 0.2, 0.97), (-0.9, 0.84, 0.2, 1.0), (-1.6, 0.82, 0.22, 1.0), (-1.88, 0.76, 0.3, 0.94), (-1.93, 0.66, 0.4, 0.74)])
    cabin([(1.0, 0.76, 0.74, 0.95, 0.96), (0.3, 0.77, 0.61, 0.96, 1.42), (-0.9, 0.77, 0.61, 0.98, 1.47), (-1.55, 0.74, 0.58, 0.98, 1.38), (-1.86, 0.7, 0.66, 0.95, 0.97)],
          [(0.32, 0.62, 1.42), (-0.4, 0.63, 1.48), (-1.1, 0.62, 1.47), (-1.6, 0.58, 1.38)], [(-0.3, -0.3, 0.79, 0.64, 0.97, 1.44), (-1.3, -1.3, 0.78, 0.63, 0.97, 1.43)])
    details(1.93, -1.93, 0.84, (1.2, -1.2), 0.3, 0.6, 0.72)
    export("car-hatch")


def sedan():
    reset()
    body([(2.25, 0.62, 0.34, 0.62), (2.12, 0.8, 0.22, 0.74), (1.5, 0.86, 0.19, 0.88), (0.9, 0.87, 0.19, 0.95), (-1.0, 0.87, 0.19, 0.98), (-1.7, 0.85, 0.2, 0.99), (-2.15, 0.8, 0.28, 0.93), (-2.25, 0.68, 0.38, 0.72)])
    cabin([(1.0, 0.78, 0.76, 0.93, 0.94), (0.2, 0.79, 0.61, 0.95, 1.38), (-0.8, 0.79, 0.61, 0.97, 1.41), (-1.6, 0.76, 0.72, 0.97, 0.98)],
          [(0.22, 0.62, 1.38), (-0.3, 0.63, 1.43), (-0.85, 0.61, 1.41)], [(-0.3, -0.3, 0.81, 0.64, 0.96, 1.4)])
    details(2.25, -2.25, 0.87, (1.38, -1.35), 0.31, 0.56, 0.7)
    export("car-sedan")


def suv():
    reset()
    body([(2.15, 0.7, 0.42, 0.82), (2.05, 0.86, 0.3, 0.95), (1.4, 0.91, 0.27, 1.08), (0.8, 0.92, 0.27, 1.12), (-1.2, 0.92, 0.27, 1.15), (-1.95, 0.9, 0.3, 1.14), (-2.12, 0.82, 0.4, 0.95)])
    cabin([(1.05, 0.84, 0.82, 1.1, 1.11), (0.45, 0.85, 0.7, 1.11, 1.66), (-1.5, 0.85, 0.69, 1.13, 1.7), (-1.95, 0.82, 0.68, 1.13, 1.6), (-2.05, 0.8, 0.76, 1.1, 1.13)],
          [(0.47, 0.71, 1.66), (-0.4, 0.73, 1.73), (-1.5, 0.71, 1.71), (-1.98, 0.68, 1.6)], [(-0.2, -0.2, 0.87, 0.73, 1.12, 1.68), (-1.2, -1.2, 0.87, 0.73, 1.12, 1.68)])
    details(2.15, -2.12, 0.92, (1.32, -1.3), 0.37, 0.74, 0.86)
    export("car-suv")


def van():
    reset()
    body([(2.5, 0.72, 0.42, 0.84), (2.38, 0.88, 0.3, 1.0), (1.9, 0.94, 0.27, 1.12), (1.3, 0.95, 0.27, 1.2), (-2.3, 0.95, 0.27, 1.25), (-2.5, 0.9, 0.35, 1.15)])
    loft([[(x, -0.93, 1.1), (x, -t, z), (x, t, z), (x, 0.93, 1.1)] for x, t, z in ((0.55, 0.78, 1.86), (-0.6, 0.8, 1.94), (-2.38, 0.78, 1.9), (-2.46, 0.74, 1.75))], "lit_paint")
    cabin([(1.75, 0.86, 0.84, 1.12, 1.13), (0.75, 0.9, 0.76, 1.15, 1.83), (0.5, 0.91, 0.78, 1.15, 1.86)], [(0.78, 0.75, 1.82), (0.4, 0.78, 1.88)], [(0.62, 0.62, 0.95, 0.8, 1.15, 1.84)])
    for s in (-1, 1):
        box(-0.35, s * 0.875, 1.3, 1.3, 0.06, 0.42, "roof_window")
        box(-1.7, s * 0.875, 1.3, 1.1, 0.06, 0.42, "roof_window")
    details(2.5, -2.48, 0.95, (1.62, -1.55), 0.34, 0.78, 0.95)
    export("car-van")


def pickup():
    reset()
    body([(2.6, 0.74, 0.5, 0.95), (2.48, 0.9, 0.38, 1.05), (1.8, 0.94, 0.34, 1.14), (1.1, 0.95, 0.34, 1.18), (-0.75, 0.95, 0.34, 1.2)])
    for y in (-0.9, 0.9):
        box(-1.65, y, 0.45, 1.85, 0.12, 0.72, "lit_paint", 0.03)
    box(-2.55, 0, 0.45, 0.1, 1.8, 0.7, "lit_paint", 0.03)
    box(-1.65, 0, 0.45, 1.85, 1.7, 0.2, "roof_trim")
    cabin([(1.25, 0.86, 0.84, 1.16, 1.17), (0.6, 0.87, 0.72, 1.17, 1.7), (-0.5, 0.87, 0.72, 1.18, 1.73), (-0.75, 0.86, 0.72, 1.18, 1.68)],
          [(0.62, 0.73, 1.7), (0, 0.74, 1.76), (-0.72, 0.72, 1.69)], [(0.05, 0.05, 0.89, 0.75, 1.17, 1.72), (-0.68, -0.68, 0.89, 0.75, 1.17, 1.7)])
    details(2.6, -2.58, 0.95, (1.65, -1.6), 0.4, 0.84, 0.86)
    export("car-pickup")


for build in (hatch, sedan, suv, van, pickup):
    build()
