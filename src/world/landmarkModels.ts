import * as THREE from 'three';
import type { Ring } from '../geo.ts';
import { Kit } from './kit.ts';

interface Model {
  /** Indices of the footprint corners at the left and right ends of the main facade, seen from outside. */
  facade?: [number, number];
  build: (k: Kit, width: number, depth: number) => void;
}

const range = (n: number, step: number) => Array.from({ length: n }, (_, i) => (i - (n - 1) / 2) * step);

const STONE = 0xe6d3ad, STONE_TRIM = 0xf3e8d0, RED_ROOF = 0xa63f33, WHITE = 0xece7db, WHITE_TRIM = 0xfaf7ef, BRONZE = 0xcfc4ab;

/** Neoclassical, 1897: arcaded porch with balcony, paired columns, three crowning statues, red metal roofs. */
function teatro(k: Kit, w: number, d: number) {
  const wall = 13;
  k.box(0, 0, -d / 2, w, wall, d, STONE);
  k.box(0, 0, -d / 2, w + 0.8, 1.1, d + 0.8, STONE_TRIM);
  k.box(0, 6.5, -d / 2, w + 0.7, 0.5, d + 0.7, STONE_TRIM);
  k.box(0, wall - 0.4, -d / 2, w + 1.5, 0.8, d + 1.5, STONE_TRIM);
  for (const s of [-1, 1]) k.balustrade((s * w) / 2, wall + 0.4, -d / 2, d, true, STONE_TRIM);
  for (const s of [-1, 1]) k.balustrade(s * 11.7, wall + 0.4, 0, w - 23.4 + 0.4, false, STONE_TRIM);

  // Porch: three arches carrying the foyer balcony.
  k.box(0, 0, 3.4, 16, 0.5, 7.4, STONE_TRIM);
  k.arcade(0, 0.5, 4, 15, 6, 1, range(3, 4.6), 3, 4.9, STONE);
  for (const s of [-1, 1]) k.box(s * 7, 0.5, 2, 1, 6, 4, STONE);
  k.box(0, 6.5, 2.2, 15.8, 0.5, 5, STONE_TRIM);
  k.balustrade(0, 7, 4.3, 15, false, STONE_TRIM);
  for (const x of range(3, 4.6)) k.opening(x, 0.5, 0.05, 2.6, 4.6, 0, 'arch', STONE_TRIM);

  // Foyer level: paired columns framing three tall windows, then the attic.
  k.box(0, 7, 0.4, 15, 5.8, 0.8, STONE);
  for (const x of range(4, 4.6)) for (const o of [-0.5, 0.5]) k.column(x + o, 7, 1.4, 0.36, 5.3, STONE_TRIM);
  for (const x of range(3, 4.6)) k.opening(x, 7.3, 0.85, 2, 4.3, 0, 'arch', STONE_TRIM);
  k.box(0, 12.3, 1.1, 16, 1, 2.4, STONE_TRIM);
  k.box(0, 13.3, 0.6, 14.6, 1.7, 1.6, STONE);
  k.gable(0, 15, 0.6, 7, 1.5, 1.6, STONE_TRIM);
  for (const [x, y] of [[-6.4, 15], [0, 16.4], [6.4, 15]]) k.statue(x, y, 0.8, 3.2, BRONZE);

  // Side bays with the statues of Calderón and Beethoven.
  for (const s of [-1, 1]) {
    k.opening(s * 11.8, 7.6, 0.05, 1.8, 3.3, 0, 'triangle', STONE_TRIM);
    k.opening(s * 11.8, 1.6, 0.05, 2, 4, 0, 'arch', STONE_TRIM);
    k.statue(s * 11.8, 0.6, 1.6, 3.2, BRONZE);
    for (const x of [9, 14.8]) k.box(s * x, 1.1, 0.2, 0.9, 11.4, 0.5, STONE_TRIM);
  }
  // Long sides: nine windows, two of them arched.
  for (const s of [-1, 1]) range(9, 7.4).forEach((z, i) => {
    const arched = i === 1 || i === 7;
    k.opening(s * (w / 2 + 0.05), 7.6, z - d / 2, 1.8, 3.4, (s * Math.PI) / 2, arched ? 'arch' : 'triangle', STONE_TRIM);
    k.opening(s * (w / 2 + 0.05), 1.7, z - d / 2, 1.8, 3.4, (s * Math.PI) / 2, 'arch', STONE_TRIM);
  });

  k.gable(0, wall + 0.4, -10, w - 3, 3.2, 18, RED_ROOF, 'roof');
  k.box(0, wall, -33, w - 5, 2.6, 28, STONE);
  k.dome(0, wall + 2.6, -33, 13, 5, 13.5, RED_ROOF, 'roof');
  k.cylinder(0, wall + 7.4, -33, 1.5, 1.4, STONE_TRIM);
  k.dome(0, wall + 8.8, -33, 1.7, 1, 1.7, RED_ROOF, 'roof');
  k.box(0, wall, -57, w - 6, 7, 18, STONE);
  k.gable(0, wall + 7, -57, w - 5, 3, 19, RED_ROOF, 'roof');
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
  // The mapped footprint (aisles, 10 m) is extruded separately; this is the raised nave over it.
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

/** Low market block: many parallel metal roofs over the stalls, awnings along the main front. */
function mercado(k: Kit, w: number, d: number) {
  const bays = 7;
  const step = (w - 6) / bays;
  range(bays, step).forEach((x, i) => {
    k.box(x, 0, -d / 2, step, 8, d - 14, 0xd8c6a4);
    k.gable(x, 8, -d / 2, step, 2.6, d - 13, i % 2 ? 0x9a4a3c : 0xb0563f, 'roof');
  });
  k.box(0, 3.2, 1, w - 8, 0.2, 2.2, RED_ROOF, 'roof');
}

export const MODELS: Record<string, Model> = {
  teatro: { facade: [1, 2], build: teatro },
  catedral: { facade: [1, 2], build: catedral },
  mercado: { facade: [3, 4], build: mercado },
  templo: { build: templo },
  quiosco: { build: quiosco },
};

/** Builds the model for a footprint and positions it on the map. */
export function placeModel({ facade, build }: Model, ring: Ring, center: THREE.Vector3, depth: number) {
  const k = new Kit();
  const at = (i: number) => new THREE.Vector3(ring[i * 2] / 10, 0, -ring[i * 2 + 1] / 10);
  const [a, b] = facade ? facade.map(at) : [center, center];
  build(k, a.distanceTo(b), depth);
  const geo = k.build();
  if (facade) geo.rotateY(Math.atan2(a.z - b.z, b.x - a.x));
  return geo.translate((a.x + b.x) / 2, 0, (a.z + b.z) / 2);
}
