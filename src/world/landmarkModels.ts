import * as THREE from 'three';
import { Kit } from './kit.ts';
import { createSign } from './sign.ts';
import type { Terrain } from './terrain.ts';

interface Model {
  /** Left and right ends of the main facade seen from outside, or the centre twice for round models. [east, north] */
  facade: [[number, number], [number, number]];
  /** Extrude the mapped footprint to this height under the model. */
  base?: number;
  /** Roof colour of that base. */
  roof?: number;
  /** Left out for models made in Blender. */
  build?: (k: Kit, width: number, depth: number) => THREE.Object3D[] | void;
}

const range = (n: number, step: number) => Array.from({ length: n }, (_, i) => (i - (n - 1) / 2) * step);

const STONE = 0xe6d3ad, STONE_TRIM = 0xf3e8d0, RED_ROOF = 0xa63f33, WHITE = 0xece7db, WHITE_TRIM = 0xfaf7ef, BRONZE = 0xcfc4ab;

/** Neoclassical, 1897. Facade follows the user's photo: wide central pediment, three arched windows in each bay, canopy, railings. */
function teatro(k: Kit, w: number, d: number) {
  const wall = 13;
  k.box(0, 0, -d / 2, w, wall, d, STONE);
  k.box(0, 0, -d / 2, w + 0.8, 1.1, d + 0.8, STONE_TRIM);
  k.box(0, 6.3, -d / 2, w + 0.7, 0.5, d + 0.7, STONE_TRIM);
  k.box(0, wall - 0.5, -d / 2, w + 1.5, 0.9, d + 1.5, STONE_TRIM);
  k.box(0, wall + 0.4, -d / 2, w + 1.1, 0.35, d + 1.1, RED_ROOF, 'roof');
  // Rusticated ground floor.
  for (const y of [1.9, 2.8, 3.7, 4.6, 5.5]) k.box(0, y, -d / 2, w + 0.16, 0.6, d + 0.16, STONE);

  // Central bay: three tall windows between columns, frieze, pediment.
  k.box(0, 0, 0.6, 16, wall, 1.2, STONE);
  k.box(0, 6.3, 0.9, 16.8, 0.5, 2.4, STONE_TRIM);
  k.balustrade(0, 6.8, 1.8, 15.6, false, STONE_TRIM);
  for (const x of range(3, 4.4)) k.opening(x, 7.3, 1.25, 2.3, 4.2, 0, 'arch', STONE_TRIM);
  for (const x of [-7.3, -6.4, -2.2, 2.2, 6.4, 7.3]) k.column(x, 6.8, 1.55, 0.36, 5.2, STONE_TRIM);
  k.box(0, 12, 1.1, 16.6, 1.5, 2.2, STONE_TRIM);
  k.gable(0, 13.5, 1.1, 17.6, 3.7, 2.2, STONE_TRIM);
  k.gable(0, 13.95, 2.25, 13.2, 2.6, 0.12, STONE);
  k.statue(0, 17, 1.1, 4.4, BRONZE);
  for (const s of [-1, 1]) k.statue(s * 8, 13.9, 1.1, 3.4, BRONZE);
  const frieze = createSign(8, 0.7, 64, (c, cw, ch) => {
    c.fillStyle = '#ece0c6';
    c.fillRect(0, 0, cw, ch);
    c.fillStyle = '#4a4030';
    c.font = '600 32px Georgia, serif';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText('TEATRO NACIONAL', cw / 2, ch / 2, cw - 20);
  });
  frieze.position.set(0, 12.75, 2.22);

  // Entrance: doors behind a columned porch with a dark barrel canopy.
  for (const x of range(3, 4.4)) k.opening(x, 0.6, 1.25, 2.2, 4.4, 0, 'arch', STONE_TRIM);
  k.box(0, 0, 4, 16, 0.4, 6, STONE_TRIM);
  k.box(0, 5.4, 3.6, 15, 0.5, 5, STONE_TRIM);
  for (const x of range(4, 4.6)) k.column(x, 0.4, 5.6, 0.28, 5, STONE_TRIM);
  k.add(new THREE.CylinderGeometry(1.9, 1.9, 4, 20, 1, false, 0, Math.PI).rotateZ(Math.PI / 2).rotateY(Math.PI / 2).scale(1, 0.8, 1).translate(0, 3.1, 8.2), 0x2b2724, 'roof');
  for (const s of [-1, 1]) k.cylinder(s * 1.8, 0, 10.1, 0.08, 3.1, 0x2b2724, 'roof');

  // Side bays: three arched windows over a balustrade, statue niches below.
  for (const s of [-1, 1]) {
    for (const x of range(3, 2.5)) {
      k.opening(s * 12.2 + x, 7.6, 0.05, 1.35, 3.7, 0, 'arch', STONE_TRIM);
      k.opening(s * 12.2 + x, 2, 0.1, 1.2, 3, 0, 'plain', STONE_TRIM);
    }
    for (const x of range(4, 2.5)) k.box(s * 12.2 + x, 6.8, 0.15, 0.45, 5.7, 0.5, STONE_TRIM);
    k.balustrade(s * 12.2, 6.8, 0.7, 7.4, false, STONE_TRIM);
    k.statue(s * 12.2, 0.6, 1.7, 3.2, BRONZE);
  }
  // Long sides: nine windows, two of them arched.
  for (const s of [-1, 1]) range(9, 7.4).forEach((z, i) => {
    const arched = i === 1 || i === 7;
    k.opening(s * (w / 2 + 0.05), 7.6, z - d / 2, 1.8, 3.4, (s * Math.PI) / 2, arched ? 'arch' : 'triangle', STONE_TRIM);
    k.opening(s * (w / 2 + 0.1), 1.7, z - d / 2, 1.8, 3.4, (s * Math.PI) / 2, 'plain', STONE_TRIM);
  });

  // Garden railing with stone piers and an open gate.
  for (const s of [-1, 1]) {
    k.box(s * 12.5, 0, 14, 18, 0.6, 0.5, 0xa58b72);
    k.fence(s * 12.5, 0.6, 14, 18, 1.9);
    for (const x of [3.5, 9.5, 15.5, 21.5]) {
      k.box(s * x, 0, 14, 0.9, 2.8, 0.9, 0xa58b72);
      k.globeLamp(s * x, 2.8, 14, 0.5);
    }
    k.globeLamp(s * 7, 0, 24, 4.2, 3);
  }
  // Star fountain on Plaza Juan Mora Fernández.
  const fz = 41;
  k.add(new THREE.TorusGeometry(4.6, 0.35, 8, 40).rotateX(Math.PI / 2).scale(1, 1.6, 1).translate(0, 0.35, fz), 0xb98f6a);
  k.cylinder(0, 0.05, fz, 4.4, 0.2, 0x4f7f8c, 'roof', 4.4, 32);
  [[3.4, 0.5], [2.6, 0.85], [1.7, 1.2], [0.9, 1.5]].forEach(([r, h], i) => {
    for (const turn of [0, Math.PI / 4]) k.add(new THREE.BoxGeometry(r * 1.42, h, r * 1.42).rotateY(turn + i * 0.3).translate(0, h / 2, fz), i % 2 ? 0x8fa3ae : 0xa99a88);
  });

  k.gable(0, wall + 0.4, -10, w - 3, 3.2, 18, RED_ROOF, 'roof');
  k.box(0, wall, -33, w - 5, 2.6, 28, STONE);
  k.dome(0, wall + 2.6, -33, 13, 5, 13.5, RED_ROOF, 'roof');
  k.cylinder(0, wall + 7.4, -33, 1.5, 1.4, STONE_TRIM);
  k.dome(0, wall + 8.8, -33, 1.7, 1, 1.7, RED_ROOF, 'roof');
  k.box(0, wall, -57, w - 6, 7, 18, STONE);
  k.gable(0, wall + 7, -57, w - 5, 3, 19, RED_ROOF, 'roof');
  return [frieze];
}

/** Neoclassical, 1871: Doric portico between two bell towers, long nave behind. */
function catedral(k: Kit, w: number, d: number) {
  k.box(0, 0, 2.6, w - 10, 0.8, 6.4, WHITE_TRIM);
  for (const x of range(6, 2.9)) k.column(x, 0.8, 4.6, 0.55, 8.6, WHITE_TRIM);
  k.box(0, 9.4, 2.5, w - 9.6, 1.4, 5.8, WHITE_TRIM);
  k.gable(0, 10.8, 2.5, w - 9.6, 3.6, 5.8, WHITE);
  for (const x of range(3, 5)) k.opening(x, 0.8, 0.05, 2.4, 5, 0, 'arch', WHITE_TRIM);

  for (const s of [-1, 1]) {
    const x = s * (w / 2 - 3);
    k.box(x, 0, -2.6, 6.6, 14.5, 6.6, WHITE);
    for (const y of [10, 14.2]) k.box(x, y, -2.6, 7.3, 0.6, 7.3, WHITE_TRIM);
    k.box(x, 14.8, -2.6, 5.4, 6.2, 5.4, WHITE);
    for (const [dx, dz, turn] of [[0, 2.75, 0], [2.75, 0, Math.PI / 2], [-2.75, 0, -Math.PI / 2], [0, -2.75, Math.PI]])
      k.opening(x + dx, 15.6, -2.6 + dz, 1.8, 4.2, turn, 'arch', WHITE_TRIM);
    k.box(x, 21, -2.6, 6.2, 0.6, 6.2, WHITE_TRIM);
    k.dome(x, 21.6, -2.6, 2.7, 3.6, 2.7, RED_ROOF, 'roof');
    k.cylinder(x, 25, -2.6, 0.2, 2.6, WHITE_TRIM);
    k.opening(x, 4, 0.75, 1.6, 4, 0, 'arch', WHITE_TRIM);
  }
  // The mapped footprint is the low aisles (see `base`); this is the raised nave over it.
  k.box(0, 0, -d / 2 - 1, 14, 14, d - 6, WHITE);
  k.gable(0, 14, -d / 2 - 1, 15.4, 4, d - 5, RED_ROOF, 'roof');
  for (const s of [-1, 1]) for (const z of range(9, 7.6)) k.opening(s * 7.05, 11, z - d / 2 - 1, 1.6, 2.4, (s * Math.PI) / 2, 'arch', WHITE_TRIM);
  k.cylinder(0, 14, -58, 5.6, 5, WHITE, 'lit', 5.6, 20);
  k.dome(0, 19, -58, 5.9, 4.6, 5.9, RED_ROOF, 'roof');
}

/** Open round temple, 1920: steps, ring of columns, dome. */
function templo(k: Kit) {
  [7.1, 6.6, 6.1].forEach((r, i) => k.cylinder(0, i * 0.4, 0, r, 0.4, WHITE_TRIM, 'lit', r, 40));
  for (let i = 0; i < 10; i++) {
    const a = ((i + 0.5) / 10) * Math.PI * 2;
    k.column(Math.cos(a) * 5, 1.2, Math.sin(a) * 5, 0.38, 5.6, WHITE_TRIM);
  }
  k.cylinder(0, 6.8, 0, 5.6, 1.1, WHITE, 'lit', 5.6, 40);
  k.cylinder(0, 7.9, 0, 6, 0.35, WHITE_TRIM, 'lit', 6, 40);
  k.dome(0, 8.25, 0, 5, 4.6, 5, WHITE);
}

/** Heavy concrete bandstand: raised drum, leaning supports, wide shell roof. */
function quiosco(k: Kit) {
  const concrete = 0xcfc8bb, pale = 0xe5e0d4;
  k.cylinder(0, 0, 0, 5.9, 2.4, concrete, 'lit', 5.9, 32);
  k.cylinder(0, 2.4, 0, 6.1, 0.3, pale, 'lit', 6.1, 32);
  for (let i = 0; i < 8; i++) {
    const a = ((i + 0.5) / 8) * Math.PI * 2;
    k.add(new THREE.BoxGeometry(1.3, 6, 0.9).rotateZ(0.18).translate(5, 5.4, 0).rotateY(a), pale);
  }
  for (let i = 0; i < 5; i++) k.box(-6.2 - i * 0.4, 0, 0, 0.4, 2.4 - i * 0.48, 4, concrete); // steps
  k.cylinder(0, 8.2, 0, 7.2, 0.6, pale, 'lit', 7.2, 32);
  k.dome(0, 8.8, 0, 6.2, 2.6, 6.2, concrete);
  k.cylinder(0, 11, 0, 1, 1.2, pale);
}

/** Low market block under parallel metal roofs. Canopy, turquoise columns and sign follow the user's photo of the main entrance. */
function mercado(k: Kit, w: number, d: number) {
  const bays = 7, turquoise = 0x58a9b4, maroon = 0x5d3a35;
  const step = (w - 6) / bays;
  range(bays, step).forEach((x, i) => {
    k.box(x, 0, -d / 2, step, 7.4, d - 8, 0xd8c6a4);
    k.gable(x, 7.4, -d / 2, step, 2.6, d - 7, i % 2 ? 0x9a4a3c : 0xb0563f, 'roof');
  });
  // Shops all round under one concrete canopy.
  const stalls = [0xd9822b, 0x3c7d6e, 0xc94f3d, 0xe0b23c, 0x3f6f9e];
  const side = (length: number, turn: number, cx: number, cz: number) => {
    const put = (x: number, y: number, z: number, bw: number, h: number, bd: number, color: number, finish?: 'roof' | 'glass') =>
      k.add(new THREE.BoxGeometry(bw, h, bd).translate(x, y + h / 2, z).rotateY(turn).translate(cx, 0, cz), color, finish);
    put(0, 3.6, 1, length + 5, 0.75, 6, maroon, 'roof');
    const n = Math.floor(length / 5);
    range(n + 1, length / n).forEach((x) => { put(x, 0, 1.6, 0.6, 1.1, 0.6, maroon); put(x, 1.1, 1.6, 0.5, 2.5, 0.5, turquoise); });
    range(n, length / n).forEach((x, i) => {
      put(x, 0.9, 0.1, length / n - 1, 1.8, 0.3, 0x2f3438, 'glass');
      put(x, 0, 0.15, length / n - 1, 0.9, 0.5, 0x8c6a50);
      put(x, 2.75, 0.3, length / n - 0.8, 0.75, 0.3, stalls[i % stalls.length]);
    });
  };
  side(w - 4, 0, 0, 0);
  side(w - 4, Math.PI, 0, -d);
  side(d - 6, Math.PI / 2, w / 2 + 0.5, -d / 2);
  side(d - 6, -Math.PI / 2, -w / 2 - 0.5, -d / 2);

  const x = w / 2 - 12;
  k.box(x, 4.35, 0.6, 15, 3.4, 1, turquoise);
  k.cylinder(x, 7.7, 0.6, 0.05, 3, 0x333333, 'roof');
  k.box(x + 0.75, 9.6, 0.6, 1.5, 0.9, 0.04, 0x2b4a9b, 'roof');
  const board = createSign(14.6, 3.2, 70, (c, cw, ch) => {
    c.fillStyle = '#4fa3ad';
    c.fillRect(0, 0, cw, ch);
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    const colors = ['#d23b2f', '#f0c33c', '#2f6db3', '#f4efe2', '#3d8f4e'];
    const word = (text: string, x0: number, y: number, size: number, color?: string) => {
      c.font = `800 ${size}px system-ui, sans-serif`;
      [...text].forEach((ch2, i) => {
        c.fillStyle = color ?? colors[i % colors.length];
        c.fillText(ch2, x0 + (i - (text.length - 1) / 2) * size * 0.78, y);
      });
    };
    word('BIENVENIDOS', cw / 2, 20, 26);
    word('MERCADO', cw * 0.19, ch * 0.42, 46);
    word('CENTRAL', cw * 0.81, ch * 0.42, 46);
    word('FUNDADO', cw * 0.19, ch * 0.76, 46, '#6b3f2a');
    word('EN 1880', cw * 0.81, ch * 0.76, 46, '#6b3f2a');
    // Painted oxcart wheel.
    const [cx, cy, r] = [cw / 2, ch * 0.62, ch * 0.36];
    for (const [q, n, col] of [[1, 24, '#f4efe2'], [0.95, 24, '#d23b2f'], [0.75, 16, '#f0c33c'], [0.6, 16, '#2f6db3'], [0.4, 8, '#f4efe2'], [0.28, 8, '#d9822b']] as const) {
      c.fillStyle = col;
      for (let i = 0; i < n; i++) {
        const a0 = (i / n) * Math.PI * 2, half = Math.PI / n;
        c.beginPath();
        c.moveTo(cx, cy);
        c.arc(cx, cy, r * q, a0, a0 + (q === 1 ? half * 2 : half));
        c.fill();
      }
    }
  });
  board.position.set(x, 6.05, 1.12);
  const heritage = createSign(12, 0.6, 64, (c, cw, ch) => {
    c.fillStyle = '#5d3a35';
    c.fillRect(0, 0, cw, ch);
    c.fillStyle = '#f0c33c';
    c.font = '800 30px system-ui, sans-serif';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText('PATRIMONIO HISTÓRICO CULTURAL', cw / 2, ch / 2);
  });
  heritage.position.set(x, 3.98, 4.02);
  return [board, heritage];
}

/** Former Cuartel Bellavista, 1917: ochre fortress around a courtyard, crenellated walls and corner towers. */
function museoNacional(k: Kit, w: number, d: number) {
  const ochre = 0xd9a441, trim = 0xe9d3a0;
  const crenels = (cx: number, cz: number, length: number, alongZ: boolean, y: number) => {
    const n = Math.floor(length / 2.2);
    for (const o of range(n, length / n)) k.box(cx + (alongZ ? 0 : o), y, cz + (alongZ ? o : 0), alongZ ? 0.6 : 1.1, 0.9, alongZ ? 1.1 : 0.6, ochre);
  };
  for (const z of [-0.3, -d + 0.3]) crenels(0, z, w - 8, false, 8);
  for (const s of [-1, 1]) crenels(s * (w / 2 - 0.3), -d / 2, d - 8, true, 8);
  for (const sx of [-1, 1]) for (const sz of [0, 1]) {
    const x = sx * (w / 2 - 2), z = sz ? -d + 2 : -2;
    k.box(x, 0, z, 6.4, 11, 6.4, ochre);
    k.box(x, 10.6, z, 7.4, 0.8, 7.4, trim);
    k.box(x, 11.4, z, 7, 0.5, 7, ochre);
    for (const e of [-1, 1]) { crenels(x, z + e * 3.2, 7, false, 11.9); crenels(x + e * 3.2, z, 7, true, 11.9); }
    k.opening(x, 6.6, z + (sz ? -3.25 : 3.25), 0.8, 2.2, sz ? Math.PI : 0, 'arch', trim);
    k.opening(x + sx * 3.25, 6.6, z, 0.8, 2.2, (sx * Math.PI) / 2, 'arch', trim);
  }
  for (const x of range(8, (w - 16) / 14)) k.opening(x, 3.4, 0.05, 1.1, 2.2, 0, 'plain', trim);
  k.box(0, 0, -d / 2, w + 0.6, 1, d + 0.6, 0x9b8566);
}

/** Sunken forecourt, following the user's photo. y = 0 is plaza level; `below` is drawn through the stencil opening. */
export function museoOro(w: number, l: number, depth: number) {
  const concrete = 0xb4aea3, dark = 0x24272a;
  const k = new Kit();
  k.box(0, -depth - 0.2, 0, w, 0.2, l, 0x8f8a80);
  for (const s of [-1, 1]) k.box(s * (w / 2 - 0.15), -depth, 0, 0.3, depth, l, concrete);
  // Doors set back under the plaza slab, behind metal grilles.
  k.box(0, -depth, -l / 2 + 0.2, w, depth, 0.4, dark);
  k.box(0, -1.35, -l / 2 + 1.6, w, 1.35, 3.2, concrete);
  for (const x of range(6, w / 6.2)) k.box(x, -depth, -l / 2 + 0.6, w / 6.2 - 0.9, depth - 1.4, 0.1, 0xe8b45a, 'glass');
  for (const x of range(7, w / 6.2)) k.box(x, -depth, -l / 2 + 2.6, 0.5, depth - 1.3, 0.5, concrete);
  for (const x of range(28, w / 28)) k.box(x, -depth, -l / 2 + 1, 0.06, depth - 1.35, 0.06, 0x4a4f52);
  // Ramp up to Calle 5.
  const run = 11;
  const ramp = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(run, 0), new THREE.Vector2(run, depth)]);
  k.add(new THREE.ExtrudeGeometry(ramp, { depth: w - 0.6, bevelEnabled: false }).rotateY(-Math.PI / 2).translate(w / 2 - 0.3, -depth, l / 2 - run), 0x9d978c);

  const top = new Kit();
  for (const s of [-1, 1]) {
    top.box(s * (w / 2), 0, 0, 0.5, 0.5, l, concrete);
    top.fence(s * (w / 2), 0.5, 0, l, 0.7, true);
  }
  top.box(0, 0, -l / 2, w + 0.5, 0.5, 0.5, concrete);
  top.fence(0, 0.5, -l / 2, w, 0.7);
  for (const x of range(5, w / 4)) top.globeLamp(x, 0.5, -l / 2, 1.1);

  const sign = createSign(6, 1.15, 80, (c, cw, ch) => {
    c.fillStyle = '#e9e5db';
    c.fillRect(0, 0, cw, ch);
    ['#d9822b', '#2f5fa8', '#e0a93c'].forEach((col, i) => {
      c.fillStyle = col;
      c.beginPath();
      c.moveTo(50, ch / 2);
      c.arc(50, ch / 2, 34, (i / 3) * 6.283, ((i + 1) / 3) * 6.283);
      c.fill();
    });
    c.fillStyle = '#23262a';
    c.font = '700 50px system-ui, sans-serif';
    c.fillText('MUSEOS', 104, 52);
    c.font = '600 19px system-ui, sans-serif';
    c.fillText('BANCO CENTRAL DE COSTA RICA', 104, 78);
  });
  sign.position.set(0, -0.67, -l / 2 + 3.23);
  return { below: k.build(), above: top.build(), sign };
}

/** Monumento Nacional: stepped granite plinth with a bronze group. */
function monumento(k: Kit) {
  [[6, 0.4], [4.8, 0.8], [3.6, 1.2]].forEach(([size, top]) => k.box(0, 0, 0, size, top, size, 0xb9b5aa));
  k.box(0, 1.2, 0, 2.6, 2.6, 2.6, 0xc6c2b6);
  k.box(0, 3.8, 0, 3, 0.35, 3, 0xd2cec3);
  for (const [x, z, h] of [[0, 0, 3.4], [0.9, 0.5, 2.7], [-0.9, 0.4, 2.6], [0.4, -0.9, 2.5], [-0.6, -0.8, 2.6]]) k.statue(x, 4, z, h, 0x4d5a48);
}

/** Corner bar on Calle 21, after the owner's photos: black walls, deep eave, wooden sign boards, billboard frame on the roof. */
function laFlota(k: Kit, w: number) {
  const black = 0x26272a, wood = 0xc9a777;
  k.box(0, 4.1, -7, w + 2.6, 0.3, 16.4, 0x1c1d1f, 'roof');
  k.gable(0, 4.4, -7, 14, 1.2, 9, 0x8f918f, 'roof');
  for (const x of [-3, 1.6]) { k.box(x, 0.1, 0.08, 1.4, 2.5, 0.16, 0x111214); k.fence(x, 0.2, 0.2, 1.3, 2.2); }
  k.box(-0.8, 1.1, 0.08, 1.8, 1.4, 0.16, 0x111214);
  k.box(0, 2.75, 0.7, w - 0.6, 0.12, 1.4, 0x33353a, 'roof');
  k.box(0, 0, 0.05, w, 0.8, 0.16, black);
  const board = (bw: number) => createSign(bw, 1.1, 90, (c, cw, ch) => {
    c.fillStyle = `#${wood.toString(16)}`;
    c.fillRect(0, 0, cw, ch);
    c.strokeStyle = '#a98658';
    for (let y = 16; y < ch; y += 18) { c.beginPath(); c.moveTo(0, y); c.lineTo(cw, y); c.stroke(); }
    c.fillStyle = '#17181a';
    c.font = 'italic 700 66px Georgia, serif';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText('La Flota', cw / 2, ch / 2);
  });
  const front = board(4);
  front.position.set(-0.5, 3.5, 0.24);
  const side = board(4.4);
  side.position.set(-w / 2 - 0.24, 3.5, -5);
  side.rotation.y = -Math.PI / 2;
  // Billboard frame, left blank.
  for (const x of [-4, 0, 4]) k.box(x, 4.4, -3, 0.15, 6.6, 0.15, 0x2b2d30, 'roof');
  k.box(0, 6.4, -2.8, 10, 4.4, 0.2, 0xb9bcc0);
  k.box(0, 6.2, -2.8, 10.3, 0.2, 0.4, 0x2b2d30, 'roof');
  return [front, side];
}

/** Closed La Primavera petrol station: weathered canopies with red and blue bands, chain-link fence, planter bench. */
function primavera(k: Kit) {
  const canopy = (x: number, z: number, w: number, d: number, h: number) => {
    k.box(x, h, z, w, 0.8, d, 0xcfccc4);
    k.box(x, h + 0.12, z, w + 0.08, 0.18, d + 0.08, 0x2f5a9c);
    k.box(x, h + 0.46, z, w + 0.08, 0.16, d + 0.08, 0xb23a35);
    k.box(x, h - 0.02, z, w - 0.3, 0.05, d - 0.3, 0xa59f93, 'roof');
    for (const s of [-1, 1]) k.cylinder(x + s * w * 0.28, -1, z, 0.28, h + 1, 0xb9b2a4);
  };
  canopy(0, -5.5, 11, 8, 4.6);
  canopy(9, -17, 10, 9, 4.9);
  k.box(1, -1, -16, 9, 4.4, 5, 0xc6c1b6);
  k.box(1, 0.6, -13.4, 5, 2, 0.15, 0x33383c, 'glass');
  for (const x of [-2, 2]) k.box(x, 0, -5.5, 0.7, 1.5, 0.5, 0x9b3b34);
  // Mesh fence toward the street.
  for (let x = -8; x <= 9; x += 2.4) k.cylinder(x, -0.5, 1.4, 0.04, 2.7, 0x9da2a5, 'lit', 0.04, 5);
  for (const y of [0.1, 0.75, 1.4, 2.1]) k.box(0.4, y, 1.4, 17, 0.03, 0.03, 0x9da2a5);
  for (let i = 0; i < 5; i++) k.cylinder(4 + (i % 3) * 0.9, 0, -1.5 - i * 0.6, 0.3, 0.9, i % 2 ? 0x6e4a35 : 0x2d3236, 'lit', 0.3, 9);
  k.cylinder(-6.5, 0, 3.6, 1.5, 0.5, 0xb9b3a7, 'lit', 1.7, 18);
  k.cylinder(-6.5, 0.5, 3.6, 1.4, 0.05, 0x5b4c3c, 'roof', 1.4, 18);
}

/** Calle 21 row: black timber gable over a terrace, then two white houses with gabled fronts and grey bases. */
function casasCalle21(k: Kit, w: number) {
  const white = 0xf0efeb, grey = 0x59606a, black = 0x202225, timber = 0xb98a5a;
  const x0 = -w / 2 + 4.6;
  k.box(0, -1, -33, w, 5, 40, 0xa9a59c);
  for (const s of [-1, 1]) k.box(x0 + s * 4, -1, -0.2, 0.3, 5.4, 0.4, black);
  k.gable(x0, 4.4, -5, 9, 3, 10.6, black, 'roof');
  for (let i = 0; i < 9; i++) { const y = 0.25 + i * 0.29; k.box(x0, 4.4 + y, 0.36, (1 - y / 3) * 8.2, 0.12, 0.08, timber); }
  for (let i = 0; i < 9; i++) k.box(x0 - 3.6 + i * 0.9, 0, 0.1, 0.06, 4.3, 0.06, black);
  k.box(x0, 0, -4.6, 8, 4.3, 0.2, 0x33372f);
  for (const o of [-3.2, 2.9]) k.add(new THREE.IcosahedronGeometry(0.75, 1).scale(1, 0.9, 0.8).translate(x0 + o, 0.65, 0.9), 0x47632f);
  [x0 + 9, x0 + 17.4].forEach((x, i) => {
    const z = i ? -1.6 : 0;
    k.box(x, -1, z - 5, 6.4, 5, 10, white);
    k.box(x, -1, z - 4.95, 6.6, 1.95, 10.1, grey);
    k.box(x, 3.7, z - 4.9, 7, 0.3, 10.6, white);
    k.gable(x, 4, z - 5, 6.4, 2.5, 10, white);
    k.gable(x, 4.15, z - 4.95, 7.4, 2.75, 10.5, 0xb9bbb8, 'roof');
    k.gable(x, 4.02, z + 0.22, 6.5, 2.45, 0.2, white);
    k.opening(x, 1.4, z + 0.05, 2.4, 1.8, 0, 'plain', 0xffffff);
    k.opening(x, 4.6, z + 0.34, 0.7, 1.1, 0, 'plain', 0xffffff);
    if (i) k.balustrade(x - 4.9, 0, 0, 3.2, false, 0xe9e8e3);
  });
}

/** CNFL yard on Calle 21: white two-storey front with blue painted cubes and an orange upright sign. */
function cnfl(k: Kit, w: number) {
  const n = 9;
  for (let i = 0; i <= n; i++) k.box((i / n - 0.5) * w, 0, 0.1, 0.5, 8.6, 0.4, 0xeeeeea);
  k.box(0, 8.2, 0.1, w, 0.5, 0.5, 0xeeeeea);
  range(n, w / n).forEach((x, i) => {
    k.opening(x, 5, 0.05, w / n - 1.8, 2, 0, 'plain', 0xdcdcd8);
    if (i % 3 === 1) k.box(x, 0, 0.1, 2.4, 2.7, 0.15, 0x4d5257);
    else k.opening(x, 1.2, 0.05, 2.2, 1.6, 0, 'plain', 0xdcdcd8);
  });
  const mural = createSign(w - 1, 1.5, 24, (c, cw, ch) => {
    c.fillStyle = '#ecece8';
    c.fillRect(0, 0, cw, ch);
    for (let i = 0; i < 46; i++) {
      const [x, y, r] = [((i * 97) % 100) / 100 * cw, 6 + ((i * 61) % 100) / 100 * (ch - 8), 6 + (i % 3) * 2];
      ['#2f6fc0', '#1d3f86', '#8fc0ea'].forEach((col, side) => {
        const a = Math.PI / 6 + side * (Math.PI * 2 / 3);
        c.fillStyle = col;
        c.beginPath();
        c.moveTo(x, y);
        for (const o of [0, Math.PI / 3, (Math.PI * 2) / 3]) c.lineTo(x + Math.cos(a + o) * r, y + Math.sin(a + o) * r);
        c.fill();
      });
    }
  });
  mural.position.set(0, 3.9, 0.2);
  const upright = createSign(1.1, 5, 60, (c, cw, ch) => {
    c.fillStyle = '#e07a1f';
    c.fillRect(0, 0, cw, ch);
    c.fillStyle = '#17336b';
    c.font = '800 52px system-ui, sans-serif';
    c.textAlign = 'center';
    [...'CNFL'].forEach((t, i) => c.fillText(t, cw / 2, 70 + i * 66));
  });
  upright.position.set(w / 2 - 6, 5.6, 0.9);
  return [mural, upright];
}

const CENTER_QUIOSCO: [number, number] = [-286.8, -53.7];
const CENTER_TEMPLO: [number, number] = [190.2, 247.2];

export const MODELS: Record<string, Model> = {
  teatro: { facade: [[-31.3, 4.3], [-34.9, -27.8]], build: teatro },
  catedral: { facade: [[-232.8, -44.7], [-235.3, -71.4]], base: 10, roof: 0xb3afa6, build: catedral },
  mercado: { facade: [[-591.4, 118.9], [-515, 111.2]], build: mercado },
  'museo-nacional': { facade: [[568, -3], [561.3, -106]], base: 8, roof: 0x9c5a45, build: museoNacional },
  'la-flota': { facade: [[855, -14], [856, -5]], base: 4.1, roof: 0x55575a, build: laFlota },
  primavera: { facade: [[870.5, 6], [869, -8]], build: primavera },
  'casas-c21': { facade: [[858, 19], [861, 44]], build: casasCalle21 },
  cnfl: { facade: [[874, 68], [870, 26]], base: 8.2, roof: 0x7f8a88, build: cnfl },
  monumento: { facade: [[680, 154], [680, 154]], build: monumento },
  tse: { facade: [[536.8, 116], [542, 186.2]], base: 14, roof: 0x9a9890 },
  asamblea: { facade: [[553, 77.5], [506.3, 80.7]] },
  'asamblea-antigua': { facade: [[631, 76.6], [577.2, 81.3]], base: 8.6, roof: 0x9c9f9e },
  'banco-nacional': { facade: [[-346.2, 194.8], [-339.4, 273.4]], base: 11, roof: 0xa19e97 },
  metalico: { facade: [[256.2, 296.3], [316.9, 291.3]] },
  melico: { facade: [[-290, 4], [-238.9, -2]] },
  aurola: { facade: [[114.3, 304.6], [162.2, 299.6]] },
  correos: { facade: [[-315.1, 192.2], [-308.3, 270.8]] },
  templo: { facade: [CENTER_TEMPLO, CENTER_TEMPLO], build: templo },
  quiosco: { facade: [CENTER_QUIOSCO, CENTER_QUIOSCO], build: quiosco },
};

/** Landmarks whose geometry comes from public/models. */
export const BLENDER_MODELS = Object.keys(MODELS).filter((id) => !MODELS[id].build);

/** Builds the model and positions it on the map. */
export function placeModel({ facade: [l, r], build }: Model, material: THREE.Material, terrain: Terrain, depth = 0, imported?: THREE.BufferGeometry) {
  const k = new Kit();
  const extras = build?.(k, Math.hypot(r[0] - l[0], r[1] - l[1]), depth) ?? [];
  const group = new THREE.Group().add(new THREE.Mesh(imported ?? k.build(), material), ...extras);
  const [e, n] = [(l[0] + r[0]) / 2, (l[1] + r[1]) / 2];
  group.position.set(e, terrain.height(e, n), -n);
  group.rotation.y = Math.atan2(r[1] - l[1], r[0] - l[0]);
  return group;
}
