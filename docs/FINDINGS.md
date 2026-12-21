# Engine and file-format findings (0 A.D. 0.28.0)

Read from the engine source at tag `v0.28.0` and checked against every shipped file (`tests/sweep_formats.py`, `logs/format_sweep.txt`).

## Packaging
- The game ships two archives: `mod/mod.zip` and `public/public.zip`. Names look like `foo.dae.cached.pmd`, `foo.png.cached.dds`,
  `foo.xml.cached.xmb` (plain XML is there too). There are 4,280 PMD meshes, 1,220 PSA animations, 8,533 DDS textures and no `.dae`.
- A mod may ship `.dae` and `.png`; the engine converts and caches them. Later mods override earlier ones, file by file.

## Space and direction
- Game: left-handed, Y up, metres. Blender `(x, y, z)` = game `(x, z, y)`; glTF = game `(x, y, -z)`. Texture V is flipped for glTF.
- A model's front faces -Y in Blender. The engine adds 180 degrees to every entity rotation. The default placement angle is 3*pi/4.

## Meshes and animation
- **PMD v4**: vertices with position, normal, 1-3 UV sets and 4 bone weights; 16-bit indices (65,535 vertices at most); bones; named
  attachment points.
- **PSA**: bone transforms in model space for each frame, not relative to the parent bone.
- **COLLADA input**: one triangle set with positions, normals and UVs. Child nodes named `prop-NAME` become attachment points.
- Shipped house-type meshes: median 1,202 triangles, 90th percentile 2,461, maximum 20,406.

## Actors, materials, templates
- An actor XML has groups; the engine picks one variant per group. Variants add meshes, textures, colours, animations and props. A prop is
  another actor on a named attachment point, so actors nest.
- `player_trans*` materials show player colour where the base texture's alpha is 0. `aoTex` needs a second UV set.
- Entity templates inherit through `parent`; token lists add to the parent's, and `-x` removes a token. `Builder/Entities` contains `structures/{civ}/house`, so a new civ's
  house becomes buildable by its own units without editing them.
- Obstruction (blocks movement) and footprint (selection, placement) are centred boxes. In 482 shipped buildings the footprint is usually 2 m
  larger.

## Maps
- **PMP v7**: patch count, 16-bit heights (`metres = value / 92`), texture names, then 8 bytes per 4 m tile (texture, unused second texture,
  signed 32-bit priority), stored in blocks of 16x16 tiles.
- **Scenario XML**: environment, camera, settings (JSON), entities (`uid`, template, player, x/z, rotation, optional actor seed, obstruction
  groups, garrison, turrets), camera paths. Height of an entity is worked out by the engine.
- **Random-map scripts** return plain arrays: heights, tile textures and priorities, entities, environment. Positions are in tiles. There is no
  field for actor seeds, obstruction groups, garrisons or paths.

## Automatic footprint
`zeroad calibrate` measures each shipped building at ground level and predicts its sizes: 59% of the predicted sides are within 10% of the shipped value
and 78% (obstruction) to 80% (footprint) within 20%; the median ratio is 1.00 and 0.97. Misses are mostly buildings with yards, walls or open sides. Use
`--obstruction` and `--footprint` for those. Data: `logs/footprint_calibration.json`.
