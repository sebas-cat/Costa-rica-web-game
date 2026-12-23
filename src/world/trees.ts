import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { City } from '../geo.ts';
import type { Terrain } from './terrain.ts';

/** Street trees at mapped positions; park trees are scattered by the build script. Shapes are 1 m tall and scaled up. */
export function createTrees({ trees, palms }: City, terrain: Terrain) {
  const group = new THREE.Group();
  const plant = (spots: City['trees'], geo: THREE.BufferGeometry, material: THREE.Material, tint?: (c: THREE.Color, i: number) => void) => {
    const mesh = new THREE.InstancedMesh(geo, material, spots.length);
    const m = new THREE.Matrix4();
    const c = new THREE.Color();
    spots.forEach(([e, n, h], i) => {
      mesh.setMatrixAt(i, m.makeRotationY(i * 2.4).scale(new THREE.Vector3(h, h, h)).setPosition(e, terrain.height(e, n) - 0.1, -n));
      if (!tint) return;
      tint(c, i);
      mesh.setColorAt(i, c);
    });
    mesh.castShadow = mesh.receiveShadow = true;
    group.add(mesh);
  };
  const bark = new THREE.MeshLambertMaterial({ color: 0x6b5442 });
  plant(trees, new THREE.CylinderGeometry(0.013, 0.023, 0.5, 5, 1, true).translate(0, 0.25, 0), bark);
  plant(trees, crown(), new THREE.MeshLambertMaterial({ flatShading: true }), (c, i) => {
    // One tree in forty is in red flower, like the one in Parque España.
    if (i % 40 === 7) c.setHSL(0.02, 0.65, 0.27);
    else c.setHSL(0.23 + ((i * 37) % 10) / 110, 0.34, 0.17 + ((i * 53) % 10) / 80);
  });
  plant(palms, new THREE.CylinderGeometry(0.014, 0.022, 0.86, 7, 1, true).translate(0, 0.43, 0), new THREE.MeshLambertMaterial({ color: 0xa39c8e }));
  plant(palms, fronds(), new THREE.MeshLambertMaterial({ color: 0x4c7a3a, side: THREE.DoubleSide }));
  return group;
}

/** Lumpy, broad canopy. */
function crown() {
  const g = new THREE.IcosahedronGeometry(0.36, 1);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const [x, y, z] = [p.getX(i), p.getY(i), p.getZ(i)];
    const k = 1 + 0.2 * Math.sin(x * 17 + 1) * Math.cos(z * 15) + 0.12 * Math.sin(y * 21);
    p.setXYZ(i, x * k * 1.08, y * k * 0.78 + 0.7, z * k * 1.08);
  }
  return g;
}

function fronds() {
  return mergeGeometries(Array.from({ length: 13 }, (_, i) => {
    const leaf = new THREE.PlaneGeometry(0.3, 0.05, 4, 1).rotateX(-Math.PI / 2).translate(0.15, 0, 0);
    const p = leaf.attributes.position;
    for (let v = 0; v < p.count; v++) {
      const x = p.getX(v);
      p.setY(v, 0.86 + x * (i % 2 ? 0.75 : 0.35) - x * x * (i % 2 ? 3 : 3.4) - Math.abs(p.getZ(v)) * 0.6);
      p.setZ(v, p.getZ(v) * (1.15 - x * 3));
    }
    leaf.computeVertexNormals();
    return leaf.rotateY((i / 13) * Math.PI * 2);
  }))!;
}
