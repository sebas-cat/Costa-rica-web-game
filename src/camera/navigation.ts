import * as THREE from 'three';
import { MapControls } from 'three/addons/controls/MapControls.js';

const EYE = 1.7;
const WALK = 6; // m/s, brisk for inspecting; Shift runs
const KEYS: Record<string, [number, number]> = {
  KeyW: [1, 0], ArrowUp: [1, 0], KeyS: [-1, 0], ArrowDown: [-1, 0],
  KeyD: [0, 1], ArrowRight: [0, 1], KeyA: [0, -1], ArrowLeft: [0, -1],
};

/** Two cameras in one: Google Earth-style orbit, and a street-level walk (no collision). */
export class Navigation {
  mode: 'aerial' | 'street' = 'aerial';
  /** What the view is centred on, for shadows and the coordinate readout. */
  readonly focus = new THREE.Vector3();
  walkHeld = false;
  private running = false;
  private readonly orbit: MapControls;
  private readonly held = new Set<string>();
  private readonly camera: THREE.PerspectiveCamera;
  private yaw = 0;
  private pitch = 0;

  constructor(camera: THREE.PerspectiveCamera, dom: HTMLElement) {
    this.camera = camera;
    this.orbit = new MapControls(camera, dom);
    Object.assign(this.orbit, { enableDamping: true, minDistance: 15, maxDistance: 5500, maxPolarAngle: 1.52, zoomToCursor: true });

    // Drag the scene, as in Street View. Positions are tracked by hand because movementX is unreliable on touch.
    let drag: { id: number; x: number; y: number } | null = null;
    dom.addEventListener('pointerdown', (e) => {
      if (this.mode !== 'street') return;
      drag ??= { id: e.pointerId, x: e.clientX, y: e.clientY };
      dom.setPointerCapture(e.pointerId);
    });
    dom.addEventListener('pointermove', (e) => {
      if (drag?.id !== e.pointerId) return;
      this.yaw -= (e.clientX - drag.x) * 0.004;
      this.pitch = THREE.MathUtils.clamp(this.pitch + (e.clientY - drag.y) * 0.004, -1.4, 1.4);
      Object.assign(drag, { x: e.clientX, y: e.clientY });
    });
    for (const ev of ['pointerup', 'pointercancel'] as const) dom.addEventListener(ev, (e) => { if (drag?.id === e.pointerId) drag = null; });
    addEventListener('keydown', (e) => {
      this.running = e.shiftKey;
      if (this.mode !== 'street' || !KEYS[e.code] || (e.target as HTMLElement).matches?.('input, select')) return;
      e.preventDefault();
      this.held.add(e.code);
    });
    addEventListener('keyup', (e) => { this.running = e.shiftKey; this.held.delete(e.code); });
    addEventListener('blur', () => { this.held.clear(); this.walkHeld = false; });
  }

  aerial(target: THREE.Vector3, distance: number, polar = 0.75) {
    this.mode = 'aerial';
    this.orbit.enabled = true;
    this.orbit.target.copy(target).setY(0);
    this.camera.position.copy(this.orbit.target).add(new THREE.Vector3().setFromSphericalCoords(distance, polar, 0));
    this.orbit.update();
  }

  street(eye: THREE.Vector3, lookAt: THREE.Vector3) {
    this.mode = 'street';
    this.orbit.enabled = false;
    this.camera.position.copy(eye).setY(EYE);
    this.yaw = Math.atan2(lookAt.x - eye.x, -(lookAt.z - eye.z));
    this.pitch = Math.atan2(lookAt.y - EYE, Math.hypot(lookAt.x - eye.x, lookAt.z - eye.z));
  }

  tick(dt: number) {
    if (this.mode === 'aerial') {
      this.orbit.target.y = 0;
      this.orbit.update();
      this.focus.copy(this.orbit.target);
      return;
    }
    let [fwd, side] = this.walkHeld ? [1, 0] : [0, 0];
    for (const k of this.held) {
      fwd += KEYS[k]?.[0] ?? 0;
      side += KEYS[k]?.[1] ?? 0;
    }
    const step = (dt * WALK * (this.running ? 4 : 1)) / Math.max(1, Math.hypot(fwd, side));
    const [s, c] = [Math.sin(this.yaw), Math.cos(this.yaw)];
    this.camera.position.x += (s * fwd + c * side) * step;
    this.camera.position.z += (-c * fwd + s * side) * step;
    this.camera.rotation.set(this.pitch, -this.yaw, 0, 'YXZ');
    this.focus.copy(this.camera.position).setY(0);
  }
}
