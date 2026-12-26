import * as THREE from 'three';
import { CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import type { City, Landmark, Polygon } from '../geo.ts';
import { buildingMaterial } from './buildingMaterial.ts';
import { groundMaterial, pavedMaterial } from './ground.ts';
import { PolyBuilder } from './geometry.ts';
import { thinOut } from './scatter.ts';
import type { Terrain } from './terrain.ts';
import { MODELS, museoOro, placeModel } from './landmarkModels.ts';

export interface PlacedLandmark extends Landmark { center: THREE.Vector3; size: number; label: CSS2DObject }

export function createLandmarks(list: Landmark[], city: City, terrain: Terrain, imported: Record<string, THREE.BufferGeometry>, onPick: (l: PlacedLandmark) => void) {
  const group = new THREE.Group();
  const placed = list.map((lm) => {
    const polys = city.landmarks[lm.id];
    const { center, size } = polys ? bounds(polys) : { center: new THREE.Vector3(lm.at![0], 0, -lm.at![1]), size: 60 };
    center.y = terrain.height(center.x, -center.z);
    if (polys) group.add(lm.depth ? sunkenEntrance(polys, lm, terrain) : lm.height ? mass(polys, lm, terrain, imported[lm.id]) : imported[lm.id] ? terraced(polys, lm, terrain, imported[lm.id]) : area(polys, lm, terrain));

    const el = document.createElement('button');
    el.className = `label tier${lm.tier}`;
    el.textContent = lm.name;
    const label = new CSS2DObject(el);
    label.position.copy(center).setY(center.y + (lm.height ?? 0) + (lm.tier === 2 ? 28 : 8));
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

function area(polys: Polygon[], lm: Landmark, terrain: Terrain) {
  const b = new PolyBuilder(terrain);
  for (const p of polys) b.ground(p, new THREE.Color(lm.color));
  const paving: Record<string, THREE.Material> = {
    'plaza-mora': pavedMaterial(1.2, 0.5, true), 'plaza-cultura': pavedMaterial(2, 0.2), 'parque-central': pavedMaterial(1.2, 0.2), espana: pavedMaterial(0.5, 0.3),
    'plaza-tse': pavedMaterial(0.4, 0.3), 'parque-nacional': pavedMaterial(0.6, 0.25), francia: pavedMaterial(1.6, 0.1),
  };
  const mesh = new THREE.Mesh(b.build(), paving[lm.id] ?? groundMaterial({ vertexColors: true }));
  mesh.renderOrder = -53;
  mesh.receiveShadow = true;
  return mesh;
}

function mass(polys: Polygon[], lm: Landmark, terrain: Terrain, imported?: THREE.BufferGeometry) {
  const material = buildingMaterial(lm.flood);
  const model = MODELS[lm.id]?.build || imported ? MODELS[lm.id] : undefined;
  const group = new THREE.Group();
  const base = model ? model.base : lm.height;
  if (base) {
    const b = new PolyBuilder(terrain);
    for (const p of polys) b.extrude(p, base, new THREE.Color(lm.color), { roof: new THREE.Color(model?.roof ?? lm.roof ?? lm.color) });
    group.add(new THREE.Mesh(b.build(), material));
  }
  if (model) {
    const placed = placeModel(model, material, terrain, lm.length, imported);
    group.add(placed);
    if (imported) thinOut(placed.children[0] as THREE.Mesh, 250);
  }
  group.traverse((m) => {
    m.castShadow = m.receiveShadow = true;
    m.renderOrder = -70; // with the buildings, before the ground
  });
  return group;
}

/** Stamps a hole into the ground: whatever is drawn after -40 inside it shows even below the terrain. */
function openGround(poly: Polygon, terrain: Terrain) {
  const opening = new PolyBuilder(terrain);
  opening.ground(poly, new THREE.Color(0x3a3426));
  const hole = opening.build();
  const stamp = new THREE.Mesh(hole, new THREE.MeshBasicMaterial({
    vertexColors: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -8,
    stencilWrite: true, stencilRef: 1, stencilZPass: THREE.ReplaceStencilOp,
  }));
  stamp.renderOrder = -41;
  // Pushes depth to the far plane inside the stamp, so the terrain no longer hides the pit.
  const clear = new THREE.Mesh(hole, new THREE.ShaderMaterial({
    colorWrite: false, depthFunc: THREE.AlwaysDepth, stencilWrite: true, stencilRef: 1, stencilFunc: THREE.EqualStencilFunc,
    vertexShader: 'void main() { gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'void main() { gl_FragColor = vec4(0.); gl_FragDepth = 1.; }',
  }));
  clear.renderOrder = -40;
  return [stamp, clear];
}

/** Plaza de la Democracia: steps and terraces lie partly below the terrain, so the ground is opened for them. */
function terraced(polys: Polygon[], lm: Landmark, terrain: Terrain, imported: THREE.BufferGeometry) {
  const placed = placeModel(MODELS[lm.id], buildingMaterial(0.12), terrain, undefined, imported);
  Object.assign(placed.children[0], { receiveShadow: true, castShadow: true, renderOrder: -39 }); // on the mesh: a group's order would come first of all
  return new THREE.Group().add(...openGround(polys[0], terrain), placed);
}

/**
 * The forecourt of the Museos del Banco Central: a concrete court cut into the plaza, ramped down from
 * Calle 5, with the doors under the plaza's edge. The opening is stamped into the stencil buffer and the
 * pit is drawn only through that stamp, so the ground layers need no hole.
 */
function sunkenEntrance([[ring]]: Polygon[], lm: Landmark, terrain: Terrain) {
  const corners = [0, 1, 2, 3].map((i) => new THREE.Vector3(ring[i * 2] / 10, 0, -ring[i * 2 + 1] / 10));
  const center = corners.reduce((a, c) => a.clone().add(c)).divideScalar(4);
  const edges = corners.map((c, i) => corners[(i + 1) % 4].clone().sub(c));
  const east = edges.reduce((a, b) => (b.x > a.x ? b : a));
  const north = edges.reduce((a, b) => (b.z < a.z ? b : a));

  const [stamp, clear] = openGround([ring], terrain);

  // Kit frame: +z faces east, toward Calle 5.
  const { below, above, sign } = museoOro(north.length(), east.length(), lm.depth!);
  const pitMaterial = buildingMaterial(0.35);
  Object.assign(pitMaterial, { stencilWrite: true, stencilRef: 1, stencilFunc: THREE.EqualStencilFunc });
  const pit = new THREE.Mesh(below, pitMaterial);
  pit.renderOrder = -39;
  sign.renderOrder = -38;
  Object.assign(sign.material, { stencilWrite: true, stencilRef: 1, stencilFunc: THREE.EqualStencilFunc });
  const rim = new THREE.Mesh(above, buildingMaterial(0.35));
  rim.castShadow = rim.receiveShadow = true;

  const placed = new THREE.Group().add(pit, sign, rim);
  placed.position.copy(center).setY(terrain.height(center.x, -center.z));
  placed.rotation.y = Math.atan2(east.x, east.z);
  return new THREE.Group().add(stamp, clear, placed);
}
