"""Models two landmarks in Blender and exports them for the web map. Rerun after editing:

  pip install bpy==5.3.1 && python scripts/blender/landmarks.py

Local frame: facing the main facade, +x right, -y toward the viewer, +z up, metres, origin at the facade's foot.
Material names are "<finish>_<name>"; the web app reads finish (lit, roof, glass) and base colour from them.
Footprints are mapped. Melico Salazar, Aurola, TSE, Asamblea (both) and Banco Nacional follow photos from the project owner, the rest general knowledge. Nothing is surveyed.
"""
import math
import random
from pathlib import Path

import bpy  # must come first: it provides bmesh
import bmesh

OUT = Path(__file__).resolve().parents[2] / "public/models"
COLORS = {
    "lit_cream": 0xE9DDBE, "lit_panel": 0xDCCB9F, "lit_trim": 0xF6F0DF, "roof_red": 0x8E3B32, "glass_pane": 0x3B3F45,
    "lit_stone": 0xC9CFC2, "lit_stonedark": 0xAEB6A9, "lit_white": 0xF0EFE6, "roof_zinc": 0x6F7B78, "roof_dark": 0x2B2F31,
    "lit_pink": 0xD6C3C1, "lit_terracotta": 0xC08A74, "roof_cream": 0xD9D5C6, "lit_grey": 0xC9C6BE, "roof_plinth": 0x55544F, "roof_brown": 0x54362B,
    "lit_offwhite": 0xE4E2DA, "roof_curtain": 0x5F97CC, "roof_side": 0x1D2126, "roof_flat": 0x9A9890,
    "lit_brown": 0x7A6A66, "lit_concrete": 0xB4B3AD, "roof_joint": 0x8C8B86, "lit_ivory": 0xE8DFC2, "lit_ochre": 0xC9B277, "roof_glass": 0x6F8FA3,
    "lit_pale": 0xD8DADC, "roof_rib": 0xA9ADB2, "roof_blue": 0x1F3A7A, "roof_white": 0xF2F2F2, "roof_flagred": 0xC8202B,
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
    """Prefabricated iron school, shipped from Belgium in the 1890s: riveted panels, two floors, courtyard behind.
    Pink walls, terracotta pilasters and cream metal roof follow the owner's aerial photo."""
    reset()
    # Wings around the courtyard mapped in the footprint (open toward the back of the central block).
    blocks = [(0, 6, w, 12), (-w / 2 + 6, d / 2, 12, d), (w / 2 - 6, d / 2, 12, d), (0, d - 3, w, 6), (0, 16, 21, 20)]
    for x, y, bw, bd in blocks:
        box(x, y, 0, bw, bd, 10, "lit_pink")
        box(x, y, 0, bw + 0.4, bd + 0.4, 0.9, "lit_terracotta", 0.05)
        box(x, y, 5, bw + 0.35, bd + 0.35, 0.35, "lit_trim", 0.06)
        box(x, y, 9.7, bw + 1.1, bd + 1.1, 0.5, "roof_red", 0.1)
        hip_roof(x, y, 10.2, bw + 0.8, bd + 0.8, 2.7, "roof_cream")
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
            prism([(u - 0.2, 0.9), (u + 0.2, 0.9), (u + 0.2, 9.7), (u - 0.2, 9.7)], 0.22, "lit_terracotta", f, 0.03)
    # Central entrance pavilion: three arches, columns, gabled crown.
    box(0, -1.2, 0, 15, 2.6, 11.2, "lit_pink")
    box(0, -1.3, 5, 15.6, 3, 0.4, "lit_trim", 0.08)
    box(0, -1.3, 11, 16.4, 3.6, 0.6, "lit_trim", 0.12)
    f = wall_frame(0, -2.5, 0)
    for u in (-4.7, 0, 4.7):
        window(f, u, 0.6, 2.7, 4, "lit_trim")
        window(f, u, 5.9, 2.4, 3.9, "lit_trim")
    for u in (-7, -2.35, 2.35, 7):
        for z, h in ((0.6, 4.4), (5.4, 5.6)):
            column(u, -2.95, z, 0.24, h, "lit_trim")
    box(0, -3.4, 0, 17, 3, 0.3, "lit_terracotta", 0.05)
    box(0, -3, 0.3, 16, 2, 0.3, "lit_terracotta", 0.05)
    prism([(-8, 0), (8, 0), (0, 3)], 3, "lit_pink", lambda u, v, o: (u, 0.2 - o, 11.6 + v))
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



def fbox(f, u, v, w, h, out, depth, mat, bevel=0.0):
    """Box on a facade frame: centred on u, standing on v, from out to out + depth."""
    prism([(u - w / 2, v), (u + w / 2, v), (u + w / 2, v + h), (u - w / 2, v + h)], depth, mat, lambda a, b, o: f(a, b, out + o), bevel)


def lettering(f, text, u, v, out, size, mat):
    curve = bpy.data.curves.new("text", "FONT")
    curve.body, curve.size, curve.extrude, curve.align_x = text, size, 0.05, "CENTER"
    curve.resolution_u = 2
    ob = bpy.data.objects.new("text", curve)
    bpy.context.collection.objects.link(ob)
    mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    for vert in mesh.vertices:
        vert.co = f(u + vert.co.x, v + vert.co.y, out + vert.co.z)
    mesh.materials.clear()
    mesh.materials.append(material(mat))
    bpy.context.collection.objects.link(bpy.data.objects.new("lettering", mesh))


def melico(w=51.4, d=37.6, c=5.0):
    """Teatro Melico Salazar, from the photo: giant order over a dark plinth, upper order above, arched pediments, cut corner."""
    reset()

    def slab(z, h, out, mat, bevel=0.0):
        k = out * 0.41
        plan = [(-w / 2 - out, -out), (w / 2 - c + k, -out), (w / 2 + out, c - k), (w / 2 + out, d + out), (-w / 2 - out, d + out)]
        prism(plan, h, mat, lambda x, y, o: (x, y, z + o), bevel)

    slab(0, 17.6, 0, "lit_grey")
    slab(0, 1.7, 0.3, "roof_plinth")
    for z, h, out, mat in ((9.7, 0.5, 0.6, "lit_white"), (10.2, 0.7, 0.35, "lit_grey"), (10.9, 0.35, 0.9, "lit_white"), (11.25, 0.25, 1.2, "lit_offwhite"),
                           (15.7, 0.4, 0.6, "lit_white"), (16.1, 0.8, 0.35, "lit_grey"), (16.9, 0.3, 0.8, "lit_white"), (17.2, 0.3, 1.05, "lit_white"), (17.5, 0.6, 0.35, "lit_white")):
        slab(z, h, out, mat, 0.05)
    slab(18.1, 0.05, -0.6, "roof_flat")

    def order(f, u, single):
        for o in (0,) if single else (-0.48, 0.48):
            x, y, _ = f(u + o, 0, 0.5)
            fbox(f, u + o, 0, 0.95, 1.8, 0, 1, "roof_plinth", 0.04)
            column(x, y, 1.8, 0.36, 7.9, "lit_white")
            column(x, y, 11.5, 0.31, 4.2, "lit_white")

    def balcony(f, u, width):
        fbox(f, u, 4.9, width, 0.25, 0, 1.1, "lit_white", 0.05)
        fbox(f, u, 5.95, width, 0.15, 0.95, 0.15, "lit_white")
        for i in range(int(width / 0.3)):
            fbox(f, u + (i + 0.5) * 0.3 - width / 2, 5.15, 0.13, 0.8, 0.96, 0.12, "lit_white")

    def facade(f, start, length, bays):
        """bays: "." plain, "b" with a balcony, "E" the wide entrance bay under the arched pediment."""
        unit = length / (len(bays) + 0.75 * bays.count("E"))
        u = start
        order(f, u + 0.5, True)
        for i, kind in enumerate(bays):
            bw = unit * (1.75 if kind == "E" else 1)
            mid = u + bw / 2
            if kind == "E":
                fbox(f, mid, 0, 3.4, 4, 0.05, 0.3, "roof_brown")
                for o in (-0.75, 0.75):
                    window(f, mid + o, 5.6, 1.15, 3, "roof_brown")
                balcony(f, mid, bw - 1.9)
                arc = [(3.3 * math.cos(t), 2.3 * math.sin(t)) for t in (math.pi * k / 14 for k in range(15))]
                prism(arc, 1.15, "lit_white", lambda a, b, o: f(mid + a, 11.5 + b, o))
                prism([(a * 0.8, 0.12 + b * 0.76) for a, b in arc], 1.2, "lit_grey", lambda a, b, o: f(mid + a, 11.5 + b, o))
                lettering(f, "TEATRO", mid, 10.62, 0.38, 0.5, "roof_brown")
                lettering(f, "MELICO SALAZAR", mid, 10.24, 0.38, 0.38, "roof_brown")
            else:
                fbox(f, mid, 0, 1.7, 3.3, 0.05, 0.3, "roof_brown")
                window(f, mid, 5.7, 1.5, 3, "roof_brown", arched=False)
                window(f, mid, 11.8, 1.5, 3, "roof_brown", arched=False)
                fbox(f, mid, 9.05, 1.5, 0.45, 0, 0.18, "lit_white", 0.05)
                if kind == "b":
                    balcony(f, mid, 2)
            u += bw
            last = i == len(bays) - 1
            order(f, u - (0.5 if last else 0), single=not (last or kind == "E" or bays[i + 1] == "E"))

    facade(wall_frame(0, 0, 0), -w / 2, w - c, "b.b.b..b.bEb.")
    facade(wall_frame(w / 2, d / 2, 90), -d / 2 + c, d - c, ".bb.bEb.")
    corner = wall_frame(w / 2 - c / 2, c / 2, 45)
    for u in (-2.6, 2.6):
        order(corner, u, False)
    fbox(corner, 0, 0, 2.6, 3.8, 0.05, 0.3, "roof_brown")
    window(corner, 0, 5.6, 1.9, 3.4, "roof_brown")
    window(corner, 0, 11.8, 1.9, 3, "roof_brown", arched=False)
    balcony(corner, 0, 2.8)
    export("melico")


def aurola(w=48.0, d=47.0):
    """Hotel Aurola, from the photo: blue curtain-wall slab between white fins, open white frame on top, wide podium.

    The photo's Holiday Inn sign is left off because the hotel has changed brand since.
    """
    reset()
    box(0, d / 2, 0, w - 7, d - 7, 4.6, "glass_pane")
    for x in spread(7, w - 2):
        box(x, 2.2, 0, 0.8, 0.8, 4.6, "lit_offwhite")
    box(0, d / 2, 4.6, w, d, 0.9, "lit_offwhite", 0.1)
    box(0, d / 2, 5.5, w - 3, d - 3, 2.6, "roof_side")
    for x in spread(14, w - 3):
        box(x, 1.3, 5.5, 1.1, 1.1, 2.6, "lit_offwhite", 0.2)
    box(0, d / 2, 8.1, w + 1, d + 1, 1.2, "lit_offwhite", 0.15)
    tw, td, y0, z0, floors, fh = 40, 16, 6, 9.3, 15, 3.3
    top = z0 + floors * fh
    box(0, y0 + td / 2, z0, tw, td, top - z0, "roof_side")
    rng = random.Random(17)
    panes = {"roof_curtain": bmesh.new(), "glass_pane": bmesh.new()}
    for f in (wall_frame(0, y0, 0), wall_frame(0, y0 + td, 180)):
        for bay in spread(5, tw):
            for px in spread(5, tw / 5 - 0.9):
                for k in range(floors):
                    bm = panes["glass_pane" if rng.random() < 0.05 else "roof_curtain"]
                    hw = (tw / 5 - 0.9) / 10 - 0.06
                    for v0, v1 in ((0.08, 1.55), (1.7, fh - 0.08)):
                        bm.faces.new([bm.verts.new(f(bay + px + a, z0 + k * fh + b, 0.06)) for a, b in ((-hw, v0), (hw, v0), (hw, v1), (-hw, v1))])
        for i in range(6):
            fbox(f, (i / 5 - 0.5) * tw, z0, 0.55, top - z0 + 3.4, 0, 0.7, "lit_offwhite")
        fbox(f, 0, top + 2.4, tw + 1.4, 1.6, -0.2, 1.1, "lit_offwhite", 0.1)
    for mat, bm in panes.items():
        new_object(bm, mat)
    for sx in (-1, 1):
        box(sx * (tw / 2 + 0.3), y0 + td / 2, top + 2.4, 0.8, td + 1, 1.6, "lit_offwhite", 0.1)
    box(0, y0 + td / 2, top, 12, 8, 2.2, "roof_flat")
    export("aurola")



FOOT = 5  # these stand on sloping ground, so their walls continue below it


def tse(w=70.4):
    """Tribunal Supremo de Elecciones, from the photos: stepped brown blocks, concrete beams, dark glass, arched concrete porch."""
    reset()
    for x, bw, y, bd, top in ((0, 30, -0.5, 44, 27), (-17.2, 4.6, 1.5, 38, 23.7), (-21.6, 4.4, 3, 34, 19.4), (17, 4.2, 1.5, 38, 22)):
        box(x, y + bd / 2, -FOOT, bw, bd, top + FOOT, "lit_brown")
        box(x, y + bd / 2, top, bw - 1, bd - 1, 0.1, "roof_flat")
    f = wall_frame(0, -0.5, 0)
    fbox(f, 0, 0, 15, 10.6, 0.02, 0.1, "roof_side")
    for u in (-5.6, -3.4, 3.4, 5.6):
        fbox(f, u, 0.3, 2, 9.8, 0.1, 0.06, "glass_pane")
    for u in (-2, 2):
        fbox(f, u, 0, 0.5, 18.2, 0.1, 0.5, "lit_concrete")
    for u in (-5, 5):
        for v in (12, 15.2):
            fbox(f, u, v, 5.6, 2.8, 0.02, 0.12, "glass_pane")
    fbox(f, 0, 12, 3.3, 6, 0.02, 0.12, "glass_pane")
    fbox(f, 0, 11, 7.2, 1, 0, 1.4, "lit_concrete", 0.1)
    fbox(f, 0, 18.4, 30, 0.9, 0, 1.6, "lit_concrete", 0.1)
    fbox(f, 0, 19.3, 31, 0.8, 0, 2.2, "lit_concrete", 0.1)
    fbox(f, 0, 20.3, 21.4, 2.7, 0.02, 0.1, "roof_side")
    for u in spread(10, 21):
        fbox(f, u, 20.5, 1.7, 2.3, 0.1, 0.06, "glass_pane")
    for x, v, y in ((-17.2, 20.4, 1.5), (-17.2, 13, 1.5), (-21.6, 15.8, 3), (-21.6, 12, 3), (17, 16, 1.5)):
        fbox(wall_frame(x, y, 0), 0, v, 3.4, 2.4, 0.02, 0.12, "glass_pane")
    # Free-standing porch with an arched opening.
    prism([(-3.8, 0), (-1.8, 0)] + [(1.8 * math.cos(t), 2 + 1.8 * math.sin(t)) for t in (math.pi * (1 - k / 10) for k in range(11))] + [(1.8, 0), (3.8, 0), (3.8, 5.4), (-3.8, 5.4)],
          0.6, "lit_concrete", lambda u, v, o: f(u, v, 3 + o))
    lettering(f, "TRIBUNAL SUPREMO DE ELECCIONES", 0, 4.6, 3.6, 0.36, "roof_plinth")
    # Flag on the plaza.
    fx, fy = -13, -14
    box(fx, fy, 0, 1.6, 1.6, 1.4, "lit_concrete", 0.1)
    box(fx, fy, 1.4, 0.12, 0.12, 13, "roof_dark")
    z = 14
    for h, mat in ((0.35, "roof_blue"), (0.35, "roof_white"), (0.7, "roof_flagred"), (0.35, "roof_white"), (0.35, "roof_blue")):
        z -= h
        box(fx + 1.8, fy, z, 3.5, 0.04, h, mat)
    export("tse")


def asamblea(w=46.8, d=52.0, h=75.0):
    """Legislative tower, from the photos: board-marked concrete monolith with scattered vertical slits."""
    reset()
    box(0, d / 2, -FOOT, w - 8, d - 8, FOOT + 6, "roof_side")
    for sx in (-1, 1):
        for y in (3, d / 2, d - 3):
            box(sx * (w / 2 - 2), y, -FOOT, 2.4, 2.4, FOOT + 6, "lit_concrete")
    box(0, d / 2, 6, w, d, h - 6, "lit_concrete")
    box(0, d / 2, h, w - 3, d - 3, 0.1, "roof_flat")
    box(-w / 4, d / 2, h, 14, 18, 3, "lit_concrete")
    rng = random.Random(57)
    for frame, length in ((wall_frame(0, 0, 0), w), (wall_frame(w / 2, d / 2, 90), d), (wall_frame(0, d, 180), w), (wall_frame(-w / 2, d / 2, 270), d)):
        floors = 17
        fh = (h - 8) / floors
        for k in range(1, floors):
            fbox(frame, 0, 6 + k * fh, length, 0.07, 0, 0.03, "roof_joint")
            for u in spread(11, length - 5):
                if rng.random() < 0.42:
                    fbox(frame, u + rng.uniform(-1.4, 1.4), 6.4 + k * fh, 0.75, fh - 1, 0.01, 0.04, "glass_pane")
    export("asamblea")


def antigua(w=54.0):
    """Original Asamblea building, from the photos: cream walls, big three-light arches, square tower with arched belvedere."""
    reset()
    f = wall_frame(0, 0, 0)
    tx = -5
    box(0, 3.5, -FOOT, w, 7, 9 + FOOT, "lit_ivory")  # front range: the mapped outline steps back behind it
    hip_roof(0, 3.5, 9, w + 1.4, 8.4, 1.2, "roof_zinc")
    box(tx, 2.2, -FOOT, 6.4, 6.4, 18.5 + FOOT, "lit_ivory")
    t = wall_frame(tx, -1, 0)
    for turn, ox, oy in ((0, 0, -3.2), (90, 3.2, 0), (180, 0, 3.2), (270, -3.2, 0)):
        side = wall_frame(tx + ox, 2.2 + oy, turn)
        for u in (-1.5, 0, 1.5):
            window(side, u, 15, 1.1, 2, "lit_ochre", mullion=False)
        fbox(side, 0, 14, 6.6, 0.35, 0, 0.2, "lit_ochre")
    for u, h in ((-1.6, 5), (0, 6), (1.6, 5)):
        window(t, u, 7, 1.1, h, "lit_ivory")
    hip_roof(tx, 2.2, 18.5, 8.2, 8.2, 1.2, "roof_zinc")
    # Upper floor arches and the arcade below, east of the tower; glazed gallery to the west.
    for u in (-24, -17, -11.5):
        window(f, u, 5, 4 if u != -11.5 else 2.6, 3.4, "lit_ochre")
        fbox(f, u, 5, 0.35, 3.2, 0.2, 0.15, "lit_ivory")
    fbox(f, -17.6, 3.9, 18, 0.5, 0, 1.6, "lit_ivory", 0.05)
    for i in range(7):
        column(-26 + i * 2.8, -1.4, 0, 0.18, 3.9, "lit_ivory")
    for u in spread(5, 17):
        window(f, u - 17.6, 0.3, 1.8, 3, "lit_ochre")
    fbox(f, 12, 4.6, 26, 3.4, 0, 0.5, "roof_glass")
    for i in range(14):
        fbox(f, -1 + i * 2, 4.6, 0.12, 3.4, 0.5, 0.1, "lit_ivory")
    export("asamblea-antigua")


def banco(w=78.9, d=55.7):
    """Banco Nacional, from the photo: slim pale slab with a recessed field of small windows. Its place on the block is assumed central."""
    reset()
    tw, td, y0, top, floors = 27, 14, d / 2 - 7, 74, 17
    box(0, y0 + td / 2, 0, tw, td, top, "lit_pale")
    for f, front in ((wall_frame(0, y0, 0), True), (wall_frame(0, y0 + td, 180), False)):
        fbox(f, 0, 12, tw - 6, top - 19, 0.01, 0.05, "lit_offwhite")
        for sx in (-1, 1):
            fbox(f, sx * (tw / 2 - 1.5), 0, 3, top + 2, 0, 1.1, "lit_pale")
        fbox(f, 0, top - 7, tw - 6, 6.5, 0, 0.6, "lit_pale")
        fh = (top - 21) / floors
        for k in range(floors):
            for u in spread(10, tw - 7):
                fbox(f, u, 13 + k * fh, 1.35, 1.35, 0.06, 0.05, "glass_pane" if (k * 7 + int(u * 3)) % 4 == 0 else "roof_side")
        if front:
            lettering(f, "BANCO NACIONAL", 0, top - 4.8, 0.62, 2.1, "roof_plinth")
    for turn, sx in ((90, 1), (270, -1)):
        side = wall_frame(sx * tw / 2, y0 + td / 2, turn)
        for u in spread(9, td):
            fbox(side, u, 0, 0.35, top, 0, 0.3, "roof_rib")
    box(0, y0 + td / 2, top + 2, tw - 5, td - 2, 0.5, "roof_brown")
    export("banco-nacional")


if __name__ == "__main__":
    for build in (metalico, correos, melico, aurola, tse, asamblea, antigua, banco):
        build()
