import * as THREE from 'three';
import { nightUniform, skyUniforms } from '../lighting/dayNight.ts';
import type { City } from '../geo.ts';
import { NOISE } from './buildingMaterial.ts';
import { PolyBuilder } from './geometry.ts';
import { tiles } from './scatter.ts';
import type { Terrain } from './terrain.ts';

export const WORLD_RADIUS = 9000;

/**
 * Only the bare terrain writes depth. Every layer on it follows the same triangles and is painted in
 * renderOrder with a small depth offset, so stacked layers never flicker, even from 3 km up.
 */
export function groundMaterial(params: THREE.MeshLambertMaterialParameters = {}) {
  return new THREE.MeshLambertMaterial({ depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -8, ...params });
}

/** Ground material with a tile pattern aligned to the street grid. `size` in metres. */
export function pavedMaterial(size: number, contrast: number, checker = false, joints?: number) {
  const mat = groundMaterial({ vertexColors: true });
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uTile: { value: size }, uContrast: { value: contrast }, uChecker: { value: checker ? 1 : 0 },
      uJoint: { value: new THREE.Color(joints ?? 0) }, uJointed: { value: joints === undefined ? 0 : 1 } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vGround;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvGround = mat2(.9954, .0958, -.0958, .9954) * position.xz;'); // 5.5 degrees
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uTile, uContrast, uChecker, uJointed; uniform vec3 uJoint; varying vec2 vGround;\n' + NOISE)
      .replace('#include <color_fragment>', `#include <color_fragment>
        vec2 t = vGround / uTile, f = fract(t);
        float fade = 1. - smoothstep(.15, .6, max(fwidth(t.x), fwidth(t.y)));
        float gap = mix(.05, .11, uJointed), joint = 1. - step(gap, f.x) * step(gap, f.y);
        float square = mod(floor(t.x) + floor(t.y), 2.);
        diffuseColor.rgb *= 1. - uContrast * mix(uChecker * .5 , mix(joint, square, uChecker), fade);
        diffuseColor.rgb = mix(diffuseColor.rgb, uJoint, uJointed * mix(.2, joint, fade));
        // Worn, patched surface.
        float wear = noise2(vGround * .18) * .5 + noise2(vGround * .9) * .3 + noise2(vGround * 5.) * .2 * fade;
        diffuseColor.rgb *= .84 + .32 * wear;`);
  };
  mat.customProgramCacheKey = () => 'paved';
  return mat;
}

/** Still water: ripples and a reflection of the sky. */
function waterMaterial() {
  const mat = groundMaterial({ vertexColors: true });
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uTop: skyUniforms.top, uHorizon: skyUniforms.horizon });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vGround;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvGround = position.xz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform vec3 uTop, uHorizon; varying vec2 vGround;\n${NOISE}`)
      .replace('#include <emissivemap_fragment>', `
        vec3 view = normalize(vViewPosition);
        vec3 ripple = normalize(normal + (vec3(noise2(vGround * 1.7), noise2(vGround * 1.9 + 7.), noise2(vGround * 1.3 + 3.)) - .5) * .12);
        float fresnel = .08 + .8 * pow(1. - max(dot(view, ripple), 0.), 3.);
        diffuseColor.rgb *= 1. - fresnel;
        totalEmissiveRadiance += mix(uHorizon, uTop, clamp(inverseTransformDirection(reflect(-view, ripple), viewMatrix).y, 0., 1.)) * fresnel * .8;`);
  };
  mat.customProgramCacheKey = () => 'water';
  return mat;
}

const LAYERS: [keyof City['ground'], number, number, THREE.Material][] = [
  ['sidewalk', -59, 0xc2b0a4, pavedMaterial(0.9, 0.3)],
  ['park', -58, 0x7f9f68, groundMaterial({ vertexColors: true })],
  ['pedestrian', -57, 0xc3a593, pavedMaterial(0.8, 0.22)],
  ['plaza', -56, 0xcdbda6, pavedMaterial(1.5, 0.18)],
  ['pavers', -56.95, 0x8f8a82, pavedMaterial(0.4, 0.3)],
  ['bandred', -56.9, 0xa06a5c, pavedMaterial(0.8, 0.22)],
  ['bandgrey', -56.8, 0x99988a, pavedMaterial(1.2, 0.18)],
  ['bandochre', -56.7, 0xc2a068, pavedMaterial(0.6, 0.22)],
  ['drain', -56.65, 0x4a4c50, pavedMaterial(0.1, 0.6)],
  ['bikeedge', -54.6, 0x5fae5c, groundMaterial({ vertexColors: true })],
  ['bike', -54.5, 0x4a80c0, groundMaterial({ vertexColors: true })],
  ['damas', -55.5, 0xd2ccc0, pavedMaterial(0.85, 0, false, 0x8a4a3c)],
  ['road', -55, 0x54575c, pavedMaterial(4, 0)],
  ['pitch', -57.5, 0x7fae58, pavedMaterial(9, 0.1, true)],
  ['track', -57.4, 0xa9583f, groundMaterial({ vertexColors: true })],
  ['water', -56.5, 0x4d6e6d, waterMaterial()],
  ['rail', -54, 0x8a7d6d, pavedMaterial(0.6, 0.3)],
  ['beds', -52, 0x7f9f68, groundMaterial({ vertexColors: true })],
];

export function createGround(city: City, terrain: Terrain) {
  const group = new THREE.Group();
  const add = (geo: THREE.BufferGeometry, material: THREE.Material, order: number, far?: number) => {
    for (const mesh of tiles(geo, material, far)) {
      mesh.renderOrder = order;
      mesh.receiveShadow = true;
      group.add(mesh);
    }
  };
  const bare = new THREE.MeshLambertMaterial({ color: 0xa7a596 });
  const around = new THREE.Mesh(surroundings(terrain), bare);
  around.renderOrder = -61;
  around.receiveShadow = true;
  group.add(around);
  add(surface(terrain), bare, -60);
  for (const [key, order, color, material] of LAYERS) {
    const b = new PolyBuilder(terrain, true);
    for (const p of city.ground[key]) b.ground(p, new THREE.Color(color));
    add(b.build(), material, order);
  }
  // Raised edges of park beds and sidewalks.
  const kerbs = new PolyBuilder(terrain, true);
  for (const p of city.ground.kerbs) kerbs.extrude(p, 0.35, new THREE.Color(0xc4bdae));
  for (const p of city.ground.hedges) kerbs.extrude(p, 0.75, new THREE.Color(0x4f7236));
  for (const line of city.curbs.yellow) kerbs.kerb(line, new THREE.Color(0xd8ae3c));
  for (const line of city.curbs.plain) kerbs.kerb(line, new THREE.Color(0xb7b2a6));
  for (const line of city.rails) kerbs.kerb(line, new THREE.Color(0x8b8580), 0.08);
  add(kerbs.build(), new THREE.MeshLambertMaterial({ vertexColors: true }), 0, 500);
  add(roadPaint(city, terrain), groundMaterial({ vertexColors: true }), -51);
  group.add(streetNames(city.streets, terrain));
  return group;
}

/** The terrain grid itself. Its diagonal must match Terrain.height. */
function surface(terrain: Terrain) {
  const { x0, y0, step, nx, ny } = terrain.grid;
  const pos: number[] = [], normal: number[] = [], index: number[] = [];
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const e = x0 + i * step, n = y0 + j * step;
    const [ne, nn, up] = terrain.normal(e, n);
    pos.push(e, terrain.node(i, j), -n);
    normal.push(ne, up, -nn);
    if (i && j) {
      const d = j * nx + i, b = d - nx, c = d - 1, a = b - 1;
      index.push(a, b, d, a, d, c);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(normal, 3));
  geo.setIndex(index);
  return geo;
}

/** Flat land from the edge of the grid to the horizon. */
function surroundings(terrain: Terrain) {
  const { x0, y0, step, nx, ny } = terrain.grid;
  const shape = new THREE.Shape().absarc(0, 0, WORLD_RADIUS, 0, Math.PI * 2, false);
  const [x1, y1] = [x0 + (nx - 1) * step, y0 + (ny - 1) * step];
  shape.holes.push(new THREE.Path([[x0, y0], [x0, y1], [x1, y1], [x1, y0]].map(([x, y]) => new THREE.Vector2(x, y))));
  return new THREE.ShapeGeometry(shape, 64).rotateX(-Math.PI / 2).translate(0, terrain.node(0, 0), 0);
}

/** Corners of a w x h rectangle turned by `deg`, counter-clockwise from its lower left. */
function rectangle(e: number, n: number, deg: number, w: number, h: number, shift = 0): [number, number][] {
  const [c, s] = [Math.cos(THREE.MathUtils.degToRad(deg)), Math.sin(THREE.MathUtils.degToRad(deg))];
  return [[-w, -h], [w, -h], [w, h], [-w, h]].map(([x, y]) => {
    const [u, v] = [x / 2, y / 2 + shift];
    return [e + c * u - s * v, n + s * u + c * v];
  });
}

/** Lane dashes and zebra crossings. */
function roadPaint({ dashes, zebras, cars }: City, terrain: Terrain) {
  const b = new PolyBuilder(terrain, true);
  const white = new THREE.Color(0xd9d9d4), yellow = new THREE.Color(0xd9a93a);
  for (const [e, n, deg, isYellow] of dashes) b.drape(rectangle(e, n, deg, 3, 0.16), isYellow ? yellow : white);
  for (const [e, n, deg, width] of zebras) {
    const stripes = Math.floor(width / 1.1);
    for (let i = 0; i < stripes; i++) b.drape(rectangle(e, n, deg, 2.8, 0.55, (i - (stripes - 1) / 2) * (width / stripes)), white);
  }
  // Parking bays: a T at the end of each occupied bay.
  for (const [e, n, deg] of cars) for (const [x, w, h] of [[3, 0.12, 1.9], [3, 0.7, 0.12]]) {
    const [c, s] = [Math.cos(THREE.MathUtils.degToRad(deg)), Math.sin(THREE.MathUtils.degToRad(deg))];
    const y = h > 1 ? 0 : 0.95;
    b.drape(rectangle(e + c * x - s * y, n + s * x + c * y, deg, w, h), white);
  }
  return b.build();
}

/** Street names painted on the asphalt. All names share one texture and one draw call. */
function streetNames(streets: City['streets'], terrain: Terrain) {
  const names = [...new Set(streets.map((s) => s[0]))];
  const [cw, ch, cols] = [256, 48, 8];
  const rows = Math.ceil(names.length / cols);
  const canvas = document.createElement('canvas');
  canvas.width = cw * cols;
  canvas.height = ch * rows;
  const ctx = canvas.getContext('2d')!;
  Object.assign(ctx, { font: '600 36px system-ui, sans-serif', textAlign: 'center', textBaseline: 'middle', lineWidth: 6, strokeStyle: '#2b2e33', fillStyle: '#fff' });
  names.forEach((text, i) => {
    const [x, y] = [((i % cols) + 0.5) * cw, (Math.floor(i / cols) + 0.5) * ch];
    ctx.strokeText(text, x, y, cw - 12);
    ctx.fillText(text, x, y, cw - 12);
  });
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 8;

  const pos: number[] = [], uv: number[] = [], index: number[] = [];
  const [w, h] = [26, 4.9];
  for (const [text, e, n, deg] of streets) {
    const cell = names.indexOf(text);
    const [c, s] = [Math.cos(THREE.MathUtils.degToRad(deg)), Math.sin(THREE.MathUtils.degToRad(deg))];
    for (const piece of terrain.split(rectangle(e, n, deg, w, h))) {
      const base = pos.length / 3;
      for (const [x, y] of piece) {
        const [u, v] = [((x - e) * c + (y - n) * s) / w + 0.5, ((y - n) * c - (x - e) * s) / h + 0.5];
        pos.push(x, terrain.height(x, y), -y);
        uv.push(((cell % cols) + u) / cols, 1 - (Math.floor(cell / cols) + 1 - v) / rows);
      }
      for (let i = 2; i < piece.length; i++) index.push(base, base + i - 1, base + i);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(index);
  const material = new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -8 });
  const mesh = new THREE.Mesh(geo, material);
  mesh.onBeforeRender = () => material.color.setScalar(1 - 0.7 * nightUniform.value);
  mesh.renderOrder = -50;
  return mesh;
}
