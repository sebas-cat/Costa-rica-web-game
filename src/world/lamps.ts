import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { City } from '../geo.ts';
import { scatter } from './scatter.ts';
import type { Terrain } from './terrain.ts';
import { nightUniform } from '../lighting/dayNight.ts';

/**
 * Streetlamps with glowing heads and painted pools of light. `height` and `reach` in metres.
 * Spots with an angle get a curved arm and bell shade over the road, as on Avenida 2; the rest get a globe.
 */
export function createLamps(lamps: City['lamps'] | City['streetLamps'], terrain: Terrain, height: number, reach: number, color: THREE.ColorRepresentation) {
  const group = new THREE.Group();
  const instanced = (geo: THREE.BufferGeometry, mat: THREE.Material, far?: number, tilt?: boolean) => {
    const cells = scatter(lamps, geo, mat, terrain, { far, tilt, night: tilt });
    group.add(cells);
    return cells;
  };
  const arm = lamps[0].length === 3;
  const post: THREE.BufferGeometry[] = [new THREE.CylinderGeometry(0.07, 0.11, height, 4, 1, true).translate(0, height / 2, 0)];
  if (arm) post.push(
    new THREE.TorusGeometry(0.7, 0.05, 3, 6, Math.PI).translate(0.7, height, 0),
    new THREE.CylinderGeometry(0.08, 0.38, 0.4, 7, 1, true).translate(1.4, height - 0.1, 0),
  );
  instanced(mergeGeometries(post)!, new THREE.MeshLambertMaterial({ color: 0x2f3b3a, side: THREE.DoubleSide }), 900);

  const head = new THREE.MeshLambertMaterial({ color: 0xf3ead2, emissive: color });
  const heads = instanced(arm ? new THREE.IcosahedronGeometry(0.24, 0).translate(1.4, height - 0.28, 0) : new THREE.IcosahedronGeometry(0.32, 1).translate(0, height + 0.2, 0), head, 900);

  // shortcut: light pools are painted on the ground, use real lights if lamps must light walls or characters
  const pool = instanced(new THREE.CircleGeometry(reach, 24).rotateX(-Math.PI / 2).translate(0, 0.05, 0), new THREE.ShaderMaterial({
    uniforms: { uNight: nightUniform, uColor: { value: new THREE.Color(color) } }, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -400, blending: THREE.AdditiveBlending,
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.); }`,
    fragmentShader: `uniform float uNight; uniform vec3 uColor; varying vec2 vUv; void main(){ float d = max(1. - length(vUv), 0.); gl_FragColor = vec4(pow(uColor * d * d * .6 * uNight, vec3(2.2)), 1.);
      #include <colorspace_fragment>
    }`,
  }), undefined, true);
  for (const cell of pool.children) {
    cell.castShadow = cell.receiveShadow = false;
    cell.renderOrder = -45;
  }
  for (const cell of heads.children) cell.onBeforeRender = () => { head.emissiveIntensity = nightUniform.value * 3; };
  return group;
}

/** Metres. */
export const LAMP_HEIGHT = { walk: 5, street: 7.5 };

/** Where the light of every lamp comes from, in scene coordinates. */
export function lampHeads({ lamps, streetLamps }: City, terrain: Terrain) {
  const head = (e: number, n: number, up: number) => new THREE.Vector3(e, terrain.height(e, n) + up, -n);
  return [
    ...lamps.map(([e, n]) => head(e, n, LAMP_HEIGHT.walk)),
    ...streetLamps.map(([e, n, deg]) => {
      const a = THREE.MathUtils.degToRad(deg);
      return head(e + Math.cos(a) * 1.4, n + Math.sin(a) * 1.4, LAMP_HEIGHT.street - 0.5);
    }),
  ];
}
