const RAD = Math.PI / 180;
const LATITUDE = 9.9333 * RAD;
// Costa Rica keeps UTC-6 (meridian 90W) but sits at 84.08W, so solar noon comes about 24 minutes early.
const SOLAR_OFFSET_H = (90 - 84.077) / 15;

export interface SunPosition {
  altitude: number;
  /** Unit vector in scene axes: x east, y up, z south. */
  dir: [number, number, number];
}

/** Sun position in San José at a local clock hour. Declination in degrees: 0 = equinox, +/-23.4 = solstices. */
export function sunAt(hour: number, declination = 0): SunPosition {
  const h = (hour + SOLAR_OFFSET_H - 12) * 15 * RAD;
  const d = declination * RAD;
  const up = Math.sin(LATITUDE) * Math.sin(d) + Math.cos(LATITUDE) * Math.cos(d) * Math.cos(h);
  const east = -Math.cos(d) * Math.sin(h);
  const north = Math.cos(LATITUDE) * Math.sin(d) - Math.sin(LATITUDE) * Math.cos(d) * Math.cos(h);
  return { altitude: Math.asin(up) / RAD, dir: [east, up, -north] };
}
