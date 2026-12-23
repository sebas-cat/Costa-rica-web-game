import * as THREE from 'three';
import { nightUniform } from '../lighting/dayNight.ts';

/** Flat painted sign, `w` by `h` metres, drawn on a canvas at `ppm` pixels per metre. Faces +z. */
export function createSign(w: number, h: number, ppm: number, draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void) {
  const canvas = document.createElement('canvas');
  canvas.width = w * ppm;
  canvas.height = h * ppm;
  draw(canvas.getContext('2d')!, canvas.width, canvas.height);
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 8;
  const material = new THREE.MeshLambertMaterial({ map, emissive: 0xffffff, emissiveMap: map });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), material);
  mesh.onBeforeRender = () => { material.emissiveIntensity = nightUniform.value * 0.45; };
  return mesh;
}
