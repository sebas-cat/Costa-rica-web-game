# Spatial reference

## Coordinate system

- Units are metres. `+x` = east, `+y` = up, `+z` = **south** (Three.js right-handed).
- Origin `(0, 0, 0)` = lat 9.9333, lon -84.0770, inside Plaza de la Cultura.
- `x = (lon + 84.0770) * 109690`, `z = -(lat - 9.9333) * 110610`.
- Axes follow **true north**. The real street grid sits about 5.5 degrees clockwise of it, so avenidas drop
  slightly toward the east and calles lean slightly east as they go north. This is kept, not straightened.

## Landmarks

Printed by `scripts/build_city.py`. Positions are bounding-box centres, sizes are bounding boxes.

| Landmark | x (east) | z (south) | Size E-W x N-S (m) | Lat, Lon |
|---|---|---|---|---|
| Teatro Nacional | 3 | 16 | 76 x 40 | 9.93316, -84.07697 |
| Catedral Metropolitana | -193 | 57 | 85 x 47 | 9.93278, -84.07876 |
| Parque Central | -287 | 58 | 92 x 89 | 9.93277, -84.07961 |
| Mercado Central | -549 | -156 | 92 x 90 | 9.93471, -84.08201 |
| Plaza de la Cultura | 2 | -29 | 91 x 54 | 9.93356, -84.07698 |
| Templo de la Música | 190 | -247 | 14 x 14 | 9.93553, -84.07527 |
| Parque España | 362 | -300 | 78 x 98 | 9.93601, -84.07370 |
| Avenida Central | -150 | -75 | label only | 9.93398, -84.07837 |
| Museo del Oro (below ground) | 38 | -33 | 13 x 15 | 9.93360, -84.07665 |
| Plaza Juan Mora Fernández | -71 | 7 | 38 x 44 | 9.93324, -84.07765 |
| Quiosco | -287 | 54 | 12 x 12 | 9.93281, -84.07962 |
| Parque Morazán | 171 | -249 | 146 x 82 | 9.93555, -84.07544 |
| La Sabana (future) | -2968 | -247 | 1270 x 624 | 9.93553, -84.10406 |
| Estadio Nacional (future) | -3367 | -384 | 245 x 310 | 9.93677, -84.10769 |
| Gran Hotel Costa Rica | -66 | -38 | label only | 9.93364, -84.07760 |
| Teatro Melico Salazar | -262 | -19 | label only | 9.93347, -84.07939 |
| Correos de Costa Rica | -327 | -233 | label only | 9.93541, -84.07998 |
| Edificio Metálico | 288 | -313 | label only | 9.93613, -84.07437 |
| Hotel Aurola | 143 | -325 | label only | 9.93624, -84.07570 |
| Museo del Jade | 458 | 17 | label only | 9.93315, -84.07282 |
| Museo Nacional | 599 | 55 | label only | 9.93280, -84.07154 |
| Asamblea Legislativa | 528 | -53 | label only | 9.93378, -84.07219 |
| Banco Nacional | -371 | -236 | label only | 9.93543, -84.08038 |

## Layout

```text
                                     N (true)
                           Hotel Aurola   Edificio Metalico
   Banco Nacional  Correos        PARQUE MORAZAN  PARQUE ESPANA
 MERCADO CENTRAL                  (Templo de la Musica)
 ====== AVENIDA CENTRAL (pedestrian) ===========================
             Melico Salazar  Gran Hotel  PLAZA DE LA CULTURA [Museo del Oro]
                             PLAZA JUAN MORA | TEATRO NACIONAL    Museo del Jade
 ------ Avenida 2 ----------------------------------------------
       PARQUE CENTRAL | CATEDRAL                              Museo Nacional
         (Quiosco)
 <-- La Sabana / Estadio Nacional, 3.0 to 3.4 km west
```

## Sources and confidence

| Item | Source | Confidence |
|---|---|---|
| Streets, parks, plazas, landmark footprints | OpenStreetMap via Overture Maps 2026-12-16.0 | High |
| Other footprints | OpenStreetMap, plus Google and Microsoft aerial detection | Medium |
| Street widths | One width per street class, set from median facade-to-facade gaps | Medium |
| Heights with a floor count (1,014 buildings) | OSM floors x 3.3 m | Medium |
| Heights without one (5,436 buildings) | Guessed from footprint size | **Low** |
| Landmark heights | Estimates, no published figures found | **Low** |
| Landmark architecture | Modelled by hand on the real footprint; proportions, roof colours, column counts from general knowledge, not survey | **Low** |
| Trees outside parks | OpenStreetMap positions, invented sizes | Medium |
| Trees inside parks | Invented: scattered off the paths, since the map has none there | **Low** |
| Museo del Oro entrance | Placed by hand at the Calle 5 edge of the plaza; stairs and 4.5 m depth are placeholders | **Low** |
| Mountain skyline | Elevation data seen from the origin (Escazu hills peak near 6 degrees, southwest) | High |
| Terrain | Flat. The real ground varies by roughly 25 m across the core, falling north and south | Not modelled |
