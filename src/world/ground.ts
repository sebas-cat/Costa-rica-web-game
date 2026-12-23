import * as THREE from 'three';
import type { City } from '../geo.ts';
import { PolyBuilder } from './geometry.ts';

export const WORLD_RADIUS = 9000;

/**
 * Everything flat lies at y = 0 and is painted in renderOrder without writing depth,
 * so stacked layers never flicker, even from 3 km up.
 */
export function groundMaterial(params: THREE.MeshLambertMaterialParameters = {}) {
  return new THREE.MeshLambertMaterial({ depthWrite: false, ...params });
}

const LAYERS: [keyof City['ground'], number][] = [
  ['sidewalk', 0xc9c4ba], ['park', 0x86a96f], ['pedestrian', 0xd9a48c], ['plaza', 0xe2c3a0], ['road', 0x4d5157],
];

export function createGround(city: City) {
  const group = new THREE.Group();
  const base = new THREE.Mesh(new THREE.CircleGeometry(WORLD_RADIUS, 96).rotateX(-Math.PI / 2), groundMaterial({ color: 0xa7a596 }));
  base.renderOrder = -60;
  group.add(base);
  LAYERS.forEach(([key, color], i) => {
    const b = new PolyBuilder();
    for (const p of city.ground[key]) b.flat(p, 0, new THREE.Color(color));
    const mesh = new THREE.Mesh(b.build(), groundMaterial({ vertexColors: true }));
    mesh.renderOrder = -59 + i;
    group.add(mesh);
  });
  group.add(streetNames(city.streets));
  group.children.forEach((m) => (m.receiveShadow = true));
  return group;
}

/** Street names painted on the asphalt, one mesh per distinct name. */
function streetNames(streets: City['streets']) {
  const group = new THREE.Group();
  const byName = Map.groupBy(streets, (s) => s[0]);
  const plane = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
  for (const [text, spots] of byName) {
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = 96;
    const ctx = canvas.getContext('2d')!;
    ctx.font = '600 72px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.lineWidth = 12;
    ctx.strokeStyle = '#2b2e33';
    ctx.strokeText(text, 256, 50, 500);
    ctx.fillStyle = '#fff';
    ctx.fillText(text, 256, 50, 500);
    const map = new THREE.CanvasTexture(canvas);
    map.colorSpace = THREE.SRGBColorSpace;
    map.anisotropy = 8;
    const mesh = new THREE.InstancedMesh(plane, new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false }), spots.length);
    spots.forEach(([, e, n, deg], i) => mesh.setMatrixAt(i, new THREE.Matrix4()
      .makeRotationY(THREE.MathUtils.degToRad(deg)).scale(new THREE.Vector3(34, 1, 6.4)).setPosition(e, 0, -n)));
    mesh.renderOrder = -50;
    group.add(mesh);
  }
  return group;
}
