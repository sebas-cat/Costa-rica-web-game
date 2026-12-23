import * as THREE from 'three';
import { nightUniform } from '../lighting/dayNight.ts';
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

/** Ground material with a tile pattern aligned to the street grid. `size` in metres. */
export function pavedMaterial(size: number, contrast: number, checker = false) {
  const mat = groundMaterial({ vertexColors: true });
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uTile: { value: size }, uContrast: { value: contrast }, uChecker: { value: checker ? 1 : 0 } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vGround;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvGround = mat2(.9954, .0958, -.0958, .9954) * position.xz;'); // 5.5 degrees
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uTile, uContrast, uChecker; varying vec2 vGround;')
      .replace('#include <color_fragment>', `#include <color_fragment>
        vec2 t = vGround / uTile, f = fract(t);
        float fade = 1. - smoothstep(.15, .6, max(fwidth(t.x), fwidth(t.y)));
        float joint = 1. - step(.05, f.x) * step(.05, f.y);
        float square = mod(floor(t.x) + floor(t.y), 2.);
        diffuseColor.rgb *= 1. - uContrast * mix(uChecker * .5 , mix(joint, square, uChecker), fade);`);
  };
  mat.customProgramCacheKey = () => 'paved';
  return mat;
}

const LAYERS: [keyof City['ground'], number, number, THREE.Material][] = [
  ['sidewalk', -59, 0xb9b4aa, pavedMaterial(1, 0.18)],
  ['park', -58, 0x7f9f68, groundMaterial({ vertexColors: true })],
  ['pedestrian', -57, 0xc3a593, pavedMaterial(0.8, 0.22)],
  ['plaza', -56, 0xcdbda6, pavedMaterial(1.5, 0.18)],
  ['road', -55, 0x54575c, groundMaterial({ vertexColors: true })],
  ['beds', -52, 0x7f9f68, groundMaterial({ vertexColors: true })],
];

export function createGround(city: City) {
  const group = new THREE.Group();
  const base = new THREE.Mesh(new THREE.CircleGeometry(WORLD_RADIUS, 96).rotateX(-Math.PI / 2), groundMaterial({ color: 0xa7a596 }));
  base.renderOrder = -60;
  group.add(base);
  for (const [key, order, color, material] of LAYERS) {
    const b = new PolyBuilder();
    for (const p of city.ground[key]) b.flat(p, 0, new THREE.Color(color));
    const mesh = new THREE.Mesh(b.build(), material);
    mesh.renderOrder = order;
    group.add(mesh);
  }
  group.add(laneDashes(city.dashes), zebras(city.zebras), streetNames(city.streets));
  group.children.forEach((m) => (m.receiveShadow = true));
  return group;
}

const onRoad = (e: number, n: number, deg: number, scale: THREE.Vector3) => new THREE.Matrix4()
  .makeRotationY(THREE.MathUtils.degToRad(deg)).scale(scale).setPosition(e, 0, -n);
const paintPlane = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);

function laneDashes(dashes: City['dashes']) {
  const mesh = new THREE.InstancedMesh(paintPlane, groundMaterial(), dashes.length);
  dashes.forEach(([e, n, deg, yellow], i) => {
    mesh.setMatrixAt(i, onRoad(e, n, deg, new THREE.Vector3(3, 1, 0.16)));
    mesh.setColorAt(i, new THREE.Color(yellow ? 0xd9a93a : 0xd9d9d4));
  });
  mesh.renderOrder = -51;
  return mesh;
}

function zebras(list: City['zebras']) {
  const canvas = document.createElement('canvas');
  canvas.width = 4;
  canvas.height = 128;
  const ctx = canvas.getContext('2d')!;
  ctx.fillStyle = '#fff';
  for (let y = 4; y < 128; y += 16) ctx.fillRect(0, y, 4, 8);
  const map = new THREE.CanvasTexture(canvas);
  map.anisotropy = 8;
  const mesh = new THREE.InstancedMesh(paintPlane, groundMaterial({ color: 0xdedcd4, map, transparent: true }), list.length);
  list.forEach(([e, n, deg, width], i) => mesh.setMatrixAt(i, onRoad(e, n, deg, new THREE.Vector3(2.8, 1, width))));
  mesh.renderOrder = -51;
  return mesh;
}

/** Street names painted on the asphalt, one mesh per distinct name. */
function streetNames(streets: City['streets']) {
  const group = new THREE.Group();
  const byName = Map.groupBy(streets, (s) => s[0]);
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
    const mesh = new THREE.InstancedMesh(paintPlane, new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false }), spots.length);
    spots.forEach(([, e, n, deg], i) => mesh.setMatrixAt(i, onRoad(e, n, deg, new THREE.Vector3(26, 1, 4.9))));
    mesh.onBeforeRender = () => mesh.material.color.setScalar(1 - 0.7 * nightUniform.value);
    mesh.renderOrder = -50;
    group.add(mesh);
  }
  return group;
}
