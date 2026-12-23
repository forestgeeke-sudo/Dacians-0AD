# Art direction: Dacian buildings and people

How Dacians and their buildings should look in this project and why. **Evidence** = the cited source says it. **Interpretation** = our choice, open to change.

**Source for every page number:** the bilingual catalogue of the Dacian sites in the Orăștie Mountains, Technical University of Cluj-Napoca. Page numbers are those
of the online viewer (the printed number is 2 lower):
`https://dacit.utcluj.ro/upload/rezultate/spread_html/files/basic-html/pageNNN.html`, for example [page 168](https://dacit.utcluj.ro/upload/rezultate/spread_html/files/basic-html/page168.html).
We read its text, not its pictures. Its own 3D models are "reconstruction proposals" (p. 197, 228). Other sources: [HISTORICAL_SOURCES.md](HISTORICAL_SOURCES.md).

## The idea in one paragraph

A mountain people rich in timber, clay, limestone and iron, who built with Greek-influenced stonework below and their own carpentry above. Wide shingle roofs, pale
clay walls, crisp limestone bases, dark iron detail. Orderly and skilled, not wild.

## Construction logic: build upwards in this order

| Layer | Rule | Tag |
|---|---|---|
| Ground | Terraces cut into slopes; surface dwellings, no pit houses in the capital area (p. 167-168). Sanctuary terraces had limestone retaining walls up to 12 m high (p. 197) | Evidence |
| Base | Stone, mostly at the foot of the building (p. 168). Limestone thresholds on some houses (p. 168-170). Fine stone was costly: limestone came from about 40 km away, andesite from about 60 km (p. 200) | Evidence |
| House walls | Either horizontal beams notched at the corners, or beams slotted into upright posts (p. 168, partly by analogy with traditional mountain houses) | Evidence |
| Round-building walls | Deep-set posts 1 m apart, wattle between, clay with chaff over it, 25-30 cm thick (p. 168, 170) | Evidence |
| Plaster | Clay with chaff. In the terrace IV house only the smaller room had it, 4-5 cm on nailed wattle (p. 169) | Evidence |
| Roof | Gable on rectangular buildings (p. 168); conical or nearly so on the great round temple (p. 199) | Evidence |
| Roof covering | Shingle on houses (p. 169-170) and mostly on temples, tiles there for smaller areas (p. 196). Tiles on the Costești dwelling tower and on nearly all towers around Blidaru (p. 225, 227) | Evidence |
| Fortress wall | Two faces of limestone blocks, earth and rubble between, timber ties in trapezoidal sockets that show on the face (p. 223) | Evidence |
| Upper fortress wall | Wood and clay above the stone is the option the catalogue favours, but all-stone walls "cannot be excluded" (p. 228) | Evidence that it is debated |
| Dwelling tower | Limestone 1.8-2 m high, then poorly fired brick to about 5-6 m, tiled roof, outside stair to an upper door (p. 225, TL1) | Evidence |
| Watchtowers round Blidaru | Usually 4 courses of limestone, then a timber frame filled with clay (p. 227) | Evidence |
| Battlements | Walkway and parapet up to 2.5 m, probably with rectangular gaps; by Greek analogy (p. 229) | Evidence by analogy |

## Proportions

| Thing | Size | Page |
|---|---|---|
| Terrace IV house | two rooms, 7 x 6 m and 5 x 6 m | 169 |
| Terrace V round house | room 6 m across, circular porch about 2 m wide | 170 |
| Terrace II polygonal building | 20 sides of 2 m, over 122 m², porch 1.5 m wide, very possibly two storeys, two entrances, two annexes | 171, 179 |
| Dwelling towers, outside | 18.9 x 14.8 m and 14.3 x 12.5 m (Costești); about 11.6 m (Blidaru) | 224-226 |
| Blidaru corner towers | three of 8 m, one of 7 m; walls 2.1 m thick (given for the 8 m towers) | 226 |
| Fortress wall height | stone preserved up to 2 m; full height estimated at 5-6 m | 228 |
| Great round temple | 29.4 m across, estimated 10-15 m high | 199 |

**Interpretation:** the game needs doors a soldier fits, thicker posts and slightly steeper roofs than life, so shapes read from the camera's height. Keep the *ratio* of
stone to clay to roof. Exaggerate height last.

## Materials and palette

Average colours of the current shared sheet (`assets/dacian_set/textures/dac_trim.png`). The materials are Evidence; every shade is **Interpretation**, except as noted.

| Material | Colour | Note |
|---|---|---|
| Limestone | `#a69d87` | squared blocks with fine joints; sockets in some courses |
| Rough base stone | `#817760` | houses |
| Clay plaster | `#c3ad8b` | uneven, warm; the round house had a thin finishing coat of clay (p. 170) |
| Poorly fired brick | `#a78463` | dull orange, never bright red |
| Shingle | `#615240` | weathered grey-brown, some moss |
| Roof tile | `#5b4737` | towers and small accents only; brown rather than red, so that towers do not look Roman |
| Beams, planks | `#755f48`, `#735d45` | fir and spruce tones |
| Iron | `#534942` | dark, matt |
| Pottery | `#986543` | painted wares were mostly red, brown and black on whitish-yellow (p. 147, Evidence) |

The player's colour goes on cloth and shields only, never on stone, plaster or roofs (**Interpretation**).

## Ornament

| Motif | Where it is known | Use | Tag |
|---|---|---|---|
| Vertical grooves on corner blocks of walls and towers; moulded gate frame at Piatra Roșie (p. 144) | on the stone itself | the one carved detail our stonework lacks | Evidence |
| Limestone half-spheres with reliefs, water birds among them | "most likely" on top of some walls (p. 144, 148) | rare accent on important walls | Evidence, use "most likely" |
| Rows of sharp triangles filled with dots, circles with an inscribed cross, paired birds, double volutes | painted pitcher, Fețele Albe (p. 146) | pottery; on cloth and banners as a transfer | motif Evidence, transfer Interpretation |
| Leaves, tendrils, flowers, eagles, hawks, griffins, wolves, bulls, deer | painted pottery (p. 145) | jars, sparingly | Evidence |
| Large iron discs with acanthus, lotus or running-wave patterns | fixed to wooden parts of important buildings such as temples (p. 147) | civic, sacred and royal doors | Evidence |
| Small iron discs with concentric circles or flowers | probably on gates and movable wooden objects (p. 147) | gates | Evidence, use "probably" |
| Embossed animal discs, long called shields (p. 163) | on a wall inside a probable cult building at Piatra Roșie (p. 148) | temple interior or wonder, not as shields | Evidence |
| Water-bird heads in iron | purpose unknown (p. 148) | small detail at most | Evidence |
| Shields and banners on house fronts | none in these pages | player colour | Interpretation |
| Draco (wolf-headed standard) on roofs and poles | not in these pages; known from Trajan's Column | on every tower roof, military and civic buildings only; also the civilization's emblem | Interpretation |

The catalogue calls the region's stone architecture **sober, with no excessive decoration** (p. 144, Evidence). Keep ornament small and rare. How temple woodwork was decorated is lost: "impossible at present" to reconstruct (p. 196).

## People

Evidence for each item is in [HISTORICAL_SOURCES.md](HISTORICAL_SOURCES.md#units-and-warfare). Pictures: `docs/images/units/`.

- **Silhouette first.** Belted tunic to mid-thigh, loose trousers gathered at the ankle, bare or capped head. A soldier must read as Dacian from the game camera without any emblem.
- **Rank grows like status:** bareheaded, then a cloak, then the felt cap. Armour belongs to champions and heroes only.
- **Natural wool colours** (undyed, brown, grey) for common people; madder red and dark green for the rich. Player colour on cloak, borders and shield face.
- **Faces:** nine looks in four hair colours. Full and trimmed beards are common, moustaches fewer, clean-shaven young men rare. Head shape and face are chosen together.
- **Curved blades** are the signature. The edge is on the *inside* of the curve.
- **Avoid:** bare chests, fur, horned helmets, skulls, war paint, tartan, studded leather, giant weapons. No armour on common soldiers.

## Avoid

**Generic medieval European, fantasy or exaggerated barbarian aesthetics.** In practice (all Interpretation, by contrast with the evidence above):

- no half-timbered facades with decorative X-frames, stone keeps, arrow-slit crosses or glazed windows; arches only for a monumental sacred entrance, where profiled
  andesite arch stones were found (p. 144, Romanian text)
- no skulls, spikes, giant horns, fur-draped roofs, oversized logs or crude boulders; the stonework was squared and the ironwork fine
- no Viking dragon heads or Celtic knotwork, and no thatch as the default roof
- no Roman look: no marble facades, no white-and-red render, no tiles on everything
- no neat grids: settlements sat on terraces along slopes

## Our buildings against the evidence

Compared with `assets/dacian_set/buildings.py`.

| Building | Matches | Mismatch |
|---|---|---|
| **rite_victory, rite_harvest** | hearth of stones with three spears leaning together, points up | The three spears are Herodotus'; hearth, shields, wolf standard, sheaves and jars are ours. Ground circles: `assets/dacian_set/build_rings.py` |
| **messenger** (`assets/dacian_infantry`) | bear hide with head, forelegs and claws; staff with a rayed sun disc | See `docs/HISTORICAL_SOURCES.md`; how such a man dressed is not known |
| **woodland_hamlet** | log hut on a stone footing, open shed with split logs, raised clay store, drying rack | Smaller and rougher than the House. The grouping, the crossed gable boards and the rack: nothing in these pages |
| **farmstead** | round house: clay walls on a frame, circular porch, shingle roof, stone footing | Room 6.5 m across and porch 1.7 m deep instead of 6 m and 2 m. Raised granary, hayrick and yard: nothing in these pages |
| **house_a, house_b** | two rooms, stone base, notched beams, one plastered room, shingle, plain gable | The small porch is not reported for this house. Rooms 6.4 and 3.9 m long instead of 7 and 5 |
| **defense_tower** | stone base, brick above, tiles, outside stair, ground-floor door | Base 3.5 m high (evidence 1.8-2 m). Brick shows for 0.9 m, then plaster. Top at 17 m, while the brick stood about 5-6 m. 7.8 m wide, the size of a corner tower, not of a dwelling tower. |
| **wall_long, medium, short** | two faces, socketed ties, clay and timber above, walkway, battlements | Stone 3 m high, more than the 2 m preserved. Walkway at 7.6 m (estimate for the whole wall: 5-6 m). |
| **wall_tower** | 8 m square, limestone below | Stone 3.5 m high. The timber-and-clay upper part is evidence for the towers *around* Blidaru, not these corner towers. |
| **wall_gate** | near towers (p. 225-226), wooden gate, iron discs | Symmetrical twin towers with a gallery, and a 12 m passage (the text admits it). Blidaru's gate forced attackers to turn right (p. 226); a straight gate does not |
| **civil_centre** | 20 sides, 1.5 m porch, two storeys, clay over timber on stone, two annexes | Sides 1.85 m, about 108 m² (evidence 2 m, over 122 m²). One entrance instead of two. The walled terrace, small tower and granary beside it are ours. The catalogue leaves open whether it was a home or a ceremonial building |
| **barracks** | "some timber buildings" stood on the Costești plateau (p. 225) | Everything else, stone ground floor and palisade included. Its text says so honestly |
| **storehouse** | timber on stone, shingle, iron and stone as goods | Open hoist gable and lean-to are ours. Storage evidence is large jars in towers and fortress rooms (p. 226) |
| **temple** (Great Sanctuary) | terrace XI temple: rows of round limestone plinths with thick timber columns, stair from the south between walls, limestone terrace (p. 198) | 4 rows of 8 columns instead of 15, plinths and columns in proportion. Clay inner room, roof shape, gable disc and crossed boards, altar block and hanging cloths are ours |
| **wonder** (Great Round Sanctuary) | real size, 29.4 m; 104 andesite blocks; groups of 6 tall pillars and 1 low; clay-walled round room; shingle cone; limestone platform with a tiled roof; andesite altar of ten slabs and a disc, 6.98 m (p. 199); paved road (p. 200) | Pillars and blocks stand clear of the roof so that they can be seen, and are left out in front of the entrance. The inner apse is not visible. Pale limestone texture instead of grey andesite |
| **forge** (Royal Ironworks) | a forge workshop on terrace VIII (p. 149); a leading metalworking centre (p. 147); iron blooms | The whole arrangement: open hall, louver, three shaft furnaces, charcoal heap |
| **fortress** (Mountain Stronghold) | four corner towers like Blidaru, entrance by a tower, limestone faces, dwelling tower inside (p. 224-226) | Square and compact, about 30 m; the real forts were larger and followed the ground. Upper storeys as for walls and towers |
| **market, stable, corral** | log walls, stone footing, shingle, painted jars as elsewhere in the set | The buildings themselves: none has been identified, and their texts say so |
| **arsenal** | Dio 67.7 and 68.9: craftsmen from Rome, engines to be surrendered | The whole workshop, half-built bolt shooter and lifting tripod |
| **outpost, sentry_tower** | watchtowers round Blidaru: limestone below, timber and clay above (p. 227) | Lighter, all timber or on fieldstone, because they cost only wood in the game |
| **dock** | dugout boats in numbers on the Danube (Arrian, *Anabasis* 1.3) | Pier, boathouse, hoist and net rack |
| **boats** (`ships.py`) | dugouts (Arrian) for the fishing boat | All plank boats, their sails, shields and the draco at the bow: we know of no find or picture of a Dacian vessel, and their texts say so |

**Next, if wanted:** tower and wall proportions. Their stone parts are higher than the evidence so that they read from the game camera.

## Unresolved questions

1. How high was the stone part of the walls, and what stood on it? (p. 228)
2. How thick were the curtain walls? These pages give thickness only for towers. Ours are 4.6 m.
3. Were the bricks of the dwelling towers plastered? Not stated.
4. Window size, roof pitch, smoke outlets, door shape and ridge finish: not stated for houses.
5. Interior stairs and rooms of towers are unknown (p. 229).
6. How did lowland Dacians build? Everything here comes from the capital's mountains; pit houses were common elsewhere (p. 167).
7. Is thatch attested at any Dacian site? Needed to justify it on farm buildings.
8. Were outer walls painted or carved? No evidence found here.
9. No specialist has reviewed any of this.
