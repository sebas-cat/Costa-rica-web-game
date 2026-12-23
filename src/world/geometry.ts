import * as THREE from 'three';
import type { Polygon } from '../geo.ts';

const points = (ring: number[]) => {
  const out: THREE.Vector2[] = [];
  for (let i = 0; i < ring.length; i += 2) out.push(new THREE.Vector2(ring[i] / 10, ring[i + 1] / 10));
  return out;
};

/** Collects flat areas and extruded footprints into one geometry (one draw call). */
export class PolyBuilder {
  private pos: number[] = [];
  private normal: number[] = [];
  private color: number[] = [];
  /** (metres along the wall, height); height is -1 on roofs. Drives the window grid. */
  private wall: number[] = [];
  private index: number[] = [];

  /** Upward-facing polygon at height y. */
  flat(poly: Polygon, y: number, c: THREE.Color) {
    const [outer, ...holes] = poly.map(points);
    const base = this.pos.length / 3;
    for (const p of [outer, ...holes].flat()) this.vertex(p.x, y, p.y, 0, 1, 0, c, 0, -1);
    for (const [a, b, d] of THREE.ShapeUtils.triangulateShape(outer, holes)) this.index.push(base + a, base + b, base + d);
  }

  /** Walls plus roof. `seed` shifts the window pattern so neighbours differ. */
  extrude(poly: Polygon, height: number, c: THREE.Color, seed: number, roof = c) {
    this.flat(poly, height, roof);
    for (const ring of poly.map(points)) {
      let along = seed;
      ring.forEach((a, i) => {
        const b = ring[(i + 1) % ring.length];
        const len = a.distanceTo(b);
        if (len === 0) return;
        const nx = (b.y - a.y) / len, ny = (a.x - b.x) / len;
        const v = this.pos.length / 3;
        for (const [p, h, s] of [[a, 0, along], [b, 0, along + len], [b, height, along + len], [a, height, along]] as const)
          this.vertex(p.x, h, p.y, nx, 0, ny, c, s, h);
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
