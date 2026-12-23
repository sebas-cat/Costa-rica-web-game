"""Models two landmarks in Blender and exports them for the web map. Rerun after editing:

  pip install bpy==5.3.1 && python scripts/blender/landmarks.py

Local frame: facing the main facade, +x right, -y toward the viewer, +z up, metres, origin at the facade's foot.
Material names are "<finish>_<name>"; the web app reads finish (lit, roof, sheet, glass) and base colour from them.
Footprints are mapped and shapes follow photos of each building. Dimensions are estimated, nothing is surveyed.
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
    "lit_lilac": 0xC2ABB9, "roof_maroon": 0x7A3F4A, "lit_iron": 0xEFECE6,
    "lit_taupe": 0xB8AD9B, "lit_taupelight": 0xCBC1B0, "roof_green": 0x6C9A66, "roof_sheet": 0x85877F, "lit_mint": 0xC5D2C6, "lit_mintlight": 0xD6E0D6,
    "lit_step": 0xA9A79C, "lit_beton": 0xB9AF9C, "lit_betonlight": 0xD0C7B4, "roof_tile": 0xB5643F, "lit_rubble": 0x9C9484,
    "lit_sand": 0xCDB283, "lit_sandlight": 0xDCC79C, "lit_basalt": 0x77746B, "lit_basaltlight": 0x8B887E, "lit_marble": 0xEFEDE6, "sheet_red": 0x96413A, "glass_globe": 0xF6F1E4,
    "roof_iron": 0x1F2224, "roof_hedge": 0x47632F, "roof_flower": 0xB0322C, "roof_water": 0x4F7F8C, "lit_kerbstone": 0xB98F6A, "lit_mosaic": 0x8FA3AE, "lit_mosaictan": 0xA99A88,
    "lit_orange": 0xDFA04C, "lit_ochregold": 0xB8975A, "lit_buttercream": 0xE4D5AB, "roof_cream": 0xD9D5C6, "lit_grey": 0xC9C6BE, "roof_plinth": 0x55544F, "roof_brown": 0x54362B,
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


def lathe(x, y, z, profile, mat, n=16, flutes=0):
    """Turned shape. flutes > 0 cuts that many grooves."""
    n = flutes * 2 or n
    bm = bmesh.new()
    rings = [[bm.verts.new((x + r * k * math.cos(t), y + r * k * math.sin(t), z + h))
              for i in range(n) for t in [2 * math.pi * i / n] for k in [0.93 if flutes and i % 2 else 1]] for r, h in profile]
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])).smooth = not flutes
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    ob = new_object(bm, mat)
    if not flutes:
        mod = ob.modifiers.new("split", "EDGE_SPLIT")  # round sides, crisp edges
        mod.split_angle = math.radians(35)
    return ob


def column(x, y, z, r, h, mat, flutes=0):
    """Base, tapering shaft, spreading capital and square abacus."""
    box(x, y, z, r * 2.9, r * 2.9, r * 0.35, mat)
    lathe(x, y, z, [(r * 1.38, r * 0.35), (r * 1.4, r * 0.6), (r * 1.12, r * 0.8), (r * 1.08, r)], mat, 14)
    lathe(x, y, z, [(r, r), (r * 1.01, h * 0.35), (r * 0.84, h - r * 1.5)], mat, 14, flutes)
    lathe(x, y, z, [(r * 0.86, h - r * 1.5), (r * 0.95, h - r * 1.4), (r * 1.25, h - r * 0.75), (r * 1.32, h - r * 0.45)], mat, 14)
    box(x, y, z + h - r * 0.45, r * 2.9, r * 2.9, r * 0.45, mat)


def dome(x, y, z, r, h, mat, n=28, steps=7):
    lathe(x, y, z, [(r * math.cos(t), h * math.sin(t)) for t in (math.pi / 2 * i / steps * 0.985 for i in range(steps + 1))], mat, n)


def around(count, start=0.0):
    return [start + 2 * math.pi * i / count for i in range(count)]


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
            column(x, y, 1.8, 0.36, 7.9, "lit_white", 9)
            column(x, y, 11.5, 0.31, 4.2, "lit_white", 8)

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
                for v in (9.05, 15.15):  # scrollwork above the windows
                    for q in (-0.5, 0, 0.5):
                        prism([(q + (0.22 if q else 0.27) * math.cos(t), (0.17 if q else 0.24) * math.sin(t)) for t in around(9)], 0.2 if q else 0.26, "lit_white", lambda a, b, o: f(mid + a, v + 0.2 + b, o))
                if kind == ".":
                    for q in (-0.4, 0.4):
                        prism([(q + 0.3 * math.cos(t), 0.42 * math.sin(t)) for t in around(10)], 0.14, "lit_white", lambda a, b, o: f(mid + a, 4.8 + b, o))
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



def urn(x, y, z, mat, k=1.0):
    lathe(x, y, z, [(0.3 * k, 0), (0.3 * k, 0.25 * k), (0.12 * k, 0.35 * k), (0.34 * k, 0.75 * k), (0.3 * k, 0.95 * k), (0.1 * k, 1.05 * k), (0.12 * k, 1.25 * k), (0.03 * k, 1.4 * k)], mat, 10)


def pilaster(f, u, v, w, h, mat, out=0.0):
    fbox(f, u, v, w * 1.35, h * 0.05, out, 0.32, mat)
    fbox(f, u, v + h * 0.05, w, h * 0.88, out, 0.22, mat)
    for k in (-0.25, 0, 0.25):
        fbox(f, u + k * w, v + h * 0.09, w * 0.1, h * 0.78, out + 0.22, 0.05, mat)
    fbox(f, u, v + h * 0.93, w * 1.45, h * 0.07, out, 0.36, mat, 0.04)


def catedral(w=26.8):
    """Taupe Doric front: porch of eight fluted columns, square bell towers with green caps, clock attic, green dome behind."""
    reset()
    M, L = "lit_taupe", "lit_taupelight"
    # Porch on four steps, wider than the body.
    pw, py = w + 3.4, -5.6
    for i in range(4):
        box(0, py / 2 - 0.2 - (3 - i) * 0.17, i * 0.17, pw + 1 + (3 - i) * 0.7, -py + 1.2 + (3 - i) * 0.35, 0.17, "lit_step")
    z0 = 0.68
    for u in (-13.6, -9.2, -4.6, -3, 3, 4.6, 9.2, 13.6):
        column(u, py + 0.6, z0, 0.52, 8.3, L, flutes=14)
    for u in (-13.6, 13.6):
        column(u, -1, z0, 0.52, 8.3, L, flutes=14)
    for z, h, out, mat in ((9, 0.75, 0, M), (9.75, 0.65, -0.06, L), (10.4, 0.25, 0.35, L), (10.65, 0.3, 0.6, M), (10.95, 0.75, -0.15, M), (11.7, 0.18, 0.1, L)):
        box(0, py / 2, z, pw + 2 * out, -py + 1.6 + 2 * out, h, mat, 0.04)
    f = wall_frame(0, py - 0.8, 0)
    prism([(-5.6, 0), (5.6, 0), (0, 1.9)], 0.7, L, lambda a, b, o: f(a, 10.9 + b, o - 0.1), 0.04)
    prism([(-4.4, 0.2), (4.4, 0.2), (0, 1.6)], 0.75, M, lambda a, b, o: f(a, 10.9 + b, o - 0.1))
    for u in (-14.4, -10.5, -7, 7, 10.5, 14.4):
        urn(u, py - 0.1, 11.88, L)
    # Church front behind the porch: three arched doors, niches.
    body = wall_frame(0, 0, 0)
    box(0, 3, 0, w, 6, 16.6, M)
    for u, dw, dh in ((0, 3, 6.2), (-6.4, 2.4, 5.2), (6.4, 2.4, 5.2)):
        window(body, u, z0, dw, dh, L)
    for u in (-11, 11):
        window(body, u, 2.6, 1.5, 3.4, L)
    for u in (-13, -8.8, -3.4, 3.4, 8.8, 13):
        pilaster(body, u, z0, 0.9, 8.2, L)
    for z, out in ((12.6, 0.25), (15.9, 0.35), (16.4, 0.6)):
        box(0, 3, z, w + out * 2, 6 + out * 2, 0.35, L, 0.05)
    for u in (-12.6, -8.2, -4.4, -1.5, 1.5, 4.4, 8.2, 12.6):
        pilaster(body, u, 12.9, 0.7, 3, L)
    # Bell towers.
    for s in (-1, 1):
        tx = s * (w / 2 - 3.2)
        box(tx, 3.1, 16.7, 6, 5.8, 0.9, M)
        box(tx, 3.1, 17.6, 5.2, 5.2, 6, M)
        for ox, oy, turn in ((0, -2.6, 0), (2.6, 0, 90), (0, 2.6, 180), (-2.6, 0, 270)):
            side = wall_frame(tx + ox, 3.1 + oy, turn)
            window(side, 0, 18.4, 1.7, 3.8, L, mullion=False)
            for u in (-2.1, 2.1):
                pilaster(side, u, 17.6, 0.75, 5.3, L)
        for z, out, h in ((22.9, 0.25, 0.3), (23.2, 0.6, 0.35), (23.55, 0.2, 0.7)):
            box(tx, 3.1, z, 5.2 + out * 2, 5.2 + out * 2, h, L, 0.05)
        for cx in (-1, 1):
            for cy in (-1, 1):
                urn(tx + cx * 2.5, 3.1 + cy * 2.5, 24.25, L, 0.8)
        lathe(tx, 3.1, 24.2, [(2.1, 0), (2.1, 0.7), (2.25, 0.75), (2.25, 0.95)], M, 24)
        dome(tx, 3.1, 25.1, 2.05, 1.5, "roof_green", 24)
        box(tx, 3.1, 26.5, 0.1, 0.1, 1.8, "roof_dark")
        box(tx, 3.1, 27.5, 0.8, 0.1, 0.1, "roof_dark")
    # Clock attic with a broken curved crown.
    box(0, 2.4, 16.7, 11.4, 4.4, 4.6, M)
    a = wall_frame(0, 0.2, 0)
    for u in (-5.1, -2.6, 2.6, 5.1):
        pilaster(a, u, 16.8, 0.7, 4.2, L)
    box(0, 2.4, 21.2, 12.4, 5.2, 0.45, L, 0.06)
    for s in (-1, 1):
        prism([(s * 6, 0), (s * 1.9, 0)] + [(s * (1.9 + 4.1 * k / 6), 1.9 * math.cos(math.pi / 2 * k / 6)) for k in range(6)], 1.2, L, lambda u, v, o: a(u, 21.65 + v, o - 1))
    box(0, 0.7, 21.65, 3.4, 1.4, 2.1, M)
    prism([(-2.1, 0), (2.1, 0), (0, 0.9)], 1.7, L, lambda u, v, o: a(u, 23.75 + v, o - 1.3))
    box(0, 0.7, 24.5, 0.14, 0.14, 2.4, "roof_dark")
    box(0, 0.7, 25.9, 1.1, 0.14, 0.14, "roof_dark")
    disc_at = lambda r, o0, d, mat: prism([(r * math.cos(t), r * math.sin(t)) for t in around(24)], d, mat, lambda u, v, o: a(u, 19.2 + v, o0 + o))
    disc_at(1.15, 0.2, 0.2, L)
    disc_at(0.92, 0.38, 0.06, "lit_white")
    for u1, v1 in ((0.07, 0.7), (0.5, 0.07)):
        prism([(0, 0), (u1, 0), (u1, v1), (0, v1)], 0.04, "roof_dark", lambda u, v, o: a(u, 19.2 + v, 0.45 + o))
    # Aisles and side buildings, simplified from the mapped outline.
    for x0, x1, y0, y1 in ((-w / 2, w / 2, 0, 73.5), (-w / 2 - 9.5, -w / 2, 39, 76.5), (w / 2, w / 2 + 5.5, 26, 36.5)):
        box((x0 + x1) / 2, (y0 + y1) / 2, 0, x1 - x0, y1 - y0, 10, M)
        box((x0 + x1) / 2, (y0 + y1) / 2, 9.7, x1 - x0 + 0.5, y1 - y0 + 0.5, 0.4, L, 0.05)
    for turn, sx, us in ((90, 1, [u for u in spread(11, 70) if not -12 < u < 2]), (270, -1, [u for u in spread(11, 70) if u > 1])):
        side = wall_frame(sx * w / 2, 36.7, turn)
        for u in us:
            window(side, u, 3, 1.7, 4, L)
    # Nave, side windows and the crossing dome.
    box(0, 38, 0, 14, 70, 13.4, M)
    hip_roof(0, 38, 13.4, 15.2, 71, 2.6, "roof_sheet", 0.02)
    for turn, sx in ((90, 1), (270, -1)):
        side = wall_frame(sx * 7, 38, turn)
        for u in spread(10, 68):
            window(side, u, 10.7, 1.4, 1.9, L)
    lathe(0, 58, 13, [(5, 0), (5, 3.4), (5.4, 3.5), (5.4, 3.9)], M, 32)
    for t in around(10):
        x, y = 5 * math.cos(t), 58 + 5 * math.sin(t)
        window(wall_frame(x, y, math.degrees(t) + 90), 0, 13.8, 1.1, 2.1, L, mullion=False)
    dome(0, 58, 16.8, 5.1, 4, "roof_green", 36, 9)
    lathe(0, 58, 20.6, [(0.8, 0), (0.8, 1), (1, 1.05), (0.15, 1.8), (0.05, 2.6)], L, 14)
    # Railing along the street.
    for s in (-1, 1):
        for i in range(24):
            box(s * (3 + i * 0.55), -7.3, 0, 0.05, 0.05, 2.2, "roof_dark")
        for z in (0.2, 1.9):
            box(s * 9.4, -7.3, z, 12.8, 0.05, 0.06, "roof_dark")
    export("catedral")


def templo():
    """Pale green ring temple: five steps, ten fluted columns, garlanded frieze, low stepped dome."""
    reset()
    M, L = "lit_mint", "lit_mintlight"
    for i in range(5):
        lathe(0, 0, i * 0.28, [(7.1 - i * 0.32, 0), (7.1 - i * 0.32, 0.28)], "lit_step", 48)
    for t in around(10, math.pi / 10):
        column(5 * math.cos(t), 5 * math.sin(t), 1.4, 0.42, 6, L, flutes=12)
    # Ring beam: open below, so the ceiling is a shallow plate.
    lathe(0, 0, 7.4, [(5.45, 0), (5.45, 0.35), (5.55, 0.4), (5.55, 1.25), (5.75, 1.35), (6.05, 1.6), (6.05, 1.75), (5.75, 1.85)], M, 56)
    for t in around(40):
        f = wall_frame(5.55 * math.cos(t), 5.55 * math.sin(t), math.degrees(t) + 90)
        prism([(0.38 * math.cos(q), 0.34 * math.sin(q)) for q in (math.pi + math.pi * k / 6 for k in range(7))], 0.09, L, lambda u, v, o: f(u, 8.52 + v, o), 0)
        fbox(f, 0.42, 8.2, 0.07, 0.36, 0, 0.1, L)
    for r0, z in ((5.6, 9.25), (5.3, 9.65), (4.95, 10.05), (4.55, 10.45)):
        lathe(0, 0, z, [(r0, 0), (r0, 0.12), (r0 - 0.12, 0.3), (r0 - 0.22, 0.42)], M, 56)
    dome(0, 0, 10.85, 4.3, 1.75, L, 48, 8)
    export("templo")


def quiosco():
    """Concrete bandstand of the 1940s: stone platform with a broad stair, eight sweeping legs, carved ring and shallow roof."""
    reset()
    lathe(0, 0, 0, [(6.6, 0), (6.6, 2.3)], "lit_rubble", 40)
    lathe(0, 0, 2.3, [(6.9, 0), (6.9, 0.12), (6.2, 0.4), (6.2, 0.46)], "roof_tile", 40)
    lathe(0, 0, 2.3, [(5.9, 0), (5.9, 0.56)], "lit_step", 40)
    steps = 12
    for i in range(steps):
        box(0, -6.3 - (steps - i) * 0.36 + 0.36, 0, 5.4, 0.4, 2.7 * (i + 1) / steps, "lit_step")
    for s in (-1, 1):
        prism([(0, 0), (5, 0), (5, 3.1), (0, 0.7)], 0.7, "lit_rubble", lambda u, v, o: (s * 3.1 - 0.35 + o, -10.9 + u, v), 0.06)
    # Legs: a rectangular section swept along a bowed line.
    spine = [(5.5, 2.7), (5.95, 4.2), (6.05, 5.8), (5.75, 7.4), (5.15, 8.9), (4.75, 10.2), (4.65, 11.2)]
    for t in around(8, math.pi / 8):
        c, sn = math.cos(t), math.sin(t)
        bm = bmesh.new()
        rows = []
        for k, (r, z) in enumerate(spine):
            half, thick = 0.85 - 0.05 * k, 0.75 - 0.04 * k
            rows.append([bm.verts.new(((r + dr) * c - q * sn, (r + dr) * sn + q * c, z)) for dr, q in ((-thick, -half), (0, -half), (0.12, 0), (0, half), (-thick, half))])
        for a, b in zip(rows, rows[1:]):
            for i in range(5):
                bm.faces.new((a[i], a[(i + 1) % 5], b[(i + 1) % 5], b[i])).smooth = False
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        new_object(bm, "lit_beton")
        lathe(4.55 * c, 4.55 * sn, 11, [(0.55, 0), (0.7, 0.3), (0.5, 0.8), (0.3, 1), (0.05, 1.25)], "lit_betonlight", 10)
    lathe(0, 0, 8.7, [(4.55, 0), (4.6, 0.15), (4.6, 1.6), (4.95, 1.75), (5.05, 1.95), (4.9, 2.05)], "lit_beton", 48)
    for t in around(48):
        f = wall_frame(4.6 * math.cos(t), 4.6 * math.sin(t), math.degrees(t) + 90)
        prism([(-0.27, 0), (0.27, 0), (0, 0.75)], 0.1, "lit_betonlight", lambda u, v, o: f(u, 9 + v, o))
        fbox(f, 0, 9.95, 0.5, 0.14, 0, 0.12, "lit_betonlight")
    dome(0, 0, 10.7, 4.7, 1.2, "lit_betonlight", 40)
    lathe(0, 0, 11.75, [(0.7, 0), (0.7, 0.3), (0.3, 0.45), (0.65, 0.95), (0.6, 1.3), (0.2, 1.6), (0.05, 2.2)], "lit_betonlight", 18)
    export("quiosco")


def museo(w=103.2, d=61.0):
    """Cuartel Bellavista: orange walls with white bands, round crenellated towers, entrance under a curved balcony."""
    reset()
    M, W = "lit_orange", "lit_white"
    f = wall_frame(0, 0, 0)

    def tower(x, y, r, h):
        lathe(x, y, -FOOT, [(r, 0), (r, h + FOOT)], M, 32)
        lathe(x, y, h - 2.1, [(r, 0), (r + 0.16, 0.06), (r + 0.16, 0.32), (r, 0.38)], W, 32)
        lathe(x, y, h - 0.55, [(r, 0), (r + 0.28, 0.12), (r + 0.28, 0.5), (r + 0.1, 0.55)], W, 32)
        for t in around(12):
            g = wall_frame(x + r * math.cos(t), y + r * math.sin(t), math.degrees(t) + 90)
            fbox(g, 0, h, 0.95, 0.85, -0.4, 0.6, M)
            fbox(g, 0, h + 0.85, 1.05, 0.14, -0.45, 0.7, W)
        for t in around(8, math.pi / 8):
            g = wall_frame(x + (r - 0.08) * math.cos(t), y + (r - 0.08) * math.sin(t), math.degrees(t) + 90)
            fbox(g, 0, 4.6, 0.75, 2.2, 0, 0.12, "glass_pane")
            fbox(g, 0, 4.35, 1.15, 0.2, 0, 0.3, W)
            fbox(g, 0, 6.8, 1, 0.16, 0, 0.18, W)

    for x, y in ((-w / 2 + 2, 2), (w / 2 - 2, 2), (-w / 2 + 2, d - 2), (w / 2 - 2, d - 2)):
        tower(x, y, 3.3, 11)
    for x in (-10.5, 10.5):
        tower(x, 1, 3.2, 10.4)
    # White double cornice on all four sides, square barred windows.
    for z, h, out in ((6.9, 0.22, 0.14), (7.75, 0.45, 0.3)):
        for turn, ox, oy, length in ((0, 0, 0, w - 8), (90, w / 2, d / 2, d - 8), (180, 0, d, w - 8), (270, -w / 2, d / 2, d - 8)):
            fbox(wall_frame(ox, oy, turn), 0, z, length, h, -0.6, out + 0.6, W, 0.04)
    for u in spread(16, w - 14):
        if abs(u) > 15:
            window(f, u, 3.5, 1.5, 1.9, M, arched=False)
    # Entrance: dark doorway, posts, curved balcony with crenels, canopy and flag behind.
    fbox(f, 0, 0, 7, 4.3, 0.02, 0.2, "roof_side")
    for u in (-2.6, 2.6):
        fbox(f, u, 0, 0.6, 4.4, 2.8, 0.6, M)
    half = [(4.6 * math.cos(t), -4.6 * math.sin(t)) for t in (math.pi * i / 18 for i in range(19))]
    prism(half[::-1], 1.1, M, lambda x, y, o: (x, y, 4.4 + o))
    prism([(x * 1.04, y * 1.04) for x, y in half[::-1]], 0.16, W, lambda x, y, o: (x, y, 5.5 + o))
    for i in range(1, 18, 2):
        t = math.pi * i / 18
        g = wall_frame(4.4 * math.cos(t), -4.4 * math.sin(t), 90 - math.degrees(t))
        fbox(g, 0, 5.66, 0.75, 0.55, -0.25, 0.45, W)
    # Stairs climbing to the balcony from both sides, with white copings.
    for s in (-1, 1):
        prism([(s * 4.2, 0), (s * 17, 0), (s * 17, 1.1), (s * 4.2, 5.4)], 2.4, M, lambda u, v, o: f(u, v, o))
        for lift in (0, 0.9):
            prism([(s * 4.2, 5.4 - lift), (s * 17, 1.1 - lift), (s * 17, 1.35 - lift), (s * 4.2, 5.65 - lift)], 0.35, W, lambda u, v, o: f(u, v, 2.2 + o))
    fbox(f, 0, 7.6, 7, 2.2, -4, 3.5, M)
    fbox(f, 0, 9.8, 7.8, 0.3, -4.3, 4.2, W, 0.05)
    box(0, 2.5, 9.9, 0.1, 0.1, 7, "roof_dark")
    z = 16.7
    for h, mat in ((0.3, "roof_blue"), (0.3, "roof_white"), (0.6, "roof_flagred"), (0.3, "roof_white"), (0.3, "roof_blue")):
        z -= h
        box(1.55, 2.5, z, 3, 0.05, h, mat)
    # Street wall with the name and the round emblem.
    wall = wall_frame(0, -5.8, 0)
    fbox(wall, 0, -1, 34, 4, -0.6, 0.6, M)
    fbox(wall, 0, 3, 34.4, 0.18, -0.75, 0.9, W)
    lettering(wall, "MUSEO NACIONAL DE COSTA RICA", 0, 2.05, 0.03, 1.05, "lit_white")
    circle = lambda r, o0, dd, mat, cx=0, cz=1.0: prism([(cx + r * math.cos(t), cz + r * math.sin(t)) for t in around(20)], dd, mat, lambda u, v, o: wall(u, v, o0 + o))
    circle(0.85, 0, 0.06, W)
    circle(0.74, 0.05, 0.04, "roof_dark")
    for t in around(6, math.pi / 6):
        circle(0.17, 0.08, 0.05, W, 0.5 * math.cos(t), 1 + 0.5 * math.sin(t))
        prism([(0.04 * -math.sin(t), 1 + 0.04 * math.cos(t)), (0.04 * math.sin(t), 1 - 0.04 * math.cos(t)), (0.5 * math.cos(t) + 0.04 * math.sin(t), 1 + 0.5 * math.sin(t) - 0.04 * math.cos(t)),
               (0.5 * math.cos(t) - 0.04 * math.sin(t), 1 + 0.5 * math.sin(t) + 0.04 * math.cos(t))], 0.04, W, lambda u, v, o: wall(u, v, 0.08 + o))
    export("museo-nacional")


def correos(w=78.8, d=31.2):
    """Correos y Telegrafos, 1917: ochre walls, paired cream columns on both floors, corner towers with pyramid roofs, scrolled dormers."""
    reset()
    M, L = "lit_ochregold", "lit_buttercream"
    box(0, d / 2, 0, w, d, 14.6, M)
    for z, h, out, mat in ((0, 1.5, 0.35, M), (1.5, 0.2, 0.45, L), (7, 0.5, 0.4, L), (7.5, 0.6, 0.2, M), (8.1, 0.25, 0.7, L), (13.6, 0.5, 0.4, L), (14.1, 0.5, 0.2, M), (14.6, 0.35, 0.95, L)):
        band(w, d, z, h, out, mat)
    hip_roof(0, d / 2, 15, w - 2, d - 2, 2.4, "roof_zinc", 0.4)

    def bay(f, u, wide=1.0):
        window(f, u, 1.9, 1.9 * wide, 3.9, L)
        fbox(f, u, 5.95, 0.5, 0.7, 0.1, 0.35, L, 0.05)
        for k in (-0.6, -0.2, 0.2, 0.6):
            fbox(f, u + k * wide, 1.9, 0.05, 3, 0.3, 0.05, "roof_dark")
        window(f, u, 9.3, 1.7 * wide, 3.3, L, arched=False)
        fbox(f, u, 8.5, 2 * wide, 0.65, 0.05, 0.12, L, 0.04)
        fbox(f, u, 12.75, 2.3 * wide, 0.5, 0.05, 0.3, L, 0.06)

    def slim(x, y, z, h):
        """Light column: there are a few hundred of these."""
        lathe(x, y, z, [(0.38, 0), (0.38, 0.14), (0.28, 0.24), (0.27, h * 0.4), (0.23, h - 0.5), (0.36, h - 0.12), (0.36, h)], L, 9)

    def pair(f, u, gap=0.42, out=0.45):
        for o in ((-gap, gap) if gap else (0,)):
            for z, h in ((1.7, 5.3), (8.35, 5.25)):
                x, y, _ = f(u + o, 0, out)
                fbox(f, u + o, z - 0.2, 0.8, 0.9, 0, 0.9, M)
                slim(x, y, z + 0.7, h - 0.7)

    def modillions(f, length, z, step=1.3):
        for i in range(int(length / step)):
            fbox(f, (i + 0.5) * step - length / 2, z, 0.3, 0.32, 0, 0.75, L)

    front, back = wall_frame(0, 0, 0), wall_frame(0, d, 180)
    ends = (wall_frame(w / 2, d / 2, 90), wall_frame(-w / 2, d / 2, 270))
    for f in (front, back):
        us = [u for u in spread(15, w - 22) if f is back or abs(u) > 6]
        for u in us:
            bay(f, u)
        step = (w - 22) / 15
        for u in sorted({round(u + s * step / 2, 2) for u in us for s in (-1, 1)}):
            if f is front:
                pair(f, u, 0)
            else:
                fbox(f, u, 1.7, 0.6, 11.9, 0, 0.3, L)
        modillions(f, w - 22, 14.2)
    for f in ends:
        for u in spread(4, d - 14):
            bay(f, u)
        for u in spread(5, (d - 14) * 5 / 4):
            pair(f, u, 0)
        modillions(f, d - 14, 14.2)
    # Scrolled dormers between centre and corners.
    for f in (front, back):
        for u in (-16, 16):
            prism([(-2, 0), (2, 0), (2, 1.4)] + [(1.4 * math.cos(t), 1.6 + 1.5 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))] + [(-2, 1.4)], 0.7, M, lambda a, b, o: f(u + a, 14.9 + b, o - 0.4), 0.05)
            prism([(0.75 * math.cos(t), 1.6 + 0.75 * math.sin(t)) for t in around(16)], 0.12, L, lambda a, b, o: f(u + a, 14.9 + b, 0.3 + o))
            x, y, _ = f(u, 0, 0)
            urn(x, y, 17.9, L, 0.9)

    # Corner towers.
    tw = 10.5
    for sx in (-1, 1):
        for y0 in (0, d):
            cx, cy = sx * (w / 2 - tw / 2 + 0.6), (tw / 2 - 0.6 if y0 == 0 else d - tw / 2 + 0.6)
            box(cx, cy, 0, tw, tw, 17.6, M)
            for z, h, out in ((0, 1.6, 0.35), (7.1, 0.5, 0.45), (8.1, 0.3, 0.8), (15.4, 0.5, 0.45), (16.6, 0.4, 1.0), (17, 0.6, 0.5)):
                box(cx, cy, z, tw + out * 2, tw + out * 2, h, L if out > 0.4 else M, 0.05)
            for turn, ox, oy in ((0, 0, -tw / 2), (90, tw / 2, 0), (180, 0, tw / 2), (270, -tw / 2, 0)):
                if (ox and ox * sx < 0) or (oy and (oy < 0) != (y0 == 0)):
                    continue  # these faces are buried in the building
                f = wall_frame(cx + ox, cy + oy, turn)
                window(f, 0, 1.9, 3.2, 4.1, L)
                for k in range(-3, 4):
                    fbox(f, k * 0.42, 1.9, 0.05, 3, 0.3, 0.05, "roof_dark")
                for u, ww in ((0, 1.7), (-1.65, 0.9), (1.65, 0.9)):
                    window(f, u, 9.3, ww, 3.1, L, arched=False, mullion=False)
                # Arched crest with a medallion breaking into the cornice.
                prism([(2.2 * math.cos(t), 1.9 * math.sin(t)) for t in (math.pi * i / 14 for i in range(15))], 0.5, L, lambda a, b, o: f(a, 13.1 + b, o + 0.05), 0.04)
                prism([(0.9 * math.cos(t), 0.9 + 0.9 * math.sin(t)) for t in around(18)], 0.65, M, lambda a, b, o: f(a, 13 + b, o + 0.05))
                for u in (-4.1, 4.1):
                    pair(f, u, 0.45, 0.5)
                modillions(f, tw + 0.6, 16.25, 1.1)
            box(cx, cy, 17.6, tw - 1.4, tw - 1.4, 2.2, M)
            for z, out in ((17.6, 0.25), (19.4, 0.6)):
                box(cx, cy, z, tw - 1.4 + out * 2, tw - 1.4 + out * 2, 0.4, L, 0.05)
            for turn, ox, oy in ((0, 0, -1), (90, 1, 0), (180, 0, 1), (270, -1, 0)):
                f = wall_frame(cx + ox * (tw / 2 - 0.7), cy + oy * (tw / 2 - 0.7), turn)
                for u in spread(4, tw - 2.4):
                    fbox(f, u, 18.15, 1.3, 1.05, 0, 0.12, L, 0.04)
            hip_roof(cx, cy, 19.8, tw + 0.2, tw + 0.2, 2.6, "roof_zinc")
            urn(cx, cy, 22.2, L, 1.2)
    # Centre: projecting bay with balcony, arms gable and small dome.
    box(0, 0.6, 0, 11, 4, 15.4, M)
    c = wall_frame(0, -1.4, 0)
    for z, h, out in ((7, 0.5, 0.4), (8.1, 0.25, 0.7), (13.6, 0.5, 0.4), (14.8, 0.4, 0.9)):
        box(0, 0.6, z, 11 + out * 2, 4 + out * 2, h, L, 0.05)
    window(c, 0, 0.3, 3, 5.8, L)
    for u in (-3.4, 3.4):
        window(c, u, 1.9, 1.6, 3.8, L)
        window(c, u, 9.3, 1.5, 3.3, L, arched=False)
    window(c, 0, 8.4, 2.6, 4.5, L)
    for u in (-4.9, -1.95, 1.95, 4.9):
        pair(c, u, 0.36)
    fbox(c, 0, 7.6, 5.2, 0.3, 0, 1.8, L, 0.06)
    fbox(c, 0, 8.7, 5.2, 0.15, 1.6, 0.18, L)
    for i in range(14):
        x, y, _ = c((i + 0.5) * 0.37 - 2.6, 0, 1.7)
        lathe(x, y, 7.9, [(0.07, 0), (0.13, 0.25), (0.06, 0.5), (0.11, 0.8)], L, 7)
    prism([(-4.6, 0), (4.6, 0), (4.6, 1.2), (3, 1.7)] + [(2.6 * math.cos(t), 2 + 2.3 * math.sin(t)) for t in (math.pi * i / 14 for i in range(15))] + [(-3, 1.7), (-4.6, 1.2)], 1, M, lambda a, b, o: c(a, 15.2 + b, o - 0.6), 0.06)
    prism([(1.3 * math.cos(t), 2.1 + 1.3 * math.sin(t)) for t in around(22)], 0.2, L, lambda a, b, o: c(a, 15.2 + b, 0.4 + o))
    lathe(0, 5, 15, [(3.4, 0), (3.4, 2.4), (3.7, 2.5), (3.7, 2.8)], M, 28)
    dome(0, 5, 17.8, 3.4, 2.8, "roof_zinc", 28)
    box(0, 5, 20.5, 0.1, 0.1, 5, "roof_dark")
    export("correos")


def metalico(w=60.9, d=43.2):
    """Iron school shipped from Belgium in the 1890s: lilac pressed panels, white ironwork, maroon band, cream metal roofs."""
    reset()
    M, L = "lit_lilac", "lit_iron"
    blocks = [(0, 6, w, 12), (-w / 2 + 6, d / 2, 12, d), (w / 2 - 6, d / 2, 12, d), (0, d - 3, w, 6), (0, 16, 21, 20)]
    for x, y, bw, bd in blocks:
        box(x, y, 0, bw, bd, 10, M)
        box(x, y, 0, bw + 0.3, bd + 0.3, 0.8, "roof_maroon", 0.04)
        box(x, y, 4.75, bw + 0.24, bd + 0.24, 0.75, "roof_maroon")
        for z, h, out in ((4.65, 0.14, 0.25), (5.5, 0.14, 0.25), (9.45, 0.2, 0.3), (9.75, 0.35, 0.75)):
            box(x, y, z, bw + out * 2, bd + out * 2, h, L, 0.03)
        hip_roof(x, y, 10.1, bw + 1, bd + 1, 2.6, "roof_cream")

    def tall(f, u, v, h, pediment):
        """Paired sashes in a white iron frame."""
        fbox(f, u, v - 0.1, 2.5, h + 0.25, 0, 0.14, L)
        for s in (-1, 1):
            fbox(f, u + s * 0.56, v, 0.98, h, 0.1, 0.07, "glass_pane")
            fbox(f, u + s * 0.56, v, 0.05, h, 0.16, 0.05, L)
            for k in (0.2, 0.4, 0.6, 0.8):
                fbox(f, u + s * 0.56, v + h * k, 0.98, 0.05, 0.16, 0.05, L)
        fbox(f, u, v - 0.25, 2.8, 0.18, 0, 0.32, L)
        if pediment:
            prism([(-1.55, 0), (1.55, 0), (0, 0.55)], 0.32, L, lambda a, b, o: f(u + a, v + h + 0.2 + b, o))
        else:
            prism([(1.4 * math.cos(t), 0.42 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))], 0.28, L, lambda a, b, o: f(u + a, v + h + 0.15 + b, o))

    sides = [(0, 0, 0, w, 14), (w / 2, d / 2, 90, d, 10), (-w / 2, d / 2, 270, d, 10), (0, d, 180, w, 14)]
    for ox, oy, turn, length, n in sides:
        f = wall_frame(ox, oy, turn)
        # Pressed horizontal ribs of the iron cladding.
        for k in range(24):
            v = 0.95 + k * 0.36
            if not 4.5 < v < 5.6:
                fbox(f, 0, v, length, 0.05, 0, 0.045, M)
        for u in spread(n, length - 1.5):
            if turn == 0 and abs(u) < 7.5:
                continue
            tall(f, u, 1.3, 2.75, True)
            tall(f, u, 6, 2.8, False)
        for i in range(n + 1):
            u = (i / n - 0.5) * (length - 1.5)
            if turn == 0 and abs(u) < 7:
                continue
            fbox(f, u, 0.8, 0.32, 8.7, 0, 0.2, L, 0.03)
            fbox(f, u, 9.1, 0.5, 0.7, 0, 0.55, L, 0.04)
            x, y, _ = f(u, 0, 0.45)
            lathe(x, y, 10.1, [(0.22, 0), (0.3, 0.3), (0.12, 0.55), (0.02, 0.8)], L, 8)
    # Entrance pavilion, one low storey taller, with an attic and lantern.
    box(0, -0.9, 0, 14.6, 2.4, 12.6, M)
    f = wall_frame(0, -2.1, 0)
    for z, h, out, mat in ((0, 0.8, 0.15, "roof_maroon"), (4.75, 0.75, 0.12, "roof_maroon"), (4.65, 0.14, 0.25, L), (5.5, 0.14, 0.25, L), (9.6, 0.2, 0.25, L), (12.1, 0.25, 0.35, L), (12.4, 0.4, 0.8, L)):
        box(0, -0.9, z, 14.6 + out * 2, 2.4 + out * 2, h, mat, 0.03)
    for u in (-7, -2.5, 2.5, 7):
        fbox(f, u, 0.8, 0.42, 11.4, 0, 0.3, L, 0.03)
        fbox(f, u, 11.6, 0.6, 0.8, 0, 0.7, L, 0.04)
    fbox(f, 0, 0.3, 2.8, 3.7, 0.02, 0.2, "roof_maroon")
    for o in (-0.7, 0.7):
        fbox(f, o, 0.4, 1.15, 2.5, 0.2, 0.06, "roof_maroon", 0.03)
        fbox(f, o, 3.05, 1.15, 0.75, 0.2, 0.05, "glass_pane")
    prism([(-2, 0), (2, 0), (0, 0.7)], 0.5, L, lambda a, b, o: f(a, 4.05 + b, o))
    for u in (-4.75, 4.75):
        tall(f, u, 1.3, 2.75, True)
        tall(f, u, 6, 2.8, False)
        window(f, u, 10, 1.7, 1.5, L, mullion=False)
    tall(f, 0, 5.9, 3, False)
    for o in (-1, 1):
        window(f, o, 10, 1.4, 1.5, L, mullion=False)
    fbox(f, 0, 5.4, 4.6, 0.2, 0, 1.3, L)
    fbox(f, 0, 6.35, 4.6, 0.1, 1.2, 0.08, L)
    for i in range(16):
        fbox(f, (i + 0.5) * 0.28 - 2.25, 5.6, 0.04, 0.75, 1.22, 0.04, L)
    hip_roof(0, 2.5, 12.8, 15.2, 9.4, 2.4, "roof_cream", 0.35)
    fbox(f, 0, 12.8, 5, 1.9, -1.2, 1.2, M)
    fbox(f, 0, 14.7, 5.6, 0.25, -1.4, 1.7, L, 0.04)
    fbox(f, 0, 13.1, 3.8, 1.25, 0, 0.08, "roof_maroon")
    lettering(f, "ESCUELAS", 0, 13.85, 0.09, 0.5, "lit_iron")
    lettering(f, "GRADUADAS", 0, 13.25, 0.09, 0.5, "lit_iron")
    prism([(-2.9, 0), (2.9, 0), (0, 1.2)], 1.4, L, lambda a, b, o: f(a, 14.95 + b, o - 1.2), 0.03)
    for u in (-7, -3.4, 3.4, 7):
        x, y, _ = f(u, 0, 0.2)
        urn(x, y, 12.8, L)
    lathe(0, 2.5, 15.1, [(0.9, 0), (0.9, 0.5), (0.5, 0.8), (0.55, 1.2), (0.1, 1.9), (0.05, 3.4)], L, 14)
    for s in (-1, 1):
        box(0, -2.9 - s * 0.25, 0, 5 + s, 1.2 + s * 0.4, 0.3 - s * 0.12, "lit_step")
    export("metalico")



def figure(x, y, z, h, mat, facing=270, wings=False, raised=False):
    """Draped standing statue, h metres tall, on a small plinth."""
    k = h / 1.8
    a = math.radians(facing)
    fx, fy = math.cos(a), math.sin(a)
    box(x, y, z, 0.6 * k, 0.6 * k, 0.12 * k, mat)
    z += 0.12 * k
    lathe(x, y, z, [(0.27 * k, 0), (0.24 * k, 0.25 * k), (0.19 * k, 0.75 * k), (0.15 * k, 1.0 * k), (0.2 * k, 1.28 * k), (0.17 * k, 1.42 * k), (0.06 * k, 1.5 * k)], mat, flutes=8)
    lathe(x, y, z + 1.48 * k, [(0.05 * k, 0), (0.1 * k, 0.07 * k), (0.105 * k, 0.17 * k), (0.06 * k, 0.26 * k)], mat, 10)

    def limb(p, q, r):
        rows, bm = [], bmesh.new()
        d = [q[i] - p[i] for i in range(3)]
        side = (-d[1], d[0], 0) if abs(d[0]) + abs(d[1]) > 1e-6 else (1, 0, 0)
        n = math.hypot(*side)
        u = [c / n for c in side]
        w = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
        m = math.sqrt(sum(c * c for c in w))
        for e, rr in ((p, r), (q, r * 0.7)):
            rows.append([bm.verts.new([e[i] + rr * (math.cos(t) * u[i] + math.sin(t) * w[i] / m) for i in range(3)]) for t in around(6)])
        for i in range(6):
            bm.faces.new((rows[0][i], rows[0][(i + 1) % 6], rows[1][(i + 1) % 6], rows[1][i]))
        bm.faces.new(rows[1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        new_object(bm, mat)

    at = lambda right, out, up: (x + (fy * right + fx * out) * k, y + (-fx * right + fy * out) * k, z + up * k)
    limb(at(0.2, 0, 1.36), at(0.32, 0.1, 1.08), 0.06 * k)
    limb(at(0.32, 0.1, 1.08), at(0.16, 0.24, 1.0), 0.05 * k)
    if raised:
        limb(at(-0.2, 0, 1.36), at(-0.34, 0.08, 1.62), 0.06 * k)
        limb(at(-0.34, 0.08, 1.62), at(-0.28, 0.14, 1.95), 0.05 * k)
    else:
        limb(at(-0.2, 0, 1.36), at(-0.3, 0.06, 1.02), 0.06 * k)
        limb(at(-0.3, 0.06, 1.02), at(-0.24, 0.18, 0.8), 0.05 * k)
    if wings:
        for s in (-1, 1):
            shape = [(0.05, 1.1), (0.3, 1.35), (0.62, 1.95), (0.7, 1.7), (0.6, 1.2), (0.42, 0.8), (0.2, 0.7)]
            prism([(s * u, v) for u, v in shape], 0.05 * k, mat, lambda u, v, o: at(u, -0.18 - abs(u) * 0.35 - o, v))


def teatro(w=32.3, d=72.6):
    """Teatro Nacional, 1897: sandstone over dark rusticated stone, central pediment with three statues, iron porch, domed canopy."""
    reset()
    M, L, B, I = "lit_sand", "lit_sandlight", "lit_basalt", "roof_iron"
    box(0, d / 2, 0, w, d, 6.2, B)
    box(0, d / 2, 6.2, w, d, 6.8, M)

    def ashlar(f, length, v0, v1, course, mat, skip=0.0):
        """Rows of slightly raised blocks with staggered joints."""
        rows = int((v1 - v0) / course)
        for k in range(rows):
            for part in ((-1, 1) if skip else (0,)):
                span = length / 2 - skip if skip else length
                mid = part * (skip + span / 2) if skip else 0
                n = max(1, round(span / 1.5))
                for i in range(n):
                    bw = span / n
                    fbox(f, mid + (i + 0.5) * bw - span / 2, v0 + k * course, bw - 0.07, course - 0.07, 0, 0.07, mat)

    sides = [(wall_frame(0, 0, 0), w), (wall_frame(w / 2, d / 2, 90), d), (wall_frame(0, d, 180), w), (wall_frame(-w / 2, d / 2, 270), d)]
    for f, length in sides:
        ashlar(f, length, 1.2, 5.9, 0.62, "lit_basaltlight", 7.6 if f is sides[0][0] else 0)
    for z, h, out, mat in ((0, 1.1, 0.35, B), (5.95, 0.3, 0.3, "lit_basaltlight"), (6.25, 0.22, 0.45, L), (7.5, 0.18, 0.25, L), (11.7, 0.35, 0.25, L), (12.05, 0.6, 0.12, M), (12.65, 0.22, 0.55, L), (12.87, 0.25, 0.85, L)):
        band(w, d, z, h, out, mat, 0.04)
    for f, length in sides:
        for i in range(int(length / 0.75)):
            fbox(f, (i + 0.5) * 0.75 - length / 2, 12.4, 0.28, 0.25, 0.1, 0.5, L)
    band(w, d, 13.12, 0.45, 0.45, "sheet_red")

    def bay(f, u):
        """Arched window between small columns over a balustrade panel."""
        window(f, u, 7.75, 1.35, 3.3, L)
        prism([(0.68 * math.cos(t), 0.68 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))], 0.3, L, lambda a, b, o: f(u + a, 10.37 + b, o))
        for i in range(5):
            x, y, _ = f(u + (i - 2) * 0.3, 0, 0.22)
            lathe(x, y, 6.55, [(0.07, 0), (0.12, 0.3), (0.06, 0.6), (0.1, 0.9)], L, 7)

    def engaged(f, u, r=0.24, z=6.5, h=5.2, flutes=0):
        x, y, _ = f(u, 0, 0.32)
        fbox(f, u, z, r * 3.3, 1, 0, 0.65, L, 0.03)
        column(x, y, z + 1, r, h - 1, L, flutes)

    front = sides[0][0]
    for s in (-1, 1):
        for o in (-2.45, 0, 2.45):
            bay(front, s * 12.1 + o)
        for o in (-3.7, -1.22, 1.22, 3.7):
            engaged(front, s * 12.1 + o)
        # Niche with a marble statue between two tall ground-floor windows.
        for o in (-2.6, 2.6):
            window(front, s * 12.1 + o, 1.5, 1.5, 3.3, "lit_basaltlight", arched=False)
        prism(arch(1.5, 3.6), 0.14, "roof_side", lambda a, b, o: front(s * 12.1 + a, 1.4 + b, o))
        fbox(front, s * 12.1, 0.4, 1.5, 1, 0, 0.9, "lit_basaltlight", 0.04)
        figure(s * 12.1, -0.55, 1.4, 2.2, "lit_marble")
    for f, _ in (sides[1], sides[3]):
        for i, u in enumerate(spread(9, d - 3)):
            window(f, u, 7.6, 1.8, 3.4, L, arched=i in (1, 7), hood=i not in (1, 7))
            window(f, u, 1.5, 1.6, 3.2, "lit_basaltlight", arched=False)
        for u in spread(10, (d - 3) * 10 / 9):
            pilaster(f, u, 6.5, 0.8, 5.2, L)

    # Centre block: projects 1.4 m, large arched windows between fluted columns.
    box(0, -0.6, 0, 15.4, 1.6, 6.2, B)
    box(0, -0.6, 6.2, 15.4, 1.6, 6.8, M)
    c = wall_frame(0, -1.4, 0)
    for z, h, out, mat in ((6.25, 0.25, 0.4, L), (11.7, 0.4, 0.3, L), (12.1, 0.9, 0.12, M), (13, 0.25, 0.5, L), (13.25, 0.3, 0.9, L)):
        box(0, -0.6, z, 15.4 + out * 2, 1.6 + out * 2, h, mat, 0.04)
    for u in (-4.5, 0, 4.5):
        window(c, u, 7, 2.4, 4.4, L)
        prism([(1.2 * math.cos(t), 1.2 * math.sin(t)) for t in (math.pi * i / 14 for i in range(15))], 0.32, L, lambda a, b, o: c(u + a, 10.2 + b, o))
        for t in (math.pi * (i + 0.5) / 7 for i in range(7)):
            x0, z0 = 0.75 * math.cos(t), 0.75 * math.sin(t)
            prism([(x0 + 0.16 * math.cos(q), z0 + 0.16 * math.sin(q)) for q in around(8)], 0.4, M, lambda a, b, o: c(u + a, 10.2 + b, o))
    for u in (-7.2, -6.35, -2.25, 2.25, 6.35, 7.2):
        engaged(c, u, 0.3, flutes=10)
    lettering(c, "TEATRO NACIONAL", 0, 12.32, 0.13, 0.62, "roof_plinth")
    # Pediment with raking cornices and carved shield.
    prism([(-7.7, 0), (7.7, 0), (0, 2.9)], 2, M, lambda a, b, o: c(a, 13.55 + b, o - 1.7))
    for s in (-1, 1):
        for lift, thick, out in ((0, 0.3, 0.75), (0.3, 0.22, 1.0)):
            prism([(s * 8.6, lift - 0.05), (0, 3.15 + lift), (0, 3.15 + lift + thick), (s * 8.6, lift + thick - 0.05)], 2.4 + out, L, lambda a, b, o: c(a, 13.5 + b, o - 2.4))
    prism([(0.95 * math.cos(t), 0.75 * math.sin(t)) for t in around(16)], 0.22, L, lambda a, b, o: c(a, 14.7 + b, 0.3 + o))
    for s in (-1, 1):
        for i in range(6):
            q = 1.3 + i * 0.62
            prism([(s * q + 0.36 * math.cos(t), 0.33 * (1 - i * 0.09) * math.sin(t)) for t in around(9)], 0.14 + 0.05 * (i % 2), L, lambda a, b, o: c(a, 14.42 - i * 0.075 + b, 0.3 + o))
    box(0, -0.9, 16.6, 1.6, 1.6, 0.9, L, 0.05)
    figure(0, -0.9, 17.5, 3.4, "lit_marble", wings=True, raised=True)
    for s in (-1, 1):
        box(s * 7.8, -0.9, 13.6, 1.3, 1.3, 1.3, L, 0.05)
        figure(s * 7.8, -0.9, 14.9, 2.6, "lit_marble", raised=s > 0)

    # Iron porch: slim paired posts, lattice frieze, glass doors behind, black fabric dome over the steps.
    for u in (-4.5, 0, 4.5):
        prism(arch(2.6, 4.9), 0.12, "roof_side", lambda a, b, o: c(u + a, 0.5 + b, o))
        for o in (-0.55, 0.55):
            fbox(c, u + o, 0.6, 1, 3.4, 0.12, 0.05, "glass_pane")
    for i in range(3):
        box(0, -4.2 - (2 - i) * 0.18, i * 0.17, 16 - i * 0.4, 5.8 - i * 0.36, 0.17, "lit_marble")
    for u in (-7.4, -6.7, -2.6, 2.6, 6.7, 7.4):
        for y in (-3, -6.6):
            lathe(u, y, 0.5, [(0.2, 0), (0.2, 0.3), (0.08, 0.45), (0.07, 4.3), (0.17, 4.6)], I, 10)
    box(0, -4.2, 5.1, 15.8, 5.6, 0.5, I)
    box(0, -4.2, 5.6, 16.4, 6.2, 0.12, I)
    for i in range(52):
        box((i + 0.5) * 0.3 - 7.8, -7.1, 5.72, 0.035, 0.035, 0.75, I)
    box(0, -7.1, 6.45, 15.8, 0.06, 0.06, I)
    for s in (-1, 1):
        lathe(s * 3.2, -7, 5.8, [(0.25, 0), (0.45, 0.45), (0.42, 0.55)], I, 12)
        dome(s * 3.2, -7, 6.3, 0.62, 0.6, "roof_flower", 9, 3)
    bm = bmesh.new()
    rows = [[bm.verts.new((2.5 * math.cos(t) * (1 if y > -9.4 else math.cos(e)), y - 1.6 * math.sin(e), 3.3 + 1.9 * math.sin(t) * math.cos(e))) for t in (math.pi * i / 14 for i in range(15))]
            for y, e in ((-6.8, 0), (-9.3, 0), (-9.5, 0.35), (-9.5, 0.8), (-9.5, 1.2), (-9.5, 1.5))]
    for a, b in zip(rows, rows[1:]):
        for i in range(14):
            bm.faces.new((a[i], b[i], b[i + 1], a[i + 1])).smooth = True
    for face in list(bm.faces):
        bm.faces.new([bm.verts.new(v.co) for v in reversed(face.verts)])  # underside
    new_object(bm, I)
    for s in (-1, 1):
        lathe(s * 2.45, -9.6, 0, [(0.05, 0), (0.05, 3.35)], "lit_betonlight", 8)

    # Garden: hedges, stone wall with railing, iron gate towers, globe lamps on scrolls.
    gy = -14
    for s in (-1, 1):
        for i in range(5):
            dome(s * (9 + i * 3), -10.5 + (i % 2), 0, 0.9, 1.15, "roof_hedge", 10, 4)
        box(s * 15, -12.6, 0, 12, 0.7, 0.35, "roof_flower")
        box(s * 15.6, gy, 0, 12.6, 0.55, 0.95, "lit_basalt")
        box(s * 15.6, gy, 0.95, 12.9, 0.75, 0.16, "lit_basaltlight", 0.04)
        for i in range(48):
            box(s * (9.6 + i * 0.255), gy, 1.1, 0.035, 0.035, 1.75 + 0.12 * (i % 2), I)
        for z in (1.3, 2.55):
            box(s * 15.6, gy, z, 12.4, 0.05, 0.06, I)
        for u in (9, 22.2):
            box(s * u, gy, 0, 1.1, 1.1, 3, "lit_basalt", 0.04)
            box(s * u, gy, 3, 1.4, 1.4, 0.3, "lit_basaltlight", 0.06)
            lathe(s * u, gy, 3.3, [(0.16, 0), (0.05, 0.3), (0.04, 1.2)], I, 8)
            dome(s * u, gy, 4.75, 0.34, 0.34, "glass_globe", 14, 5)
            lathe(s * u, gy, 4.41, [(0.03, 0), (0.25, 0.1), (0.34, 0.34)], "glass_globe", 14)
        # Open ironwork tower beside the gate.
        for ox in (-0.5, 0.5):
            for oy in (-0.5, 0.5):
                box(s * 3.7 + ox, gy + oy, 0, 0.14, 0.14, 3.8, I)
        for z in (0, 0.9, 1.8, 2.7, 3.7):
            box(s * 3.7, gy, z, 1.2, 1.2, 0.12, I)
        for i in range(4):
            for q in (-0.3, 0, 0.3):
                box(s * 3.7 + q, gy - 0.5, i * 0.9 + 0.1, 0.04, 0.04, 0.8, I)
                box(s * 3.7 + 0.5 * s * -1, gy + q, i * 0.9 + 0.1, 0.04, 0.04, 0.8, I)
        lathe(s * 3.7, gy, 3.8, [(0.75, 0), (0.7, 0.15), (0.3, 0.35), (0.42, 0.7), (0.5, 0.95), (0.45, 1.05)], I, 14)
        # Triple lamps on the plaza.
        lathe(s * 8, -24, 0, [(0.28, 0), (0.28, 0.35), (0.13, 0.7), (0.08, 1.2), (0.06, 4)], I, 10)
        for t in around(3, math.pi / 2):
            lathe(s * 8 + 0.55 * math.cos(t), -24 + 0.55 * math.sin(t), 3.95, [(0.05, 0), (0.2, 0.1), (0.28, 0.35), (0.22, 0.6), (0.05, 0.72)], "glass_globe", 10)
        box(s * 8, -24, 3.9, 1.1, 0.05, 0.06, I)

    # Star fountain on Plaza Juan Mora Fernandez.
    fy = -41
    lathe(0, fy, 0, [(4.9, 0), (4.9, 0.55), (5.05, 0.62), (4.35, 0.68)], "lit_kerbstone", 40)
    lathe(0, fy, 0.69, [(4.3, 0), (4.3, 0.02)], "roof_water", 40)
    for i, (rr, h) in enumerate(((3.5, 0.95), (2.8, 1.2), (2.1, 1.45), (1.4, 1.75), (0.85, 2))):
        star = [((rr if q % 2 == 0 else rr * 0.72) * math.cos(t), (rr if q % 2 == 0 else rr * 0.72) * math.sin(t)) for q, t in enumerate(around(16, i * 0.2))]
        prism(star, h, "lit_mosaic" if i % 2 else "lit_mosaictan", lambda x, y, o: (x, fy + y, o), 0.03)

    # Roofs: foyer, auditorium dome with lantern, stage house.
    box(0, 11, 13.1, w - 1, 21, 0.5, "sheet_red")
    hip_roof(0, 11, 13.5, w - 1, 21, 3.4, "sheet_red")
    box(0, 36, 13, w - 5, 29, 2.8, M)
    box(0, 36, 15.7, w - 4.2, 29.8, 0.35, L, 0.05)
    bm = bmesh.new()
    rows = [[bm.verts.new((13.2 * math.cos(e) * math.cos(t), 36 + 13.8 * math.cos(e) * math.sin(t), 16 + 5.2 * math.sin(e))) for t in around(40)] for e in (math.pi / 2 * i / 9 * 0.97 for i in range(10))]
    for a, b in zip(rows, rows[1:]):
        for i in range(40):
            bm.faces.new((a[i], a[(i + 1) % 40], b[(i + 1) % 40], b[i])).smooth = True
    bm.faces.new(rows[-1])
    new_object(bm, "roof_red")
    lathe(0, 36, 21, [(1.6, 0), (1.6, 1.3), (1.9, 1.4), (1.9, 1.6)], L, 18)
    dome(0, 36, 22.6, 1.8, 1.1, "roof_red", 18, 5)
    box(0, 61, 13, w - 6, 19, 7, M)
    for z, out in ((14, 0.15), (19.6, 0.5)):
        box(0, 61, z, w - 6 + out * 2, 19 + out * 2, 0.4, L, 0.05)
    hip_roof(0, 61, 20, w - 4.6, 20.4, 3.2, "sheet_red")
    export("teatro")


if __name__ == "__main__":
    for build in (teatro, catedral, templo, quiosco, museo, metalico, correos, melico, aurola, tse, asamblea, antigua, banco):
        build()
