import * as THREE from 'three';
import { nightUniform } from '../lighting/dayNight.ts';

/** Vertex-coloured whitebox material with a faint window grid by day, lit windows and optional floodlighting by night. */
export function buildingMaterial(flood = 0) {
  const mat = new THREE.MeshLambertMaterial({ vertexColors: true });
  mat.onBeforeCompile = (s) => {
    s.uniforms.uNight = nightUniform;
    s.uniforms.uFlood = { value: flood };
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec2 wall; varying vec2 vWall;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWall = wall;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float uNight, uFlood; varying vec2 vWall;')
      .replace('#include <emissivemap_fragment>', `
        if (vWall.x < -.5) {
          totalEmissiveRadiance += uNight * vec3(1., .5, .16) * .75;
        } else if (vWall.y >= 0.) {
          vec2 cell = vWall / vec2(3., 3.4), f = fract(cell), id = floor(cell);
          float pane = (1. - step(.01, uFlood)) * step(.25, f.x) * step(f.x, .75) * step(.3, f.y) * step(f.y, .75);
          float blur = smoothstep(.25, .9, max(fwidth(cell.x), fwidth(cell.y)));
          float rnd = fract(sin(dot(id, vec2(12.9898, 78.233))) * 43758.5453);
          float lit = mix(pane * step(rnd, .3), .07, blur);
          diffuseColor.rgb *= 1. - .22 * mix(pane, .22 * (1. - step(.01, uFlood)), blur);
          totalEmissiveRadiance += uNight * lit * mix(vec3(1., .72, .38), vec3(.85, .92, 1.), step(.24, rnd)) * (1. - uFlood);
          // Lamps sit low and to the west: undersides and west faces catch the most light.
          vec3 wn = inverseTransformDirection(normal, viewMatrix);
          float uplight = .3 + .7 * max(-wn.x, 0.) + .35 * max(-wn.y, 0.) + .25 * abs(wn.z);
          totalEmissiveRadiance += uNight * uFlood * diffuseColor.rgb * vec3(1., .74, .42) * (.12 + .75 * exp(-vWall.y / 11.)) * uplight;
        }`);
  };
  mat.customProgramCacheKey = () => 'building';
  return mat;
}
