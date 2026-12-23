import * as THREE from 'three';
import type { City } from '../geo.ts';
import { buildingMaterial } from './buildingMaterial.ts';
import { PolyBuilder } from './geometry.ts';
import type { Terrain } from './terrain.ts';

// Painted stucco on low buildings, bare concrete and glass on towers, zinc sheet on most roofs.
const FACADES = [0xe8dfc8, 0xe3cf9f, 0xd9b27c, 0xd8a08a, 0xc7d3c4, 0xa9c2c4, 0xeae6dc, 0xcfc6b8, 0xdcc9b0, 0xb9b4aa, 0xe6d5c3, 0xc98f73];
const TOWERS = [0xc9c7c0, 0xb5b8ba, 0xd6d0c2, 0x9fadb5, 0xbdb3a4];
const ZINC = [0xa8a7a2, 0x8f918f, 0xb7b2a7, 0x9c5a45, 0x8a4d3d, 0xa9705a, 0x7f8a88];
const SLABS = [0xb3afa6, 0xa19e97, 0xc2bdb2];

const pick = (list: number[], i: number, salt: number) => list[((i * salt) >>> 3) % list.length];

/** Every non-landmark building, merged into one mesh. Colours are invented; the map has none. */
export function createBuildings(buildings: City['buildings'], terrain: Terrain) {
  const b = new PolyBuilder(terrain);
  buildings.forEach(([h, ...poly], i) => {
    const tall = h > 220;
    b.extrude(poly, h / 10, new THREE.Color(pick(tall ? TOWERS : FACADES, i, 7919)), (i % 500) * 12, new THREE.Color(pick(tall ? SLABS : ZINC, i, 6101)), h <= 130);
  });
  const mesh = new THREE.Mesh(b.build(), buildingMaterial());
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}
