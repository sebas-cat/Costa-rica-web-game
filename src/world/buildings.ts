import * as THREE from 'three';
import type { City } from '../geo.ts';
import { buildingMaterial } from './buildingMaterial.ts';
import { PolyBuilder } from './geometry.ts';

/** Every non-landmark building, merged into one mesh. */
export function createBuildings(buildings: City['buildings']) {
  const b = new PolyBuilder();
  const c = new THREE.Color();
  buildings.forEach(([h, ...poly], i) => {
    const shade = 0.72 + ((i * 7919) % 100) / 100 * 0.16;
    b.extrude(poly, h / 10, c.setRGB(shade, shade * 0.985, shade * 0.95), (i % 500) * 3);
  });
  const mesh = new THREE.Mesh(b.build(), buildingMaterial());
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}
