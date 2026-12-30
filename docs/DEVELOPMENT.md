# Working on Kanto 3D FPV

If you just want to play, use the [ready-to-use ZIP](https://github.com/ColtinDS/Kanto-3D-FPV/releases/download/v1.4.2/Kanto-3D-FPV-v1.4.2.zip). This guide is for people changing the source. All commands below run from the repository root.

## Build and check the sender

With Python 3.10 or newer and Node.js 24 installed, run these commands in a Python environment of your choice.

```sh
python -m pip install ziglang==0.13.0 pyelftools
python build.py
python -m tests.release.check
```

Open **`dist/Kanto-3D-FPV.html`** in desktop Chrome or Edge. The checklist is beside it. Both work offline. The build and the release comparison need no ROMs, saves, emulator or adapter.

## Where changes belong

| If you want to change… | Start here |
| --- | --- |
| Connection screen and instructions | [sender/page.html](../sender/page.html) and [sender/app.js](../sender/app.js) |
| GB-Link transfer | [sender/camera.js](../sender/camera.js) and [sender/link](../sender/link) |
| Field input and returning from menus | [engine/lens.h](../engine/lens.h) and [engine/camera.h](../engine/camera.h) |
| Scenery and perspective | [engine/view.h](../engine/view.h), [engine/scenery.h](../engine/scenery.h) and [engine/rays.s](../engine/rays.s) |
| Building footprints, wall samples and rear entrances | [engine/buildings.h](../engine/buildings.h) and [the memory layout](HOW-IT-WORKS.md#how-the-scenery-fits-in-ram) |
| Furniture, indoor walls, PCs and stairs | [engine/interiors.h](../engine/interiors.h) and [placement checks](../tests/maps/placements.py) |
| Forest trees and overlapping scenery | [engine/scenery.h](../engine/scenery.h) and [tree checks](../tests/maps/trees.py) |
| Gatehouses, terrain and TVs | [engine/gates.h](../engine/gates.h), [engine/features.h](../engine/features.h) and [engine/television.h](../engine/television.h) |
| Tile rules and packing | [engine/rooms.def](../engine/rooms.def), [engine/terrain.def](../engine/terrain.def) and [tools/surfaces.py](../tools/surfaces.py) |
| Game and revision settings | [tools/bindings.tsv](../tools/bindings.tsv) and [tools/targets.py](../tools/targets.py) |
| Test coverage | [tests](../tests) and [the testing guide](TESTING.md) |

[build.py](../build.py) coordinates compilation, packing and bundling. The engine uses a single C translation unit with several included headers to fit the GBA memory budget. The [linker](../engine/link.ld) checks the Help reserve, fast loop, two placement banks, read-only region and temporary startup area. See [how it works](HOW-IT-WORKS.md) for the memory layout.

### Changing tile rules

Edit the indoor or outdoor definition file and rebuild. Each section starts with a decimal tileset bank. A tile number or range is hexadecimal. Bank 0 supplies the shared rules. On map entry, the renderer applies the matching secondary bank over the shared rules. The compiler checks for overlapping ranges in a bank and generates `surfaces.h` in each target directory.

The [outdoor definitions](../engine/terrain.def) also select which part of a tree, fence or post to draw. For these tiles, add 24 to the profile number. The [scenery code](../engine/scenery.h) selects a row for the viewing direction and the type of tree. Each byte holds two selections, with the first in the low four bits. Zero leaves the column transparent. Keep the packer and [decoder](../engine/features.h) in sync when changing the range of rule numbers.

Check the [Cycling Road lamps](../tests/maps/landmarks.py) for a visible post, a transparent background and rails on either side. For the Cinnabar, Five Island and Seven Island approaches, check the building from both maps. A neighboring map may show only the last few tiles of a building.

For service desks, check the decorative ends as well as tiles with behavior `0x80`. The [placement test](../tests/maps/placements.py) checks both. Use the [indoor statue tests](../tests/maps/statues.py) for figures that overlap walls or furniture and the [boundary tests](../tests/maps/boundaries.py) for office shutters and floor edges.

For rows of objects, use the [shop and scenery checks](../tests/maps/shops.py) to compare the display and the wall or aisle behind it. The tests cover both Cerulean houses through the [outdoor scan](../tests/maps/trees.py), as well as bicycles, barrels, rocks, posts and slot machines through the [placement scan](../tests/maps/placements.py).

### Checking the ferry canopy

The [scenery code](../engine/scenery.h) uses three outdoor slots for the two posts and the center panel on the Vermilion and S.S. Anne maps. [Terrain rules](../engine/terrain.def) keep the other rows at deck height. The high bit distinguishes the awning from short grass at close range in [the ray renderer](../engine/rays.s). Check the Route 6 border whenever you change those slots.

Run the [ferry test](../tests/maps/ferry.py) with the private verifier. It compares the three lanes in both directions with the overhead view and checks the eastern pier. The full verifier includes this test on each supplied cartridge revision.

### Checking movement and live map changes

The [gameplay tests](../tests/field/campaign.py) use the [Card Key fixture](../tests/fixtures/card.c) for Silph Co. and a separate postgame fixture for the other cases. Run the [private verifier](TESTING.md#reproducing-the-tests) with your own dump. The fixtures stay out of the sender.

When changing the scenery cache, check the shutter and the ice **before** turning. Compare the view with a fresh redraw at the same position. Check all five approaches to the two drops in Pokémon Mansion. For Cinnabar, compare the same turn and input timing on the same revision.

When changing input handling, test R just before SELECT, R held on its own, immediate Left and Right reversals and A after backing up or stepping sideways. Check both the view and the Trainer’s position. Confirm that you can still talk to the nurse when facing her.

### Checking arrival direction

The [input code](../engine/lens.h) synchronizes the view with the Trainer after the game handles the landing. The [landing tests](../tests/field/landings.py) find both ends of each staircase or escalator from the game maps. Run the [verifier](TESTING.md#reproducing-the-tests) to check holding forward and releasing it during travel. The disposable test party has the Game Corner stairs unlocked. Connected route boundaries and Fly use separate checks.

### Checking Gym walls and Route 23

Run the [Saffron Gym checks](../tests/maps/walls.py) and [League checks](../tests/maps/league.py) with the [emulator verifier](TESTING.md#reproducing-the-tests). The first test looks in four directions from each of the nine rooms, then checks a warp pad and the exit. The second finds the statue artwork in the game maps and checks the pedestal, the tile behind it and the surface under each span. It also crosses the steps between Route 23 and Indigo Plateau in all three lanes, facing both directions.

For a [manual comparison](TESTING.md#saffron-city-gym-and-route-23), press **L** or briefly hold **R** in FPV to move sideways without turning. Use **R + SELECT** to compare the same position from overhead.

### Changing a building

Each row of [the building table](../engine/buildings.h) describes one exterior or a connected row of buildings. Use unpadded map coordinates, with the origin at the left end of the front wall. Include the full width and height of the artwork. Select a wall column clear of the entrance and check both columns when sampling across a seam. The rear door field counts from one, with zero reserved for a solid back.

[The packing script](../tools/sites.py) reads the `SITE` rows, groups them by area and writes `sites.h` in the target directory. The first bank holds the area headers and shared shapes. The second stores each position and its shape index. Each area header gives the length of its records in bytes. A record takes two or three bytes depending on the shape and coordinates. The packer decodes the complete stream and compares every field with the original rows. Keep [the reader](../engine/view.h) in sync with [the record format](HOW-IT-WORKS.md#sharing-building-shapes). Edit the source rows and rebuild to regenerate the packed data.

Keep each layout within the 24 available records. Include a neighboring map's border when a building is visible across a connection. Check the front, sides and back in the field. For the four north entrances, [the exterior tests](../tests/maps/exteriors.py) also check the destination after walking through the door.

### Four versions from the same source

Each column in the binding table corresponds to one English cartridge. Addresses already include the offset in the second column. A ROM offset of 1 indicates a Thumb entry point. Avoid adding the bit twice. The build checks table columns, unique symbols, shared RAM locations and Thumb bits, then emits `target.h`, `target.inc` and `target.py` in each version's build directory.

The compiler reads these settings directly. No source files are rewritten. The bundler supplies `sender/image.js` in memory from each target's receiver and image. Open the assembled page in `dist/` to use it.

### Generated files

- `build/<target>/` contains the generated settings, intermediate files and private test outputs. A target such as `BPRE0` means FireRed 1.0.
- `dist/` contains the two offline HTML pages. Rebuild them after changes.
- [docs/results](results) preserves the published measurements. Normal builds leave them alone.

Only the source and reference measurements belong in Git. Keep personal dumps, captures and save files outside the checkout.

## What the comparison checks

The reference values in [tests/release/v1.4.2.json](../tests/release/v1.4.2.json) are the expected checksums for [v1.4.2](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.4.2). The sender test runs 40 simulated exchanges, compares each transfer with the independent compiler output and records the successful exchanges. The release check then verifies nine SHA-256 values for each of the four revisions.

| File | What it covers |
| --- | --- |
| `core.bin` | Main engine section |
| `fast-loop.bin` | Fast drawing section, called `.aux` in the linker |
| `tables.bin` | Read-only data and routines |
| `site-a.bin` | Area headers, shared building shapes and other data |
| `site-b.bin` | Building positions, shape indices and supporting scenery data |
| `startup.bin` | Temporary startup routines |
| `installer.bin` | Receiver sent to the cartridge |
| `image.bin` | Packed program sent after the receiver |
| `ok.bin` | The complete successful message exchange with simulated replies |

A mismatch names the affected version and file. Keep these reference values fixed when reorganizing code. A deliberate gameplay change may need its own baseline after testing. A byte match establishes that the cartridge receives the same program. It cannot measure physical cable timing or validate a browser layout.

## Test organization

The [landmark checks](../tests/maps/landmarks.py) verify Gym exits and other scenery with the game running in mGBA. The [cave checks](../tests/maps/tunnels.py) cover both floors of Rock Tunnel with Flash, exterior entrances, exits and ladder placement. The [sender checks](../tests/sender) run in Node.js and Chrome. [Emulator support](../tests/emulator) and [test fixtures](../tests/fixtures) are separate from the engine. They support tests grouped by [game state](../tests/game), [battle](../tests/battle), [field controls](../tests/field), [map connections](../tests/maps) and [scenery](../tests/scenery). Run the [private verifier](TESTING.md#reproducing-the-tests) to select the right revision and create a disposable test directory.

When contributing, describe what changed, which checks you ran and any hardware you used. For flashcart runs, include the flashcart model and the game revision as separate details. The [hardware results](TESTING.md#physical-hardware) include SuperChis and ChisFlash 1.1. Keep the original credits and component licenses with the source.
