import * as THREE from 'three';
import type { Terrain } from './terrain.ts';

const CELL = 350;

/** [east, north, optional angle in degrees or size, ...] */
type Spot = readonly number[];

interface Options {
  /** Hidden when the camera is further away than this many metres. */
  far?: number;
  /** Lie along the slope instead of standing upright. */
  tilt?: boolean;
  /** Scale by the spot's third number (tree height) instead of turning by it. */
  sized?: boolean;
  /** `index` is the spot's position in the full list. */
  tint?: (color: THREE.Color, index: number) => void;
}

const limited: { mesh: THREE.Object3D; center: THREE.Vector3; far: number }[] = [];

/** Splits items into map cells so that whole cells can be skipped when out of view. */
export function byCell<T>(items: T[], at: (item: T) => Spot) {
  return Map.groupBy(items.map((item, index) => ({ item, index })), ({ item }) => {
    const [e, n] = at(item);
    return `${Math.floor(e / CELL)},${Math.floor(n / CELL)}`;
  }).values();
}

/** Places many copies of one model on the terrain. */
export function scatter(spots: Spot[], geo: THREE.BufferGeometry, material: THREE.Material, terrain: Terrain, { far, tilt, sized, tint }: Options = {}) {
  const group = new THREE.Group();
  const up = new THREE.Vector3(0, 1, 0);
  const color = new THREE.Color();
  for (const cell of byCell(spots, (s) => s)) {
    const mesh = new THREE.InstancedMesh(geo, material, cell.length);
    cell.forEach(({ item: [e, n, third = 0], index }, i) => {
      const q = new THREE.Quaternion();
      if (tilt) {
        const [ne, nn, y] = terrain.normal(e, n);
        q.setFromUnitVectors(up, new THREE.Vector3(ne, y, -nn));
      }
      q.multiply(new THREE.Quaternion().setFromAxisAngle(up, sized ? index * 2.4 : THREE.MathUtils.degToRad(third)));
      const size = sized ? third : 1;
      mesh.setMatrixAt(i, new THREE.Matrix4().compose(new THREE.Vector3(e, terrain.height(e, n), -n), q, new THREE.Vector3(size, size, size)));
      if (!tint) return;
      tint(color, index);
      mesh.setColorAt(i, color);
    });
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.computeBoundingSphere();
    if (far) limited.push({ mesh, center: mesh.boundingSphere!.center, far: far + mesh.boundingSphere!.radius });
    group.add(mesh);
  }
  return group;
}

/** Call once per frame. `reach` below 1 hides small objects sooner. */
export function hideDistant(camera: THREE.Vector3, reach: number) {
  for (const { mesh, center, far } of limited) mesh.visible = center.distanceTo(camera) < far * reach;
}
