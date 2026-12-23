import type { Navigation } from '../camera/navigation.ts';
import type { DayNight } from '../lighting/dayNight.ts';
import type { PlacedLandmark } from '../world/landmarks.ts';
import { toLatLon } from '../geo.ts';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;

export function createPanel(nav: Navigation, sky: DayNight, places: PlacedLandmark[], go: (p: PlacedLandmark, mode: Navigation['mode']) => void) {
  const time = $<HTMLInputElement>('time');
  const place = $<HTMLSelectElement>('place');
  const play = $('play');
  let current = places[0];

  for (const p of places) if (p.eye) place.add(new Option(p.name, p.id));

  const travel = (mode: Navigation['mode'], p = current) => {
    current = p;
    if (p.eye) place.value = p.id;
    go(p, mode);
  };
  place.addEventListener('change', () => travel(nav.mode, places.find((p) => p.id === place.value)));
  $('overview').addEventListener('click', () => nav.aerial(places[0].center, 1000));
  $('aerial').addEventListener('click', () => travel('aerial'));
  $('street').addEventListener('click', () => travel('street', current.eye ? current : places[0]));

  const setPlaying = (on: boolean) => {
    sky.playing = on;
    play.textContent = on ? 'Pause' : 'Play';
  };
  play.addEventListener('click', () => setPlaying(!sky.playing));
  time.addEventListener('input', () => { setPlaying(false); sky.setHour(+time.value); });
  document.querySelectorAll<HTMLButtonElement>('[data-hour]').forEach((b) =>
    b.addEventListener('click', () => { setPlaying(false); sky.setHour(+b.dataset.hour!); }));

  $('labels').addEventListener('change', (e) => document.body.classList.toggle('no-labels', !(e.target as HTMLInputElement).checked));

  const walk = $('walk');
  walk.addEventListener('pointerdown', () => { nav.walkHeld = true; });
  for (const ev of ['pointerup', 'pointercancel', 'pointerleave']) walk.addEventListener(ev, () => { nav.walkHeld = false; });
  walk.addEventListener('contextmenu', (e) => e.preventDefault());

  /** Per-frame readouts. Heading in degrees clockwise from north. */
  const refresh = (heading: number) => {
    if (document.activeElement !== time || sky.playing) time.value = String(sky.hour);
    const minutes = Math.floor(sky.hour * 60 + 0.01);
    const clock = `${String(Math.floor(minutes / 60)).padStart(2, '0')}:${String(minutes % 60).padStart(2, '0')}`;
    $('clock').textContent = clock;
    time.setAttribute('aria-valuetext', clock);
    $('needle').style.transform = `rotate(${-heading}deg)`;
    document.body.dataset.mode = nav.mode;
    const { lat, lon } = toLatLon(nav.focus);
    $('coords').textContent = `x ${nav.focus.x.toFixed(0)}  z ${nav.focus.z.toFixed(0)}  ·  ${lat.toFixed(5)}, ${lon.toFixed(5)}`;
    $<HTMLAnchorElement>('gmaps').href = `https://www.google.com/maps/@${lat.toFixed(6)},${lon.toFixed(6)},400m/data=!3m1!1e3`;
  };
  const showRate = (fps: number) => { $('rate').textContent = `${Math.round(fps)} fps`; };
  const high = $<HTMLInputElement>('high');
  const showHigh = (on: boolean) => { high.checked = on; };
  const onHigh = (change: (on: boolean) => void) => high.addEventListener('change', () => change(high.checked));
  return { refresh, travel, showRate, showHigh, onHigh };
}
