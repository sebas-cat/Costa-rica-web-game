import * as THREE from 'three';
import { nightUniform } from '../lighting/dayNight.ts';
import type { Terrain } from './terrain.ts';

const CELL = 350;
const TILE = 600;

/** [east, north, optional angle in degrees or size, ...] */
type Spot = readonly number[];

interface Options {
  /** Hidden when the camera is further away than this many metres. */
  far?: number;
  /** Simpler shape to show beyond `far` instead of nothing. */
  beyond?: THREE.BufferGeometry;
  /** Where that simpler shape disappears too. */
  end?: number;
  /** Only drawn after dark. */
  night?: boolean;
  /** Lie along the slope instead of standing upright. */
  tilt?: boolean;
  /** Scale by the spot's third number (tree height) instead of turning by it. */
  sized?: boolean;
  /** `index` is the spot's position in the full list. */
  tint?: (color: THREE.Color, index: number) => void;
}

const limited: { mesh: THREE.Object3D; center: THREE.Vector3; far: number; beyond?: THREE.Object3D; end: number; night?: boolean }[] = [];

/** Splits items into map cells so that whole cells can be skipped when out of view. */
export function byCell<T>(items: T[], at: (item: T) => Spot) {
  return Map.groupBy(items.map((item, index) => ({ item, index })), ({ item }) => {
    const [e, n] = at(item);
    return `${Math.floor(e / CELL)},${Math.floor(n / CELL)}`;
  }).values();
}

/** Places many copies of one model on the terrain. */
export function scatter(spots: Spot[], geo: THREE.BufferGeometry, material: THREE.Material, terrain: Terrain, { far, beyond, end = Infinity, night, tilt, sized, tint }: Options = {}) {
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
    group.add(mesh);
    let simple: THREE.InstancedMesh | undefined;
    if (beyond) {
      simple = new THREE.InstancedMesh(beyond, material, 0);
      Object.assign(simple, { count: mesh.count, instanceMatrix: mesh.instanceMatrix, instanceColor: mesh.instanceColor, boundingSphere: mesh.boundingSphere, castShadow: true, receiveShadow: true });
      group.add(simple);
    }
    const { center, radius } = mesh.boundingSphere!;
    if (far || night) limited.push({ mesh, center, far: (far ?? Infinity) + radius, beyond: simple, end: end + radius, night });
  }
  return group;
}

/** Call once per frame. `reach` below 1 hides small objects sooner. */
export function hideDistant(camera: THREE.Vector3, reach: number) {
  for (const { mesh, center, far, beyond, end, night } of limited) {
    const distance = center.distanceTo(camera);
    const near = distance < far * reach;
    mesh.visible = near && (!night || nightUniform.value > 0);
    if (beyond) beyond.visible = !near && distance < end * reach;
  }
}

/** Beyond `far` metres, draws only the model's larger faces: ornaments are thinner than a pixel there. */
export function thinOut(mesh: THREE.Mesh, far: number, smallest = 0.6) {
  const { position } = mesh.geometry.attributes;
  const t = new THREE.Triangle();
  const kept: number[] = [];
  for (let i = 0; i < position.count; i += 3) {
    t.setFromAttributeAndIndices(position, i, i + 1, i + 2);
    if (t.getArea() > smallest) kept.push(i, i + 1, i + 2);
  }
  const geo = new THREE.BufferGeometry();
  Object.assign(geo.attributes, mesh.geometry.attributes);
  geo.setIndex(kept);
  mesh.geometry.computeBoundingSphere();
  geo.boundingSphere = mesh.geometry.boundingSphere;
  const beyond = new THREE.Mesh(geo, mesh.material);
  mesh.parent!.add(beyond);
  mesh.updateWorldMatrix(true, false);
  const { center, radius } = mesh.geometry.boundingSphere!.clone().applyMatrix4(mesh.matrixWorld);
  limited.push({ mesh, center, far: far + radius, beyond, end: Infinity });
}

/** Splits one big mesh into map squares that share its vertices, so squares out of view (or beyond `far`) are skipped. */
export function tiles(geo: THREE.BufferGeometry, material: THREE.Material, far?: number) {
  const { position } = geo.attributes;
  const index = geo.index!.array;
  const cells = new Map<string, number[]>();
  for (let i = 0; i < index.length; i += 3) {
    const key = `${Math.floor(position.getX(index[i]) / TILE)},${Math.floor(position.getZ(index[i]) / TILE)}`;
    if (!cells.has(key)) cells.set(key, []);
    cells.get(key)!.push(index[i], index[i + 1], index[i + 2]);
  }
  const p = new THREE.Vector3();
  return [...cells.values()].map((corners) => {
    const part = new THREE.BufferGeometry();
    Object.assign(part.attributes, geo.attributes);
    part.setIndex(corners);
    const box = new THREE.Box3();
    for (const i of corners) box.expandByPoint(p.fromBufferAttribute(position, i));
    const { center, radius } = part.boundingSphere = box.getBoundingSphere(new THREE.Sphere());
    const mesh = new THREE.Mesh(part, material);
    if (far) limited.push({ mesh, center, far: far + radius, end: 0 });
    return mesh;
  });
}
