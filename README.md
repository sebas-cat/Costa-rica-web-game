# San José centro

Browser 3D map of downtown San José, Costa Rica. Real street layout, modelled landmarks, day/night cycle.
Loop 1: blockout. Loop 2: landmark architecture and trees.
Loop 3: facades, paving, road markings, streetlamps, photo-based landmark fronts.
Loop 4: terrain, Blender-made landmarks, fewer draw calls.
Loop 5: Melico Salazar, Hotel Aurola and Parque España from photos.
Loop 6: street objects, pitched roofs, Asamblea, TSE, Banco Nacional and Parque Nacional.
Loop 7: Barrio La California, and more realistic buildings, trees, vehicles, streets and sky.
Loop 8: six landmarks rebuilt from photos, solid walls, museum ramp, speed.
Loop 10: Escalante, Amon-Otoya, Colegio Superior de Senoritas, Liceo de Costa Rica, railway, smaller downloads.
Loop 11: Paseo Colon and La Sabana, Estadio Nacional, Museo del Jade, Estacion al Atlantico, Parque Francia, Torre SER, Sasta Pub.
Loop 12: Paseo Colon with La Merced, Hospital San Juan de Dios, Centro Colon, Museo de Arte Costarricense; smoother map edges.
Loop 13: about half the triangles per view, download cut from 13 MB to 3 MB, live at https://costa-rica-web-game.vercel.app (Vercel; not linked to GitHub yet, so each version is deployed by hand).
Loop 14: about 30% less work per frame on tablets and automatic quality aimed at 60 fps; Hospital Nacional de Ninos, Edificio de Especialidades, Mercado de la Coca-Cola.
Loop 15: Amor de Barrio and Casa Felix from owner photos; sharpness recovers by itself after a slow start.
Loop 16: Biblioteca Nacional, CENAC gate, Libertad Electoral colonnade, Avenida 1 bars, Edificio Sasso, Mocapan and the mural corner on Calle 19, from owner Street View screenshots.
Loop 17: rail-yard steps and ramp, Paseo de las Damas paving, hydrants, Calle 17 bridge; Paseo de las Damas to the Barrio Chino gate along Calle 9, INS and CCSS towers, from owner Street View screenshots.
Loop 18: Paseo de los Estudiantes from the Barrio Chino gate to the Liceo: La Soledad, Plaza de las Artes, corner buildings, real paving, shop names at mapped positions.
Loop 19: Plaza de las Artes with proper John Lennon and Gustavo Cerati statues and more seating.
Loop 20: 61 individually modelled buildings along the Paseo de los Estudiantes, Barrio Chino gate to Avenida 14.
Loop 21: the Panda building on the old Cinema 2000 lot, and Avenida 2 from Calle 9 to Caja de ANDE.
Loop 22: Plaza de la Democracia with walkable steps and amphitheatre, the glass sphere, the Figueres monument, and Avenida 2 up to Calle 15.
Loop 9: Teatro Nacional rebuilt, Mercado and Melico enriched, high quality mode for fast graphics cards.

```bash
npm install
npm run dev
```

`npm test` checks the map data and sun position. `npm run build` type-checks and bundles to `dist/`.

## Stack

Vite, TypeScript and plain Three.js. No React: the UI is one small panel.

## Structure

```text
scripts/build_city.py     Real map data -> public/data/city.json
scripts/blender/          Blender models -> public/models/*.glb.gz
public/data/city.json     Generated. Do not edit by hand
src/data/landmarks.json   Landmark names, heights, colours, viewpoints. Edit this to tune landmarks
src/data/looks.json       Real colours for photographed buildings, by map position
src/geo.ts                Coordinate frame and data types
src/world/                Ground, buildings, lamps, trees, horizon
src/world/landmarkModels.ts  Landmark architecture, assembled from parts in kit.ts
src/lighting/             Sun position, day/night controller (settings in DAY_NIGHT), high quality effects
src/camera/               Aerial and street-level navigation, solid walls
src/ui/                   Control panel
docs/SPATIAL_REFERENCE.md Coordinates, sources and confidence levels
```

A landmark's height, colour and viewpoint apply on reload. Changing its `match` or `rect`, or `looks.json`, needs a rerun of `scripts/build_city.py`.

## Blender models

Blender itself is not needed; its Python package is enough. It requires Python 3.13.

```bash
pip install bpy==5.3.1
python scripts/blender/landmarks.py
python scripts/blender/vehicles.py
python scripts/blender/barrios.py
python scripts/blender/paseo.py
python scripts/blender/avenida2.py
python scripts/blender/democracia.py
sh scripts/blender/shrink.sh
```

To use a model made by hand, export it to `public/models/<landmark id>.glb`, run `shrink.sh`, name its materials `lit_*`, `roof_*` or
`glass_*`, and add the id to `MODELS` in `src/world/landmarkModels.ts`.

## Data licence

Map data © OpenStreetMap contributors (ODbL), via Overture Maps, with footprints from Google Open Buildings and
Microsoft. `city.json` is derived from it, so keep the on-screen attribution. Elevation: AWS Terrain Tiles.
