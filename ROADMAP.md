# Roadmap

**Phase 1: pipelines. Done.** See `reports/`.

**Phase 2: first playable Dacian slice**
1. `dac` civilization file, reusing Gaul units at first, so the civ can be selected.
2. Building set from the shared texture sheet: civic centre, storehouse, farmstead, barracks, tower, *murus Dacicus* walls.
3. Damage and construction stages; texture variants through actor groups.
4. The owner plays a test match and reports.
5. Unit test case: one Dacian soldier made from existing skeletons and new clothing/weapon props.

**Phase 3: Asset Studio** (interface over `convert`, `validate`, `catalog`)
Live preview, footprint editing, attachment-point picking, budgets per building class, batch jobs.

**Phase 4: World Studio** (interface over `map-*`)
Terrain blending preview, entity palette from the catalog, map resize, garrison/turret/trigger editing, script export.

**Later:** more civilizations, publishing on mod.io, continuous integration for the tests that do not need the game.
