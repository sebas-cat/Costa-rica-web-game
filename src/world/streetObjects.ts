import * as THREE from 'three';
import type { City } from '../geo.ts';
import { Kit } from './kit.ts';
import type { Terrain } from './terrain.ts';

// Common car colours; the last one is the red of Costa Rican taxis.
const PAINT = [0xf2f2f0, 0xc9ccd0, 0x8b9097, 0x2b2d31, 0x3b5a86, 0x7a2f2c, 0xd8d3c4, 0xc4201d];

/** Parked cars, traffic lights and benches. Nothing moves. Models point along +x. */
export function createStreetObjects({ cars, signals, benches }: City, terrain: Terrain) {
  const group = new THREE.Group();
  const place = (spots: City['cars'], geo: THREE.BufferGeometry, material: THREE.Material = new THREE.MeshLambertMaterial({ vertexColors: true })) => {
    const mesh = new THREE.InstancedMesh(geo, material, spots.length);
    const up = new THREE.Vector3(0, 1, 0);
    spots.forEach(([e, n, deg], i) => {
      const [ne, nn, y] = terrain.normal(e, n);
      const tilt = new THREE.Quaternion().setFromUnitVectors(up, new THREE.Vector3(ne, y, -nn));
      const spin = new THREE.Quaternion().setFromAxisAngle(up, THREE.MathUtils.degToRad(deg));
      mesh.setMatrixAt(i, new THREE.Matrix4().makeRotationFromQuaternion(tilt.multiply(spin)).setPosition(e, terrain.height(e, n), -n));
    });
    mesh.castShadow = mesh.receiveShadow = true;
    group.add(mesh);
    return mesh;
  };

  const parked = place(cars, car());
  cars.forEach((_, i) => parked.setColorAt(i, new THREE.Color(PAINT[(i * 7919 >>> 3) % PAINT.length])));
  place(signals, signalPost());
  place(signals, signalLights(), new THREE.MeshBasicMaterial({ vertexColors: true }));
  place(benches, bench());
  return group;
}

function car() {
  const k = new Kit();
  const glass = 0x1b2126, tyre = 0x17181a;
  k.box(0, 0.3, 0, 4.2, 0.6, 1.7, 0xffffff);
  const cabin = new THREE.CylinderGeometry(1.0, 1.42, 0.55, 4, 1).rotateY(Math.PI / 4).scale(1.15, 1, 0.8).translate(-0.2, 1.17, 0);
  k.add(cabin, glass);
  k.box(-0.2, 1.42, 0, 1.6, 0.06, 1.12, 0xffffff);
  for (const x of [-1.3, 1.3]) k.add(new THREE.CylinderGeometry(0.32, 0.32, 1.72, 8).rotateX(Math.PI / 2).translate(x, 0.32, 0), tyre);
  return k.build();
}

const HEADS: [number, number][] = [[4, 5.3], [0.35, 2.6]];

/** Green pole and arm, as at the corner of the Teatro Melico Salazar. */
function signalPost() {
  const k = new Kit();
  k.cylinder(0, 0, 0, 0.16, 5.9, 0x2fa84a, 'lit', 0.1, 8);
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

function bench() {
  const k = new Kit();
  k.box(0, 0.38, 0, 0.45, 0.08, 1.7, 0xe6e2d8);
  k.box(-0.2, 0.46, 0, 0.07, 0.42, 1.7, 0xe6e2d8);
  for (const z of [-0.65, 0.65]) k.box(0, 0, z, 0.4, 0.38, 0.12, 0xb9b4a8);
  return k.build();
}
