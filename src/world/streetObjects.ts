import * as THREE from 'three';
import type { City } from '../geo.ts';
import { Kit } from './kit.ts';
import { scatter } from './scatter.ts';
import type { Terrain } from './terrain.ts';

// Common car colours; the last one is the red of Costa Rican taxis.
const PAINT = [0xf2f2f0, 0xc4c8cc, 0x81868d, 0x24262a, 0x2f4d7c, 0x74292a, 0xf2f2f0, 0xbb1f1b];
/** How often each vehicle turns up. Vans are always white, taxis always sedans. */
const TRAFFIC = ['car-hatch', 'car-sedan', 'car-suv', 'car-hatch', 'car-sedan', 'car-van', 'car-suv', 'car-hatch', 'car-pickup', 'car-sedan'];
export const VEHICLES = [...new Set(TRAFFIC)];

const POLE_H = 9;

/** Two boxes, for cars too far away to tell the model. White takes the car's paint. */
function distantCar() {
  const k = new Kit();
  k.box(0, 0.3, 0, 4.2, 0.65, 1.75, 0xffffff);
  k.box(-0.2, 0.95, 0, 2.3, 0.55, 1.5, 0x2a2e33);
  return k.build();
}

/** Parked vehicles, traffic lights, benches and power lines. Nothing moves. Models point along +x. */
export function createStreetObjects({ cars, signals, benches, poles, hydrants }: City, terrain: Terrain, models: Record<string, THREE.BufferGeometry>) {
  const group = new THREE.Group();
  const painted = new THREE.MeshLambertMaterial({ vertexColors: true });
  const kind = (i: number) => TRAFFIC[((i * 7919) >>> 3) % TRAFFIC.length];
  const distant = distantCar();
  for (const name of VEHICLES) {
    if (!models[name]) continue;
    const spots = cars.filter((_, i) => kind(i) === name);
    group.add(scatter(spots, models[name], painted, terrain, {
      far: 40, beyond: distant, end: 550, tilt: true, tint: (c, i) => c.set(name === 'car-van' ? 0xf2f2f0 : PAINT[((i * 6101) >>> 2) % (name === 'car-sedan' ? 8 : 7)]),
    }));
  }
  group.add(
    scatter(signals, signalPost(), painted, terrain, { far: 900 }),
    scatter(signals, signalLights(), new THREE.MeshBasicMaterial({ vertexColors: true }), terrain, { far: 900 }),
    scatter(hydrants, hydrant(), painted, terrain, { far: 250 }),
    scatter(benches, bench(), painted, terrain, { far: 350 }),
    scatter(poles.flat(), utilityPole(), painted, terrain, { far: 700 }),
    cables(poles, terrain),
  );
  return group;
}

const HEADS: [number, number][] = [[4, 5.3], [0.35, 2.6]];

/** Green pole and arm, as at the corner of the Teatro Melico Salazar. */
function signalPost() {
  const k = new Kit();
  k.cylinder(0, 0, 0, 0.16, 5.9, 0x2fa84a, 'lit', 0.1, 8);
  k.cylinder(0, 0, 0, 0.3, 0.25, 0xd9b13a, 'lit', 0.3, 8);
  k.box(2, 5.75, 0, 4.2, 0.12, 0.12, 0x2fa84a);
  for (const [x, y] of HEADS) k.box(x, y - 0.5, 0, 0.36, 1.05, 0.3, 0x141617);
  return k.build();
}

function signalLights() {
  const k = new Kit();
  for (const [x, y] of HEADS) [0xff2a1a, 0x3a2c08, 0x0b2a12].forEach((color, i) =>
    k.add(new THREE.CylinderGeometry(0.12, 0.12, 0.34, 8).rotateX(Math.PI / 2).translate(x, y + 0.37 - i * 0.33, 0), color));
  return k.build();
}

function hydrant() {
  const k = new Kit();
  k.box(0, 0, 0, 0.55, 0.12, 0.55, 0xe0a52a);
  k.cylinder(0, 0.12, 0, 0.14, 0.55, 0xe0a52a, 'lit', 0.14, 10);
  k.cylinder(0, 0.5, 0, 0.2, 0.07, 0xe0a52a, 'lit', 0.2, 10);
  k.dome(0, 0.67, 0, 0.16, 0.16, 0.16, 0xe0a52a);
  k.box(0, 0.42, 0, 0.5, 0.12, 0.12, 0xe0a52a);
  k.box(0, 0.42, 0.14, 0.14, 0.14, 0.16, 0xe0a52a);
  return k.build();
}

function bench() {
  const k = new Kit();
  k.box(0, 0.38, 0, 0.45, 0.08, 1.7, 0xe6e2d8);
  k.box(-0.2, 0.46, 0, 0.07, 0.42, 1.7, 0xe6e2d8);
  for (const z of [-0.65, 0.65]) k.box(0, 0, z, 0.4, 0.38, 0.12, 0xb9b4a8);
  return k.build();
}

function utilityPole() {
  const k = new Kit();
  k.cylinder(0, 0, 0, 0.16, POLE_H, 0x77716a, 'lit', 0.1, 7);
  k.box(0, POLE_H - 0.5, 0, 0.1, 0.12, 1.9, 0x5b4a3c);
  k.cylinder(0.3, POLE_H - 2.3, 0, 0.22, 0.75, 0x8d9296, 'lit', 0.22, 8);
  return k.build();
}

/** Sagging cables between neighbouring poles. */
function cables(runs: City['poles'], terrain: Terrain) {
  const pos: number[] = [];
  const steps = 6;
  for (const run of runs) for (let i = 1; i < run.length; i++) {
    const [a, b] = [run[i - 1], run[i]].map(([e, n]) => new THREE.Vector3(e, terrain.height(e, n), -n));
    const side = new THREE.Vector3(b.z - a.z, 0, a.x - b.x).normalize();
    for (const [offset, height, sag] of [[-0.8, POLE_H - 0.35, 0.5], [0, POLE_H - 0.35, 0.6], [0.8, POLE_H - 0.35, 0.45], [0.12, POLE_H - 2, 0.9], [0.12, POLE_H - 2.3, 1.1]]) {
      const at = (t: number) => a.clone().lerp(b, t).addScaledVector(side, offset).add(new THREE.Vector3(0, height - sag * 4 * t * (1 - t), 0));
      for (let s = 0; s < steps; s++) pos.push(...at(s / steps), ...at((s + 1) / steps));
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  return new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: 0x1d1f21, transparent: true, opacity: 0.75 }));
}
