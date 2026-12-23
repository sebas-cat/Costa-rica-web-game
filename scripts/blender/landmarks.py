"""Models two landmarks in Blender and exports them for the web map. Rerun after editing:

  pip install bpy==5.3.1 && python scripts/blender/landmarks.py

Local frame: facing the main facade, +x right, -y toward the viewer, +z up, metres, origin at the facade's foot.
Material names are "<finish>_<name>"; the web app reads finish (lit, roof, glass) and base colour from them.
Shapes follow general knowledge of the buildings, on their mapped footprints. They are not surveyed.
"""
import math
from pathlib import Path

import bpy  # must come first: it provides bmesh
import bmesh

OUT = Path(__file__).resolve().parents[2] / "public/models"
COLORS = {
    "lit_cream": 0xE9DDBE, "lit_panel": 0xDCCB9F, "lit_trim": 0xF6F0DF, "roof_red": 0x8E3B32, "glass_pane": 0x3B3F45,
    "lit_stone": 0xC9CFC2, "lit_stonedark": 0xAEB6A9, "lit_white": 0xF0EFE6, "roof_zinc": 0x6F7B78, "roof_dark": 0x2B2F31,
}


def srgb(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material(name):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        h = COLORS[name]
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (srgb(h >> 16), srgb(h >> 8 & 255), srgb(h & 255), 1)
    return m


def new_object(bm, mat, bevel=0.0):
    mesh = bpy.data.meshes.new("part")
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material(mat))
    ob = bpy.data.objects.new("part", mesh)
    bpy.context.collection.objects.link(ob)
    if bevel:
        mod = ob.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, 1, "ANGLE"
    return ob


def box(x, y, z, w, d, h, mat, bevel=0.0):
    """Centred on x, y; standing on z."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = (x + v.co.x * w, y + v.co.y * d, z + (v.co.z + 0.5) * h)
    return new_object(bm, mat, bevel)


def prism(points, depth, mat, place, bevel=0.0):
    """Extrudes a facade outline [(u, v)] by depth, then maps (u, v, outward) to the world with place()."""
    bm = bmesh.new()
    front = [bm.verts.new(place(u, v, depth)) for u, v in points]
    back = [bm.verts.new(place(u, v, 0)) for u, v in points]
    bm.faces.new(front)
    bm.faces.new(back[::-1])
    for i in range(len(points)):
        j = (i + 1) % len(points)
        bm.faces.new((front[i], back[i], back[j], front[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_object(bm, mat, bevel)


def arch(w, h, n=8):
    r = w / 2
    return [(-r, 0), (r, 0)] + [(r * math.cos(a), h - r + r * math.sin(a)) for a in (math.pi * i / n for i in range(n + 1))]


def lathe(x, y, z, profile, mat, n=12):
    bm = bmesh.new()
    rings = [[bm.verts.new((x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z + h)) for i in range(n)] for r, h in profile]
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    return new_object(bm, mat)


def column(x, y, z, r, h, mat):
    lathe(x, y, z, [(r * 1.45, 0), (r * 1.45, r * 0.5), (r * 1.1, r * 0.8), (r, r), (r * 1.02, h * 0.35), (r * 0.84, h - r * 1.3), (r * 1.3, h - r * 0.6), (r * 1.3, h)], mat)


def hip_roof(x, y, z, w, d, h, mat, flat=0.0):
    """Hipped roof; flat > 0 leaves a flat top that fraction of the size (mansard)."""
    bm = bmesh.new()
    lo = [bm.verts.new((x + sx * w / 2, y + sy * d / 2, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    inset = min(w, d) / 2 * (1 - flat)
    tw, td = max(w / 2 - inset, 0.01), max(d / 2 - inset, 0.01)
    hi = [bm.verts.new((x + sx * tw, y + sy * td, z + h)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]))
    bm.faces.new(hi)
    return new_object(bm, mat)


def wall_frame(ox, oy, turn):
    """Maps facade (u, v, outward) to the world. turn 0 = front, 90 = right side, 180 = back, 270 = left side."""
    a = math.radians(turn)
    right, out = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a))
    return lambda u, v, o: (ox + right[0] * u + out[0] * o, oy + right[1] * u + out[1] * o, v)


def window(frame, u, v, w, h, trim, arched=True, hood=False, mullion=True):
    at = lambda du, dv, do=0.0: (lambda a, b, o: frame(u + du + a, v + dv + b, do + o))
    rect = lambda ww, hh: [(-ww / 2, 0), (ww / 2, 0), (ww / 2, hh), (-ww / 2, hh)]
    outline = arch if arched else rect
    prism(outline(w + 0.5, h + 0.25), 0.18, trim, at(0, 0))
    prism(outline(w, h), 0.24, "glass_pane", at(0, 0))
    if mullion:
        prism(rect(0.09, h - 0.1), 0.3, trim, at(0, 0))
        prism(rect(w, 0.09), 0.3, trim, at(0, h * 0.6))
    prism(rect(w + 0.8, 0.22), 0.42, trim, at(0, -0.22))
    if hood:
        prism([(-w / 2 - 0.45, 0), (w / 2 + 0.45, 0), (0, 0.75)], 0.45, trim, at(0, h + 0.35))


def export(name):
    for ob in bpy.context.collection.objects:
        ob.select_set(True)
    OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT / f"{name}.glb"), export_apply=True, export_texcoords=False, export_yup=True, export_animations=False)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def band(w, d, z, h, out, mat, bevel=0.05):
    box(0, d / 2, z, w + out * 2, d + out * 2, h, mat, bevel)


def spread(n, span):
    return [(i - (n - 1) / 2) * span / n for i in range(n)]


def metalico(w=60.9, d=43.2):
    """Prefabricated iron school, shipped from Belgium in the 1890s: riveted panels, two floors, courtyard behind."""
    reset()
    # Wings around the courtyard mapped in the footprint (open toward the back of the central block).
    blocks = [(0, 6, w, 12), (-w / 2 + 6, d / 2, 12, d), (w / 2 - 6, d / 2, 12, d), (0, d - 3, w, 6), (0, 16, 21, 20)]
    for x, y, bw, bd in blocks:
        box(x, y, 0, bw, bd, 10, "lit_cream")
        box(x, y, 0, bw + 0.4, bd + 0.4, 0.9, "lit_panel", 0.05)
        box(x, y, 5, bw + 0.35, bd + 0.35, 0.35, "lit_trim", 0.06)
        box(x, y, 9.7, bw + 1.1, bd + 1.1, 0.5, "lit_trim", 0.1)
        hip_roof(x, y, 10.2, bw + 0.8, bd + 0.8, 2.7, "roof_red")
    sides = [(0, 0, 0, w, 14), (w / 2, d / 2, 90, d, 10), (-w / 2, d / 2, 270, d, 10), (0, d, 180, w, 14)]
    for ox, oy, turn, length, n in sides:
        f = wall_frame(ox, oy, turn)
        for u in spread(n, length - 1.5):
            if turn == 0 and abs(u) < 7.5:
                continue
            window(f, u, 1.5, 1.7, 3, "lit_trim", arched=False)
            window(f, u, 6, 1.7, 3, "lit_trim", arched=True)
        # Iron pilasters between panels, with the pressed panel fields under each window.
        for i in range(n + 1):
            u = (i / n - 0.5) * (length - 1.5)
            if turn == 0 and abs(u) < 7:
                continue
            prism([(u - 0.2, 0.9), (u + 0.2, 0.9), (u + 0.2, 9.7), (u - 0.2, 9.7)], 0.22, "lit_trim", f, 0.03)
    # Central entrance pavilion: three arches, columns, gabled crown.
    box(0, -1.2, 0, 15, 2.6, 11.2, "lit_cream")
    box(0, -1.3, 5, 15.6, 3, 0.4, "lit_trim", 0.08)
    box(0, -1.3, 11, 16.4, 3.6, 0.6, "lit_trim", 0.12)
    f = wall_frame(0, -2.5, 0)
    for u in (-4.7, 0, 4.7):
        window(f, u, 0.6, 2.7, 4, "lit_trim")
        window(f, u, 5.9, 2.4, 3.9, "lit_trim")
    for u in (-7, -2.35, 2.35, 7):
        for z, h in ((0.6, 4.4), (5.4, 5.6)):
            column(u, -2.95, z, 0.24, h, "lit_trim")
    box(0, -3.4, 0, 17, 3, 0.3, "lit_panel", 0.05)
    box(0, -3, 0.3, 16, 2, 0.3, "lit_panel", 0.05)
    prism([(-8, 0), (8, 0), (0, 3)], 3, "lit_cream", lambda u, v, o: (u, 0.2 - o, 11.6 + v))
    prism([(-6.4, 0.4), (6.4, 0.4), (0, 2.6)], 0.15, "lit_trim", lambda u, v, o: (u, -2.8 - o, 11.6 + v))
    export("metalico")


def correos(w=78.8, d=31.2):
    """Post office, 1917: three floors, projecting centre and corner pavilions with mansard crowns, arched windows."""
    reset()
    box(0, d / 2, 0, w, d, 15, "lit_stone")
    band(w, d, 0, 1.2, 0.35, "lit_stonedark")
    for z, h, out in ((5.4, 0.45, 0.4), (10.2, 0.3, 0.25), (14.6, 0.7, 0.8)):
        band(w, d, z, h, out, "lit_white", 0.08)
    # Rusticated ground floor.
    for z in (1.5, 2.3, 3.1, 3.9, 4.7):
        band(w, d, z, 0.62, 0.1, "lit_stone", 0.06)
    hip_roof(0, d / 2, 15.3, w - 1, d - 1, 2.6, "roof_zinc", 0.4)
    # Pavilions stand proud of the front and carry mansards.
    for x, pw, top, crown in ((0, 17, 17, 4.4), (-w / 2 + 6, 12.5, 16, 3.6), (w / 2 - 6, 12.5, 16, 3.6)):
        box(x, 3, 0, pw, 8.4, top, "lit_stone")
        for z, h in ((5.4, 0.5), (14.6, 0.5), (top - 0.2, 0.7)):
            box(x, 3, z, pw + 1.3, 9.7, h, "lit_white", 0.1)
        hip_roof(x, 3.2, top + 0.5, pw - 0.4, 7.8, crown, "roof_zinc", 0.45)
        f = wall_frame(x, -1.2, 0)
        for u in spread(3, pw - 1.6):
            window(f, u, 1.4, 2.0, 3.4, "lit_white")
            window(f, u, 6.4, 1.8, 3.3, "lit_white", hood=True)
            window(f, u, 11, 1.7, 3, "lit_white")
        n = 4
        for i in range(n):
            column(x + (i / (n - 1) - 0.5) * (pw - 0.9), -1.65, 5.9, 0.34, 8.7, "lit_white")
        for i in range(8):
            lathe(x + (i / 7 - 0.5) * (pw + 0.4), -1.6, top + 0.5, [(0.16, 0), (0.22, 0.3), (0.1, 0.65), (0.2, 0.85), (0.2, 1)], "lit_white", 6)
    # Central clock gable and doors.
    prism([(-4.2, 0), (4.2, 0), (4.2, 1.6)] + [(3.6 * math.cos(a), 1.8 + 3 * math.sin(a)) for a in (math.pi * i / 12 for i in range(13))] + [(-4.2, 1.6)],
          1, "lit_stone", lambda u, v, o: (u, -0.7 - o, 17.4 + v), 0.05)
    prism([(1.25 * math.cos(2 * math.pi * i / 20), 1.25 * math.sin(2 * math.pi * i / 20)) for i in range(20)], 0.25, "lit_white", lambda u, v, o: (u, -1.7 - o, 19.9 + v))
    for u1, v1 in ((0.08, 0.85), (0.6, 0.08)):
        prism([(0, 0), (u1, 0), (u1, v1), (0, v1)], 0.1, "roof_dark", lambda u, v, o: (u, -1.95 - o, 19.9 + v))
    f = wall_frame(0, 0, 0)
    gaps = [u for u in spread(17, w - 2) if 9 < abs(u) < w / 2 - 12.8]
    back = wall_frame(0, d, 180)
    for frame, us in ((f, gaps), (back, spread(17, w - 2)), (wall_frame(w / 2, d / 2, 90), spread(6, d - 3)), (wall_frame(-w / 2, d / 2, 270), spread(6, d - 3))):
        for u in us:
            window(frame, u, 1.4, 1.9, 3.3, "lit_white")
            window(frame, u, 6.4, 1.6, 3.1, "lit_white", arched=False, hood=True)
            window(frame, u, 11, 1.6, 2.8, "lit_white")
    export("correos")


metalico()
correos()
