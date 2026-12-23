import * as THREE from 'three';
import type { Terrain } from '../world/terrain.ts';
import type { Walls } from './walls.ts';
import { MapControls } from 'three/addons/controls/MapControls.js';

const EYE = 1.7;
const WALK = 6; // m/s, brisk for inspecting; Shift runs
const KEYS: Record<string, [number, number]> = {
  KeyW: [1, 0], ArrowUp: [1, 0], KeyS: [-1, 0], ArrowDown: [-1, 0],
  KeyD: [0, 1], ArrowRight: [0, 1], KeyA: [0, -1], ArrowLeft: [0, -1],
};

/** Two cameras in one: Google Earth-style orbit, and a street-level walk. */
export class Navigation {
  mode: 'aerial' | 'street' = 'aerial';
  /** What the view is centred on, for shadows and the coordinate readout. */
  readonly focus = new THREE.Vector3();
  walkHeld = false;
  private running = false;
  private readonly orbit: MapControls;
  private readonly held = new Set<string>();
  private readonly camera: THREE.PerspectiveCamera;
  private readonly terrain: Terrain;
  private readonly walls: Walls;
  private yaw = 0;
  private pitch = 0;

  constructor(camera: THREE.PerspectiveCamera, dom: HTMLElement, terrain: Terrain, walls: Walls) {
    this.camera = camera;
    this.terrain = terrain;
    this.walls = walls;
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
    this.orbit.target.copy(target).setY(this.groundAt(target));
    this.camera.position.copy(this.orbit.target).add(new THREE.Vector3().setFromSphericalCoords(distance, polar, 0));
    this.orbit.update();
  }

  street(eye: THREE.Vector3, lookAt: THREE.Vector3) {
    this.mode = 'street';
    this.orbit.enabled = false;
    this.camera.position.copy(eye).setY(this.groundAt(eye) + EYE);
    this.yaw = Math.atan2(lookAt.x - eye.x, -(lookAt.z - eye.z));
    this.pitch = Math.atan2(lookAt.y - this.camera.position.y, Math.hypot(lookAt.x - eye.x, lookAt.z - eye.z));
  }

  private groundAt(p: THREE.Vector3) {
    return this.terrain.height(p.x, -p.z);
  }

  tick(dt: number) {
    if (this.mode === 'aerial') {
      this.orbit.target.y = this.groundAt(this.orbit.target);
      this.orbit.update();
      this.camera.position.y = Math.max(this.camera.position.y, this.groundAt(this.camera.position) + 1);
      this.focus.copy(this.orbit.target);
      return;
    }
    let [fwd, side] = this.walkHeld ? [1, 0] : [0, 0];
    for (const k of this.held) {
      fwd += KEYS[k]?.[0] ?? 0;
      side += KEYS[k]?.[1] ?? 0;
    }
    const step = fwd || side ? (dt * WALK * (this.running ? 4 : 1)) / Math.max(1, Math.hypot(fwd, side)) : 0;
    const [s, c] = [Math.sin(this.yaw), Math.cos(this.yaw)];
    if (step) {
      const { x, z } = this.camera.position;
      const [e, n] = this.walls.walk([x, -z], [x + (s * fwd + c * side) * step, -z + (c * fwd - s * side) * step]);
      this.camera.position.x = e;
      this.camera.position.z = -n;
    }
    this.camera.rotation.set(this.pitch, -this.yaw, 0, 'YXZ');
    this.focus.copy(this.camera.position).setY(this.groundAt(this.camera.position));
    this.camera.position.y = this.focus.y + EYE - this.walls.drop(this.camera.position.x, -this.camera.position.z);
  }
}
