import * as THREE from 'three';
import type { City } from '../geo.ts';
import { buildingMaterial } from './buildingMaterial.ts';
import { PolyBuilder } from './geometry.ts';
import { byCell } from './scatter.ts';
import type { Terrain } from './terrain.ts';

// Painted stucco on low buildings, bare concrete and glass on towers, zinc sheet on most roofs.
const FACADES = [0xe8dfc8, 0xe9e6de, 0xd9c08f, 0xc9a075, 0xd6a08c, 0xeceae4, 0xb9c6bb, 0x9fb4bf, 0xeae6dc, 0xc9c1b4, 0x8c98a8, 0xb2ada4, 0xe6d5c3, 0xb98d78, 0xdedad0, 0x6f7681, 0xdccb92, 0x93a698];
const TOWERS = [0xc9c7c0, 0xb5b8ba, 0xd6d0c2, 0x9fadb5, 0xbdb3a4];
const ZINC = [0x9d9b95, 0x858683, 0xaca69b, 0x8a5243, 0x7a4538, 0x96654f, 0x74807d, 0x9b4335];
const SLABS = [0xa5a198, 0x93908a, 0xb3aea4];

const pick = (list: number[], i: number, salt: number) => list[((i * salt) >>> 3) % list.length];

/** Every non-landmark building, one mesh per map cell. Colours are invented except for those in looks.json. */
export function createBuildings({ buildings, looks }: City, terrain: Terrain) {
  const group = new THREE.Group();
  const material = buildingMaterial();
  for (const cell of byCell(buildings, ([, [x, y]]) => [x / 10, y / 10])) {
    const b = new PolyBuilder(terrain);
    for (const { item: [h, ...poly], index: i } of cell) {
      const tall = h > 220;
      const look = looks[i];
      b.extrude(poly, h / 10, new THREE.Color(look?.wall ?? pick(tall ? TOWERS : FACADES, i, 7919)), {
        seed: (i % 500) * 12, pitched: h <= 130 && !look?.fascia,
        roof: new THREE.Color(look?.roof ?? pick(tall ? SLABS : ZINC, i, 6101)),
        style: 0.05 + ((i * 0.61803) % 0.9), dado: look?.dado, fascia: look?.fascia,
      });
    }
    const mesh = new THREE.Mesh(b.build(), material);
    mesh.castShadow = mesh.receiveShadow = true;
    group.add(mesh);
  }
  return group;
}
