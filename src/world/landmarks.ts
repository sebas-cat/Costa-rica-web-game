import * as THREE from 'three';
import { CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import type { City, Landmark, Polygon } from '../geo.ts';
import { nightUniform } from '../lighting/dayNight.ts';
import { buildingMaterial } from './buildingMaterial.ts';
import { groundMaterial } from './ground.ts';
import { PolyBuilder } from './geometry.ts';

export interface PlacedLandmark extends Landmark { center: THREE.Vector3; size: number; label: CSS2DObject }

export function createLandmarks(list: Landmark[], city: City, onPick: (l: PlacedLandmark) => void) {
  const group = new THREE.Group();
  const placed = list.map((lm) => {
    const polys = city.landmarks[lm.id];
    const { center, size } = polys ? bounds(polys) : { center: new THREE.Vector3(lm.at![0], 0, -lm.at![1]), size: 60 };
    if (polys) group.add(lm.depth ? sunkenEntrance(polys, lm) : lm.height ? mass(polys, lm, center, size) : area(polys, lm));

    const el = document.createElement('button');
    el.className = `label tier${lm.tier}`;
    el.textContent = lm.name;
    const label = new CSS2DObject(el);
    label.position.copy(center).setY((lm.towers?.height ?? (lm.height ?? 0) + (lm.cap ?? 0)) + (lm.tier === 2 ? 28 : 8));
    label.center.set(0.5, 1);
    group.add(label);
    const p: PlacedLandmark = { ...lm, center, size, label };
    el.addEventListener('click', () => onPick(p));
    return p;
  });
  return { group, placed };
}

/** Hides labels that would cover an earlier (higher priority) one. */
export function declutter(placed: PlacedLandmark[], camera: THREE.Camera) {
  const shown: [number, number, number][] = [];
  const v = new THREE.Vector3();
  for (const { label } of placed) {
    if (!label.visible) continue;
    v.setFromMatrixPosition(label.matrixWorld).project(camera);
    const [x, y, half] = [(v.x * innerWidth) / 2, (v.y * innerHeight) / 2, label.element.textContent!.length * 4 + 8];
    label.visible = !shown.some(([sx, sy, sh]) => Math.abs(sx - x) < sh + half && Math.abs(sy - y) < 24);
    if (label.visible) shown.push([x, y, half]);
  }
}

function bounds(polys: Polygon[]) {
  const box = new THREE.Box2();
  for (const [outer] of polys) for (let i = 0; i < outer.length; i += 2) box.expandByPoint(new THREE.Vector2(outer[i] / 10, outer[i + 1] / 10));
  const c = box.getCenter(new THREE.Vector2());
  const s = box.getSize(new THREE.Vector2());
  return { center: new THREE.Vector3(c.x, 0, -c.y), size: Math.max(s.x, s.y) };
}

function area(polys: Polygon[], lm: Landmark) {
  const b = new PolyBuilder();
  for (const p of polys) b.flat(p, 0, new THREE.Color(lm.color));
  const mesh = new THREE.Mesh(b.build(), groundMaterial({ vertexColors: true }));
  mesh.renderOrder = -53;
  mesh.receiveShadow = true;
  return mesh;
}

function mass(polys: Polygon[], lm: Landmark, center: THREE.Vector3, size: number) {
  const color = new THREE.Color(lm.color);
  const b = new PolyBuilder();
  for (const p of polys) b.extrude(p, lm.height!, color, 0);
  for (const [e, n] of lm.towers?.at ?? []) {
    const r = 35; // half-width in decimetres
    b.extrude([[e * 10 - r, n * 10 - r, e * 10 + r, n * 10 - r, e * 10 + r, n * 10 + r, e * 10 - r, n * 10 + r]], lm.towers!.height, color, 0);
  }
  const group = new THREE.Group();
  group.add(new THREE.Mesh(b.build(), buildingMaterial(lm.flood)));
  if (lm.cap) {
    const dome = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshLambertMaterial({ color, emissive: color }));
    dome.onBeforeRender = () => { dome.material.emissiveIntensity = nightUniform.value * (lm.flood ?? 0) * 0.45; };
    dome.scale.set(size / 2, lm.cap, size / 2);
    dome.position.copy(center).setY(lm.height!);
    group.add(dome);
  }
  group.children.forEach((m) => (m.castShadow = m.receiveShadow = true));
  return group;
}

/**
 * A stairwell cut into the ground. The opening is stamped into the stencil buffer and the pit is
 * drawn only through that stamp, so the ground layers need no hole.
 */
function sunkenEntrance([[ring]]: Polygon[], lm: Landmark) {
  const group = new THREE.Group();
  const corner = (i: number) => new THREE.Vector3(ring[(i * 2) % 8] / 10, 0, -ring[(i * 2 + 1) % 8] / 10);
  const c = corner(0).add(corner(1)).add(corner(2)).add(corner(3)).divideScalar(4);
  // Find the edge that runs closest to east, so the stairs descend eastward from the plaza.
  const east = [0, 1, 2, 3].map((i) => corner(i + 1).sub(corner(i))).reduce((a, b) => (b.x > a.x ? b : a));
  const w = east.length();
  const l = Math.max(...[0, 1].map((i) => corner(i).distanceTo(corner(i + 1))));
  const depth = lm.depth!;

  const b = new PolyBuilder();
  b.flat([ring], 0, new THREE.Color(0x3a3426));
  const opening = new THREE.Mesh(b.build(), new THREE.MeshBasicMaterial({
    vertexColors: true, depthWrite: false, stencilWrite: true, stencilRef: 1, stencilZPass: THREE.ReplaceStencilOp,
  }));
  opening.renderOrder = -40;
  group.add(opening);

  const pit = new THREE.Group();
  const inPit = (color: string | number, side: THREE.Side = THREE.FrontSide) =>
    new THREE.MeshLambertMaterial({ color, side, stencilWrite: true, stencilRef: 1, stencilFunc: THREE.EqualStencilFunc });
  const add = (geo: THREE.BufferGeometry, mat: THREE.Material, x: number, y: number) => {
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, 0);
    m.renderOrder = -39;
    pit.add(m);
  };
  add(new THREE.BoxGeometry(w, depth, l), inPit(lm.color!, THREE.BackSide), 0, -depth / 2);
  const steps = 14;
  const stair = inPit(0xe9e2d2);
  for (let i = 0; i < steps; i++) {
    const h = depth * (1 - (i + 1) / (steps + 1));
    const run = (w * 0.7) / steps;
    add(new THREE.BoxGeometry(run, h, l * 0.5), stair, -w / 2 + run * (i + 0.5), -depth + h / 2);
  }
  pit.position.copy(c);
  pit.rotation.y = -Math.atan2(east.z, east.x);
  group.add(pit);

  // Railing so the opening reads from street level.
  const rail = new THREE.LineSegments(
    new THREE.EdgesGeometry(new THREE.BoxGeometry(w, 1.1, l)), new THREE.LineBasicMaterial({ color: lm.color }));
  rail.position.copy(c).setY(0.55);
  rail.rotation.y = pit.rotation.y;
  group.add(rail);
  return group;
}
