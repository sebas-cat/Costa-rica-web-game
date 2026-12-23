import * as THREE from 'three';
import type { City } from '../geo.ts';
import { nightUniform } from '../lighting/dayNight.ts';

/** Streetlamps: posts, glowing heads and painted pools of light. `height` and `reach` in metres. */
export function createLamps(lamps: City['lamps'], height: number, reach: number, color: THREE.ColorRepresentation) {
  const group = new THREE.Group();
  const instanced = (geo: THREE.BufferGeometry, mat: THREE.Material) => {
    const mesh = new THREE.InstancedMesh(geo, mat, lamps.length);
    lamps.forEach(([e, n], i) => mesh.setMatrixAt(i, new THREE.Matrix4().makeTranslation(e, 0, -n)));
    group.add(mesh);
    return mesh;
  };
  instanced(new THREE.CylinderGeometry(0.07, 0.11, height, 6).translate(0, height / 2, 0), new THREE.MeshLambertMaterial({ color: 0x2f3b3a }));

  const head = new THREE.MeshLambertMaterial({ color: 0xf3ead2, emissive: color });
  instanced(new THREE.SphereGeometry(0.32, 8, 6).translate(0, height + 0.2, 0), head);

  // shortcut: light pools are painted on the ground, use real lights if lamps must light walls or characters
  const pool = instanced(new THREE.CircleGeometry(reach, 24).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
    uniforms: { uNight: nightUniform, uColor: { value: new THREE.Color(color) } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.); }`,
    fragmentShader: `uniform float uNight; uniform vec3 uColor; varying vec2 vUv; void main(){ float d = max(1. - length(vUv), 0.); gl_FragColor = vec4(uColor * d * d * .6 * uNight, 1.); }`,
  }));
  pool.renderOrder = -30;
  pool.onBeforeRender = () => { head.emissiveIntensity = nightUniform.value * 3; };
  return group;
}
