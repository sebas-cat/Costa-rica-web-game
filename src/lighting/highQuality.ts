import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { FullScreenQuad, Pass } from 'three/addons/postprocessing/Pass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { nightUniform } from './dayNight.ts';

const VERTEX = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';

/** Renders the scene with smooth edges, then darkens corners and contact points using the depth buffer. */
class ScenePass extends Pass {
  private readonly scene: THREE.Scene;
  private readonly camera: THREE.PerspectiveCamera;
  private readonly target: THREE.WebGLRenderTarget;
  private readonly occlusion = new THREE.WebGLRenderTarget(1, 1, { type: THREE.UnsignedByteType, depthBuffer: false });
  private readonly find: THREE.ShaderMaterial;
  private readonly apply: THREE.ShaderMaterial;
  private readonly quad = new FullScreenQuad();

  constructor(scene: THREE.Scene, camera: THREE.PerspectiveCamera) {
    super();
    this.scene = scene;
    this.camera = camera;
    // The sunken museum entrance needs a stencil buffer here too.
    this.target = new THREE.WebGLRenderTarget(1, 1, {
      type: THREE.HalfFloatType, samples: 4, stencilBuffer: true,
      depthTexture: new THREE.DepthTexture(1, 1, THREE.UnsignedInt248Type, undefined, undefined, undefined, undefined, undefined, undefined, THREE.DepthStencilFormat),
    });
    this.find = new THREE.ShaderMaterial({
      uniforms: { tDepth: { value: this.target.depthTexture }, uInverse: { value: camera.projectionMatrixInverse }, uScale: { value: 1 }, uTexel: { value: new THREE.Vector2() } },
      vertexShader: VERTEX, depthTest: false, depthWrite: false,
      fragmentShader: `
        uniform sampler2D tDepth; uniform mat4 uInverse; uniform float uScale; uniform vec2 uTexel; varying vec2 vUv;
        vec3 at(vec2 uv) { vec4 p = uInverse * vec4(uv * 2. - 1., texture2D(tDepth, uv).r * 2. - 1., 1.); return p.xyz / p.w; }
        void main() {
          vec3 p = at(vUv);
          float dist = -p.z;
          if (dist > 900.) { gl_FragColor = vec4(1.); return; }
          // Take the flatter neighbour on each axis, so silhouettes do not smear the normal.
          vec3 l = p - at(vUv - vec2(uTexel.x, 0.)), r = at(vUv + vec2(uTexel.x, 0.)) - p, b = p - at(vUv - vec2(0., uTexel.y)), t = at(vUv + vec2(0., uTexel.y)) - p;
          vec3 n = normalize(cross(abs(l.z) < abs(r.z) ? l : r, abs(b.z) < abs(t.z) ? b : t));
          float reach = mix(1.4, 9., smoothstep(20., 500., dist)); // metres
          float turn = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.2832;
          float sum = 0.;
          for (int i = 0; i < 16; i++) {
            float k = (float(i) + .5) / 16., a = float(i) * 2.39996 + turn;
            vec2 uv = vUv + vec2(cos(a), sin(a)) * sqrt(k) * min(reach * uScale / dist, .12) * vec2(uTexel.x / uTexel.y, 1.);
            vec3 d = at(uv) - p;
            float len = length(d);
            sum += max(dot(n, d / max(len, .001)) - .08, 0.) * (1. - smoothstep(reach * .6, reach * 1.6, len));
          }
          float ao = 1. - min(sum / 16. * 3., .88);
          gl_FragColor = vec4(mix(ao, 1., smoothstep(500., 900., dist)));
        }`,
    });
    this.apply = new THREE.ShaderMaterial({
      uniforms: { tColor: { value: this.target.texture }, tAo: { value: this.occlusion.texture }, tDepth: { value: this.target.depthTexture }, uTexel: { value: new THREE.Vector2() }, uNear: { value: camera.near }, uFar: { value: camera.far } },
      vertexShader: VERTEX, depthTest: false, depthWrite: false,
      fragmentShader: `
        uniform sampler2D tColor, tAo, tDepth; uniform vec2 uTexel; uniform float uNear, uFar; varying vec2 vUv;
        float metres(vec2 uv) { float z = texture2D(tDepth, uv).r * 2. - 1.; return 2. * uNear * uFar / (uFar + uNear - z * (uFar - uNear)); }
        void main() {
          float here = metres(vUv), sum = 0., weight = 0.;
          for (int x = -2; x < 2; x++) for (int y = -2; y < 2; y++) {
            vec2 uv = vUv + (vec2(x, y) + .5) * uTexel;
            float w = 1. / (.02 + abs(metres(uv) - here) / here * 20.);
            sum += texture2D(tAo, uv).r * w;
            weight += w;
          }
          gl_FragColor = vec4(texture2D(tColor, vUv).rgb * (sum / weight), 1.);
        }`,
    });
  }

  setSize(width: number, height: number) {
    this.target.setSize(width, height);
    this.occlusion.setSize(width, height);
    this.find.uniforms.uTexel.value.set(1 / width, 1 / height);
    this.apply.uniforms.uTexel.value.set(1 / width, 1 / height);
  }

  render(renderer: THREE.WebGLRenderer, output: THREE.WebGLRenderTarget) {
    renderer.setRenderTarget(this.target);
    renderer.render(this.scene, this.camera);
    this.find.uniforms.uScale.value = this.camera.projectionMatrix.elements[5] / 2;
    this.quad.material = this.find;
    renderer.setRenderTarget(this.occlusion);
    this.quad.render(renderer);
    this.quad.material = this.apply;
    renderer.setRenderTarget(output);
    this.quad.render(renderer);
  }
}

const LAMP_LIGHTS = 14;

/**
 * The effects chain for fast graphics cards: soft contact shadows, 4x edge smoothing, glow around lights,
 * and real light from the street lamps nearest the camera. `heads` are the lamp heads.
 */
export function createHighQuality(renderer: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.PerspectiveCamera, heads: THREE.Vector3[]) {
  const lights = Array.from({ length: LAMP_LIGHTS }, () => new THREE.PointLight(0xffa64f, 0, 26, 1.6));
  scene.add(...lights);
  const placedFrom = new THREE.Vector3(Infinity);
  /** Moves the lights to the lamps closest to a point a little ahead of the camera. */
  const placeLights = () => {
    const ahead = camera.getWorldDirection(new THREE.Vector3()).multiplyScalar(18).add(camera.position);
    if (ahead.distanceTo(placedFrom) < 4) return;
    placedFrom.copy(ahead);
    const near = heads.filter((h) => Math.abs(h.x - ahead.x) < 130 && Math.abs(h.z - ahead.z) < 130)
      .sort((a, b) => a.distanceToSquared(ahead) - b.distanceToSquared(ahead));
    lights.forEach((l, i) => {
      l.userData.on = i < near.length;
      if (near[i]) l.position.copy(near[i]);
    });
  };

  const composer = new EffectComposer(renderer);
  const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), 0, 0.55, 1);
  composer.addPass(new ScenePass(scene, camera));
  composer.addPass(bloom);
  composer.addPass(new OutputPass());
  return {
    /** Turning the lights off also returns the materials to their cheaper version. */
    enable(on: boolean) {
      for (const l of lights) l.visible = on;
    },
    resize() {
      composer.setPixelRatio(renderer.getPixelRatio());
      composer.setSize(innerWidth, innerHeight);
    },
    render() {
      if (nightUniform.value > 0) placeLights();
      for (const l of lights) l.intensity = l.userData.on ? 46 * nightUniform.value : 0;
      bloom.strength = 0.12 + 0.42 * nightUniform.value;
      bloom.threshold = 1.1 - 0.35 * nightUniform.value;
      composer.render();
    },
  };
}
