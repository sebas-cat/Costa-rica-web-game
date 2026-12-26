"""Builds public/data/city.json from real map data. Rerun only to refresh the map:

  pip install -r scripts/requirements.txt && python scripts/build_city.py

Buildings, streets, parks: Overture Maps (OpenStreetMap contributors, ODbL).
Horizon: AWS Terrain Tiles. Raw downloads are cached in .cache/ (delete to refetch).
Output frame: metres, x = east, y = TRUE north, origin inside Plaza de la Cultura.
"""
import io, json, math, os, random, re, sys, urllib.request, zlib
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

import numpy as np
import shapely
import shapely.affinity
from shapely.affinity import affine_transform, rotate
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box, shape
from shapely.geometry.polygon import orient
from shapely.ops import linemerge, unary_union

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"
RELEASE = "2026-12-16.0"
LAT0, LON0 = 9.9333, -84.0770
KX, KY = 109690, 110610  # metres per degree at this latitude; also in src/geo.ts
CENTRO = (-84.0890, 9.9215, -84.0580, 9.9420)  # takes in Amon-Otoya, Escalante and the Liceo de Costa Rica
OESTE = (-84.1125, 9.9290, -84.0890, 9.9420)  # Paseo Colon and La Sabana

# Carriageway widths (m). Façade-to-façade medians measured from this data:
# residential 11.8, tertiary 12.6, trunk 21.9, pedestrian 17.3.
ROAD_W = {"trunk": 14, "secondary": 10, "tertiary": 8.5, "residential": 7.5, "service": 4}
PED_W = {"pedestrian": 14, "footway": 2.5, "steps": 2.5}
SIDEWALK = 2.5
CORE = box(-900, -930, 2050, 850).union(box(-3850, -430, -900, 800))  # where streets get cars, crossings and poles
CARS = {"trunk", "secondary", "tertiary", "residential"}


def fetch(tag, bbox, theme, kind):
    path = CACHE / f"{tag}_{kind}.json"
    if path.exists():
        return json.loads(path.read_text())
    import pyarrow.compute as pc, pyarrow.dataset as ds, pyarrow.fs as pafs
    proxy = urlparse(os.environ.get("HTTPS_PROXY", ""))
    opts = {"scheme": proxy.scheme, "host": proxy.hostname, "port": proxy.port} if proxy.hostname else None
    s3 = pafs.S3FileSystem(anonymous=True, region="us-west-2", proxy_options=opts)
    b = lambda k: pc.field("bbox", k)
    w, s, e, n = bbox
    rows = ds.dataset(f"overturemaps-us-west-2/release/{RELEASE}/theme={theme}/type={kind}", filesystem=s3).to_table(
        filter=(b("xmin") < e) & (b("xmax") > w) & (b("ymin") < n) & (b("ymax") > s)).to_pylist()
    for r in rows:
        r["geometry"] = json.loads(shapely.to_geojson(shapely.from_wkb(r["geometry"])))
    path.write_text(json.dumps(rows, default=str, ensure_ascii=False))
    return rows


def local(r):
    g = affine_transform(shape(r["geometry"]), [KX, 0, 0, KY, -LON0 * KX, -LAT0 * KY])
    return g if g.is_valid or g.geom_type not in ("Polygon", "MultiPolygon") else g.buffer(0)


def name(r):
    return (r.get("names") or {}).get("primary") or ""


def polys(g):
    """Geometry -> [[outer, hole...]...], rings as flat decimetre ints, outer CCW, unclosed."""
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area < 4:
            continue
        p = orient(p.simplify(0.15), 1)
        out.append([[round(v * 10) for xy in ring.coords[:-1] for v in xy] for ring in (p.exterior, *p.interiors)])
    return out


def height(r, area):
    if r["height"]:
        return r["height"]
    floors = r["num_floors"]
    if floors:
        return floors * 3.3 + 1
    if r["class"] in ("roof", "parking"):
        return 3.5
    # shortcut: untagged heights are guessed from footprint size, replace when surveyed heights exist
    pick = zlib.crc32(r["id"].encode()) % 3
    floors = 1 + pick // 2 if area < 150 else 1 + pick if area < 700 else 2 + pick
    return floors * 3.5 + 0.5


def dem(zoom, x0, y0, n):
    """n x n block of AWS terrain tiles as metres above sea level, cached."""
    path = CACHE / f"dem_{zoom}_{x0}_{y0}_{n}.npy"
    if path.exists():
        return np.load(path)
    from PIL import Image

    def get(ij):
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{zoom}/{x0 + ij[0]}/{y0 + ij[1]}.png"
        a = np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(url).read())).convert("RGB")).astype(float)
        return ij, a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768

    H = np.zeros((n * 256, n * 256))
    with ThreadPoolExecutor(12) as ex:
        for (i, j), a in ex.map(get, [(i, j) for i in range(n) for j in range(n)]):
            H[j * 256:j * 256 + 256, i * 256:i * 256 + 256] = a
    np.save(path, H)
    return H


def tile(zoom, lat, lon):
    n = 2 ** zoom
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def terrain(marks_geo):
    """Ground height on a 50 m grid, in decimetres relative to the origin.

    The source sees rooftops as ground, so it is smoothed. Landmark sites are levelled (models have flat bases)
    and the outer 400 m fades to 60 m below the centre, about the level of the valley around it.
    """
    step, x0, y0, nx, ny = 50, -4600, -2000, 145, 81
    tx, ty = (int(v) for v in tile(14, LAT0 + 2000 / KY, LON0 - 4600 / KX))
    H = dem(14, tx, ty, 6)

    def raw(e, n):
        x, y = tile(14, LAT0 + n / KY, LON0 + e / KX)
        return H[min(max(int((y - ty) * 256), 0), 1535), min(max(int((x - tx) * 256), 0), 1535)]

    h = np.array([[raw(x0 + i * step, y0 + j * step) for i in range(nx)] for j in range(ny)])
    kernel = np.exp(-0.5 * (np.arange(-6, 7) / 2.0) ** 2)
    kernel /= kernel.sum()
    for axis in (0, 1):
        h = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 6, "edge"), kernel, "valid"), axis, h)
    h -= h[int(-y0 / step), int(-x0 / step)]
    groups = [["teatro", "plaza-mora", "plaza-cultura", "museo-oro"], ["catedral", "parque-central", "melico"], ["mercado"], ["templo", "aurola", "metalico", "espana"],
              ["museo-nacional"], ["correos"], ["monumento"], ["estadio"], ["francia-banca"]]
    nodes = [(j, i, Point(x0 + i * step, y0 + j * step)) for j in range(ny) for i in range(nx)]
    flat = []
    for ids in groups:
        site = unary_union([marks_geo[i] for i in ids])
        near = [(j, i, p.distance(site)) for j, i, p in nodes if abs(p.x - site.centroid.x) < 500 and abs(p.y - site.centroid.y) < 500]
        near = [n for n in near if n[2] < 140]
        flat.append((near, np.mean([h[j, i] for j, i, d in near if d < 72])))
    out, weight = np.zeros_like(h), np.zeros_like(h)
    for near, level in flat:
        for j, i, d in near:
            w = 1e4 if d < 72 else 1 / (d - 71) - 1 / 69  # 72 m covers every cell the site touches
            out[j, i] += w * level
            weight[j, i] += w
    h = (h * 0.05 + out) / (0.05 + weight)
    # The museum's level ends at the plaza's upper edge; the plaza steps down from there.
    for n, level in ((0, DEMOCRACIA_FOOT), (-50, DEMOCRACIA_FOOT), (-100, DEMOCRACIA_FOOT), (-150, -2)):
        h[(n - y0) // step, (500 - x0) // step] = level
    for j in range(ny):
        for i in range(nx):
            h[j, i] = -60 + (h[j, i] + 60) * min(1, min(i, j, nx - 1 - i, ny - 1 - j) / 8)
    return {"x0": x0, "y0": y0, "step": step, "nx": nx, "ny": ny, "h": [round(v * 10) for v in h.ravel()]}


# Plaza de la Democracia, laid out from the National Museum's panorama photo. Metres relative to the origin, like the terrain.
DEMOCRACIA = Polygon([(498, -4), (493, -98), (552, -103), (553, -4)])
DEMOCRACIA_FOOT, DEMOCRACIA_TOP = -2.6, 0.4


def democracia():
    """Flat pieces covering the plaza without overlaps: [kind, level in metres, polygon]."""
    foot, top = DEMOCRACIA_FOOT, DEMOCRACIA_TOP
    far = 200
    pieces = []

    def lay(kind, level, shape):
        shape = shape.intersection(DEMOCRACIA)
        for p in pieces:
            p[2] = p[2].difference(shape)
        pieces.append([kind, level, shape])

    lay("pave", foot - 0.33, DEMOCRACIA)
    lay("pave", foot - 0.17, Polygon([(498.6, 0), (493.6, -98), (560, -110), (560, 0)]))
    lay("pave", foot, Polygon([(499.2, 0), (494.2, -98), (560, -110), (560, 0)]))
    # Three flights of six steps, turning southeast at their southern end.
    rise = (top - foot) / 18
    for k in range(18):
        x = 517.5 + (0, 7.5, 15)[k // 6] + k % 6 * 0.9
        c = 0.788 * 517.5 - 0.616 * 66 + x - 517.5
        slope = lambda n: (c - 0.616 * n) / 0.788
        bend = (c - 0.788 * x) / 0.616
        lay("pave", foot + rise * (k + 1), Polygon([(x, -43), (x, bend), (slope(-far), -far), (900, -far), (900, -43)]))
    # Amphitheatre round the stage, its tiers running on to the west as stepped platforms.
    cx, cy, stage = 530, -28, foot + rise * 4
    for k in range(4):
        lay("pave", foot + rise * (k + 1), Polygon([(517.6 + k * 0.45, -39), (517.6 + k * 0.45, 0), (560, 0), (560, -39)]))
    lay("brick", stage, Point(cx, cy).buffer(4.7))
    for k in range(7):
        r = 10 + k * 1.25
        inner = unary_union([Point(cx, cy).buffer(r, 24), box(400, -far, cx, cy + r), Polygon([(cx, cy), (cx + far, cy - far * 0.5), (cx + far, -far), (cx, -far)])])
        lay("pave", stage + (top - stage) * (k + 1) / 7, box(508.6 + 3.6 * k, -far, 560, 0).difference(inner))
    lay("pave", top, box(549, -43, 560, 0))
    # Planted beds, the play area, and the bed carrying the glass sphere.
    lay("bed", stage + 0.35, Polygon([(504, -31), (517, -35.5), (541, -36.5), (544, -43), (513, -43), (504, -38)]))
    lay("gravel", foot + 0.02, Polygon([(505, -79), (521, -80), (528, -90), (530, -96), (507, -94)]))
    lay("bed", foot + 0.9, Polygon([(534, -92), (552, -88), (552, -103), (535, -101)]))
    lay("bed", top + 0.02, Point(547, -81).buffer(5.6, 6))
    return [[kind, level, p] for kind, level, shape in pieces for p in getattr(shape, "geoms", [shape]) if p.geom_type == "Polygon" and p.area > 0.05]


def horizon():
    """Real skyline: highest elevation angle (deg) every 2 degrees of azimuth, in two distance bands."""
    path = CACHE / "horizon.json"
    if path.exists():
        return json.loads(path.read_text())
    x0, y0 = (int(v) - 3 for v in tile(11, LAT0, LON0))
    H = dem(11, x0, y0, 7)

    def elev(e, nn):
        x, y = tile(11, LAT0 + nn / KY, LON0 + e / KX)
        return H[int((y - y0) * 256), int((x - x0) * 256)]

    h0, out = elev(0, 0), {}
    for band, lo, hi in (("near", 5000, 13000), ("far", 13000, 45000)):
        out[band] = [round(max(math.degrees(math.atan2(
            elev(d * math.sin(math.radians(a)), d * math.cos(math.radians(a))) - h0 - d * d / 14e6, d))
            for d in range(lo, hi, 120)), 2) for a in range(0, 360, 2)]
    path.write_text(json.dumps(out))
    return out


def street_labels(named):
    out = []
    for text, lines in named.items():
        merged = linemerge(MultiLineString(lines)) if len(lines) > 1 else lines[0]
        for line in getattr(merged, "geoms", [merged]):
            if line.length < 60:
                continue
            count = max(1, round(line.length / 230))
            for i in range(count):
                d = line.length * (i + 0.5) / count
                p, a, b = line.interpolate(d), line.interpolate(d - 5), line.interpolate(d + 5)
                ang = math.degrees(math.atan2(b.y - a.y, b.x - a.x))
                ang = (ang + 90) % 180 - 90  # keep text upright when north is up
                out.append([text, round(p.x), round(p.y), round(ang, 1)])
    return out


def lamps(lines):
    """Alternating sides of the Avenida Central boulevard, one every 20 m."""
    out = []
    merged = linemerge(MultiLineString(lines))
    for line in getattr(merged, "geoms", [merged]):
        for i in range(int(line.length // 20) + 1):
            p, q = line.interpolate(i * 20), line.interpolate(min(i * 20 + 1, line.length))
            if p.distance(q) < 0.5:
                continue
            side = 4.5 if i % 2 else -4.5
            out.append([round(p.x - (q.y - p.y) * side, 1), round(p.y + (q.x - p.x) * side, 1)])
    return out


def tangent(line, d):
    a, b = line.interpolate(max(d - 1, 0)), line.interpolate(min(d + 1, line.length))
    n = a.distance(b)
    return (b.x - a.x) / n, (b.y - a.y) / n


def one_way(r):
    return any(a["access_type"] == "denied" and (a.get("when") or {}).get("heading") == "backward" for a in r["access_restrictions"] or [])


def street_furniture(segments, solid, paved, boulevard, signal_points, beds):
    """Objects along the mapped streets. Traffic lights stand at mapped junctions; everything else is placed by rule, so INVENTED."""
    rng = random.Random(1719)
    width = lambda r: ROAD_W.get(r["class"]) or PED_W[r["class"]]
    joins = defaultdict(list)
    for g, r in segments:
        for c in r["connectors"] if r["class"] in CARS or r["class"] == "pedestrian" else []:
            joins[c["connector_id"]].append(r)
    tree = shapely.STRtree(solid)
    blocked = lambda q, r: len(tree.query(q.buffer(r), predicate="intersects")) > 0
    turn = lambda x, y: round(math.degrees(math.atan2(y, x)), 1)
    dashes, zebras, cars, street_lamps, walk_lamps = [], [], [], [], []
    core = CORE
    for g, r in segments:
        w = width(r) if r["class"] in ROAD_W or r["class"] in PED_W else 0
        if r["class"] in CARS:
            nodes = []
            for c in r["connectors"]:
                others = [o for o in joins[c["connector_id"]] if o["id"] != r["id"] and (name(o) != name(r) or not name(r))]
                if others:
                    nodes.append((c["at"] * g.length, max(map(width, others)) / 2))
            for at, half in nodes:
                for d in (at - half - 2.6, at + half + 2.6):
                    if 2 < d < g.length - 2:
                        p, (tx, ty) = g.interpolate(d), tangent(g, d)
                        if core.contains(p) and all(math.hypot(p.x - z[0], p.y - z[1]) > 7 for z in zebras):
                            zebras.append([round(p.x, 1), round(p.y, 1), round(math.degrees(math.atan2(ty, tx)), 1), w])
            if r["class"] != "residential":
                for d in range(4, int(g.length), 8):
                    if all(abs(d - at) > half + 6 for at, half in nodes):
                        p, (tx, ty) = g.interpolate(d), tangent(g, d)
                        for off in (-3.5, 0, 3.5) if r["class"] == "trunk" else (0,):
                            dashes.append([round(p.x - ty * off, 1), round(p.y + tx * off, 1), round(math.degrees(math.atan2(ty, tx)), 1),
                                           int(off == 0 and not one_way(r))])
            if r["class"] in ("residential", "tertiary"):
                side = rng.choice((-1, 1)) * (w / 2 - 1.1)
                for d in range(6, int(g.length) - 4, 6):
                    p, (tx, ty) = g.interpolate(d), tangent(g, d)
                    q = Point(p.x - ty * side, p.y + tx * side)
                    if rng.random() < 0.42 and core.contains(q) and all(abs(d - at) > half + 9 for at, half in nodes) and not blocked(q, 2):
                        cars.append([round(q.x, 1), round(q.y, 1), turn(tx, ty) + (180 if side > 0 else 0)])
        gap, side = (32, w / 2 + 1) if r["class"] in CARS else (40, w / 2 + 0.6) if r["class"] in PED_W else (0, 0)
        if not gap or name(r).startswith("Avenida Central"):
            continue
        for i, d in enumerate(range(8, int(g.length), gap)):
            p, (tx, ty) = g.interpolate(d), tangent(g, d)
            s = side if i % 2 else -side
            q = Point(p.x - ty * s, p.y + tx * s)
            if paved.contains(q) or blocked(q, 0.6) or any(math.hypot(q.x - x, q.y - y) < 8 for x, y in boulevard):
                continue
            spot = [round(q.x, 1), round(q.y, 1)]
            if r["class"] in CARS:
                street_lamps.append([*spot, turn(p.x - q.x, p.y - q.y)])
            else:
                walk_lamps.append(spot)

    # Traffic lights: the map marks a point on the roadway, the pole goes on the nearest clear kerb.
    roads = [(g, width(r)) for g, r in segments if r["class"] in CARS]
    index = shapely.STRtree([g for g, _ in roads])
    signals = []
    for s in signal_points:
        g, w = roads[index.nearest(s)]
        at = g.project(s)
        for along, side in ((a, b) for a in (0, -7, 7, -10, 10, -13, 13) for b in (w / 2 + 0.7, -w / 2 - 0.7)):
            d = at + along
            if not 0 <= d <= g.length:
                continue
            p, (tx, ty) = g.interpolate(d), tangent(g, d)
            q = Point(p.x - ty * side, p.y + tx * side)
            if not paved.contains(q) and not blocked(q, 0.4) and all(math.hypot(q.x - x, q.y - y) > 5 for x, y, _ in signals):
                signals.append([round(q.x, 1), round(q.y, 1), turn(p.x - q.x, p.y - q.y)])
                break

    # Benches face the path around the two parks whose beds are laid out.
    benches = []
    for bed in getattr(beds, "geoms", [beds]):
        edge = bed.exterior
        for d in range(6, int(edge.length), 16):
            p, (tx, ty) = edge.interpolate(d), tangent(edge, d)
            q = min((Point(p.x + ty * k, p.y - tx * k) for k in (0.7, -0.7)), key=lambda c: bed.contains(c))
            if blocked(q, 1):
                continue
            benches.append([round(q.x, 1), round(q.y, 1), turn(q.x - p.x, q.y - p.y)])
    return {"dashes": dashes, "zebras": zebras, "cars": cars, "signals": signals, "benches": benches,
            "streetLamps": street_lamps, "lamps": boulevard + walk_lamps}


def kerb_lines(segments, zebras, ped):
    """Edges of the carriageways as open lines with the road on their left, split into yellow (near junctions) and plain."""
    cars = [(g, ROAD_W[r["class"]], r) for g, r in segments if r["class"] in CARS]
    seen = defaultdict(int)
    for _, _, r in cars:
        for c in r["connectors"]:
            seen[c["connector_id"]] += 1
    road = unary_union([g.buffer(w / 2, quad_segs=3) for g, w, _ in cars])
    edges = [LineString(ring.coords) for p in getattr(road, "geoms", [road]) for q in [orient(p, 1)] for ring in (q.exterior, *q.interiors)]
    gaps = [rotate(box(x - 1.7, y - w, x + 1.7, y + w), a) for x, y, a, w in zebras]
    gaps += [g.buffer(2.2) for g, r in segments if r["class"] == "service"]
    openings = unary_union([*gaps, ped])
    junctions = unary_union([g.interpolate(c["at"], normalized=True).buffer(16) for g, _, r in cars for c in r["connectors"] if seen[c["connector_id"]] > 2]
                            + [g.buffer(8) for g, _, r in cars if zlib.crc32(r["id"].encode()) % 3 == 0])
    out = {"yellow": [], "plain": []}
    for e in edges:
        e = e.simplify(0.08).difference(openings)
        for key, part in (("yellow", e.intersection(junctions)), ("plain", e.difference(junctions))):
            out[key] += [[round(v * 10) for xy in line.coords for v in xy] for line in getattr(part, "geoms", [part]) if line.geom_type == "LineString" and line.length > 0.5]
    return out


def rails(segments_all):
    """Railway track: ballast areas, and both rails as open lines."""
    # The bridge over Calle 17 and its banks are modelled, so the track stops there.
    bridge = Point(701.6, 251).buffer(16)
    lines = [p for g, r in segments_all if r["subtype"] == "rail" for p in getattr(g.difference(bridge), "geoms", [g.difference(bridge)]) if p.length > 4]
    pairs = [side for g in lines for side in (g.parallel_offset(0.55, "left"), g.parallel_offset(0.55, "right"))]
    flat = [p for s in pairs for p in getattr(s, "geoms", [s]) if not p.is_empty]
    return polys(unary_union([g.buffer(1.5) for g in lines])), [[round(v * 10) for xy in p.simplify(0.05).coords for v in xy] for p in flat]


def utility_poles(segments, solid, paved):
    """Runs of power poles along one side of smaller streets, 32 m apart. INVENTED."""
    tree, core, runs = shapely.STRtree(solid), CORE, []
    for g, r in segments:
        if r["class"] not in ("residential", "tertiary") or g.length < 60 or (zlib.crc32(r["id"].encode()) % 5 > 2 and not name(r).startswith("Calle 21")):
            continue
        side, run = ROAD_W[r["class"]] / 2 + 0.6, []
        for d in [*range(16, int(g.length), 32), None]:
            q = None
            if d is not None:
                p, (tx, ty) = g.interpolate(d), tangent(g, d)
                q = Point(p.x + ty * side, p.y - tx * side)
                if paved.contains(q) or len(tree.query(q.buffer(0.3), predicate="intersects")) or not core.contains(q):
                    q = None
            if q:
                run.append([round(q.x, 1), round(q.y, 1)])
            else:
                if len(run) > 1:
                    runs.append(run)
                run = []
    return runs


def smooth(points, rounds=3):
    """Chaikin corner cutting."""
    for _ in range(rounds):
        cut = [q for a, b in zip(points, points[1:]) for q in ((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))]
        points = [points[0], *cut, points[-1]]
    return points


# Parque España traced by eye from the owner's aerial photo. (u, v): 0-1 from the west and north edges.
ESPANA_PATHS = [
    [(0, 0), (0.2, 0.2)], [(0.2, 0.25), (0.15, 0.5), (0.2, 0.7), (0.15, 0.9)], [(0.25, 0.25), (0.45, 0.36), (0.6, 0.47), (0.8, 0.42), (1, 0.52)],
    [(0.55, 0.42), (0.48, 0.6), (0.56, 0.8), (0.5, 1)], [(0.5, 0), (0.52, 0.15), (0.46, 0.38)], [(0.17, 0.62), (0.35, 0.58), (0.5, 0.64)], [(0.6, 0.45), (0.78, 0.65), (0.8, 1)]]


def park_beds(marks_geo, footways):
    """Planted beds. Parque Nacional follows its mapped paths plus four INVENTED diagonals. Parque Central (four beds round the quiosco) is INVENTED; Parque España is traced from a photo."""
    park, c = marks_geo["parque-central"], marks_geo["quiosco"].centroid
    cross = [rotate(box(c.x - 5, c.y - 70, c.x + 5, c.y + 70), a, origin=c) for a in (-5.5, 84.5)]
    central = park.buffer(-9).difference(unary_union([*cross, c.buffer(17)])).buffer(-2).buffer(2)
    espana = marks_geo["espana"]
    nw, sw, se, ne = np.array([(330.7, 349.3), (323.2, 253.6), (396.5, 250.9), (401.3, 332.3)])
    at = lambda u, v: tuple((nw * (1 - u) + ne * u) * (1 - v) + (sw * (1 - u) + se * u) * v)
    paths = [LineString(smooth([at(*p) for p in path])).buffer(2.4) for path in ESPANA_PATHS]
    square, corner = Point(at(0.2, 0.22)), Point(at(0.14, 0.92))
    beds = espana.buffer(-2.5).difference(unary_union([*paths, square.buffer(12), corner.buffer(9)])).buffer(-2).buffer(3.5).buffer(-1.5)
    island = shapely.affinity.scale(square.buffer(1), 4.6, 3.2)
    nacional, monument = marks_geo["parque-nacional"], marks_geo["monumento"].centroid
    walks = [g.buffer(2.5) for g in footways if g.intersects(nacional)]
    walks += [LineString([monument, end]).buffer(2.2) for end in ((583, 208), (582, 117), (768, 96), (775, 172))]
    lawns = nacional.buffer(-2.5).difference(unary_union([*walks, monument.buffer(16)])).buffer(-1.5).buffer(1.5)
    francia, middle = marks_geo["francia"], marks_geo["francia-banca"].centroid
    ways = [LineString([middle, end]).buffer(2) for end in ((1222, 142), (1249, 106), (1293, 137), (1260, 175), (1236, 121), (1277, 156))]
    rounds = francia.buffer(-2.2).difference(unary_union([*ways, middle.buffer(10)])).buffer(-1).buffer(1)
    hedges = rounds.buffer(-0.5).difference(rounds.buffer(-1.4))
    palms = [(1106, 364), (1111, 334), (1116, 364), (1152, 353), (1166, 309)]  # around Santa Teresita, from photos
    return unary_union([central, beds, island, lawns, rounds]), [*palms, at(0.3, 0.95), at(0.06, 0.88)], hedges


def trees(geo, marks_geo, landmarks, road, paved, buildings, beds, palms, clear):
    """Mapped trees and tree rows, plus INVENTED ones filling parks, where the map has none."""
    rng = random.Random(506)
    pts = [g for g, r in geo["land"] if r["class"] == "tree"]
    for g, r in geo["land"]:
        if r["class"] == "tree_row":
            pts += [g.interpolate(d) for d in range(0, int(g.length) + 1, 8)]
    # Street widths are estimates, so some mapped trees land on the asphalt: move those just past the kerb.
    edge = road.boundary
    for i, p in enumerate(pts):
        if road.contains(p):
            q = edge.interpolate(edge.project(p))
            d = p.distance(q) or 1
            pts[i] = Point(q.x + (q.x - p.x) / d * 1.2, q.y + (q.y - p.y) / d * 1.2)
    parks = [g for g, r in geo["land_use"] if r["class"] == "park" and not name(r).startswith("Plaza") and "Sabana" not in name(r)]
    parks += [p for g, r in geo["land"] if r["class"] == "wood" for p in getattr(g, "geoms", [g]) if CORE.intersects(p)]
    keep_out = unary_union([paved.buffer(2), *[g.buffer(4) for g in buildings],
                            *[LineString([lm["eye"], marks_geo[lm["id"]].centroid.coords[0]]).buffer(6) for lm in landmarks if lm.get("height") and "eye" in lm],
                            *[Point(lm["eye"]).buffer(6) for lm in landmarks if "eye" in lm],
                            marks_geo["parque-central"].difference(beds), *[marks_geo[i].difference(beds) for i in ("espana", "parque-nacional", "francia")],
                            marks_geo["templo"].buffer(8)])
    # shortcut: La Sabana maps only part of its woods, so the rest is spread evenly; replace if its woods get mapped.
    parks += [g.difference(marks_geo["estadio"].convex_hull.buffer(8)) for g, r in geo["land_use"] if r["class"] == "park" and name(r) == "Parque Metropolitano La Sabana"]
    keep_out = keep_out.union(clear)
    index = shapely.STRtree(list(keep_out.geoms))
    for park in parks:
        near = unary_union([keep_out.geoms[i] for i in index.query(park)] or [Point()])
        free = park.intersection(CORE).difference(near).buffer(-1.5)
        if free.is_empty:
            continue
        shapely.prepare(free)
        x0, y0, x1, y1 = free.bounds
        dense = any(park.contains(marks_geo[i].centroid) for i in ("espana", "parque-nacional"))  # tall, closed canopy in the photos
        step = 7 if dense else 15 if park.area > 2e5 else 10
        for i in range(int((x1 - x0) // step) + 1):
            for j in range(int((y1 - y0) // step) + 1):
                p = Point(x0 + step * i + rng.uniform(0, 7), y0 + step * j + rng.uniform(0, 7))
                if rng.random() < (0.9 if dense else 0.7) and free.contains(p):
                    pts.append(p)
    pts = [p for p in pts if marks_geo["museo-oro"].distance(p) > 1]
    out = [[round(p.x, 1), round(p.y, 1), round(rng.uniform(12, 19) if marks_geo["espana"].contains(p) or marks_geo["parque-nacional"].contains(p) else rng.uniform(6, 13), 1)] for p in pts]
    out += [[816.9, -12.2, 7.5], [824, -12.9, 7]]  # flowering trees in front of the purple house, from Street View
    # Royal palms seen in the photos of Parque España and the Aurola.
    return {"trees": out, "palms": [[round(x, 1), round(y, 1), h] for (x, y), h in zip([*palms, (126, 292), (150, 290)], (14, 16, 13, 15, 14, 15, 14, 17, 13))]}


def main():
    CACHE.mkdir(exist_ok=True)
    kinds = {"building": "buildings", "segment": "transportation", "land_use": "base", "land": "base", "infrastructure": "base", "water": "base"}
    jobs = [(tag, bbox, theme, kind) for kind, theme in kinds.items() for tag, bbox in (("centro", CENTRO), ("oeste", OESTE))]
    with ThreadPoolExecutor(6) as ex:
        found = list(ex.map(lambda a: fetch(*a), jobs))
    # The two areas share an edge, so keep each object once.
    raw = {kind: list({r["id"]: r for (_, _, _, k), rows in zip(jobs, found) if k == kind for r in rows}.values()) for kind in kinds}
    area = lambda b: box((b[0] - LON0) * KX, (b[1] - LAT0) * KY, (b[2] - LON0) * KX, (b[3] - LAT0) * KY)
    clip = area(CENTRO).union(area(OESTE))
    geo = {k: [(local(r), r) for r in rows] for k, rows in raw.items()}

    # The map marks all of Avenida Central's east end as pedestrian; the owner's photos show traffic from Calle 19 on.
    split = []
    for g, r in geo["segment"]:
        if r["class"] == "pedestrian" and name(r).startswith("Avenida Central") and g.bounds[2] > 800:
            for part, cls in ((g.intersection(box(-5000, -5000, 775, 5000)), "pedestrian"), (g.intersection(box(775, -5000, 5000, 5000)), "residential")):
                nodes = [(part.project(g.interpolate(c["at"], normalized=True)), g.interpolate(c["at"], normalized=True), c) for c in r["connectors"]]
                split.append((part, {**r, "id": r["id"] + cls, "class": cls,
                                     "connectors": [{**c, "at": d / part.length} for d, p, c in nodes if part.distance(p) < 0.5]}))
        else:
            split.append((g, r))
    geo["segment"] = split
    landmarks = json.loads((ROOT / "src/data/landmarks.json").read_text())
    marks, marks_geo, taken = {}, {}, set()
    for lm in landmarks:
        if "rect" in lm:
            (x, y), (w, h) = lm["rect"]["center"], lm["rect"]["size"]
            g = rotate(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), -lm["rect"]["bearing"])
        elif "match" in lm:
            m = lm["match"]
            if m["type"] == "row":  # several neighbouring buildings modelled as one
                row = [max(((g, r) for g, r in geo["building"] if g.contains(Point(p))), key=lambda h: h[0].area) for p in m["at"]]
                taken.update(r["id"] for _, r in row)
                marks[lm["id"]], marks_geo[lm["id"]] = [q for g, _ in row for q in polys(g)], unary_union([g for g, _ in row])
                continue
            hits = [(g, r) for g, r in geo[m["type"]] if (name(r) == m["name"] if "name" in m else g.contains(Point(m["at"])))]
            if not hits:
                sys.exit(f"landmark not found in map data: {lm['id']}")
            g, r = max(hits, key=lambda h: h[0].area)
            taken.add(r["id"])
        else:
            continue
        marks[lm["id"]], marks_geo[lm["id"]] = polys(g), g

    apron = marks_geo["plaza-democracia"].difference(DEMOCRACIA)
    marks["plaza-democracia"], marks_geo["plaza-democracia"] = polys(DEMOCRACIA), DEMOCRACIA
    parks = [g for g, r in geo["land_use"] if r["class"] in ("park", "garden", "grass") and r["id"] not in taken]
    plazas = [g for g, r in geo["land_use"] if r["class"] == "plaza" and r["id"] not in taken]
    # Aerial-image detectors mistake paving, statues and buses for roofs, so ML-only footprints lose to mapped open space and streets.
    open_space = unary_union([g for g, r in geo["land_use"] if r["class"] in ("park", "plaza", "garden")]
                             + [g.buffer(2) for g, r in geo["segment"] if r["class"] in ROAD_W and r["class"] != "service" or r["class"] == "pedestrian"])
    of = lambda kind, *classes: unary_union([g.intersection(clip) for g, r in geo[kind] if r["class"] in classes and g.geom_type.endswith("Polygon")] or [Point()])
    lake = of("water", "lake")
    buildings, solid, stats, looks = [], [], defaultdict(int), {}
    painted = json.loads((ROOT / "src/data/looks.json").read_text())
    for g, r in geo["building"]:
        ml = r["sources"][0]["dataset"] != "OpenStreetMap"
        if r["id"] in taken or marks_geo["aros"].contains(g.centroid) or (r["level"] or 0) < 0 or (ml and g.intersection(open_space).area > g.area * 0.3):
            stats["dropped"] += r["id"] not in taken
            continue
        stats["tagged height" if r["height"] or r["num_floors"] else "estimated height"] += 1
        solid.append(g)
        look = next((k for k in painted if g.contains(Point(k["at"]))), None)
        if look:
            looks[len(buildings)] = {k: v for k, v in look.items() if k in ("wall", "roof", "dado", "fascia")}
        buildings += [[round((look["height"] if look else height(r, g.area)) * 10), *p] for p in polys(g)]

    road, walk, ped, named, central = [], [], [apron], defaultdict(list), []
    for g, r in geo["segment"]:
        if r["subtype"] != "road":
            continue
        g = g.intersection(clip)
        if g.is_empty:
            continue
        parts = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "LineString"]
        cls = r["class"]
        if cls in PED_W:
            ped.append(g.buffer(PED_W[cls] / 2))
        else:
            w = ROAD_W.get(cls, 6)
            road.append(g.buffer(w / 2))
            if cls != "service":
                walk.append(g.buffer(w / 2 + SIDEWALK))
        m = re.match(r"(Avenida|Calle|Paseo|Diagonal|Transversal) (\w+)", name(r))
        if m:
            named[("Av. " if m[1] == "Avenida" else "C. " if m[1] == "Calle" else m[1] + " ") + m[2]] += parts
        if cls == "pedestrian" and name(r).startswith("Avenida Central"):
            central += parts

    paved, (beds, palms, hedges) = unary_union(road + ped), park_beds(marks_geo, [g for g, r in geo["segment"] if r["class"] == "footway"])
    solid += [marks_geo[lm["id"]] for lm in landmarks if lm.get("height") and lm["id"] in marks_geo]
    segments = [(g, r) for g, r in geo["segment"] if r["subtype"] == "road" and g.length > 4]
    signal_points = [g for g, r in geo["infrastructure"] if r["class"] == "traffic_signals"]
    if len(looks) != len(painted):
        sys.exit(f"only {len(looks)} of {len(painted)} painted buildings found")
    ballast, rail_lines = rails([(g.intersection(clip), r) for g, r in geo["segment"] if r["subtype"] == "rail" and g.intersection(clip).geom_type == "LineString"])
    street = street_furniture(segments, solid, paved, lamps(central), signal_points, beds)
    tracks = unary_union([g for g, r in geo["segment"] if r["subtype"] == "rail"])
    street["cars"] = [c for c in street["cars"] if tracks.distance(Point(c[:2])) > 7]
    # Pale slabs with red joints along Paseo de las Damas, wide by the library, from photos.
    damas = [g for g, r in geo["segment"] if r["subtype"] == "road" and name(r).startswith("Avenida 3 Jenaro") and 330 < g.centroid.x < 900]
    slabs = unary_union([g.buffer(8.6) for g in damas] + [g.buffer(13, single_sided=True) if g.coords[0][0] < g.coords[-1][0] else g.buffer(-13, single_sided=True) for g in damas if 570 < g.centroid.x < 700])
    slabs = slabs.difference(unary_union([*road, *ped, marks_geo["parque-nacional"], marks_geo["espana"], marks_geo["plaza-tse"]]))
    # Paseo de los Estudiantes, from photos: ochre centre with a drain, grey borders, terracotta sides; blue and green cycle path across the plaza.
    paseo = [g for g, r in geo["segment"] if r["class"] == "pedestrian" and "Paseo de los Estudiantes" in name(r)][0]
    cycle = LineString([(122, -153), (184, -161), (190, -178), (204, -189), (221, -194), (234, -191), (327, -202)])
    bands = {"pavers": unary_union([g for g, r in geo["land_use"] if name(r) in ("Plaza de las Artes", "Plazoleta La Soledad")] + [Polygon([(227, -133), (247, -136), (253, -192), (218, -194)])]),
             "bandred": paseo.buffer(6.4), "bandgrey": paseo.buffer(3.9), "bandochre": paseo.buffer(3.1).difference(paseo.buffer(0.35)), "drain": paseo.buffer(0.17),
             "bikeedge": cycle.buffer(1.7).difference(cycle.buffer(1.2)), "bike": cycle.buffer(1.2)}
    # Trees, benches and lamps along it. Their spacing is INVENTED.
    paseo_trees, walls = [], shapely.STRtree(solid)
    for k, d in enumerate(range(16, int(paseo.length) - 230, 9)):
        p, (tx, ty) = paseo.interpolate(d), tangent(paseo, d)
        side = 4.4 if k % 2 else -4.4
        q = Point(p.x - ty * side, p.y + tx * side)
        if -205 < q.y < -128 or unary_union(road).distance(q) < 5 or len(walls.query(q.buffer(0.8), predicate="intersects")):
            continue
        if k % 6 in (0, 1):
            street["streetLamps"].append([round(q.x, 1), round(q.y, 1), round(math.degrees(math.atan2(p.y - q.y, p.x - q.x)), 1)])
        elif k % 6 in (2, 3):
            paseo_trees.append([round(q.x, 1), round(q.y, 1), 4.8 + k % 4 * 0.5])
        else:
            street["benches"].append([round(q.x, 1), round(q.y, 1), round(math.degrees(math.atan2(p.y - q.y, p.x - q.x)), 1)])
    # Mapped hydrants, plus two seen in photos.
    hydrants = [[round(g.x, 1), round(g.y, 1)] for g, r in geo["infrastructure"] if r["class"] == "fire_hydrant" and g.geom_type == "Point"] + [[865.6, 67.6], [797.5, 170.5]]
    city = {
        "hydrants": hydrants,
        "ground": {"damas": polys(slabs), **{k: polys(g) for k, g in bands.items()}, "sidewalk": polys(unary_union(walk)), "park": polys(unary_union(parks)), "plaza": polys(unary_union(plazas)),
                   "pedestrian": polys(unary_union(ped)), "road": polys(unary_union(road)), "beds": polys(beds), "rail": ballast,
                   "water": polys(lake), "pitch": polys(of("land_use", "pitch").difference(lake)), "track": polys(of("land_use", "track")), "hedges": polys(hedges), "kerbs": polys(beds.difference(beds.buffer(-0.45)))},
        "buildings": buildings, "landmarks": marks, "streets": street_labels(named), 
        **street, "curbs": kerb_lines(segments, street["zebras"], unary_union(ped)), "poles": utility_poles(segments, solid, paved), "looks": looks, "rails": rail_lines,
        **trees(geo, marks_geo, landmarks, unary_union(road), paved, solid, beds, palms, unary_union([lake, of("land_use", "pitch", "track", "plaza")]).buffer(3)), "horizon": horizon(), "terrain": terrain(marks_geo)}
    city["trees"] += paseo_trees + [[199, -157, 15], [193, -146, 9], [196, -186, 7], [189, -180, 6]]  # the plaza's big guanacaste and its neighbours
    city["trees"] += [[266, -71.5, 6.5], [273.5, -72.4, 7], [284.5, -73.6, 7.5]]  # north side of Avenida 2, from a photo
    # Plaza de la Democracia: only keep trees and lamps where the terraces meet the terrain they stand on. Added trees follow the photo.
    terraces = democracia()
    city["terraces"] = [[kind, round(level * 100), *ring] for kind, level, p in terraces for ring in polys(p)]
    city["trees"] = [t for t in city["trees"] if not DEMOCRACIA.contains(Point(t[:2]))] + [
        [524, -38.5, 11], [531.5, -40.5, 9], [514, -37, 7], [541, -95, 9], [548.5, -95.5, 10], [517, 0.5, 11], [530, 1.5, 12], [543.5, 1, 12]]
    slope = lambda x: DEMOCRACIA_FOOT + (DEMOCRACIA_TOP - DEMOCRACIA_FOOT) * (x - 500) / 50
    level = lambda q: next((v for _, v, p in terraces if p.contains(Point(q))), None)
    city["lamps"] = [q for q in city["lamps"] + [[502, -50], [501, -74], [532, -58], [547, -60], [548, -24], [548, -10]]
                     if level(q) is None or abs(level(q) - slope(q[0])) < 0.25]
    out = ROOT / "public/data/city.json"
    out.write_text(json.dumps(city, separators=(",", ":"), ensure_ascii=False))
    print(dict(stats), {k: len(v) for k, v in city.items()}, f"{out.stat().st_size / 1e6:.2f} MB")

    print("\n| Landmark | x (east) | z (south) | Size E-W x N-S (m) | Lat, Lon |\n|---|---|---|---|---|")
    for lm in landmarks:
        if lm["id"] in marks:
            pts = np.array(marks[lm["id"]][0][0]).reshape(-1, 2) / 10
            (x0, y0), (x1, y1) = pts.min(0), pts.max(0)
            x, y, size = (x0 + x1) / 2, (y0 + y1) / 2, f"{x1 - x0:.0f} x {y1 - y0:.0f}"
        else:
            (x, y), size = lm["at"], "label only"
        print(f"| {lm['name']} | {x:.0f} | {-y:.0f} | {size} | {LAT0 + y / KY:.5f}, {LON0 + x / KX:.5f} |")


if __name__ == "__main__":
    main()
