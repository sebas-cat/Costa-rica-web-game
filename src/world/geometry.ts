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

interface ExtrudeOptions {
  /** Shifts the window pattern so neighbours differ. */
  seed?: number;
  roof?: THREE.Color;
  /** Put a gable with eaves on four-cornered plans. */
  pitched?: boolean;
  /** 0 = blank walls with simple windows, 0-1 = the building's own mix of shops, doors, paint and wear. */
  style?: number;
  /** Fixed colours for the painted base or the sign band. */
  dado?: string;
  fascia?: string;
}

/** Collects ground areas and extruded footprints into one geometry (one draw call). */
export class PolyBuilder {
  private pos: number[] = [];
  private normal: number[] = [];
  private color: number[] = [];
  /** (metres along the wall, height above ground); height is -1 on roofs. Drives the window grid. */
  private wall: number[] = [];
  private style: number[] = [];
  private accent: number[] = [];
  private current: [number, number, number, number, number] = [0, 0, 0, 0, 0];
  private index: number[] = [];
  private terrain: Terrain;
  private plain: boolean;

  /** `plain` leaves out the facade data that only buildings use. */
  constructor(terrain: Terrain, plain = false) {
    this.terrain = terrain;
    this.plain = plain;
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

  /** Raised stone edge along a line that has the road on its left. */
  kerb(line: number[], c: THREE.Color, w = 0.24) {
    const h = 0.13;
    const pts = points(line);
    for (let i = 1; i < pts.length; i++) {
      const [a, b] = [pts[i - 1], pts[i]];
      const len = a.distanceTo(b);
      const [nx, ny] = [(b.y - a.y) / len, (a.x - b.x) / len]; // to the right, away from the road
      const steps = Math.ceil(len / 14);
      for (let s = 0; s < steps; s++) {
        const [p, q] = [a.clone().lerp(b, s / steps), a.clone().lerp(b, (s + 1) / steps)];
        const [hp, hq] = [this.terrain.height(p.x, p.y), this.terrain.height(q.x, q.y)];
        const v = this.pos.length / 3;
        for (const [t, o, y, n, up] of [[p, 0, hp - 0.05, -1, 0], [q, 0, hq - 0.05, -1, 0], [q, 0, hq + h, -1, 0], [p, 0, hp + h, -1, 0],
          [p, 0, hp + h, 0, 1], [q, 0, hq + h, 0, 1], [q, w, hq + h, 0, 1], [p, w, hp + h, 0, 1]] as const)
          this.vertex(t.x + nx * o, y, t.y + ny * o, nx * n, up, ny * n, c, 0, -1);
        // The road side is on the left, so its face winds the other way from the top.
        this.index.push(v, v + 2, v + 1, v, v + 3, v + 2, v + 4, v + 6, v + 5, v + 4, v + 7, v + 6);
      }
    }
  }

  /** Walls plus roof. */
  extrude(poly: Polygon, height: number, c: THREE.Color, { seed = 0, roof = c, pitched = false, style = 0, dado, fascia }: ExtrudeOptions = {}) {
    const accent = new THREE.Color(fascia ?? dado ?? 0);
    this.current = [style, accent.r, accent.g, accent.b, fascia ? 1 : dado ? 0.5 : 0];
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
    this.current = [0, 0, 0, 0, 0];
  }

  /** Low gable with its ridge along the longer side, starting at height y. */
  private gable(plan: THREE.Vector2[], y: number, wall: THREE.Color, roof: THREE.Color) {
    const len = (i: number) => plan[i].distanceTo(plan[(i + 1) % 4]);
    const [p, q, r, s] = len(0) + len(2) >= len(1) + len(3) ? plan : [plan[1], plan[2], plan[3], plan[0]];
    const half = (q.distanceTo(r) + s.distanceTo(p)) / 4;
    const slope = 0.32;
    const [m, k] = [q.clone().lerp(r, 0.5), s.clone().lerp(p, 0.5)];
    const along = m.clone().sub(k).normalize();
    // Points are (east, up, north), a left-handed frame, so cross products are taken in reverse.
    const face = (vs: THREE.Vector3[], color: THREE.Color, ribbed: boolean) => {
      const n = new THREE.Vector3().crossVectors(vs[2].clone().sub(vs[0]), vs[1].clone().sub(vs[0])).normalize();
      const base = this.pos.length / 3;
      for (const v of vs) this.vertex(v.x, v.y, v.z, n.x, n.y, n.z, color, ribbed ? 100 + (v.x - k.x) * along.x + (v.z - k.y) * along.y : 0, color === wall ? 3.6 : -1);
      for (let i = 2; i < vs.length; i++) this.index.push(base, base + i - 1, base + i);
    };
    const at = (v: THREE.Vector2, h: number) => new THREE.Vector3(v.x, h, v.y);
    face([at(q, y), at(r, y), at(m, y + half * slope)], wall, false);
    face([at(s, y), at(p, y), at(k, y + half * slope)], wall, false);

    // The sheet overhangs the walls; its underside shows from the street.
    const [over, end] = [0.55, 0.35];
    const eave = (v: THREE.Vector2, mid: THREE.Vector2, dir: number) => {
      const out = v.clone().sub(mid).normalize();
      return at(v.clone().addScaledVector(out, over).addScaledVector(along, dir * end), y - over * slope + 0.06);
    };
    const ridge = (v: THREE.Vector2, dir: number) => at(v.clone().addScaledVector(along, dir * end), y + half * slope + 0.06);
    const under = new THREE.Color(0xcfcabd);
    for (const sheet of [[eave(p, k, -1), eave(q, m, 1), ridge(m, 1), ridge(k, -1)], [eave(r, m, 1), eave(s, k, -1), ridge(k, -1), ridge(m, 1)]]) {
      face(sheet, roof, true);
      face([...sheet].reverse(), under, false);
    }
  }

  build() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.normal, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.color, 3));
    g.setIndex(this.index);
    if (this.plain) return g;
    g.setAttribute('wall', new THREE.Float32BufferAttribute(this.wall, 2));
    g.setAttribute('style', new THREE.Float32BufferAttribute(this.style, 1));
    g.setAttribute('accent', new THREE.Float32BufferAttribute(this.accent, 4));
    return g;
  }

  private vertex(x: number, y: number, north: number, nx: number, ny: number, nn: number, c: THREE.Color, s: number, h: number) {
    this.pos.push(x, y, -north);
    this.normal.push(nx, ny, -nn);
    this.color.push(c.r, c.g, c.b);
    if (this.plain) return;
    this.wall.push(s, h);
    this.style.push(this.current[0]);
    this.accent.push(...this.current.slice(1));
  }
}
