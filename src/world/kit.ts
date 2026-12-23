import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

/** 'lit' takes floodlight at night, 'roof' stays dark, 'glass' glows from inside. */
type Finish = 'lit' | 'roof' | 'glass';

/**
 * Assembles a landmark from simple parts into one geometry.
 * Local frame: facing the main facade, +x is right, +y up, +z toward the viewer. y arguments are the part's base.
 */
export class Kit {
  private parts: THREE.BufferGeometry[] = [];

  add(geo: THREE.BufferGeometry, color: number, finish: Finish = 'lit') {
    const g = geo.index ? geo.toNonIndexed() : geo;
    g.deleteAttribute('uv');
    const pos = g.attributes.position;
    const c = new THREE.Color(color);
    const colors = new Float32Array(pos.count * 3);
    const wall = new Float32Array(pos.count * 2);
    for (let i = 0; i < pos.count; i++) {
      c.toArray(colors, i * 3);
      wall[i * 2] = finish === 'glass' ? -1 : 0;
      wall[i * 2 + 1] = finish === 'roof' ? -1 : Math.max(pos.getY(i), 0);
    }
    g.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    g.setAttribute('wall', new THREE.BufferAttribute(wall, 2));
    this.parts.push(g);
  }

  box(x: number, y: number, z: number, w: number, h: number, d: number, color: number, finish?: Finish) {
    this.add(new THREE.BoxGeometry(w, h, d).translate(x, y + h / 2, z), color, finish);
  }

  cylinder(x: number, y: number, z: number, r: number, h: number, color: number, finish?: Finish, rTop = r, sides = 16) {
    this.add(new THREE.CylinderGeometry(rTop, r, h, sides).translate(x, y + h / 2, z), color, finish);
  }

  /** Column with a square base and capital. */
  column(x: number, y: number, z: number, r: number, h: number, color: number) {
    this.box(x, y, z, r * 2.6, r * 0.7, r * 2.6, color);
    this.cylinder(x, y, z, r, h, color, 'lit', r * 0.85, 12);
    this.box(x, y + h - r * 0.9, z, r * 2.6, r * 0.9, r * 2.6, color);
  }

  dome(x: number, y: number, z: number, rx: number, h: number, rz: number, color: number, finish?: Finish) {
    this.add(new THREE.SphereGeometry(1, 28, 10, 0, Math.PI * 2, 0, Math.PI / 2).scale(rx, h, rz).translate(x, y, z), color, finish);
  }

  /** Triangular prism with its ridge along z: a gable roof or a pediment. */
  gable(x: number, y: number, z: number, w: number, h: number, d: number, color: number, finish?: Finish) {
    const s = new THREE.Shape([new THREE.Vector2(-w / 2, 0), new THREE.Vector2(w / 2, 0), new THREE.Vector2(0, h)]);
    this.add(new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }).translate(x, y, z - d / 2), color, finish);
  }

  /** Wall panel in the xy plane with round-headed openings centred at `at`. */
  arcade(x: number, y: number, z: number, w: number, h: number, d: number, at: number[], openW: number, openH: number, color: number) {
    // One outline that dips into each opening, since openings reach the ground.
    const s = new THREE.Shape();
    s.moveTo(-w / 2, 0);
    for (const c of at) {
      s.lineTo(c - openW / 2, 0);
      s.lineTo(c - openW / 2, openH - openW / 2);
      s.absarc(c, openH - openW / 2, openW / 2, Math.PI, 0, true);
      s.lineTo(c + openW / 2, 0);
    }
    s.lineTo(w / 2, 0);
    s.lineTo(w / 2, h);
    s.lineTo(-w / 2, h);
    this.add(new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false, curveSegments: 10 }).translate(x, y, z - d / 2), color);
  }

  /** Window or door on a wall facing `turn` radians from +z, with an optional triangular or arched head. */
  opening(x: number, y: number, z: number, w: number, h: number, turn: number, head: 'triangle' | 'arch' | 'plain', trim: number) {
    const put = (g: THREE.BufferGeometry, color: number, finish?: Finish) => this.add(g.rotateY(turn).translate(x, y, z), color, finish);
    const s = new THREE.Shape();
    s.moveTo(-w / 2, 0);
    s.lineTo(w / 2, 0);
    if (head === 'arch') {
      s.lineTo(w / 2, h - w / 2);
      s.absarc(0, h - w / 2, w / 2, 0, Math.PI, false);
    } else {
      s.lineTo(w / 2, h);
      s.lineTo(-w / 2, h);
    }
    put(new THREE.ExtrudeGeometry(s, { depth: 0.12, bevelEnabled: false, curveSegments: 8 }), 0x3b3f45, 'glass');
    for (const side of [-1, 1]) put(new THREE.BoxGeometry(0.25, h, 0.35).translate((side * (w + 0.25)) / 2, h / 2, 0.1), trim);
    put(new THREE.BoxGeometry(w + 0.9, 0.25, 0.55).translate(0, -0.12, 0.15), trim);
    if (head === 'arch') return;
    put(new THREE.BoxGeometry(w + 0.9, 0.3, 0.55).translate(0, h + 0.15, 0.15), trim);
    if (head === 'triangle') {
      const t = new THREE.Shape([new THREE.Vector2(-w / 2 - 0.45, 0), new THREE.Vector2(w / 2 + 0.45, 0), new THREE.Vector2(0, 0.8)]);
      put(new THREE.ExtrudeGeometry(t, { depth: 0.4, bevelEnabled: false }).translate(0, h + 0.3, 0), trim);
    }
  }

  balustrade(x: number, y: number, z: number, length: number, alongZ: boolean, color: number) {
    const rail = (yy: number, h: number) => this.box(x, yy, z, alongZ ? 0.4 : length, h, alongZ ? length : 0.4, color);
    rail(y, 0.2);
    rail(y + 0.85, 0.2);
    const n = Math.round(length / 0.8);
    for (let i = 0; i <= n; i++) {
      const o = (i / n - 0.5) * (length - 0.3);
      this.box(x + (alongZ ? 0 : o), y + 0.2, z + (alongZ ? o : 0), 0.22, 0.65, 0.22, color);
    }
  }

  statue(x: number, y: number, z: number, h: number, color: number) {
    this.box(x, y, z, h * 0.4, h * 0.25, h * 0.4, color);
    this.cylinder(x, y + h * 0.25, z, h * 0.16, h * 0.58, color, 'lit', h * 0.09, 8);
    this.add(new THREE.SphereGeometry(h * 0.075, 8, 6).translate(x, y + h * 0.9, z), color);
  }

  build() {
    return mergeGeometries(this.parts)!;
  }
}
