import * as THREE from 'three';
import { nightUniform, skyUniforms } from '../lighting/dayNight.ts';

/** Shared GLSL: cheap value noise. */
export const NOISE = `
float hash21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise2(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(hash21(i), hash21(i + vec2(1, 0)), f.x), mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), f.x), f.y);
}`;

/**
 * Vertex-coloured walls. Ordinary buildings (style > 0) get a ground floor of shops or barred house windows, upper windows
 * in one of three patterns, a painted base, sign bands and weathering. Landmarks (flood > 0) get floodlights at night.
 * Attributes: wall = (metres along the wall, height; -1 on roofs), style = 0-1 per building, accent = base or sign colour,
 * its alpha 0 = pick one, 0.5 = base, 1 = sign band.
 */
export function buildingMaterial(flood = 0) {
  const mat = new THREE.MeshLambertMaterial({ vertexColors: true });
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uNight: nightUniform, uFlood: { value: flood }, uTop: skyUniforms.top, uHorizon: skyUniforms.horizon });
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec2 wall; attribute float style; attribute vec4 accent; varying vec2 vWall; varying float vStyle; varying vec4 vAccent; varying vec2 vPlan;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWall = wall; vStyle = style; vAccent = accent; vPlan = (modelMatrix * vec4(position, 1.)).xz;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>
        uniform float uNight, uFlood; uniform vec3 uTop, uHorizon;
        varying vec2 vWall; varying float vStyle; varying vec4 vAccent; varying vec2 vPlan;
        ${NOISE}
        float box2(vec2 f, vec4 r) { return step(r.x, f.x) * step(f.x, r.y) * step(r.z, f.y) * step(f.y, r.w); }
        vec3 signColor(float h) { return h < .2 ? vec3(.42, .09, .07) : h < .38 ? vec3(.55, .25, .09) : h < .52 ? vec3(.07, .15, .3) : h < .66 ? vec3(.02, .02, .025) : h < .78 ? vec3(.06, .24, .19) : h < .9 ? vec3(.55, .4, .1) : vec3(.6); }`)
      .replace('#include <emissivemap_fragment>', `
        float glass = 0.;
        float h1 = fract(vStyle * 17.13), h2 = fract(vStyle * 41.77), h3 = fract(vStyle * 71.31), h4 = fract(vStyle * 113.9);
        if (vWall.x < -.5) {
          glass = 1.;
          totalEmissiveRadiance += uNight * vec3(1., .5, .16) * .75;
        } else if (abs(inverseTransformDirection(normal, viewMatrix).y) > .3) {
          // Corrugated sheet on pitched roofs, with rust and stains.
          float ribs = step(.01, vWall.x) * (1. - smoothstep(.1, .5, fwidth(vWall.x) / .3));
          diffuseColor.rgb *= 1. - .16 * ribs * (.5 + .5 * sin(vWall.x * 21.));
          float stain = noise2(vPlan * .35) * .6 + noise2(vPlan * 1.7) * .4;
          diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.72, .52, .4), smoothstep(.55, .85, stain) * .55 * step(.01, vStyle));
          diffuseColor.rgb *= .9 + .2 * stain;
        } else {
          float ordinary = step(.01, vStyle) * (1. - step(.01, uFlood));
          float y = max(vWall.y, 0.), blur = smoothstep(.25, .9, max(fwidth(vWall.x) / 3., fwidth(y) / 3.4));
          // Weathering: patchy paint, streaks from above, splash-back at the foot.
          float patchy = noise2(vWall * vec2(.35, .5) + vStyle * 90.), streak = noise2(vec2(vWall.x * 2.3, y * .12 + vStyle * 30.));
          diffuseColor.rgb *= (.9 + .16 * patchy) * (1. - .16 * smoothstep(.55, .95, streak) * ordinary);
          diffuseColor.rgb *= 1. - .22 * (1. - smoothstep(.0, .7, y)) * (.5 + .5 * patchy);

          bool shop = ordinary > .5 && y < 3.4 && (h1 > .5 || vAccent.a > .9);
          bool house = ordinary > .5 && y < 3.4 && !shop;
          vec2 cell = shop ? vec2(vWall.x / 4.2, y / 3.4) : house ? vec2(vWall.x / 3.4, y / 3.4) : vec2(vWall.x / 3., y / 3.4);
          vec2 f = fract(cell), id = floor(cell);
          float rnd = fract(sin(dot(id, vec2(12.9898, 78.233)) + vStyle * 50.) * 43758.5453);
          bool door = house && rnd > .7;
          vec4 r = shop ? vec4(.05, .95, .03, .78) : door ? vec4(.34, .62, .0, .66) : house ? vec4(.25, .72, .3, .7)
            : h3 < .5 || ordinary < .5 ? vec4(.25, .75, .3, .75) : h3 < .78 ? vec4(.04, .96, .36, .78) : vec4(.33, .67, .16, .84);
          float plain = 1. - step(.01, uFlood);
          float pane = plain * box2(f, r);
          float frame = plain * box2(f, r + vec4(-.035, .035, -.035, .035)) - pane;
          float near = 1. - blur;

          // Painted base and sign band.
          vec3 base = vAccent.a > .4 && vAccent.a < .6 ? vAccent.rgb : h2 < .3 ? signColor(h4) * .8 : diffuseColor.rgb * .55;
          float dado = ordinary * step(y, vAccent.a > .4 && vAccent.a < .6 ? .75 : .55 + h4 * .5) * step(h2, .75);
          if (!shop) diffuseColor.rgb = mix(diffuseColor.rgb, base, max(dado, 0.));
          float signId = floor(vWall.x / 8.4) + vStyle * 77.;
          vec3 band = vAccent.a > .9 ? vAccent.rgb : signColor(hash21(vec2(signId, 3.)));
          float hasSign = shop ? max(step(.35, hash21(vec2(signId, 9.))), step(.9, vAccent.a)) : 0.;
          float inBand = hasSign * step(2.72, y) * step(y, 3.36);
          float letters = inBand * step(.35, noise2(vec2(vWall.x * 5., signId))) * step(2.9, y) * step(y, 3.18) * step(.25, fract(vWall.x / 8.4)) * step(fract(vWall.x / 8.4), .75) * near;
          diffuseColor.rgb = mix(diffuseColor.rgb, mix(band, vec3(.85), letters), inBand);

          // Openings: shutters, doors, or glass behind security bars.
          bool shutter = shop && rnd > .5;
          vec3 fill = shutter ? mix(vec3(.3, .31, .31), signColor(h4), step(.75, h2)) * (.75 + .25 * step(.35, fract(y * 6.))) : door ? base * .8 + .02 : vec3(.03, .04, .05);
          float bars = house ? near * max(step(.8, fract(vWall.x * 6.)), step(.93, fract(y * 2.2))) : near * step(.94, fract((f.x - r.x) / (r.y - r.x) * (shop ? 2. : 2.)));
          vec3 trim = h2 < .3 ? base : vec3(.72);
          diffuseColor.rgb = mix(diffuseColor.rgb, mix(fill, shutter || door ? fill : trim, bars * .8), .92 * mix(pane, .28 * plain, blur));
          diffuseColor.rgb = mix(diffuseColor.rgb, trim, frame * near * ordinary * .8);
          diffuseColor.rgb *= 1. - .35 * near * pane * smoothstep(r.w - .12, r.w, f.y);  // shadow under the lintel
          diffuseColor.rgb *= 1. - .25 * plain * near * step(3.36, y) * step(y, 3.5);
          glass = shutter || door ? 0. : pane * (1. - bars) * near;

          float lit = mix(pane * step(rnd, shop ? .4 : .3) * (1. - .7 * bars), .07 * plain, blur);
          totalEmissiveRadiance += uNight * lit * mix(vec3(1., .66, .3), vec3(.8, .9, 1.), step(.24, rnd)) * .8;
          totalEmissiveRadiance += uNight * inBand * mix(band, vec3(.9), letters) * step(.5, rnd) * .5;
          // Lamps sit low in front of the main facades, which face west or east.
          vec3 wn = inverseTransformDirection(normal, viewMatrix);
          float uplight = .3 + .7 * max(-wn.x, 0.) + .55 * max(wn.x, 0.) + .35 * max(-wn.y, 0.) + .4 * abs(wn.z);
          totalEmissiveRadiance += uNight * uFlood * diffuseColor.rgb * vec3(1., .74, .42) * (.12 + .75 * exp(-vWall.y / 11.)) * uplight;
        }
        if (glass > 0.) {
          vec3 view = normalize(vViewPosition);
          vec3 mirror = inverseTransformDirection(reflect(-view, normal), viewMatrix);
          float fresnel = .16 + .7 * pow(1. - max(dot(view, normal), 0.), 3.);
          vec3 sky = mix(uHorizon, uTop, clamp(mirror.y * 1.8, 0., 1.)) * (mirror.y < 0. ? .35 : 1.);
          totalEmissiveRadiance += sky * fresnel * glass * (1. - uNight * .8);
        }`);
  };
  mat.customProgramCacheKey = () => 'building';
  return mat;
}
