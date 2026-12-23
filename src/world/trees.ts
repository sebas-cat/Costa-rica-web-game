import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { City } from '../geo.ts';
import { scatter } from './scatter.ts';
import type { Terrain } from './terrain.ts';

/** Street trees at mapped positions; park trees are scattered by the build script. Shapes are 1 m tall and scaled up. */
export function createTrees({ trees, palms }: City, terrain: Terrain) {
  const plant = (spots: City['trees'], geo: THREE.BufferGeometry, material: THREE.Material, options?: Parameters<typeof scatter>[4]) =>
    scatter(spots, geo, material, terrain, { sized: true, ...options });
  const group = new THREE.Group();
  group.add(
    plant(trees, trunk(), new THREE.MeshLambertMaterial({ color: 0x6f5f50 }), { far: 700 }),
    plant(trees, crown(46, 0.29), leafMaterial(), { far: 150, beyond: crown(15, 0.48), tint: (c, i) => {
      // One tree in forty is in red flower, like the one in Parque España.
      if (i % 40 === 7) c.setHSL(0.02, 0.6, 0.42);
      else c.setHSL(0.21 + ((i * 37) % 10) / 90, 0.42, 0.36 + ((i * 53) % 10) / 55);
    } }),
    plant(palms, new THREE.CylinderGeometry(0.014, 0.022, 0.86, 7, 1, true).translate(0, 0.43, 0), new THREE.MeshLambertMaterial({ color: 0xa39c8e })),
    plant(palms, fronds(), new THREE.MeshLambertMaterial({ color: 0x4c7a3a, side: THREE.DoubleSide })),
  );
  return group;
}

function trunk() {
  const parts: THREE.BufferGeometry[] = [new THREE.CylinderGeometry(0.014, 0.026, 0.42, 6, 1, true).translate(0, 0.2, 0)];
  for (let i = 0; i < 4; i++) parts.push(new THREE.CylinderGeometry(0.005, 0.011, 0.34, 4, 1, true)
    .translate(0, 0.17, 0).rotateZ(0.55 + (i % 2) * 0.25).rotateY(i * 1.7).translate(0, 0.36, 0));
  return mergeGeometries(parts)!;
}

/** Canopy of crossed leaf cards. Normals point outward from the middle, which gives soft, rounded shading. */
function crown(count: number, size: number) {
  const cards: THREE.BufferGeometry[] = [];
  for (let i = 0; i < count; i++) {
    // Even spread over a flattened ball, denser toward the outside.
    const y = 1 - (2 * (i + 0.5)) / count;
    const a = i * 2.39996;
    const r = 0.18 + 0.15 * ((i * 7) % 5) / 4;
    const ring = Math.sqrt(1 - y * y);
    const at = new THREE.Vector3(Math.cos(a) * ring * r * 1.25, y * r * 0.85, Math.sin(a) * ring * r * 1.25);
    const card = new THREE.PlaneGeometry(size, size).rotateX(i * 1.3).rotateY(a).rotateZ((i % 3) * 0.5).translate(at.x, at.y + 0.68, at.z);
    const [p, n] = [card.attributes.position, card.attributes.normal];
    for (let v = 0; v < p.count; v++) {
      const out = new THREE.Vector3(p.getX(v), (p.getY(v) - 0.6) * 1.3, p.getZ(v)).normalize();
      n.setXYZ(v, out.x, out.y, out.z);
    }
    cards.push(card);
  }
  return mergeGeometries(cards)!;
}

function leafMaterial() {
  const size = 256;
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = size;
  const c = canvas.getContext('2d')!;
  // Faint fill so that smaller mipmaps fade to leaf colour, not black.
  c.fillStyle = 'rgba(150,150,150,0.02)';
  c.fillRect(0, 0, size, size);
  for (let i = 0; i < 420; i++) {
    const a = i * 2.39996, r = Math.sqrt(i / 420) * size * 0.45;
    const shade = 120 + ((i * 73) % 110);
    c.save();
    c.translate(size / 2 + Math.cos(a) * r, size / 2 + Math.sin(a) * r);
    c.rotate(i * 1.9);
    c.fillStyle = `rgb(${shade},${shade},${shade * 0.9})`;
    c.beginPath();
    c.ellipse(0, 0, 11, 4.2, 0, 0, Math.PI * 2);
    c.fill();
    c.restore();
  }
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  const material = new THREE.MeshLambertMaterial({ map, alphaTest: 0.4, side: THREE.DoubleSide });
  material.onBeforeCompile = (s) => {
    // Drop cards seen nearly edge-on, which would smear.
    s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      vec3 flat_ = normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition)));
      if (abs(dot(flat_, normalize(vViewPosition))) < .3) discard;`);
    // Keep the outward normals on both sides of a card.
    s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', 'float faceDirection = 1.; vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;');
  };
  return material;
}

function fronds() {
  return mergeGeometries(Array.from({ length: 17 }, (_, i) => {
    const leaf = new THREE.PlaneGeometry(0.3, 0.045, 5, 1).rotateX(-Math.PI / 2).translate(0.15, 0, 0);
    const p = leaf.attributes.position;
    for (let v = 0; v < p.count; v++) {
      const x = p.getX(v);
      p.setY(v, 0.86 + x * (i % 2 ? 0.75 : 0.35) - x * x * (i % 2 ? 3 : 3.4) - Math.abs(p.getZ(v)) * 0.6);
      p.setZ(v, p.getZ(v) * (1.15 - x * 3));
    }
    leaf.computeVertexNormals();
    return leaf.rotateY((i / 17) * Math.PI * 2);
  }))!;
}
