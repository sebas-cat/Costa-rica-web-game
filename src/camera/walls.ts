import type { City, Landmark, Ring } from '../geo.ts';
import { Terrain } from '../world/terrain.ts';

const CELL = 40;
const BODY = 0.4; // metres from the walker's centre to a wall
// Open structures the walker may enter: canopies, colonnades, gates and steps.
const OPEN = ['primavera', 'templo', 'barrio-chino', 'cenac-portal', 'calle17', 'anden', 'aros', 'plaza-artes', 'esfera'];

type Wall = [number, number, number, number];
type Point = [number, number];

/** Building outlines as wall segments, for walking. Works in metres, [east, north]. */
export class Walls {
  private cells = new Map<string, Wall[]>();
  /** The sunken forecourt of the Museo del Oro: corner, unit vector west from Calle 5, unit vector along it, sizes. */
  private pit?: { origin: Point; inward: Point; length: number; width: number; depth: number };

  private terraces: City['terraces'];
  private terrain: Terrain;

  constructor(city: City, landmarks: Landmark[]) {
    this.terraces = city.terraces;
    this.terrain = new Terrain(city.terrain);
    for (const [, ...rings] of city.buildings) rings.forEach((r) => this.ring(r));
    for (const l of landmarks) {
      const polys = city.landmarks[l.id];
      if (!polys || OPEN.includes(l.id)) continue;
      if (l.height) polys.flat().forEach((r) => this.ring(r));
      if (l.depth) this.sink(polys[0][0], l.depth);
    }
  }

  /** Moves from a to b, sliding along walls. */
  walk(a: Point, b: Point): Point {
    const steps = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.25)); // shorter than BODY, so no wall is skipped
    const p: Point = [...a];
    for (let i = 0; i < steps; i++) {
      p[0] += (b[0] - a[0]) / steps;
      p[1] += (b[1] - a[1]) / steps;
      // Twice, so a corner between two walls settles.
      for (let k = 0; k < 2; k++) for (const w of this.near(p)) push(p, w);
    }
    return p;
  }

  /** How far the ground drops below the terrain here; negative on terraces above it. */
  drop(e: number, n: number) {
    const terrace = this.terraces.find(([, , outer, ...holes]) => within(outer, e, n) && !holes.some((h) => within(h, e, n)));
    if (terrace) return this.terrain.height(e, n) - terrace[1] / 100;
    if (!this.pit) return 0;
    const { origin, inward, length, width, depth } = this.pit;
    const [x, y] = [e - origin[0], n - origin[1]];
    const into = x * inward[0] + y * inward[1];
    const across = -x * inward[1] + y * inward[0];
    if (into < 0 || into > length || Math.abs(across) > width / 2) return 0;
    return depth * Math.min(into / 11, 1); // the ramp is 11 m long
  }

  private sink(ring: number[], depth: number) {
    const c = [0, 1, 2, 3].map((i): Point => [ring[i * 2] / 10, ring[i * 2 + 1] / 10]).sort((a, b) => a[0] - b[0]);
    const mid = (a: Point, b: Point): Point => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    const [west, east] = [mid(c[0], c[1]), mid(c[2], c[3])];
    const length = Math.hypot(west[0] - east[0], west[1] - east[1]);
    const inward: Point = [(west[0] - east[0]) / length, (west[1] - east[1]) / length];
    this.pit = { origin: east, inward, length, width: Math.hypot(c[2][0] - c[3][0], c[2][1] - c[3][1]), depth };
    // Railings on three sides; the side facing Calle 5 is the way in.
    const [nw, sw] = c[0][1] > c[1][1] ? [c[0], c[1]] : [c[1], c[0]];
    const [ne, se] = c[2][1] > c[3][1] ? [c[2], c[3]] : [c[3], c[2]];
    for (const [a, b] of [[ne, nw], [nw, sw], [sw, se]]) this.add([a[0], a[1], b[0], b[1]]);
  }

  private ring(r: number[]) {
    for (let i = 0; i < r.length; i += 2) {
      const j = (i + 2) % r.length;
      this.add([r[i] / 10, r[i + 1] / 10, r[j] / 10, r[j + 1] / 10]);
    }
  }

  private add(w: Wall) {
    const span = (a: number, b: number) => [Math.floor((Math.min(a, b) - 1) / CELL), Math.floor((Math.max(a, b) + 1) / CELL)];
    const [x0, x1] = span(w[0], w[2]);
    const [y0, y1] = span(w[1], w[3]);
    for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) {
      const key = `${x},${y}`;
      if (!this.cells.has(key)) this.cells.set(key, []);
      this.cells.get(key)!.push(w);
    }
  }

  private near([e, n]: Point) {
    return this.cells.get(`${Math.floor(e / CELL)},${Math.floor(n / CELL)}`) ?? [];
  }
}

function within(r: Ring, e: number, n: number) {
  let inside = false;
  for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) {
    const [x0, y0, x1, y1] = [r[i] / 10, r[i + 1] / 10, r[j] / 10, r[j + 1] / 10];
    if (y0 > n !== y1 > n && e < ((x1 - x0) * (n - y0)) / (y1 - y0) + x0) inside = !inside;
  }
  return inside;
}

function push(p: Point, [x0, y0, x1, y1]: Wall) {
  const [dx, dy] = [x1 - x0, y1 - y0];
  const t = Math.min(Math.max(((p[0] - x0) * dx + (p[1] - y0) * dy) / (dx * dx + dy * dy || 1), 0), 1);
  const [ox, oy] = [p[0] - x0 - dx * t, p[1] - y0 - dy * t];
  const d = Math.hypot(ox, oy);
  if (d >= BODY || d === 0) return;
  p[0] += (ox / d) * (BODY - d);
  p[1] += (oy / d) * (BODY - d);
}
