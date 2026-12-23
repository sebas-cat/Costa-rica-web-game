import * as THREE from 'three';
import type { City } from '../geo.ts';
import { WORLD_RADIUS } from './ground.ts';

/** Central Valley skyline from real elevation data: far ranges behind, near hills (Escazú to the southwest) in front. */
export function createHorizon({ near, far }: City['horizon']) {
  const group = new THREE.Group();
  const layer = (angles: number[], radius: number, order: number) => {
    const pos: number[] = [];
    const index: number[] = [];
    for (let i = 0; i <= angles.length; i++) {
      const deg = angles[i % angles.length];
      const az = (i / angles.length) * Math.PI * 2;
      const [x, z] = [Math.sin(az) * radius, -Math.cos(az) * radius];
      pos.push(x, -200, z, x, Math.max(radius * Math.tan(THREE.MathUtils.degToRad(deg)), 0), z);
      if (i) index.push(i * 2 - 2, i * 2 - 1, i * 2, i * 2, i * 2 - 1, i * 2 + 1);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setIndex(index);
    const mat = new THREE.MeshBasicMaterial({ fog: false, depthWrite: false, side: THREE.DoubleSide });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.renderOrder = order;
    group.add(mesh);
    return mat;
  };
  const farMat = layer(far, WORLD_RADIUS, -91);
  const nearMat = layer(near, WORLD_RADIUS - 200, -90);
  /** Hazier with distance. */
  const tint = (hills: THREE.Color, haze: THREE.Color) => {
    farMat.color.copy(hills).lerp(haze, 0.6);
    nearMat.color.copy(hills).lerp(haze, 0.25);
  };
  return { group, tint };
}
