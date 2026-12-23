import type { City } from '../geo.ts';

type Point = [number, number];

/**
 * Ground height as flat triangles on a square grid. Everything on the ground is cut along the same
 * triangles (see `split`), so roads and plazas lie exactly on the surface.
 */
export class Terrain {
  readonly grid: City['terrain'];

  constructor(grid: City['terrain']) {
    this.grid = grid;
  }

  /** Height in metres at a map position; the level of the grid's edge outside it. */
  height(e: number, n: number) {
    const { x0, y0, step, nx, ny } = this.grid;
    const x = (e - x0) / step, y = (n - y0) / step;
    if (!(x >= 0 && y >= 0 && x <= nx - 1 && y <= ny - 1)) return this.node(0, 0);
    const i = Math.min(Math.floor(x), nx - 2), j = Math.min(Math.floor(y), ny - 2);
    const u = x - i, v = y - j;
    const a = this.node(i, j), d = this.node(i + 1, j + 1);
    return u >= v
      ? a + (this.node(i + 1, j) - a) * u + (d - this.node(i + 1, j)) * v
      : a + (d - this.node(i, j + 1)) * u + (this.node(i, j + 1) - a) * v;
  }

  node(i: number, j: number) {
    return this.grid.h[j * this.grid.nx + i] / 10;
  }

  /** Smooth normal as [east, north, up], for lighting only. */
  normal(e: number, n: number): [number, number, number] {
    const d = this.grid.step;
    const dx = (this.height(e - d, n) - this.height(e + d, n)) / (2 * d);
    const dy = (this.height(e, n - d) - this.height(e, n + d)) / (2 * d);
    const len = Math.hypot(dx, dy, 1);
    return [dx / len, dy / len, 1 / len];
  }

  /** Cuts a convex polygon along the terrain's triangle edges. */
  split(poly: Point[]): Point[][] {
    const { x0, y0, step } = this.grid;
    const families = [(p: Point) => (p[0] - x0) / step, (p: Point) => (p[1] - y0) / step, (p: Point) => (p[0] - x0 - p[1] + y0) / step];
    return families.reduce((pieces, f) => pieces.flatMap((piece) => slabs(piece, f)), [poly]);
  }
}

/** Splits a convex polygon wherever f crosses a whole number. */
function slabs(poly: Point[], f: (p: Point) => number): Point[][] {
  const values = poly.map(f);
  const lo = Math.floor(Math.min(...values) + 1e-6), hi = Math.ceil(Math.max(...values) - 1e-6);
  if (hi - lo <= 1) return [poly];
  const out: Point[][] = [];
  for (let k = lo; k < hi; k++) {
    const piece = clip(clip(poly, (p) => f(p) - k), (p) => k + 1 - f(p));
    if (piece.length > 2) out.push(piece);
  }
  return out;
}

/** Keeps the part of a convex polygon where side(p) >= 0. */
function clip(poly: Point[], side: (p: Point) => number): Point[] {
  const out: Point[] = [];
  poly.forEach((a, i) => {
    const b = poly[(i + 1) % poly.length];
    const sa = side(a), sb = side(b);
    if (sa >= 0) out.push(a);
    if (sa * sb < 0) {
      const t = sa / (sa - sb);
      out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
    }
  });
  return out;
}
