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
| Teatro Melico Salazar | -263 | -19 | 55 x 42 | 9.93347, -84.07939 |
| Hotel Aurola | 142 | -325 | 55 x 52 | 9.93624, -84.07571 |
| Museo Nacional | 596 | 58 | 70 x 115 | 9.93278, -84.07156 |
| Correos de Costa Rica | -327 | -233 | 38 x 81 | 9.93540, -84.07998 |
| Edificio Metálico | 288 | -315 | 64 x 48 | 9.93615, -84.07437 |
| Asamblea Legislativa | 528 | -53 | 50 x 55 | 9.93378, -84.07219 |
| Tribunal Supremo de Elecciones | 504 | -168 | 76 x 104 | 9.93482, -84.07241 |
| Parque Nacional | 681 | -151 | 205 x 121 | 9.93467, -84.07079 |
| Banco Nacional | -370 | -236 | 62 x 83 | 9.93544, -84.08038 |
| Parque España | 362 | -300 | 78 x 98 | 9.93601, -84.07370 |
| Avenida Central | -150 | -75 | label only | 9.93398, -84.07837 |
| Museo del Oro (below the plaza) | 36 | -31 | 22 x 24 | 9.93358, -84.07667 |
| Plaza Juan Mora Fernández | -71 | 7 | 38 x 44 | 9.93324, -84.07765 |
| Quiosco | -287 | 54 | 12 x 12 | 9.93281, -84.07962 |
| Parque Morazán | 171 | -249 | 146 x 82 | 9.93555, -84.07544 |
| Gran Hotel Costa Rica | -66 | -38 | label only | 9.93364, -84.07760 |
| Centro Nacional de la Cultura | 436 | -280 | 63 x 86 | 9.93583, -84.07303 |
| Monumento Nacional | 680 | -154 | 7 x 7 | 9.93469, -84.07080 |
| Plaza de la Libertad Electoral | 546 | -165 | 53 x 102 | 9.93479, -84.07203 |
| Asamblea, edificio principal | 605 | -48 | 67 x 66 | 9.93374, -84.07149 |
| Barrio La California | 866 | -30 | label only | 9.93357, -84.06911 |
| Bar La Flota | 848 | 9 | 16 x 11 | 9.93322, -84.06927 |
| Antigua Bomba La Primavera | 882 | 4 | 24 x 24 | 9.93326, -84.06896 |
| Casas de Calle 21 | 833 | -34 | 55 x 30 | 9.93361, -84.06940 |
| CNFL, Plantel Calle 21 | 907 | -44 | 74 x 49 | 9.93370, -84.06873 |
| Colegio Superior de Señoritas | -24 | 174 | 87 x 79 | 9.93173, -84.07722 |
| Liceo de Costa Rica | 89 | 858 | 83 x 85 | 9.92555, -84.07618 |
| Liceo de Costa Rica (east block) | 192 | 882 | 78 x 59 | 9.92533, -84.07525 |
| Barrio Amón | 268 | -476 | label only | 9.93760, -84.07456 |
| Barrio Otoya | 499 | -458 | label only | 9.93744, -84.07245 |
| Castillo del Moro | -20 | -665 | 17 x 21 | 9.93931, -84.07718 |
| Casa Amarilla | 411 | -380 | 27 x 41 | 9.93674, -84.07326 |
| Barrio Escalante | 1490 | -200 | label only | 9.93511, -84.06342 |
| Iglesia Santa Teresita | 1143 | -336 | 51 x 38 | 9.93634, -84.06658 |
| Antigua Aduana | 1093 | -212 | 121 x 215 | 9.93522, -84.06704 |
| Museo del Jade | 460 | 17 | 49 x 50 | 9.93314, -84.07281 |
| Estación al Atlántico | 891 | -152 | 47 x 31 | 9.93468, -84.06888 |
| Parque Francia | 1257 | -140 | 74 x 71 | 9.93457, -84.06554 |
| Ronda del Parque Francia | 1257 | -140 | 8 x 8 | 9.93457, -84.06554 |
| Torre SER Escalante | 1290 | -162 | 24 x 26 | 9.93477, -84.06524 |
| Sasta Pub (línea del tren) | 1146 | -37 | 12 x 15 | 9.93363, -84.06655 |
| Parque La Sabana | -2908 | -157 | label only | 9.93472, -84.10351 |
| Estadio Nacional | -3367 | -384 | 245 x 310 | 9.93677, -84.10769 |
| Iglesia de La Merced | -742 | -4 | 65 x 42 | 9.93333, -84.08376 |
| Hospital San Juan de Dios | -1010 | 3 | 277 x 281 | 9.93327, -84.08621 |
| Centro Colón | -2141 | -320 | 63 x 91 | 9.93619, -84.09652 |
| Museo de Arte Costarricense | -2415 | -237 | 34 x 58 | 9.93544, -84.09902 |
| Paseo Colón | -1720 | -224 | label only | 9.93533, -84.09268 |
| Torre Mercedes | -1357 | -246 | label only | 9.93552, -84.08937 |
| Hospital Nacional de Niños | -1151 | -61 | 129 x 159 | 9.93385, -84.08750 |
| Emergencias, Hospital de Niños | -1212 | -58 | label only | 9.93382, -84.08805 |
| Mercado de la Coca-Cola | -986 | -274 | 92 x 64 | 9.93577, -84.08599 |
| Amor de Barrio | 847 | -90 | 36 x 17 | 9.93412, -84.06928 |
| Casa Félix | 818 | -6 | 20 x 35 | 9.93336, -84.06955 |
| Biblioteca Nacional | 621 | -247 | 77 x 39 | 9.93553, -84.07134 |
| Sistema Nacional de Bibliotecas | 672 | -241 | 30 x 32 | 9.93548, -84.07087 |
| Edificio Sasso | 908 | -84 | 65 x 23 | 9.93406, -84.06873 |
| Drink or Die y Vintage Archive | 849 | -58 | 29 x 28 | 9.93382, -84.06926 |
| House Pub y Butt's | 822 | -60 | 28 x 28 | 9.93385, -84.06950 |
| Edificio angosto, Avenida 1 | 827 | -101 | 9 x 32 | 9.93422, -84.06946 |
| Parqueo, Avenida 1 | 806 | -103 | 39 x 34 | 9.93423, -84.06965 |
| Mocapan y Casa Josefino | 813 | -141 | 46 x 25 | 9.93457, -84.06959 |
| Esquina del mural, Calle 19 | 801 | -158 | 22 x 22 | 9.93473, -84.06970 |
| Bodegas junto a la línea del tren | 822 | -243 | 45 x 33 | 9.93550, -84.06950 |
| Portal del CENAC | 564 | -238 | 11 x 11 | 9.93545, -84.07186 |
| Columnata de la Libertad Electoral | 556 | -197 | 21 x 21 | 9.93508, -84.07193 |
| Patio del tren, Paseo de las Damas | 804 | -182 | 78 x 33 | 9.93494, -84.06967 |
| Puente del tren, Calle 17 | 702 | -217 | 4 x 3 | 9.93526, -84.07060 |
| IFED, antigua bodega de la Fábrica de Licores | 438 | -197 | 42 x 52 | 9.93508, -84.07301 |
| Universidad San Marcos | 372 | -201 | 35 x 52 | 9.93511, -84.07361 |
| Hotel Paseo Las Damas | 307 | -214 | 64 x 32 | 9.93523, -84.07420 |
| Instituto Nacional de Seguros | 349 | -398 | 75 x 81 | 9.93690, -84.07382 |
| El Social | 263 | -232 | 20 x 7 | 9.93540, -84.07460 |
| Key Largo | 203 | -176 | 22 x 38 | 9.93490, -84.07515 |
| Hotel del Rey | 265 | -153 | 26 x 42 | 9.93469, -84.07458 |
| Horseshoe Casino | 235 | -115 | 16 x 21 | 9.93434, -84.07486 |
| Tico Burguesas | 263 | -113 | 24 x 22 | 9.93433, -84.07460 |
| Punto de Moda y Palace, Calle 9 | 259 | -108 | 17 x 11 | 9.93428, -84.07464 |
| Portal del Barrio Chino | 234 | 87 | 12 x 3 | 9.93251, -84.07487 |
| Esquitelandia, Avenida 2 | 254 | 106 | 35 x 30 | 9.93235, -84.07468 |
| Panadería Tiquicia | 219 | 93 | 15 x 15 | 9.93246, -84.07500 |
| Montecillos | 228 | 48 | 16 x 29 | 9.93286, -84.07492 |
| CCSS, Edificio Laureano Echandi | 83 | 94 | 80 x 45 | 9.93245, -84.07624 |
| CCSS, Edificio Jenaro Valverde | 94 | 130 | 44 x 28 | 9.93213, -84.07614 |
| Restaurante del Mar | 227 | -178 | 20 x 28 | 9.93491, -84.07493 |
| Iglesia de La Soledad | 285 | 177 | 70 x 43 | 9.93170, -84.07440 |
| Paseo de los Estudiantes | 203 | 310 | label only | 9.93050, -84.07515 |
| Estatua de John Lennon | 215 | 140 | 4 x 3 | 9.93203, -84.07504 |
| Estatua de Gustavo Cerati | 206 | 182 | label only | 9.93165, -84.07512 |
| Plaza de las Artes | 199 | 157 | label only | 9.93188, -84.07519 |
| Aros de la Plaza de las Artes | 203 | 142 | 14 x 16 | 9.93202, -84.07515 |
| Casa San Pancracio | 233 | 213 | 29 x 24 | 9.93138, -84.07487 |
| Centro Plaza Paseo de los Estudiantes | 196 | 207 | 23 x 27 | 9.93143, -84.07522 |
| Pastelería de la plaza | 179 | 144 | 18 x 26 | 9.93200, -84.07537 |
| Esquina gris, Avenida 4 | 165 | 181 | 35 x 37 | 9.93166, -84.07550 |
| Tea Garden | 252 | 125 | 36 x 17 | 9.93217, -84.07470 |
| Esquina norte de la plaza | 212 | 122 | 20 x 13 | 9.93220, -84.07507 |
| Calle 9 junto al portal chino, lado este | 246 | 115 | 20 x 8 | 9.93226, -84.07476 |
| Calle 9 junto al portal chino, lado oeste | 211 | 102 | 28 x 12 | 9.93237, -84.07508 |
| Calle 9, Avenidas 6 a 8, lado este | 225 | 241 | 17 x 20 | 9.93112, -84.07495 |
| Calle 9, Avenidas 6 a 8, lado oeste | 196 | 241 | 19 x 21 | 9.93113, -84.07521 |
| Calle 9, Avenidas 8 a 10, lado este | 216 | 346 | 25 x 15 | 9.93017, -84.07503 |
| Calle 9, Avenidas 8 a 10, lado oeste | 176 | 342 | 37 x 19 | 9.93021, -84.07540 |
| Calle 9, Avenidas 10 a 12, lado este | 204 | 433 | 23 x 22 | 9.92939, -84.07514 |
| Calle 9, Avenidas 10 a 12, lado oeste | 147 | 446 | 69 x 47 | 9.92927, -84.07566 |
| Calle 9, Avenidas 12 a 14, lado este | 204 | 542 | 45 x 19 | 9.92840, -84.07514 |
| Calle 9, Avenidas 12 a 14, lado oeste | 153 | 558 | 36 x 14 | 9.92826, -84.07561 |
| Avenida 2, Calles 9 a 11, lado norte | 257 | 58 | 12 x 18 | 9.93278, -84.07466 |
| Avenida 2, Calles 9 a 11, lado sur | 276 | 104 | 13 x 19 | 9.93236, -84.07448 |
| Defensa Pública | 343 | 110 | 14 x 14 | 9.93231, -84.07387 |
| Caja de ANDE | 385 | 53 | 86 x 73 | 9.93282, -84.07349 |
| Plaza de la Democracia | 523 | 54 | 60 x 99 | 9.93282, -84.07223 |
| Esfera del Museo Nacional | 547 | 81 | 8 x 8 | 9.93257, -84.07201 |
| Monumento a José Figueres Ferrer | 556 | 37 | 4 x 12 | 9.93297, -84.07194 |
| Avenida 2, Calles 13 a 15, lado sur | 436 | 125 | 33 x 27 | 9.93217, -84.07303 |
| Avenida 2 y Calle 13 | 438 | 82 | 12 x 22 | 9.93256, -84.07301 |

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
| Heights with a floor count (3,162 buildings) | OSM floors x 3.3 m | Medium |
| Heights without one (12,305 buildings) | Guessed from footprint size | **Low** |
| Landmark heights | Estimates, no published figures found | **Low** |
| Teatro, Mercado and Museo del Oro fronts | Modelled from photos supplied by the project owner and visitarcostarica.com; dimensions estimated | Medium |
| Catedral, Templo, quiosco, Museo Nacional, Correos, Edificio Metálico | Modelled in Blender from published photos (Ministry of Culture, Museo Nacional, visitarcostarica.com, Wikimedia Commons); dimensions estimated, unseen sides simplified | Medium |
| Building colours, shopfronts, signs, wear, roofs | Invented, except ten buildings in `src/data/looks.json` matched to owner photos | **Low** |
| Calle 21: La Flota, La Primavera, white houses, CNFL | Modelled from owner photos on mapped footprints; the exact lots of the three gabled fronts are assumed | Medium |
| Avenida Central east of Calle 19 | Changed from pedestrian to a street, following owner photos | Medium |
| Lane markings, zebra crossings, streetlamps | Placed by rule along real streets | **Low** |
| Parque Central beds | Invented | **Low** |
| Trees outside parks | OpenStreetMap positions, invented sizes | Medium |
| Trees inside parks | Invented: scattered off the paths, since the map has none there | **Low** |
| Museo del Oro position | Calle 5 side of the plaza, from the photo; size and 3.6 m depth estimated | Medium |
| Mercado sign positions | Turquoise sign at the east end of the Avenida Central front, white starburst sign on Calle 6, both assumed | **Low** |
| Mountain skyline | Elevation data seen from the origin (Escazu hills peak near 6 degrees, southwest) | High |
| Terrain | AWS elevation data on a 50 m grid, smoothed because the source sees rooftops as ground; levelled under landmarks | Medium |
| Melico Salazar, Hotel Aurola, TSE, Asamblea (both), Banco Nacional | Modelled in Blender on the real footprint from owner photos; dimensions estimated | Medium |
| Banco Nacional tower position | Centred on its block, assumed | **Low** |
| Parque Nacional | Mapped main paths and monument; four diagonal paths and all trees invented; monument simplified | Medium |
| Traffic lights | Mapped junctions, moved to the nearest kerb | Medium |
| Parked cars, benches, power lines, yellow kerbs, roof pitch | Placed by rule | **Low** |
| Colegio de Señoritas, Liceo de Costa Rica | Fronts from owner photos on mapped outlines. Which Liceo wall carries the entrance is assumed (Avenida 20). Rear of the Colegio simplified | Medium |
| Castillo del Moro, Casa Amarilla, Santa Teresita, Antigua Aduana | From published photos (Ministry of Culture, Mi Costa Rica de Antaño) on mapped outlines; unseen sides simplified | Medium |
| House colours and roofs in Escalante and Amón-Otoya | Invented, in each barrio's usual palette | **Low** |
| Museo del Jade, Antigua Aduana, Sasta Pub | From owner photos on mapped outlines | Medium |
| Estación al Atlántico, Estadio Nacional | From published photos on mapped outlines. Stadium roof folds, seat pattern and entrance side (west) approximate | Medium |
| Torre SER Escalante | Drawn finished, from the developer's picture | Medium |
| Parque Francia | Round bench and tiles from owner photos; path lines and hedges by rule | Medium |
| Paseo de las Damas west (IFED, San Marcos, hotel, CENAC halls, INS), Calle 9 (Key Largo, Del Mar, Hotel del Rey, Horseshoe, Tico Burguesas, PDM), Avenida 2 corner shops, CCSS towers | Fronts from owner Street View screenshots (May 2024) on mapped outlines; tower heights estimated, rear sides plain | High / Medium |
| Barrio Chino gate, rail-yard steps and ramp, Calle 17 gatepost and billboard, bus shelter | From owner screenshots, placed by eye; gate width follows the mapped street | Medium |
| La Soledad, Plaza de las Artes and the buildings around it | From published photos (micostaricadeantano.com 2017 and 2023, visitarcostarica.com) on mapped outlines. Statues at mapped points, their figures simplified. Colours may have changed since | High / Medium |
| Lennon and Cerati statues | Poses from photos (ticosound.com, Infobae), at mapped points; Cerati's facing and base assumed | High / Medium |
| Seating on the Plaza de las Artes | Types known (bench circles, rounded steps, steel benches); number and places approximate | **Low** |
| Paving of Paseo de los Estudiantes and cycle path | Pattern and colours from photos; widths by rule, cycle route by eye across the plaza | Medium |
| Concejo Municipal; Mr. Li, Banco Cathay, and Mini Super El Bosque blocks | Fronts from published photos (micostaricadeantano.com 1956, 2016, 2017, 2022; Grupo Nacion), details simplified. | Medium |
| Panda building (Super Panda, Restaurante Panda, Cafe Panda) on the former Cinema 2000 lot, with its corner kiosk | Three photos supplied by the user. Storey heights estimated; rear, north side and depth of the roof terrace assumed; the kiosk's name is only partly legible | High / Medium |
| Avenida 2 from Calle 9 to Calle 13: TeleDolar, blue corner shop, La Gran Fortuna, Grupo Mutual, white block with roof screen, Defensa Publica, Caja de ANDE | One street photo (Google Street View, December 2024) matched to mapped outlines; heights estimated from it. Fronts seen edge-on, so bay counts are approximate | Medium |
| Plaza de la Democracia: amphitheatre, stage, three flights, planted bed, play area | Measured by eye from the Museo Nacional's panorama photo (museocostarica.go.cr), checked against mapped paths and two detected footprints. About 2 m accuracy; 3 m total drop follows the terrain data's order of magnitude | Medium |
| Glass sphere and Figueres monument | Shapes from photos (museocostarica.go.cr, micostaricadeantano.com), heights from the museum's text; positions from detected footprints | High / Medium |
| Avenida 2 facing the plaza: El Lobo Estepario, Coopealianza, Nuestra Tierra, Sapore, Fundacion Arias | Names and outlines mapped, fronts INVENTED | **Low** |
| Evergreen, bb.q Chicken and Centro Mueblero on Avenida 2; avenue front of Caja de ANDE beyond its first bays | Names and outlines mapped, fronts INVENTED | **Low** |
| All other fronts on Calle 9 from the gate to Avenida 14 | Outlines, some floor counts and business names mapped (names may be out of date). Fronts, colours, most heights, tree and lamp spacing INVENTED | **Low** |
| Paving of Paseo de las Damas, fire hydrants | Paving pattern from photos, widths by rule. 53 hydrants mapped, 2 from photos | Medium |
| Rooftop advert and painted walls | Advert invented; murals simplified | **Low** |
| Biblioteca Nacional, its office wing, Edificio Sasso, Avenida 1 bars, Mocapan, Calle 19 mural corner, railway warehouses | Fronts from owner Street View screenshots (May 2024) on mapped outlines; order of the bars confirmed by mapped place names. Heights estimated, rear sides plain | High / Medium |
| CENAC gate and walls, Libertad Electoral colonnade | From owner screenshots; not in the map data, so placed by eye at the corner of Avenida 3 and Calle 15 | Medium |
| Murals and graffiti | Same colours and places, simplified or invented shapes and words | **Low** |
| Amor de Barrio, Casa Félix | Street fronts from owner photos on mapped outlines (tagged Teatro La Esquina and Hotel La California); rear sides plain | High / Medium |
| Hospital Nacional de Niños | Fronts from owner photos. Which streets they face is assumed: coloured front to Paseo Colón, emergencies to Calle 20 | Medium |
| Edificio de Especialidades | Pink tower from an owner photo; position at the northwest of the hospital block and heights assumed | **Low** |
| Mercado de la Coca-Cola | Built from two undated historic photos on the mapped outline; stalls, colours and signs invented | **Low** |
| La Merced, Hospital San Juan de Dios, Centro Colón, Museo de Arte Costarricense | Main fronts from published photos on mapped outlines; heights and unseen sides estimated. Hospital wings away from the park are simplified | Medium |
| Land beyond the mapped area | Flat, 60 m below the Plaza de la Cultura | **Low** |
| La Sabana | Lake, pitches, track and paths mapped. About 740 trees mapped, the rest INVENTED at an even spacing | Medium / **Low** |
| Leumi Business Center | 42 floors, as tagged in the map data; not checked | **Low** |
| Railway | Mapped line; ballast and rails drawn by rule | High |
| Parque España paths, beds, palms | Traced by eye from an owner aerial photo; individual trees invented | Medium |
