# Castlevania: Belmont's Curse – Archipelago PopTracker pack

Based on the `worlds/cvbc` source of Odyce/Belmont_s_Curse_APWorld (WORLD_VERSION 0.1.0, Beta).

## Install
1. Put `cbc-poptracker.zip` (not unzipped) in PopTracker's `packs` folder.
2. In PopTracker pick *Castlevania: Belmont's Curse*, variant **Map Tracker**.
3. Connect to your Archipelago server from PopTracker (Archipelago button). Items and checks are tracked automatically;
   you can also click everything by hand.

## What is in it
- **410 checks**, each one its own pin, grouped by area (map tab). Pins and sections carry the exact Archipelago location name
  (for example `CoP - Throat of Hell : Silver Chest`).
- **Logic** is a direct port of `Rules.py` / `RuleTable.py`: a check is in logic when its region is reachable through the
  region connections *and* its own rule holds. "Progressive Virtue" is
  unlocked in order (4 virtues, then The Self), and "Progressive <weapon class>" items from the server unlock the next weapon of that class.
- **Endings** (Bad / Neutral / True) are on the Master's Quarters tab as manual checks with their access rule.
- Tracked items: skills, keys, Mammon's Eyes, The Shadow Confronted, Virtues, all 16 Tarot cards, Heart Fragments,
  ATK/DEF books, and all 28 individual weapons (one icon each, no progressive weapon items). Relics, clues and EXP statues only matter as checks.

## Known limits
- **The maps are schematic.** Each room is a labelled tile holding one slot per check, not a spot on the real Paris map. The Gamer Guides
  map loads its markers dynamically (and its free version stops at 50), so no per-check coordinates could be taken from it.
- Works of Mercy checks are listed because the APWorld lists them, but in v0.1.0 they always stay vanilla.
- Written without PopTracker at hand: the logic was verified against a Python port of the rules (see `tools/test_logic.py`),
  the layout / manifest files follow PopTracker's documented format but were not opened in the app.

## Regenerating / real map positions
```
python3 tools/extract.py <path to Belmont_s_Curse_APWorld checkout> cbc.json
python3 tools/build_pack.py cbc.json out_dir --bundle cbc-pin-bundle.zip      # zip from the offline pin placer
python3 tools/build_pack.py cbc.json out_dir [--pins pins.json] [--maps-dir my_maps] [--icons-dir my_icons]
python3 tools/test_logic.py cbc.json out_dir tools/build_pack.py     # needs: pip install lupa
```
- `--maps-dir`: folder with `<area>.png` (`ps hic cop mh l nd ct hom mq wom`) replacing the generated images.
- `--pins`: JSON like `{"_image_sizes": {"cop": [3000, 1200]}, "cop/CoP - Throat of Hell : Silver Chest": [812, 340]}` with the pixel position of each
  check on its area image. The pin placer page writes this file. Pins are rescaled if the image size differs from `_image_sizes`,
  checks without a position are parked along the top edge, and pin size follows the image width.
- `--bundle`: the zip the offline pin placer downloads (pins.json, images/<area>.<ext>, icons/<code>.<ext>). It sets the three options above.
  Map images wider than 4096 px are shrunk; pins are rescaled to match.
- `--icons-dir`: `<item code>.png` files (codes are in `items/items.json`, plus `chest_unopened` and `chest_opened`). Icons are made square, max 64 px.
- `--share`: build for sharing. Your reference maps (from a website) are only used for their *shape*: the room mask is traced and redrawn
  as flat shapes in a different palette (navy / teal / sand), so art, texture, text and watermarks are not in the pack. Doors placed in the pin placer's *Door mode* are stored in pins.json (`_doors`) but not drawn. Item and chest icons you
  supplied are **not** used either; they are replaced by original generic glyphs (key, eye, sword, shield, ...). Use it like
  `python3 tools/build_pack.py cbc.json out_dir --bundle cbc-pin-bundle.zip --share`.
