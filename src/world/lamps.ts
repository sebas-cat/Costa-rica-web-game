import * as THREE from 'three';
import type { City } from '../geo.ts';
import { nightUniform } from '../lighting/dayNight.ts';

const POST_H = 5;

/** Streetlamps along the Avenida Central boulevard: posts, glowing heads and painted pools of light. */
export function createLamps(lamps: City['lamps']) {
  const group = new THREE.Group();
  const instanced = (geo: THREE.BufferGeometry, mat: THREE.Material) => {
    const mesh = new THREE.InstancedMesh(geo, mat, lamps.length);
    lamps.forEach(([e, n], i) => mesh.setMatrixAt(i, new THREE.Matrix4().makeTranslation(e, 0, -n)));
    group.add(mesh);
    return mesh;
  };
  instanced(new THREE.CylinderGeometry(0.07, 0.11, POST_H, 6).translate(0, POST_H / 2, 0), new THREE.MeshLambertMaterial({ color: 0x2f3b3a }));

  const head = new THREE.MeshLambertMaterial({ color: 0xf3ead2, emissive: 0xffc26b });
  instanced(new THREE.SphereGeometry(0.32, 10, 8).translate(0, POST_H + 0.2, 0), head);

  // shortcut: light pools are painted on the ground, use real lights if lamps must light walls or characters
  const pool = instanced(new THREE.CircleGeometry(11, 24).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
    uniforms: { uNight: nightUniform }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.); }`,
    fragmentShader: `uniform float uNight; varying vec2 vUv; void main(){ float d = max(1. - length(vUv), 0.); gl_FragColor = vec4(vec3(1., .66, .3) * d * d * .75 * uNight, 1.); }`,
  }));
  pool.renderOrder = -30;
  pool.onBeforeRender = () => { head.emissiveIntensity = nightUniform.value * 3; };
  return group;
}
