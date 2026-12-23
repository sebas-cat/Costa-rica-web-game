import * as THREE from 'three';
import { CSS2DRenderer } from 'three/addons/renderers/CSS2DRenderer.js';
import './style.css';
import landmarkList from './data/landmarks.json';
import { Navigation } from './camera/navigation.ts';
import { Walls } from './camera/walls.ts';
import type { City, Landmark } from './geo.ts';
import { DayNight } from './lighting/dayNight.ts';
import { createPanel } from './ui/panel.ts';
import { createBuildings } from './world/buildings.ts';
import { createGround } from './world/ground.ts';
import { createHorizon } from './world/horizon.ts';
import { createLamps } from './world/lamps.ts';
import { createLandmarks, declutter, type PlacedLandmark } from './world/landmarks.ts';
import { BLENDER_MODELS } from './world/landmarkModels.ts';
import { loadModels } from './world/models.ts';
import { hideDistant } from './world/scatter.ts';
import { createStreetObjects, VEHICLES } from './world/streetObjects.ts';
import { Terrain } from './world/terrain.ts';
import { createTrees } from './world/trees.ts';

async function start() {
  const res = await fetch('./data/city.json');
  if (!res.ok) throw new Error(`Map data failed to load (HTTP ${res.status})`);
  const [city, imported] = await Promise.all([res.json() as Promise<City>, loadModels([...BLENDER_MODELS, ...VEHICLES])]);
  const terrain = new Terrain(city.terrain);

  const renderer = new THREE.WebGLRenderer({ antialias: true, stencil: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, matchMedia('(pointer: coarse)').matches ? 1.5 : 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.autoUpdate = false;
  const labels = new CSS2DRenderer();
  labels.domElement.id = 'label-layer';
  document.getElementById('view')!.append(renderer.domElement, labels.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(55, 1, 0.5, 20000);
  const sky = new DayNight(scene, renderer);
  const horizon = createHorizon(city.horizon);
  const nav = new Navigation(camera, renderer.domElement, terrain, new Walls(city, landmarkList as Landmark[]));

  const go = (p: PlacedLandmark, mode: Navigation['mode']) => {
    if (mode === 'street' && p.eye) {
      nav.street(new THREE.Vector3(p.eye[0], 0, -p.eye[1]), p.center.clone().setY(p.center.y + (p.height ? p.height * 0.4 : 1.5)));
    } else nav.aerial(p.center, Math.max(120, p.size * 2.4), 0.95);
  };
  const { group, placed } = createLandmarks(landmarkList as Landmark[], city, terrain, imported, (p) => panel.travel(nav.mode, p));
  const panel = createPanel(nav, sky, placed, go);
  scene.add(horizon.group, createGround(city, terrain), createBuildings(city, terrain),
    createLamps(city.lamps, terrain, 5, 11, 0xffb85c), createLamps(city.streetLamps, terrain, 7.5, 13, 0xffa04a), createTrees(city, terrain), createStreetObjects(city, terrain, imported), group);
  nav.aerial(placed[0].center, 1000);

  const resize = () => {
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(innerWidth, innerHeight);
    labels.setSize(innerWidth, innerHeight);
  };
  addEventListener('resize', resize);
  resize();

  const forward = new THREE.Vector3();
  const reach = [0, 5000, 1100, 1e9]; // how far each label tier stays visible
  let last = performance.now();
  let frames = 0, spent = 0, detail = 1;
  renderer.setAnimationLoop((now) => {
    const dt = Math.min((now - last) / 1000, 0.1);
    last = now;
    // Trade sharpness for speed on slow devices.
    spent += dt;
    if (++frames === 60) {
      const ratio = renderer.getPixelRatio();
      panel.showRate(frames / spent);
      if (spent / frames > 1 / 28) {
        if (ratio > 0.75) renderer.setPixelRatio(Math.max(ratio * 0.8, 0.75));
        else if (detail === 1) {
          detail = 0.45;
          sky.lowerShadows();
        }
      }
      frames = spent = 0;
    }
    nav.tick(dt);
    sky.tick(dt);
    sky.follow(nav.focus, nav.mode === 'street' ? 200 : camera.position.distanceTo(nav.focus));
    horizon.tint(sky.hills, (scene.fog as THREE.FogExp2).color);
    for (const p of placed) p.label.visible = camera.position.distanceTo(p.center) < (nav.mode === 'street' && p.tier < 3 ? 260 : reach[p.tier]);
    hideDistant(camera.position, detail);
    declutter(placed, camera);
    camera.getWorldDirection(forward);
    panel.refresh(THREE.MathUtils.radToDeg(Math.atan2(forward.x, -forward.z)));
    renderer.render(scene, camera);
    labels.render(scene, camera);
  });
  document.getElementById('status')!.remove();
  if (import.meta.env.DEV) Object.assign(window, { debug: { renderer, scene, nav, sky, placed } });
}

start().catch((err: Error) => {
  console.error(err);
  document.getElementById('status')!.textContent = `Could not start the map: ${err.message}`;
});
