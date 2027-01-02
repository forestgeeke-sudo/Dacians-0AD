# Unit Atlas verification

Unit Atlas compares the effective unit and building templates, shows rotatable previews of the installed artwork, and estimates matchups from the active game data. The full instructions and app source are in the [Unit Atlas guide](https://github.com/forestgeeke-sudo/0-A.D./tree/main/tools/unit-atlas). Run `~/Projects/0ad-unit-atlas/run` on the Mac, Nitro or IdeaPad.

Check each changed Dacian unit and promotion after generation, plus the exact actor and variants for changed equipment. A base Dacian unit and its Additional Ages variant can have different behavior. Test the actual combined stack before release. Changes to this guide travel through the normal release process because advancing the default branch triggers game mod synchronization.

## Before handing off a change

1. Build the mod in your own checkout or staging folder using the project's normal process. Use the enabled mod order for the release, including overrides. Unit Atlas regenerates its rows from the files it reads. Edit the owning source or generator if an expected value is wrong.
2. Run the Atlas with the staged mod, then check each affected template ID. Use `--expect Field/Path=value` for expected values and `--model` when changing art. Verify new and changed fields, promotion chains, costs, attack modes, armor and restrictions as applicable.

   ```sh
   cd ~/Projects/0ad-unit-atlas
   ./run check --layer dacians=/absolute/path/to/built/dacians \
     --unit EXACT_TEMPLATE_ID --show --model
   ```

3. Open the staged Atlas with `./run serve --open --layer dacians=/absolute/path/to/built/dacians`. Inspect the unit's stats beside a comparable unit. For art, use **Expand** to turn the model and review any affected appearance variants. For damage changes, check **Combat Lab** against an intended target and a second target for comparison. Use the actual phase and classes and note which technologies or auras were enabled.
4. Document any changes that depend on scripts, player state, terrain or other match conditions. Run this project's existing gameplay checks where authorized. Browser estimates are based on the visible templates and selected numeric modifiers.
5. After the normal authorized installation, refresh the Atlas on each updated machine. Report the exact template ID, expected values, artwork and matchup checks in the existing status or handoff.

The Atlas reads game data without writing to it, and it can check staged changes without starting a game or changing the installed mods.
