import * as THREE from 'three';
import { sunAt } from './sun.ts';

export const DAY_NIGHT = {
  /** Real seconds for a full 24 h when playing. */
  cycleSeconds: 90,
  /** Sun declination in degrees (0 = equinox). */
  declination: 0,
  moonDir: new THREE.Vector3(-0.45, 0.75, 0.5).normalize(),
};

/** Shared by every material that lights up after dark: 0 by day, 1 at night. */
export const nightUniform = { value: 0 };
/** Sky colours, also reflected in windows. */
export const skyUniforms = { top: { value: new THREE.Color() }, horizon: { value: new THREE.Color() } };

interface Look { alt: number; top: number; horizon: number; light: number; power: number; ambient: number; hills: number }
// Keyed by sun altitude in degrees. Below -4 the directional light is the moon.
const LOOKS: Look[] = [
  { alt: -14, top: 0x0c1636, horizon: 0x2b3a63, light: 0x8fa8e0, power: 0.55, ambient: 0.55, hills: 0x0b1224 },
  { alt: -4, top: 0x1c2a58, horizon: 0xb0607a, light: 0x8fa8e0, power: 0, ambient: 1.2, hills: 0x2a2744 },
  { alt: 1, top: 0x3f5f9e, horizon: 0xf79a5b, light: 0xff8a45, power: 1.8, ambient: 1.6, hills: 0x5a4a63 },
  { alt: 10, top: 0x4f86c9, horizon: 0xf6cf9c, light: 0xffb067, power: 4.2, ambient: 1.9, hills: 0x6a7387 },
  { alt: 28, top: 0x3a7fd0, horizon: 0xcfe3f0, light: 0xfff0d8, power: 3.4, ambient: 1.6, hills: 0x64879a },
  { alt: 90, top: 0x2b74cf, horizon: 0xc6e0f2, light: 0xfffaf0, power: 3.7, ambient: 1.7, hills: 0x5f8795 },
];

export class DayNight {
  hour = 10;
  playing = false;
  readonly hills = new THREE.Color();
  private readonly light = new THREE.DirectionalLight();
  private readonly ambient = new THREE.HemisphereLight(0xffffff, 0x8d8578);
  private readonly sky: THREE.ShaderMaterial;
  private readonly fog = new THREE.FogExp2(0xffffff, 0.00012);
  private readonly dir = new THREE.Vector3();
  private readonly renderer: THREE.WebGLRenderer;
  private readonly focus = new THREE.Vector3();
  private reach = 0;
  private readonly drawnFocus = new THREE.Vector3();
  private readonly drawnDir = new THREE.Vector3();
  private drawnReach = -1;

  constructor(scene: THREE.Scene, renderer: THREE.WebGLRenderer) {
    this.renderer = renderer;
    this.light.castShadow = true;
    const size = matchMedia('(pointer: coarse)').matches ? 2048 : 4096;
    this.light.shadow.mapSize.set(size, size);
    this.sky = new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false,
      uniforms: { ...skyUniforms, night: nightUniform, sun: { value: new THREE.Vector3() }, glow: { value: new THREE.Color() } },
      vertexShader: `varying vec3 vDir; void main(){ vDir = position; gl_Position = (projectionMatrix * vec4(mat3(viewMatrix) * position, 1.)).xyww; }`,
      fragmentShader: `uniform vec3 top, horizon, sun, glow; uniform float night; varying vec3 vDir;
        float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
        float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
          return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
        float fbm(vec2 p) { float s = 0., a = .5; for (int i = 0; i < 5; i++) { s += a * noise(p); p = p * 2.03 + 17.; a *= .5; } return s; }
        void main(){ vec3 d = normalize(vDir); float s = max(dot(d, sun), 0.);
          vec3 c = mix(horizon, top, pow(clamp(d.y * 1.6, 0., 1.), .55));
          c += glow * (pow(s, 6.) * .18 + smoothstep(.9994, .9997, s) * 3.);
          // Cumulus over the valley, projected on a flat layer.
          if (d.y > .02) {
            vec2 p = d.xz / (d.y + .12) * 1.6;
            float n = fbm(p), cover = smoothstep(.5, .72, n) * smoothstep(.02, .16, d.y);
            float shade = smoothstep(.45, .85, fbm(p + sun.xz * .12));
            vec3 white = mix(vec3(1.05), horizon * 1.1, .25) * (1. - .28 * shade) + glow * pow(s, 4.) * .25;
            c = mix(c, mix(white * (.35 + .65 * max(max(horizon.r, horizon.g), horizon.b)), horizon * .5, night), cover * mix(.9, .35, night));
          }
          gl_FragColor = vec4(c, 1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    });
    const dome = new THREE.Mesh(new THREE.SphereGeometry(100, 48, 32), this.sky);
    dome.frustumCulled = false;
    dome.renderOrder = 100; // last, at the far end, so clouds are only worked out where nothing covers them
    scene.fog = this.fog;
    scene.add(dome, this.light, this.light.target, this.ambient);
    this.setHour(this.hour);
  }

  setHour(hour: number) {
    this.hour = ((hour % 24) + 24) % 24;
    const { altitude, dir } = sunAt(this.hour, DAY_NIGHT.declination);
    const alt = THREE.MathUtils.clamp(altitude, LOOKS[0].alt, 90);
    const i = Math.max(1, LOOKS.findIndex((l) => l.alt >= alt));
    const [a, b] = [LOOKS[i - 1], LOOKS[i]];
    const t = (alt - a.alt) / (b.alt - a.alt);
    const mix = (out: THREE.Color, k: 'top' | 'horizon' | 'light' | 'hills') => out.set(a[k]).lerp(new THREE.Color(b[k]), t);
    const u = this.sky.uniforms;
    mix(u.top.value, 'top');
    mix(u.horizon.value, 'horizon');
    mix(this.light.color, 'light');
    mix(this.hills, 'hills');
    this.fog.color.copy(u.horizon.value);
    this.ambient.color.copy(u.top.value).lerp(new THREE.Color(0xffffff), 0.55);
    this.ambient.intensity = THREE.MathUtils.lerp(a.ambient, b.ambient, t);
    this.light.intensity = THREE.MathUtils.lerp(a.power, b.power, t);
    u.sun.value.set(...dir);
    u.glow.value.copy(this.light.color).multiplyScalar(THREE.MathUtils.smoothstep(altitude, -6, 2));
    this.dir.copy(altitude > -4 ? u.sun.value : DAY_NIGHT.moonDir);
    this.dir.y = Math.max(this.dir.y, 0.03);
    nightUniform.value = 1 - THREE.MathUtils.smoothstep(altitude, -5, 3);
    this.placeLight();
  }

  /** Keeps the shadow map on what the camera looks at; it only re-renders when something moved. */
  follow(focus: THREE.Vector3, viewDistance: number) {
    const reach = Math.ceil(THREE.MathUtils.clamp(viewDistance, 200, 1400) / 200) * 200;
    if (reach === this.reach && focus.distanceTo(this.focus) < reach * 0.15) return;
    this.reach = reach;
    this.focus.copy(focus);
    const cam = this.light.shadow.camera;
    cam.left = cam.bottom = -reach;
    cam.right = cam.top = reach;
    cam.near = 10;
    cam.far = 6000;
    cam.updateProjectionMatrix();
    this.light.shadow.normalBias = reach / 700;
    this.placeLight();
  }

  setShadowSize(size: number) {
    this.light.shadow.mapSize.set(size, size);
    this.light.shadow.map?.dispose();
    this.light.shadow.map = null;
    this.renderer.shadowMap.needsUpdate = true;
  }

  tick(dt: number) {
    if (this.playing) this.setHour(this.hour + (dt * 24) / DAY_NIGHT.cycleSeconds);
  }

  private placeLight() {
    this.light.target.position.copy(this.focus);
    // The shadow map redraws the whole city, so skip it until the light has turned by a third of a degree.
    if (this.focus.equals(this.drawnFocus) && this.reach === this.drawnReach && this.dir.dot(this.drawnDir) > 0.99998) return;
    this.drawnFocus.copy(this.focus);
    this.drawnDir.copy(this.dir);
    this.drawnReach = this.reach;
    this.light.position.copy(this.focus).addScaledVector(this.dir, 3000);
    this.renderer.shadowMap.needsUpdate = true;
  }
}
