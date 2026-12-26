import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import * as THREE from 'three';
import type { City, Landmark, Ring } from '../src/geo.ts';
import { Governor } from '../src/governor.ts';
import { Walls } from '../src/camera/walls.ts';
import { sunAt } from '../src/lighting/sun.ts';
import { PolyBuilder } from '../src/world/geometry.ts';
import { tiles } from '../src/world/scatter.ts';
import { Terrain } from '../src/world/terrain.ts';

const read = (p: string) => JSON.parse(readFileSync(new URL(p, import.meta.url), 'utf8'));
const city: City = read('../public/data/city.json');
const landmarks: Landmark[] = read('../src/data/landmarks.json');

const inside = (r: Ring, x: number, y: number) => {
  let hit = false;
  for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) {
    if (r[i + 1] > y !== r[j + 1] > y && x < ((r[j] - r[i]) * (y - r[i + 1])) / (r[j + 1] - r[i + 1]) + r[i]) hit = !hit;
  }
  return hit;
};
const centre = (id: string) => {
  const r = city.landmarks[id][0][0];
  const xs = r.filter((_, i) => i % 2 === 0), ys = r.filter((_, i) => i % 2);
  return [(Math.min(...xs) + Math.max(...xs)) / 20, (Math.min(...ys) + Math.max(...ys)) / 20];
};

test('sun follows San José time', () => {
  assert.ok(sunAt(8).dir[0] > 0, 'morning sun is in the east');
  assert.ok(sunAt(16).dir[0] < 0, 'afternoon sun is in the west');
  assert.ok(sunAt(11.6).altitude > 79 && sunAt(11.6).dir[2] > 0, 'equinox noon is high and slightly south');
  assert.ok(Math.abs(sunAt(5.605).altitude) < 0.5 && Math.abs(sunAt(17.605).altitude) < 0.5);
  assert.ok(sunAt(0).altitude < -70);
});

test('landmarks sit in their real relative positions', () => {
  const [tx, ty] = centre('teatro'), [cx, cy] = centre('plaza-cultura');
  assert.ok(ty < cy && Math.abs(tx - cx) < 10, 'Teatro is directly south of Plaza de la Cultura');
  assert.ok(centre('plaza-mora')[0] < tx, 'Plaza Juan Mora is west of the Teatro');
  assert.ok(centre('parque-central')[0] < centre('catedral')[0], 'Parque Central is west of the Catedral');
  assert.ok(centre('espana')[0] > centre('morazan')[0], 'Parque España is east of Morazán');
  assert.ok(centre('mercado')[0] < centre('parque-central')[0], 'Mercado Central is further west');
  assert.ok(centre('estadio')[0] < -3000, 'Estadio Nacional is over 3 km west');
});

test('street viewpoints are not inside a building', () => {
  const solid = [...city.buildings.map((b) => b[1]), ...landmarks.filter((l) => l.height && l.id !== 'estadio').flatMap((l) => city.landmarks[l.id].map((p) => p[0]))];
  for (const l of landmarks) if (l.eye) assert.ok(!solid.some((r) => inside(r, l.eye![0] * 10, l.eye![1] * 10)), l.id);
});

test('no phantom buildings on Plaza de la Cultura', () => {
  const plaza = city.landmarks['plaza-cultura'][0][0];
  for (const [, outer] of city.buildings) {
    let x = 0, y = 0;
    for (let i = 0; i < outer.length; i += 2) { x += outer[i]; y += outer[i + 1]; }
    assert.ok(!inside(plaza, (x * 2) / outer.length, (y * 2) / outer.length));
  }
});

test('street furniture stays out of buildings', () => {
  const near = (r: Ring, x: number, y: number) => Math.abs(r[0] - x) < 2000 && Math.abs(r[1] - y) < 2000 && inside(r, x, y);
  assert.ok(city.zebras.length > 100 && city.dashes.length > 1000 && city.streetLamps.length > 500 && city.cars.length > 300 && city.signals.length > 80);
  for (const [e, n] of city.cars) assert.ok(!city.zebras.some((z) => Math.hypot(z[0] - e, z[1] - n) < 3.5), `car on a crossing at ${e}, ${n}`);
  for (const [e, n] of [...city.streetLamps, ...city.cars, ...city.signals, ...city.benches]) {
    const hit = city.buildings.some(([, outer, ...yards]) => near(outer, e * 10, n * 10) && !yards.some((y) => inside(y, e * 10, n * 10)));
    assert.ok(!hit, `${e}, ${n}`);
  }
});

test('terrain cuts ground areas without losing any, and pieces are planar', () => {
  const t = new Terrain(city.terrain);
  const area = (p: [number, number][]) => p.reduce((a, [x, y], i) => a + x * p[(i + 1) % p.length][1] - p[(i + 1) % p.length][0] * y, 0) / 2;
  const tri: [number, number][] = [[-137, -88], [211, -40], [33, 260]];
  const pieces = t.split(tri);
  assert.ok(Math.abs(pieces.reduce((a, p) => a + area(p), 0) - area(tri)) < 1e-3);
  for (const p of pieces) {
    const [cx, cy] = [0, 1].map((k) => p.reduce((a, q) => a + q[k], 0) / p.length);
    const mean = p.reduce((a, q) => a + t.height(q[0], q[1]), 0) / p.length;
    assert.ok(Math.abs(t.height(cx, cy) - mean) < 1e-6);
  }
});

test('landmark sites are level', () => {
  const t = new Terrain(city.terrain);
  // These have walls that continue below ground, so they may stand on a slope.
  const footed = ['cenac', 'tse', 'asamblea', 'asamblea-antigua', 'banco-nacional', 'la-flota', 'primavera', 'casas-c21', 'cnfl', 'senoritas', 'liceo', 'liceo-este', 'moro', 'amarilla', 'teresita', 'aduana', 'jade', 'sasta', 'estacion', 'merced', 'hospital', 'centro-colon', 'arte', 'ninos', 'coca', 'amor', 'casafelix', 'biblioteca', 'sinabi', 'sasso', 'av1-bares', 'av1-pubs', 'av1-angosto', 'av1-parqueo', 'mocapan', 'esquina-mural', 'almacen', 'cenac-portal', 'columnata', 'soledad', 'casa-paseo', 'centro-plaza', 'pasteleria', 'bodega', 'esquina-roja', 'esquina-gris', 'aros', 'plaza-artes', 'esfera', 'anden', 'calle17', 'ifed', 'usam', 'hotel-damas', 'ins', 'social', 'key-largo', 'del-mar', 'hotel-del-rey', 'horseshoe', 'tico', 'pdm', 'barrio-chino', 'esquitelandia', 'tiquicia', 'montecillos', 'ccss-laureano', 'ccss-jenaro'];
  for (const l of landmarks) if (l.height && !footed.includes(l.id) && !l.id.startsWith('fila-') && city.landmarks[l.id]) {
    const hs = city.landmarks[l.id].flatMap(([r]) => r.flatMap((_, i) => (i % 2 ? [] : [t.height(r[i] / 10, r[i + 1] / 10)])));
    assert.ok(Math.max(...hs) - Math.min(...hs) < 0.25, `${l.id} varies ${Math.max(...hs) - Math.min(...hs)}`);
  }
});

test('walls stop a walker, who slides along them', () => {
  const walls = new Walls(city, landmarks);
  const teatro = city.landmarks.teatro[0][0];
  // Run from Plaza Juan Mora straight at the facade, fast enough to cross it in one step.
  const [e, n] = walls.walk([-60, -10], [20, -14]);
  assert.ok(!inside(teatro, e * 10, n * 10) && e < -32 && e > -36, `stopped at ${e}, ${n}`);
  const [, slid] = walls.walk([-36, -10], [-30, -20]);
  assert.ok(slid < -14, 'slides south along the wall');
});

test('the museum forecourt is entered from Calle 5 only', () => {
  const walls = new Walls(city, landmarks);
  assert.equal(walls.drop(10, 33), 0);
  const [e, n] = walls.walk([50, 32], [30, 30]);
  assert.ok(e < 31 && walls.drop(e, n) > 3.5, `reached ${e}, ${n}, drop ${walls.drop(e, n)}`);
  assert.ok(walls.walk([20, 30], [36, 31])[0] < 27, 'the plaza side has a railing');
});

test('a walker climbs the steps of Plaza de la Democracia', () => {
  const walls = new Walls(city, landmarks), t = new Terrain(city.terrain);
  const floor = (e: number) => t.height(e, -55) - walls.drop(e, -55);
  const heights = Array.from({ length: 60 }, (_, i) => floor(505 + i * 0.7));
  heights.slice(1).forEach((h, i) => assert.ok(h - heights[i] > -0.01 && h - heights[i] < 0.35, `step of ${h - heights[i]} at ${505 + i * 0.7}`));
  assert.ok(Math.abs(heights[0] + 2.6) < 0.01 && Math.abs(heights.at(-1)! - 0.4) < 0.05);
});

test('ground tiles keep every triangle and know their own size', () => {
  const b = new PolyBuilder(new Terrain(city.terrain), true);
  for (const p of city.ground.road) b.ground(p, new THREE.Color());
  const whole = b.build();
  const parts = tiles(whole, new THREE.MeshBasicMaterial());
  assert.equal(parts.reduce((n, m) => n + m.geometry.index!.count, 0), whole.index!.count);
  const p = new THREE.Vector3();
  for (const { geometry: g } of parts) for (const i of g.index!.array)
    assert.ok(g.boundingSphere!.distanceToPoint(p.fromBufferAttribute(g.attributes.position, i)) < 0.01);
});

test('quality steps down until smooth, but not when the device caps the rate', () => {
  const run = (rate: (step: number) => number, samples = 20) => {
    const g = new Governor(3);
    for (let i = 0; i < samples; i++) g.sample(rate(g.step));
    return g.step;
  };
  assert.equal(run(() => 60), 0);
  assert.equal(run((step) => [30, 42, 55, 60][step]), 2, 'stops at the first smooth step');
  assert.equal(run(() => 30), 0, 'a fixed 30 gets full sharpness back');
  const g = new Governor(3);
  for (const fps of [20, 20, 60, 60, 60, 60, 60, 60]) g.sample(fps);
  assert.equal(g.step, 0, 'recovers after a slow start');
  for (const fps of [40, 40, 60, 60, 60, 60, 60, 60, 60]) g.sample(fps);
  assert.equal(g.step, 1, 'does not swing back and forth');
  assert.equal(run(() => 12), 3, 'a very slow device ends at the lowest step');
});

test('the shadow shortcut for tablets still matches the three.js shader', () => {
  assert.match(THREE.ShaderChunk.shadowmap_pars_fragment, /shadow = \([\s\S]*?\) \* 0\.2;/);
});
