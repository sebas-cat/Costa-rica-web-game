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

  /** Walls plus roof. `seed` shifts the window pattern so neighbours differ. `pitched` puts a gable on four-cornered plans. */
  extrude(poly: Polygon, height: number, c: THREE.Color, seed: number, roof = c, pitched = false) {
    const rings = poly.map(points);
    const [outer, ...holes] = rings;
    const mid = outer.reduce((a, p) => a.add(p), new THREE.Vector2()).divideScalar(outer.length);
    const floor = this.terrain.height(mid.x, mid.y);

    if (pitched && outer.length === 4 && !holes.length) this.gable(outer, floor + height, c, roof);
    else {
      const base = this.pos.length / 3;
      for (const p of rings.flat()) this.vertex(p.x, floor + height, p.y, 0, 1, 0, roof, 0, -1);
      for (const t of THREE.ShapeUtils.triangulateShape(outer, holes)) this.index.push(...t.map((i) => base + i));
    }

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

  /** Low gable with its ridge along the longer side, starting at height y. */
  private gable(plan: THREE.Vector2[], y: number, wall: THREE.Color, roof: THREE.Color) {
    const len = (i: number) => plan[i].distanceTo(plan[(i + 1) % 4]);
    const [p, q, r, s] = len(0) + len(2) >= len(1) + len(3) ? plan : [plan[1], plan[2], plan[3], plan[0]];
    const rise = Math.min(q.distanceTo(r), s.distanceTo(p)) * 0.16;
    const at = (v: THREE.Vector2, h: number) => new THREE.Vector3(v.x, h, v.y);
    const [a, b] = [q.clone().lerp(r, 0.5), s.clone().lerp(p, 0.5)].map((v) => at(v, y + rise));
    const [P, Q, R, S] = [p, q, r, s].map((v) => at(v, y));
    for (const [face, color] of [[[P, Q, a, b], roof], [[R, S, b, a], roof], [[Q, R, a], wall], [[S, P, b], wall]] as const) {
      // Points are (east, up, north), a left-handed frame, so the cross product is taken in reverse.
      const n = new THREE.Vector3().crossVectors(face[2].clone().sub(face[0]), face[1].clone().sub(face[0])).normalize();
      const base = this.pos.length / 3;
      for (const v of face) this.vertex(v.x, v.y, v.z, n.x, n.y, n.z, color, 0, -1);
      for (let i = 2; i < face.length; i++) this.index.push(base, base + i - 1, base + i);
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
