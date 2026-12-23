import * as THREE from 'three';
import type { City } from '../geo.ts';
import type { Terrain } from './terrain.ts';

/** Street trees at mapped positions; park trees are scattered by the build script. */
export function createTrees(trees: City['trees'], terrain: Terrain) {
  const group = new THREE.Group();
  const trunk = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.025, 0.04, 0.5, 5, 1, true).translate(0, 0.25, 0), new THREE.MeshLambertMaterial({ color: 0x6b5442 }), trees.length);
  const crown = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.34, 1).scale(1, 0.85, 1).translate(0, 0.68, 0), new THREE.MeshLambertMaterial({ flatShading: true }), trees.length);
  const m = new THREE.Matrix4();
  const c = new THREE.Color();
  trees.forEach(([e, n, h], i) => {
    m.makeRotationY(i * 2.4).scale(new THREE.Vector3(h, h, h)).setPosition(e, terrain.height(e, n) - 0.1, -n);
    trunk.setMatrixAt(i, m);
    crown.setMatrixAt(i, m);
    crown.setColorAt(i, c.setHSL(0.27 + ((i * 37) % 10) / 160, 0.38, 0.24 + ((i * 53) % 10) / 90));
  });
  group.add(trunk, crown);
  group.children.forEach((o) => (o.castShadow = o.receiveShadow = true));
  return group;
}
