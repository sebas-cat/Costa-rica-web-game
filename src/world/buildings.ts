import * as THREE from 'three';
import type { City } from '../geo.ts';
import { buildingMaterial } from './buildingMaterial.ts';
import { PolyBuilder } from './geometry.ts';
import { byCell } from './scatter.ts';
import type { Terrain } from './terrain.ts';

// Painted stucco on low buildings, bare concrete and glass on towers, zinc sheet on most roofs.
const FACADES = [0xe8dfc8, 0xe9e6de, 0xd9c08f, 0xc9a075, 0xd6a08c, 0xeceae4, 0xb9c6bb, 0x9fb4bf, 0xeae6dc, 0xc9c1b4, 0x8c98a8, 0xb2ada4, 0xe6d5c3, 0xb98d78, 0xdedad0, 0x6f7681, 0xdccb92, 0x93a698];
const TOWERS = [0xc9c7c0, 0xb5b8ba, 0xd6d0c2, 0x9fadb5, 0xbdb3a4];
const ZINC = [0x9d9b95, 0x858683, 0xaca69b, 0x8a5243, 0x7a4538, 0x96654f, 0x74807d, 0x8f4f42];
const SLABS = [0xa5a198, 0x93908a, 0xb3aea4];

// Two barrios with their own look, for buildings up to 13 m: [west, south, east, north] in metres.
const BARRIOS = [
  { box: [1150, -70, 2050, 620], walls: [0xf1ece0, 0xe9d9b8, 0xe2c9a0, 0xd9b48c, 0xf4f1ea, 0xc9d0c4, 0xb9846a, 0xdcd6cb], roofs: [0xa9775c, 0x9a6b54, 0xb08468, 0x8f6656, 0xa27460, 0x8d8f8a] }, // Escalante: clay tile
  { box: [-4300, -460, -1900, 1000], walls: [0xf0ede6, 0xe8dcc2, 0xe2d5b0, 0xd9dcd8, 0xf3f1ec, 0xcfd3d6], roofs: [0x955248, 0x88504a, 0xa0604f, 0x955248, 0xa99468, 0x70876c, 0x9a9b96] }, // Around La Sabana: red sheet roofs
  { box: [-160, 330, 760, 740], walls: [0xe9dfc4, 0xc9d8cc, 0xe7c9bd, 0xb9cbd6, 0xf0ece2, 0xd9c79b, 0xcdb7c4, 0xa9bfa9], roofs: [0x86574e, 0x7a4d47, 0x9a9b96, 0x8f6252, 0x6f7a76] }, // Amon-Otoya: painted wood, red zinc
];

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
      const [e, n] = [poly[0][0] / 10, poly[0][1] / 10];
      const barrio = h <= 130 ? BARRIOS.find(({ box: [w, s, x, y] }) => e > w && e < x && n > s && n < y) : undefined;
      b.extrude(poly, h / 10, new THREE.Color(look?.wall ?? pick(barrio?.walls ?? (tall ? TOWERS : FACADES), i, 7919)), {
        seed: (i % 500) * 12, pitched: h <= 130 && !look?.fascia,
        roof: new THREE.Color(look?.roof ?? pick(barrio?.roofs ?? (tall ? SLABS : ZINC), i, 6101)),
        style: 0.05 + ((i * 0.61803) % 0.9), dado: look?.dado, fascia: look?.fascia,
      });
    }
    const mesh = new THREE.Mesh(b.build(), material);
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.renderOrder = -70; // before the ground, which then skips everything they hide
    group.add(mesh);
  }
  return group;
}
