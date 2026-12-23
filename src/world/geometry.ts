import * as THREE from 'three';
import type { Polygon } from '../geo.ts';
import type { Terrain } from './terrain.ts';

/** How far walls continue below their ground line, so buildings on slopes show no gap. */
const FOOTING = 6;

const points = (ring: number[]) => {
  const out: THREE.Vector2[] = [];
  for (let i = 0; i < ring.length; i += 2) out.push(new THREE.Vector2(ring[i] / 10, ring[i + 1] / 10));
  return out;
};

/** Collects ground areas and extruded footprints into one geometry (one draw call). */
export class PolyBuilder {
  private pos: number[] = [];
  private normal: number[] = [];
  private color: number[] = [];
  /** (metres along the wall, height above ground); height is -1 on roofs. Drives the window grid. */
  private wall: number[] = [];
  private index: number[] = [];
  private terrain: Terrain;

  constructor(terrain: Terrain) {
    this.terrain = terrain;
  }

  /** Area lying on the terrain. */
  ground(poly: Polygon, c: THREE.Color) {
    const [outer, ...holes] = poly.map(points);
    const all = [outer, ...holes].flat();
    for (const t of THREE.ShapeUtils.triangulateShape(outer, holes)) this.drape(t.map((i) => [all[i].x, all[i].y]), c);
  }

  /** Convex, counter-clockwise polygon in metres, lying on the terrain. */
  drape(poly: [number, number][], c: THREE.Color) {
    for (const piece of this.terrain.split(poly)) {
      const base = this.pos.length / 3;
      for (const [e, n] of piece) {
        const [ne, nn, up] = this.terrain.normal(e, n);
        this.vertex(e, this.terrain.height(e, n), n, ne, up, nn, c, 0, -1);
      }
      for (let i = 2; i < piece.length; i++) this.index.push(base, base + i - 1, base + i);
    }
  }

  /** Walls plus roof. `seed` shifts the window pattern so neighbours differ. */
  extrude(poly: Polygon, height: number, c: THREE.Color, seed: number, roof = c) {
    const rings = poly.map(points);
    const [outer, ...holes] = rings;
    const mid = outer.reduce((a, p) => a.add(p), new THREE.Vector2()).divideScalar(outer.length);
    const floor = this.terrain.height(mid.x, mid.y);

    const base = this.pos.length / 3;
    for (const p of rings.flat()) this.vertex(p.x, floor + height, p.y, 0, 1, 0, roof, 0, -1);
    for (const t of THREE.ShapeUtils.triangulateShape(outer, holes)) this.index.push(...t.map((i) => base + i));

    for (const ring of rings) {
      let along = seed;
      ring.forEach((a, i) => {
        const b = ring[(i + 1) % ring.length];
        const len = a.distanceTo(b);
        if (len === 0) return;
        const nx = (b.y - a.y) / len, ny = (a.x - b.x) / len;
        const v = this.pos.length / 3;
        for (const [p, h, s] of [[a, -FOOTING, along], [b, -FOOTING, along + len], [b, height, along + len], [a, height, along]] as const)
          this.vertex(p.x, floor + h, p.y, nx, 0, ny, c, s, h);
        this.index.push(v, v + 1, v + 2, v, v + 2, v + 3);
        along += len;
      });
    }
  }

  build() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.normal, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.color, 3));
    g.setAttribute('wall', new THREE.Float32BufferAttribute(this.wall, 2));
    g.setIndex(this.index);
    return g;
  }

  private vertex(x: number, y: number, north: number, nx: number, ny: number, nn: number, c: THREE.Color, s: number, h: number) {
    this.pos.push(x, y, -north);
    this.normal.push(nx, ny, -nn);
    this.color.push(c.r, c.g, c.b);
    this.wall.push(s, h);
  }
}
