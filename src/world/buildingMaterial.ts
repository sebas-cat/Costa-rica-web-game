import * as THREE from 'three';
import { nightUniform } from '../lighting/dayNight.ts';

/** Vertex-coloured walls. Ordinary buildings get shopfronts and windows; landmarks (flood > 0) get floodlights at night. */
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
          bool shop = vWall.y < 3.4;
          vec2 cell = shop ? vec2(vWall.x / 4., vWall.y / 3.4) : vWall / vec2(3., 3.4), f = fract(cell), id = floor(cell);
          vec4 r = shop ? vec4(.07, .93, .04, .78) : vec4(.25, .75, .3, .75);
          float plain = 1. - step(.01, uFlood);
          float pane = plain * step(r.x, f.x) * step(f.x, r.y) * step(r.z, f.y) * step(f.y, r.w);
          float blur = smoothstep(.25, .9, max(fwidth(vWall.x) / 3., fwidth(vWall.y) / 3.4));
          float rnd = fract(sin(dot(id, vec2(12.9898, 78.233))) * 43758.5453);
          // Shopfronts are glass, or a rolled-down metal shutter.
          vec3 fill = shop && rnd > .55 ? vec3(.36, .36, .35) * (.85 + .15 * step(.5, fract(vWall.y * 5.))) : vec3(.1, .13, .16);
          diffuseColor.rgb = mix(diffuseColor.rgb, fill, .8 * mix(pane, .25 * plain, blur));
          diffuseColor.rgb *= 1. - .3 * plain * (1. - blur) * step(3.1, vWall.y) * step(vWall.y, 3.4);
          float lit = mix(pane * step(rnd, shop ? .4 : .3), .07 * plain, blur);
          totalEmissiveRadiance += uNight * lit * mix(vec3(1., .66, .3), vec3(.8, .9, 1.), step(.24, rnd)) * .8;
          // Lamps sit low in front of the main facades, which face west or east.
          vec3 wn = inverseTransformDirection(normal, viewMatrix);
          float uplight = .3 + .7 * max(-wn.x, 0.) + .55 * max(wn.x, 0.) + .35 * max(-wn.y, 0.) + .4 * abs(wn.z);
          totalEmissiveRadiance += uNight * uFlood * diffuseColor.rgb * vec3(1., .74, .42) * (.12 + .75 * exp(-vWall.y / 11.)) * uplight;
        }`);
  };
  mat.customProgramCacheKey = () => 'building';
  return mat;
}
