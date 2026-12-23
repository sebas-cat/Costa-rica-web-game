import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { City } from '../geo.ts';
import type { Terrain } from './terrain.ts';
import { nightUniform } from '../lighting/dayNight.ts';

/**
 * Streetlamps with glowing heads and painted pools of light. `height` and `reach` in metres.
 * Spots with an angle get a curved arm and bell shade over the road, as on Avenida 2; the rest get a globe.
 */
export function createLamps(lamps: City['lamps'] | City['streetLamps'], terrain: Terrain, height: number, reach: number, color: THREE.ColorRepresentation) {
  const group = new THREE.Group();
  const instanced = (geo: THREE.BufferGeometry, mat: THREE.Material) => {
    const mesh = new THREE.InstancedMesh(geo, mat, lamps.length);
    lamps.forEach(([e, n, deg = 0], i) => mesh.setMatrixAt(i, new THREE.Matrix4()
      .makeRotationY(THREE.MathUtils.degToRad(deg)).setPosition(e, terrain.height(e, n), -n)));
    group.add(mesh);
    return mesh;
  };
  const arm = lamps[0].length === 3;
  const post: THREE.BufferGeometry[] = [new THREE.CylinderGeometry(0.07, 0.11, height, 4, 1, true).translate(0, height / 2, 0)];
  if (arm) post.push(
    new THREE.TorusGeometry(0.7, 0.05, 3, 6, Math.PI).translate(0.7, height, 0),
    new THREE.CylinderGeometry(0.08, 0.38, 0.4, 7, 1, true).translate(1.4, height - 0.1, 0),
  );
  instanced(mergeGeometries(post)!, new THREE.MeshLambertMaterial({ color: 0x2f3b3a, side: THREE.DoubleSide }));

  const head = new THREE.MeshLambertMaterial({ color: 0xf3ead2, emissive: color });
  instanced(arm ? new THREE.IcosahedronGeometry(0.24, 0).translate(1.4, height - 0.28, 0) : new THREE.IcosahedronGeometry(0.32, 1).translate(0, height + 0.2, 0), head);

  // shortcut: light pools are painted on the ground, use real lights if lamps must light walls or characters
  const up = new THREE.Vector3(0, 1, 0);
  const pool = instanced(new THREE.CircleGeometry(reach, 24).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
    uniforms: { uNight: nightUniform, uColor: { value: new THREE.Color(color) } }, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -400, blending: THREE.AdditiveBlending,
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.); }`,
    fragmentShader: `uniform float uNight; uniform vec3 uColor; varying vec2 vUv; void main(){ float d = max(1. - length(vUv), 0.); gl_FragColor = vec4(uColor * d * d * .6 * uNight, 1.); }`,
  }));
  lamps.forEach(([e, n], i) => {
    const [ne, nn, y] = terrain.normal(e, n);
    const tilt = new THREE.Quaternion().setFromUnitVectors(up, new THREE.Vector3(ne, y, -nn));
    pool.setMatrixAt(i, new THREE.Matrix4().makeRotationFromQuaternion(tilt).setPosition(e, terrain.height(e, n) + 0.05, -n));
  });
  pool.renderOrder = -45;
  pool.onBeforeRender = () => { head.emissiveIntensity = nightUniform.value * 3; };
  return group;
}
