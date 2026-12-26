import type { Vector3 } from 'three';

// Scene frame: metres, +x = east, +y = up, +z = SOUTH. Map data is (east, north), so z = -north.
// Origin and scale must match scripts/build_city.py.
const LAT0 = 9.9333;
const LON0 = -84.077;
const M_PER_LAT = 110610;
const M_PER_LON = 109690;

export const toLatLon = (p: Vector3) => ({ lat: LAT0 - p.z / M_PER_LAT, lon: LON0 + p.x / M_PER_LON });

/** Flat [x0, y0, x1, y1, ...] in decimetres, unclosed. */
export type Ring = number[];
/** [outer (counter-clockwise), ...holes] */
export type Polygon = Ring[];

export interface City {
  ground: Record<'sidewalk' | 'park' | 'plaza' | 'pedestrian' | 'road' | 'beds' | 'kerbs' | 'rail' | 'water' | 'pitch' | 'track' | 'hedges' | 'damas' | 'pavers' | 'bandred' | 'bandgrey' | 'bandochre' | 'drain' | 'bike' | 'bikeedge', Polygon[]>;
  /** [height in decimetres, outer, ...holes] */
  buildings: [number, ...Ring[]][];
  landmarks: Record<string, Polygon[]>;
  /** Yellow fire hydrants. */
  hydrants: [number, number][];
  /** [text, east, north, angle in degrees] */
  streets: [string, number, number, number][];
  /** Lamps on boulevards and park paths. */
  lamps: [number, number][];
  /** [east, north, angle in degrees]. Lamps, signals and benches face along the angle; cars drive along it. */
  streetLamps: [number, number, number][];
  signals: [number, number, number][];
  benches: [number, number, number][];
  cars: [number, number, number][];
  /** Open lines in decimetres with the road on their left. */
  curbs: { yellow: Ring[]; plain: Ring[] };
  /** Railway rails, open lines in decimetres. */
  rails: Ring[];
  /** Runs of power poles joined by cables. */
  poles: [number, number][][];
  /** Colours for photographed buildings, by index into `buildings`. */
  looks: Record<string, Look>;
  /** [east, north, travel angle in degrees, 1 = yellow centre line] */
  dashes: [number, number, number, number][];
  /** [east, north, travel angle in degrees, road width] */
  zebras: [number, number, number, number][];
  /** [east, north, height] */
  trees: [number, number, number][];
  palms: [number, number, number][];
  /** Plaza de la Democracia as flat, non-overlapping pieces: [material, level in centimetres, outer, ...holes]. */
  terraces: [string, number, ...Ring[]][];
  /** Skyline elevation angle in degrees, every 2 degrees clockwise from north. */
  horizon: { near: number[]; far: number[] };
  /** Grid of heights in decimetres, row by row from the southwest corner. */
  terrain: { x0: number; y0: number; step: number; nx: number; ny: number; h: number[] };
}

export interface Look { wall: string; roof: string; dado?: string; fascia?: string }

export interface Landmark {
  id: string;
  name: string;
  /** 1 = priority, 2 = orientation label, 3 = distant reference */
  tier: number;
  at?: number[];
  height?: number;
  /** Metres from the main facade to the back, for modelled landmarks. */
  length?: number;
  depth?: number;
  color?: string;
  /** Roof colour, when it differs from the walls. */
  roof?: string;
  /** Night floodlight strength, 0-1. */
  flood?: number;
  /** Street-level viewpoint [east, north]. */
  eye?: number[];
}
