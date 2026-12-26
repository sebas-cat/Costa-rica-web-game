import * as THREE from 'three';
import { Kit } from './kit.ts';
import { createSign } from './sign.ts';
import type { Terrain } from './terrain.ts';

interface Model {
  /** Left and right ends of the main facade seen from outside, or the centre twice for round models. [east, north] */
  facade: [[number, number], [number, number]];
  /** Extrude the mapped footprint to this height under the model. */
  base?: number;
  /** Roof colour of that base. */
  roof?: number;
  /** Left out for models made in Blender. */
  build?: (k: Kit, width: number, depth: number) => THREE.Object3D[] | void;
}

const range = (n: number, step: number) => Array.from({ length: n }, (_, i) => (i - (n - 1) / 2) * step);

/** Low market block under parallel metal roofs. Canopy, turquoise columns and sign follow the user's photo of the main entrance. */
function mercado(k: Kit, w: number, d: number) {
  const bays = 7, turquoise = 0x58a9b4, maroon = 0x5d3a35;
  const step = (w - 6) / bays;
  range(bays, step).forEach((x, i) => {
    k.box(x, 0, -d / 2, step, 7.4, d - 8, 0xd8c6a4);
    k.gable(x, 7.4, -d / 2, step, 2.6, d - 7, i % 2 ? 0x8d4a3e : 0x9d5341, 'sheet');
  });
  // Shops all round under one concrete canopy.
  const stalls = [0xd9822b, 0x3c7d6e, 0xc94f3d, 0xe0b23c, 0x3f6f9e];
  const side = (length: number, turn: number, cx: number, cz: number) => {
    const put = (x: number, y: number, z: number, bw: number, h: number, bd: number, color: number, finish?: 'roof' | 'glass') =>
      k.add(new THREE.BoxGeometry(bw, h, bd).translate(x, y + h / 2, z).rotateY(turn).translate(cx, 0, cz), color, finish);
    put(0, 3.6, 1, length + 5, 0.75, 6, maroon, 'roof');
    const n = Math.floor(length / 5);
    range(n + 1, length / n).forEach((x) => { put(x, 0, 1.6, 0.6, 1.1, 0.6, maroon); put(x, 1.1, 1.6, 0.5, 2.5, 0.5, turquoise); });
    range(n, length / n).forEach((x, i) => {
      put(x, 0.9, 0.1, length / n - 1, 1.8, 0.3, 0x2f3438, 'glass');
      put(x, 0, 0.15, length / n - 1, 0.9, 0.5, 0x8c6a50);
      put(x, 2.75, 0.3, length / n - 0.8, 0.75, 0.3, stalls[i % stalls.length]);
      // Crates of fruit, sacks and hanging goods.
      for (let g = 0; g < 4; g++) {
        const gx = x + (g - 1.5) * 0.85, tone = [0xd98a2b, 0x7aa03c, 0xb5382e, 0xe0c04a, 0x8c5a86][(i * 3 + g) % 5];
        put(gx, 0, 1.05, 0.75, 0.45 + (g % 2) * 0.3, 0.6, 0x9a7449);
        put(gx, 0.45 + (g % 2) * 0.3, 1.05, 0.65, 0.12, 0.5, tone);
        put(gx, 2.05, 0.55, 0.3, 0.6, 0.12, tone);
      }
    });
  };
  side(w - 4, 0, 0, 0);
  side(w - 4, Math.PI, 0, -d);
  side(d - 6, Math.PI / 2, w / 2 + 0.5, -d / 2);
  side(d - 6, -Math.PI / 2, -w / 2 - 0.5, -d / 2);

  const x = w / 2 - 12;
  k.box(x, 4.35, 0.6, 15, 3.4, 1, turquoise);
  k.cylinder(x, 7.7, 0.6, 0.05, 3, 0x333333, 'roof');
  k.box(x + 0.75, 9.6, 0.6, 1.5, 0.9, 0.04, 0x2b4a9b, 'roof');
  const board = createSign(14.6, 3.2, 70, (c, cw, ch) => {
    c.fillStyle = '#4fa3ad';
    c.fillRect(0, 0, cw, ch);
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    const colors = ['#d23b2f', '#f0c33c', '#2f6db3', '#f4efe2', '#3d8f4e'];
    const word = (text: string, x0: number, y: number, size: number, color?: string) => {
      c.font = `800 ${size}px system-ui, sans-serif`;
      [...text].forEach((ch2, i) => {
        c.fillStyle = color ?? colors[i % colors.length];
        c.fillText(ch2, x0 + (i - (text.length - 1) / 2) * size * 0.78, y);
      });
    };
    word('BIENVENIDOS', cw / 2, 20, 26);
    word('MERCADO', cw * 0.19, ch * 0.42, 46);
    word('CENTRAL', cw * 0.81, ch * 0.42, 46);
    word('FUNDADO', cw * 0.19, ch * 0.76, 46, '#6b3f2a');
    word('EN 1880', cw * 0.81, ch * 0.76, 46, '#6b3f2a');
    // Painted oxcart wheel.
    const [cx, cy, r] = [cw / 2, ch * 0.62, ch * 0.36];
    for (const [q, n, col] of [[1, 24, '#f4efe2'], [0.95, 24, '#d23b2f'], [0.75, 16, '#f0c33c'], [0.6, 16, '#2f6db3'], [0.4, 8, '#f4efe2'], [0.28, 8, '#d9822b']] as const) {
      c.fillStyle = col;
      for (let i = 0; i < n; i++) {
        const a0 = (i / n) * Math.PI * 2, half = Math.PI / n;
        c.beginPath();
        c.moveTo(cx, cy);
        c.arc(cx, cy, r * q, a0, a0 + (q === 1 ? half * 2 : half));
        c.fill();
      }
    }
  });
  board.position.set(x, 6.05, 1.12);
  const heritage = createSign(12, 0.6, 64, (c, cw, ch) => {
    c.fillStyle = '#5d3a35';
    c.fillRect(0, 0, cw, ch);
    c.fillStyle = '#f0c33c';
    c.font = '800 30px system-ui, sans-serif';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText('PATRIMONIO HISTÓRICO CULTURAL', cw / 2, ch / 2);
  });
  heritage.position.set(x, 3.98, 4.02);
  // East entrance on Calle 6: white wall with the starburst, after a published photo.
  const starburst = createSign(12, 4, 80, (c, cw, ch) => {
    c.fillStyle = '#f1efe9';
    c.fillRect(0, 0, cw, ch);
    const colors = ['#d23b2f', '#f0a53c', '#2f6db3', '#3d8f4e', '#58a9b4'];
    const [cx, cy, radius] = [cw / 2, ch * 0.56, ch * 0.29];
    for (let i = 0; i < 12; i++) for (const [q, o] of [[1, 0], [0.75, 1], [0.5, 2]]) {
      const a = (i / 12) * Math.PI * 2;
      c.fillStyle = colors[(i + o) % 5];
      c.beginPath();
      c.moveTo(cx + Math.cos(a - 0.26) * radius * 0.4, cy + Math.sin(a - 0.26) * radius * 0.4);
      c.lineTo(cx + Math.cos(a + 0.2) * radius * q, cy + Math.sin(a + 0.2) * radius * q);
      c.lineTo(cx + Math.cos(a + 0.26) * radius * 0.4, cy + Math.sin(a + 0.26) * radius * 0.4);
      c.fill();
    }
    for (const [q, col] of [[0.42, '#c93a52'], [0.3, '#f4efe2'], [0.18, '#c93a52'], [0.08, '#f0c33c']] as const) {
      c.fillStyle = col;
      c.beginPath();
      c.arc(cx, cy, radius * q, 0, Math.PI * 2);
      c.fill();
    }
    c.lineWidth = 4;
    c.strokeStyle = '#4a4a4a';
    c.beginPath();
    c.arc(cx, cy, radius * 1.06, 0, Math.PI * 2);
    c.stroke();
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    const letters = (text: string, size: number, place: (i: number) => [number, number, number], color?: string) => {
      c.font = `800 ${size}px system-ui, sans-serif`;
      [...text].forEach((t, i) => {
        const [px, py, turn] = place(i);
        c.save();
        c.translate(px, py);
        c.rotate(turn);
        c.fillStyle = color ?? colors[i % 5];
        c.fillText(t, 0, 0);
        c.restore();
      });
    };
    letters('BIENVENIDOS', 42, (i) => { const a = (i - 5) * 0.27; return [cx + Math.sin(a) * radius * 1.33, cy - Math.cos(a) * radius * 1.33, a]; });
    const row = (x0: number, y: number, n: number) => (i: number): [number, number, number] => [x0 + (i - (n - 1) / 2) * 38, y, 0];
    letters('MERCADO', 50, row(cw * 0.2, ch * 0.56, 7));
    letters('CENTRAL', 50, row(cw * 0.8, ch * 0.56, 7));
    letters('FUNDADO', 46, row(cw * 0.2, ch * 0.74, 7), '#3b3b3b');
    letters('EN 1880', 46, row(cw * 0.8, ch * 0.74, 7), '#3b3b3b');
  });
  k.box(w / 2 + 0.6, 4.3, -d / 2, 0.7, 4.2, 12.4, 0xf1efe9);
  starburst.position.set(w / 2 + 1, 6.4, -d / 2);
  starburst.rotation.y = Math.PI / 2;
  return [board, heritage, starburst];
}

/** Sunken forecourt, following the user's photo. y = 0 is plaza level; `below` is drawn through the stencil opening. */
export function museoOro(w: number, l: number, depth: number) {
  const concrete = 0xb4aea3, dark = 0x24272a;
  const k = new Kit();
  k.box(0, -depth - 0.2, 0, w, 0.2, l, 0x8f8a80);
  for (const s of [-1, 1]) k.box(s * (w / 2 - 0.15), -depth, 0, 0.3, depth, l, concrete);
  // Doors set back under the plaza slab, behind metal grilles.
  k.box(0, -depth, -l / 2 + 0.2, w, depth, 0.4, dark);
  k.box(0, -1.35, -l / 2 + 1.6, w, 1.35, 3.2, concrete);
  for (const x of range(6, w / 6.2)) k.box(x, -depth, -l / 2 + 0.6, w / 6.2 - 0.9, depth - 1.4, 0.1, 0xe8b45a, 'glass');
  for (const x of range(7, w / 6.2)) k.box(x, -depth, -l / 2 + 2.6, 0.5, depth - 1.3, 0.5, concrete);
  for (const x of range(28, w / 28)) k.box(x, -depth, -l / 2 + 1, 0.06, depth - 1.35, 0.06, 0x4a4f52);
  // Ramp up to Calle 5.
  const run = 11;
  const ramp = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(run, 0), new THREE.Vector2(run, depth)]);
  k.add(new THREE.ExtrudeGeometry(ramp, { depth: w - 0.6, bevelEnabled: false }).rotateY(-Math.PI / 2).translate(w / 2 - 0.3, -depth, l / 2 - run), 0x9d978c);

  const top = new Kit();
  for (const s of [-1, 1]) {
    top.box(s * (w / 2), 0, 0, 0.5, 0.5, l, concrete);
    top.fence(s * (w / 2), 0.5, 0, l, 0.7, true);
  }
  top.box(0, 0, -l / 2, w + 0.5, 0.5, 0.5, concrete);
  top.fence(0, 0.5, -l / 2, w, 0.7);
  for (const x of range(5, w / 4)) top.globeLamp(x, 0.5, -l / 2, 1.1);

  const sign = createSign(6, 1.15, 80, (c, cw, ch) => {
    c.fillStyle = '#e9e5db';
    c.fillRect(0, 0, cw, ch);
    ['#d9822b', '#2f5fa8', '#e0a93c'].forEach((col, i) => {
      c.fillStyle = col;
      c.beginPath();
      c.moveTo(50, ch / 2);
      c.arc(50, ch / 2, 34, (i / 3) * 6.283, ((i + 1) / 3) * 6.283);
      c.fill();
    });
    c.fillStyle = '#23262a';
    c.font = '700 50px system-ui, sans-serif';
    c.fillText('MUSEOS', 104, 52);
    c.font = '600 19px system-ui, sans-serif';
    c.fillText('BANCO CENTRAL DE COSTA RICA', 104, 78);
  });
  sign.position.set(0, -0.67, -l / 2 + 3.23);
  return { below: k.build(), above: top.build(), sign };
}

/** Round red bench of Parque Francia on its ring of patterned tiles, with four red urns. */
function rondaFrancia(k: Kit) {
  const red = 0xa5493a;
  k.cylinder(0, -0.5, 0, 7.4, 0.54, 0xd3d6da, 'roof', 7.4, 48);
  for (let i = 0; i < 48; i++) k.add(new THREE.BoxGeometry(0.42, 0.02, 1.4).translate(0, 0.05, 6.1).rotateY((i / 48) * Math.PI * 2), i % 2 ? 0x8fa3bd : 0xb9a79b, 'roof');
  k.cylinder(0, 0, 0, 4.5, 0.2, red, 'lit', 4.3, 40);
  k.cylinder(0, 0.2, 0, 3.9, 0.3, red, 'lit', 4.5, 40);
  k.cylinder(0, 0.5, 0, 4.6, 0.14, 0xb65a49, 'lit', 4.6, 40);
  k.cylinder(0, 0.64, 0, 3.9, 0.35, red, 'lit', 3.8, 40);
  k.cylinder(0, 0.98, 0, 3.6, 0.02, 0x5b6b4a, 'roof', 3.6, 40);
  for (let i = 0; i < 4; i++) {
    const [x, z] = [Math.cos(i * Math.PI / 2 + 0.7) * 11.5, Math.sin(i * Math.PI / 2 + 0.7) * 11.5];
    k.cylinder(x, 0, z, 0.4, 0.5, red, 'lit', 0.25, 12);
    k.cylinder(x, 0.5, z, 0.25, 0.5, red, 'lit', 0.7, 14);
  }
}

/** Monumento Nacional: stepped granite plinth with a bronze group. */
function monumento(k: Kit) {
  [[6, 0.4], [4.8, 0.8], [3.6, 1.2]].forEach(([size, top]) => k.box(0, 0, 0, size, top, size, 0xb9b5aa));
  k.box(0, 1.2, 0, 2.6, 2.6, 2.6, 0xc6c2b6);
  k.box(0, 3.8, 0, 3, 0.35, 3, 0xd2cec3);
  for (const [x, z, h] of [[0, 0, 3.4], [0.9, 0.5, 2.7], [-0.9, 0.4, 2.6], [0.4, -0.9, 2.5], [-0.6, -0.8, 2.6]]) k.statue(x, 4, z, h, 0x4d5a48);
}

/** Corner bar on Calle 21, after the owner's photos: black walls, deep eave, wooden sign boards, billboard frame on the roof. */
function laFlota(k: Kit, w: number) {
  const black = 0x26272a, wood = 0xc9a777;
  k.box(0, 4.1, -7, w + 2.6, 0.3, 16.4, 0x1c1d1f, 'roof');
  k.gable(0, 4.4, -7, 14, 1.2, 9, 0x8f918f, 'roof');
  for (const x of [-3, 1.6]) { k.box(x, 0.1, 0.08, 1.4, 2.5, 0.16, 0x111214); k.fence(x, 0.2, 0.2, 1.3, 2.2); }
  k.box(-0.8, 1.1, 0.08, 1.8, 1.4, 0.16, 0x111214);
  k.box(0, 2.75, 0.7, w - 0.6, 0.12, 1.4, 0x33353a, 'roof');
  k.box(0, 0, 0.05, w, 0.8, 0.16, black);
  const board = (bw: number) => createSign(bw, 1.1, 90, (c, cw, ch) => {
    c.fillStyle = `#${wood.toString(16)}`;
    c.fillRect(0, 0, cw, ch);
    c.strokeStyle = '#a98658';
    for (let y = 16; y < ch; y += 18) { c.beginPath(); c.moveTo(0, y); c.lineTo(cw, y); c.stroke(); }
    c.fillStyle = '#17181a';
    c.font = 'italic 700 66px Georgia, serif';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText('La Flota', cw / 2, ch / 2);
  });
  const front = board(4);
  front.position.set(-0.5, 3.5, 0.24);
  const side = board(4.4);
  side.position.set(-w / 2 - 0.24, 3.5, -5);
  side.rotation.y = -Math.PI / 2;
  // Billboard frame, left blank.
  for (const x of [-4, 0, 4]) k.box(x, 4.4, -3, 0.15, 6.6, 0.15, 0x2b2d30, 'roof');
  k.box(0, 6.4, -2.8, 10, 4.4, 0.2, 0xb9bcc0);
  k.box(0, 6.2, -2.8, 10.3, 0.2, 0.4, 0x2b2d30, 'roof');
  return [front, side];
}

/** Closed La Primavera petrol station: weathered canopies with red and blue bands, chain-link fence, planter bench. */
function primavera(k: Kit) {
  const canopy = (x: number, z: number, w: number, d: number, h: number) => {
    k.box(x, h, z, w, 0.8, d, 0xcfccc4);
    k.box(x, h + 0.12, z, w + 0.08, 0.18, d + 0.08, 0x2f5a9c);
    k.box(x, h + 0.46, z, w + 0.08, 0.16, d + 0.08, 0xb23a35);
    k.box(x, h - 0.02, z, w - 0.3, 0.05, d - 0.3, 0xa59f93, 'roof');
    for (const s of [-1, 1]) k.cylinder(x + s * w * 0.28, -1, z, 0.28, h + 1, 0xb9b2a4);
  };
  canopy(0, -5.5, 11, 8, 4.6);
  canopy(9, -17, 10, 9, 4.9);
  k.box(1, -1, -16, 9, 4.4, 5, 0xc6c1b6);
  k.box(1, 0.6, -13.4, 5, 2, 0.15, 0x33383c, 'glass');
  for (const x of [-2, 2]) k.box(x, 0, -5.5, 0.7, 1.5, 0.5, 0x9b3b34);
  // Mesh fence toward the street.
  for (let x = -8; x <= 9; x += 2.4) k.cylinder(x, -0.5, 1.4, 0.04, 2.7, 0x9da2a5, 'lit', 0.04, 5);
  for (const y of [0.1, 0.75, 1.4, 2.1]) k.box(0.4, y, 1.4, 17, 0.03, 0.03, 0x9da2a5);
  for (let i = 0; i < 5; i++) k.cylinder(4 + (i % 3) * 0.9, 0, -1.5 - i * 0.6, 0.3, 0.9, i % 2 ? 0x6e4a35 : 0x2d3236, 'lit', 0.3, 9);
  k.cylinder(-6.5, 0, 3.6, 1.5, 0.5, 0xb9b3a7, 'lit', 1.7, 18);
  k.cylinder(-6.5, 0.5, 3.6, 1.4, 0.05, 0x5b4c3c, 'roof', 1.4, 18);
}

/** Calle 21 row: black timber gable over a terrace, then two white houses with gabled fronts and grey bases. */
function casasCalle21(k: Kit, w: number) {
  const white = 0xf0efeb, grey = 0x59606a, black = 0x202225, timber = 0xb98a5a;
  const x0 = -w / 2 + 4.6;
  k.box(0, -1, -33, w, 5, 40, 0xa9a59c);
  for (const s of [-1, 1]) k.box(x0 + s * 4, -1, -0.2, 0.3, 5.4, 0.4, black);
  k.gable(x0, 4.4, -5, 9, 3, 10.6, black, 'roof');
  for (let i = 0; i < 9; i++) { const y = 0.25 + i * 0.29; k.box(x0, 4.4 + y, 0.36, (1 - y / 3) * 8.2, 0.12, 0.08, timber); }
  for (let i = 0; i < 9; i++) k.box(x0 - 3.6 + i * 0.9, 0, 0.1, 0.06, 4.3, 0.06, black);
  k.box(x0, 0, -4.6, 8, 4.3, 0.2, 0x33372f);
  for (const o of [-3.2, 2.9]) k.add(new THREE.IcosahedronGeometry(0.75, 1).scale(1, 0.9, 0.8).translate(x0 + o, 0.65, 0.9), 0x47632f);
  [x0 + 9, x0 + 17.4].forEach((x, i) => {
    const z = i ? -1.6 : 0;
    k.box(x, -1, z - 5, 6.4, 5, 10, white);
    k.box(x, -1, z - 4.95, 6.6, 1.95, 10.1, grey);
    k.box(x, 3.7, z - 4.9, 7, 0.3, 10.6, white);
    k.gable(x, 4, z - 5, 6.4, 2.5, 10, white);
    k.gable(x, 4.15, z - 4.95, 7.4, 2.75, 10.5, 0xb9bbb8, 'roof');
    k.gable(x, 4.02, z + 0.22, 6.5, 2.45, 0.2, white);
    k.opening(x, 1.4, z + 0.05, 2.4, 1.8, 0, 'plain', 0xffffff);
    k.opening(x, 4.6, z + 0.34, 0.7, 1.1, 0, 'plain', 0xffffff);
    if (i) k.balustrade(x - 4.9, 0, 0, 3.2, false, 0xe9e8e3);
  });
}

/** CNFL yard on Calle 21: white two-storey front with blue painted cubes and an orange upright sign. */
function cnfl(k: Kit, w: number) {
  const n = 9;
  for (let i = 0; i <= n; i++) k.box((i / n - 0.5) * w, 0, 0.1, 0.5, 8.6, 0.4, 0xeeeeea);
  k.box(0, 8.2, 0.1, w, 0.5, 0.5, 0xeeeeea);
  range(n, w / n).forEach((x, i) => {
    k.opening(x, 5, 0.05, w / n - 1.8, 2, 0, 'plain', 0xdcdcd8);
    if (i % 3 === 1) k.box(x, 0, 0.1, 2.4, 2.7, 0.15, 0x4d5257);
    else k.opening(x, 1.2, 0.05, 2.2, 1.6, 0, 'plain', 0xdcdcd8);
  });
  // Mural of grey, blue and black shards on the corner with Avenida 1, on both walls.
  const shards = [0x8f9499, 0x6f9cc4, 0x2c2f33, 0xe9e9e6, 0x5c6166, 0xb9cfe2];
  for (const side of [0, 1]) for (let i = 0; i < 26; i++) {
    const [a, r] = [((i * 41) % 26) / 26 * Math.PI * 2, 2 + ((i * 17) % 5) * 0.45];
    const [cx, cy] = [side ? 5.2 : 4.2, 3.4];
    const tri = new THREE.Shape([[0, 0], [Math.cos(a - 0.2) * r * 0.6, Math.sin(a - 0.2) * r * 0.6], [Math.cos(a) * r, Math.sin(a) * r], [Math.cos(a + 0.2) * r * 0.6, Math.sin(a + 0.2) * r * 0.6]]
      .map(([x, y]) => new THREE.Vector2(x * 1.35, y)));
    const g = new THREE.ExtrudeGeometry(tri, { depth: 0.03 + (i % 4) * 0.01, bevelEnabled: false }).translate(0, cy, 0);
    if (side) g.rotateY(-Math.PI / 2).translate(-w / 2 - 0.4, 0, -cx);
    else g.translate(-w / 2 + cx, 0, 0.55);
    k.add(g, shards[i % 6], 'lit');
  }
  const mural = createSign(w - 1, 1.5, 24, (c, cw, ch) => {
    c.fillStyle = '#ecece8';
    c.fillRect(0, 0, cw, ch);
    for (let i = 0; i < 46; i++) {
      const [x, y, r] = [((i * 97) % 100) / 100 * cw, 6 + ((i * 61) % 100) / 100 * (ch - 8), 6 + (i % 3) * 2];
      ['#2f6fc0', '#1d3f86', '#8fc0ea'].forEach((col, side) => {
        const a = Math.PI / 6 + side * (Math.PI * 2 / 3);
        c.fillStyle = col;
        c.beginPath();
        c.moveTo(x, y);
        for (const o of [0, Math.PI / 3, (Math.PI * 2) / 3]) c.lineTo(x + Math.cos(a + o) * r, y + Math.sin(a + o) * r);
        c.fill();
      });
    }
  });
  mural.position.set(0, 3.9, 0.2);
  const upright = createSign(1.1, 5, 60, (c, cw, ch) => {
    c.fillStyle = '#e07a1f';
    c.fillRect(0, 0, cw, ch);
    c.fillStyle = '#17336b';
    c.font = '800 52px system-ui, sans-serif';
    c.textAlign = 'center';
    [...'CNFL'].forEach((t, i) => c.fillText(t, cw / 2, 70 + i * 66));
  });
  upright.position.set(w / 2 - 6, 5.6, 0.9);
  return [mural, upright];
}

export const MODELS: Record<string, Model> = {
  teatro: { facade: [[-31.3, 4.3], [-34.9, -27.8]] },
  // Set back 6.4 m, because the mapped outline includes the porch.
  catedral: { facade: [[-226.4, -45.3], [-228.9, -72]] },
  mercado: { facade: [[-591.4, 118.9], [-515, 111.2]], build: mercado },
  'museo-nacional': { facade: [[568, -3], [561.3, -106]], base: 8, roof: 0x9c5a45 },
  'la-flota': { facade: [[855, -14], [856, -5]], base: 4.1, roof: 0x55575a, build: laFlota },
  primavera: { facade: [[870.5, 6], [869, -8]], build: primavera },
  'casas-c21': { facade: [[858, 19], [861, 44]], build: casasCalle21 },
  cnfl: { facade: [[874, 68], [870, 26]], base: 8.2, roof: 0x7f8a88, build: cnfl },
  monumento: { facade: [[680, 154], [680, 154]], build: monumento },
  tse: { facade: [[536.8, 116], [542, 186.2]], base: 14, roof: 0x9a9890 },
  asamblea: { facade: [[553, 77.5], [506.3, 80.7]] },
  'asamblea-antigua': { facade: [[631, 76.6], [577.2, 81.3]], base: 8.6, roof: 0x9c9f9e },
  'banco-nacional': { facade: [[-346.2, 194.8], [-339.4, 273.4]], base: 11, roof: 0xa19e97 },
  metalico: { facade: [[256.2, 296.3], [316.9, 291.3]] },
  melico: { facade: [[-290, 4], [-238.9, -2]] },
  aurola: { facade: [[114.3, 304.6], [162.2, 299.6]] },
  correos: { facade: [[-315.1, 192.2], [-308.3, 270.8]] },
  senoritas: { facade: [[18.8, -144.7], [-60.6, -134.3]] },
  liceo: { facade: [[86.5, -892.5], [120.1, -895.9]] },
  'liceo-este': { facade: [[188.9, -906.9], [226.3, -911.2]] },
  moro: { facade: [[-13.5, 654.1], [-11.3, 670.7]] },
  amarilla: { facade: [[397.2, 363], [417.8, 359.6]] },
  teresita: { facade: [[1124.2, 355.6], [1118.1, 337.6]] },
  aduana: { facade: [[1111, 319.4], [1054, 173]] },
  jade: { facade: [[435, -38.9], [476.4, -42.4]] },
  estacion: { facade: [[867, 154.1], [908.2, 136.4]] },
  ser: { facade: [[1277.8, 170.5], [1300.8, 149.5]] },
  merced: { facade: [[-768.3, 17.2], [-770.8, 1.8]] },
  hospital: { facade: [[-900.8, -102.5], [-871.9, 130.2]] },
  'centro-colon': { facade: [[-2172.6, 278.3], [-2118.1, 274.3]] },
  ninos: { facade: [[-1086.8, 121.1], [-1203.9, 132.7]] },
  'fila-0e': { facade: [[235.3, -110.1], [233.9, -119.9]] },
  'fila-0w': { facade: [[224.6, -114.9], [226.1, -105.1]] },
  'fila-1e': { facade: [[212.8, -266.2], [211.6, -276.2]] },
  'fila-1w': { facade: [[200.8, -283.6], [201.9, -273.7]] },
  'fila-2e': { facade: [[201.7, -365.3], [200.6, -375.2]] },
  'fila-2w': { facade: [[189.7, -383.4], [190.8, -373.4]] },
  'fila-3e': { facade: [[190.6, -474.5], [189.7, -484.5]] },
  'fila-3w': { facade: [[180.2, -478.8], [181.2, -468.9]] },
  'fila-4e': { facade: [[179.6, -580.0], [178.5, -590.0]] },
  'fila-4w': { facade: [[166.9, -605.8], [167.9, -595.8]] },
  'fila-av2n': { facade: [[250.8, -65.9], [313.8, -73.3]] },
  'fila-av2s': { facade: [[327.7, -102.3], [272.1, -94.5]] },
  'fila-av2t': { facade: [[363.9, -105.7], [337.2, -102.6]] },
  'fila-ande': { facade: [[342.2, -80.0], [423.9, -89.3]] },
  'plaza-democracia': { facade: [[495, -4], [495, -98]] },
  esfera: { facade: [[543, -77], [543, -85]] },
  figueres: { facade: [[553.5, -31], [553.5, -43]] },
  'fila-av2e': { facade: [[550, -127], [419, -111]] },
  'fila-av2f': { facade: [[432, -91], [451, -93]] },
  soledad: { facade: [[252.7, -158.6], [250.2, -180.8]] },
  'casa-paseo': { facade: [[220.5, -202.5], [218.7, -219.5]] },
  'centro-plaza': { facade: [[204.9, -218.8], [207.1, -199.9]] },
  pasteleria: { facade: [[185.1, -155.5], [188, -133.6]] },
  bodega: { facade: [[177.9, -200.1], [182.2, -169.8]] },
  'esquina-roja': { facade: [[235.9, -116.3], [234.3, -129.2]] },
  'esquina-gris': { facade: [[220.8, -128.4], [222.2, -118.7]] },
  aros: { facade: [[205.4, -148.2], [208.6, -145.8]] },
  'plaza-artes': { facade: [[214, -140.2], [216, -139.8]] },
  anden: { facade: [[762.7, 198.4], [845, 164]] },
  calle17: { facade: [[692, 214], [704, 213]] },
  ifed: { facade: [[458.8, 220.1], [428.1, 222.7]] },
  usam: { facade: [[369.3, 226], [355.4, 226.5]] },
  'hotel-damas': { facade: [[339.1, 224.1], [279.2, 226.7]] },
  ins: { facade: [[316.9, 368.4], [375.6, 357.1]] },
  cenac: { facade: [[409, 320.7], [404.3, 240.1]] },
  social: { facade: [[273.3, 234.6], [256, 235.4]] },
  'key-largo': { facade: [[211.3, 194.6], [192.2, 191.5]] },
  'del-mar': { facade: [[237.1, 189.5], [218.2, 190.5]] },
  'hotel-del-rey': { facade: [[251.7, 174.1], [252, 132.4]] },
  horseshoe: { facade: [[242.9, 124.7], [229.5, 125.3]] },
  tico: { facade: [[271.2, 123.9], [251.5, 124.2]] },
  pdm: { facade: [[251.1, 114.2], [250.8, 103.1]] },
  'barrio-chino': { facade: [[239.6, -88.3], [227.4, -86.4]] },
  esquitelandia: { facade: [[272.1, -94.5], [239.2, -90.5]] },
  tiquicia: { facade: [[226.8, -87.3], [213.8, -85.5]] },
  montecillos: { facade: [[220, -61.3], [234, -62.8]] },
  'ccss-laureano': { facade: [[123.5, -79.5], [74.3, -72.8]] },
  'ccss-jenaro': { facade: [[116.5, -121.6], [75.6, -116.1]] },
  biblioteca: { facade: [[582.5, 232.3], [657.2, 227.4]] },
  sinabi: { facade: [[657.2, 227.4], [685.6, 225.2]] },
  sasso: { facade: [[874.9, 79.2], [938.7, 73]] },
  'av1-bares': { facade: [[863.2, 69.4], [836.6, 71.9]] },
  'av1-pubs': { facade: [[836.6, 71.9], [810.6, 74.5]] },
  'av1-angosto': { facade: [[822.5, 86.1], [828.9, 85.4]] },
  'av1-parqueo': { facade: [[788.7, 89.5], [822.5, 86.1]] },
  mocapan: { facade: [[791.7, 151.7], [789.9, 131.6]] },
  'esquina-mural': { facade: [[791.7, 167.9], [791.2, 151.8]] },
  almacen: { facade: [[800, 238.9], [837.9, 226.7]] },
  'cenac-portal': { facade: [[557.2, 231.2], [570.8, 244.5]] },
  columnata: { facade: [[563.8, 189.2], [548.2, 204.8]] },
  amor: { facade: [[828.9, 85.4], [863.3, 81.8]] },
  casafelix: { facade: [[807.5, -9.4], [823.7, -11.1]] },
  coca: { facade: [[-1031.8, 251], [-945.7, 241.7]] },
  arte: { facade: [[-2407, 219.5], [-2405.3, 248.5]] },
  sasta: { facade: [[1152.4, 41.5], [1144.5, 44.5]] },
  estadio: { facade: [[-3368.4, 394], [-3368, 374]] },
  'francia-banca': { facade: [[1257, 141], [1257, 139]], build: rondaFrancia },
  // Round models sit on the middle of this short line and face west.
  templo: { facade: [[190.2, 248], [190.2, 246.4]] },
  quiosco: { facade: [[-286.8, -53], [-286.8, -54.4]] },
};

/** Landmarks whose geometry comes from public/models. */
export const BLENDER_MODELS = Object.keys(MODELS).filter((id) => !MODELS[id].build);

/** Builds the model and positions it on the map. */
export function placeModel({ facade: [l, r], build }: Model, material: THREE.Material, terrain: Terrain, depth = 0, imported?: THREE.BufferGeometry) {
  const k = new Kit();
  const extras = build?.(k, Math.hypot(r[0] - l[0], r[1] - l[1]), depth) ?? [];
  const group = new THREE.Group().add(new THREE.Mesh(imported ?? k.build(), material), ...extras);
  const [e, n] = [(l[0] + r[0]) / 2, (l[1] + r[1]) / 2];
  group.position.set(e, terrain.height(e, n), -n);
  group.rotation.y = Math.atan2(r[1] - l[1], r[0] - l[0]);
  return group;
}
