# Kanto 3D FPV 1.1.0 · Compatibility and testing

## Physical hardware

**Only the English releases of FireRed and LeafGreen have been tested and verified.** The sender supports the four revisions listed below.

ColtinDS confirmed all four original cartridge revisions with GB-Link for 1.0.0. ColtinDS also tested **SuperChis** and **ChisFlash 1.1** and expects FPV to work on most GBA flashcarts running an unmodified supported game. The revisions used for those two flashcart sessions were not recorded.

The current release checks use the offline sender, Chrome with a simulated adapter, and local copies of the four games in mGBA. The earlier cartridge results establish hardware compatibility for the versions tested at the time. A physical transfer of FPV v1.1.0 is still unconfirmed.

## Offline tests for FPV 1.1.0

| English game | Target | Packed image | Change from FPV 1.0.1 | Rear entrances | Gate transitions | TV rooms | Ledge maps |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FireRed 1.0 | BPRE0 | 18,836 B | 200 B smaller | 4 / 4 | 66 / 66 | 27 / 27 | 31 / 31 |
| FireRed 1.1 | BPRE1 | 18,832 B | 204 B smaller | 4 / 4 | 66 / 66 | 27 / 27 | 31 / 31 |
| LeafGreen 1.0 | BPGE0 | 18,836 B | 204 B smaller | 4 / 4 | 66 / 66 | 27 / 27 | 31 / 31 |
| LeafGreen 1.1 | BPGE1 | 18,836 B | 200 B smaller | 4 / 4 | 66 / 66 | 27 / 27 | 31 / 31 |

### Buildings, water and scenery

- **[Pond and rear entrances](../tests/maps/exteriors.py).** The test views Celadon's round pond from all four directions and checks that the twelve tiles stay at ground level. It walks toward the rim from the east and west and checks where the player stops. It then enters Celadon Mansion, the two Cerulean houses and the Fuchsia house from the north and checks that FPV resumes in the correct room.
- **[Plants and Route 14](../tests/maps/plants.py).** The test checks the two ways the game places a potted plant. It checks the leaf and pot artwork in sample rooms and runs the placement rules on 376 plants across 142 maps. It also checks the fence and tree by the Route 14 sign and the connecting rails on Route 13.
- **Building coverage.** A separate comparison against each game's map data accounted for 116 standard front doors and four rear entrances. On LeafGreen 1.1, the emulator loaded all 185 records across 41 layouts. Some records cover attached buildings or the visible edge of a neighboring map. These counts measure placement data. They do not guarantee a perfect view from every tile.
- **Image comparison.** The four games produced identical pixels in 34 selected first-person views and one additional frame after walking. The sample included Celadon's roofs, both ponds and the rear entrances. Matching images establish consistency between revisions. The visual review covered selected angles.

### Field and gatehouse checks

- **[Fly and table height](../tests/field/arrival.py).** A temporary party selects Fly through the game menus. The first visible frame faces south on arrival in Viridian, Pewter and Pallet, including a return trip to the current town. Cancelling keeps the old direction. Flying from the overhead view leaves FPV off. The room checks cover both tables on all five upper floors and the original height in the three single-story Route 2 halls.
- **[Gatehouses](../tests/maps/gates.py).** The 66 transitions cover 13 gates, both passages on Route 16 and both directions on five staircases. Each test starts close to an entrance and checks the destination, FPV state and direction. The League exit test starts past the badge checkpoint.
- **[Scenery](../tests/maps/details.py).** The test finds all 27 TV rooms and checks the cabinet from four sides in the Pallet Town bedroom. It verifies the rendering rules for 961 outdoor ledge and corner tiles across 31 maps, samples a view on each map and walks from the Route 15 gate into Fuchsia. The tile count measures rule coverage, not 961 separate screenshots.

## Other release checks

- **Identification.** The local verifier checked the 16 MiB size, code, revision and SHA-1 of each supplied image against the [pret/pokefirered reference list](https://github.com/pret/pokefirered#readme). The sender only sees the cartridge's reported identity. The receiver independently checks the game header. These checks cannot authenticate a physical cartridge.
- **Sender.** The Node test replayed the camera server from the bundled page and compared the installer and transfer bytes with independent builds. All 40 cases passed, covering four accepted identities, malformed data, unsupported games, languages and revisions, allocation failure and a mismatched receipt. Chrome tests used a simulated USB adapter and status events for firmware refusal, connect, waiting, disconnect, progress and all four labels. The 18-item checklist kept separate notes for each game and exported a report marked v1.1.0 at 390 and 1,050 pixels wide.
- **Startup.** mGBA ran an in-memory test copy with the cartridge's own Mystery Gift interpreter and simulated link replies. The title sequence ran with the camera installed and off. The tests rejected a damaged transfer, insufficient RAM and each of the other three receivers on every game.
- **Field.** The test party stopped at the Pallet Town water boundary without Surf. Other checks covered leaving a house, a cave, four close-up directions, sprite depth, repeated toggling and held movement. The Start test checked 2,487 active frames per game, including the party, Bag, Trainer Card, Options, save cancellation and closing the menu. A separate check returned from the Pokédex. The 8,490-frame conversation test covered a sign, multi-page dialogue, both healing responses, PC and shop interaction.
- **Battles and saving.** Each version reached the native battle transition and commands, opened the Bag and party, ran attack animations, used a Potion, won a fight and showed the experience reward. A separate replay caught a Pokémon, saved a two-member party to blank emulated Flash, then loaded it through Continue with and without the camera. Audio checks measured signal activity and timing in the field and battle. The command view held its horizontal positions for 600 frames with and without the camera. No personal saves were used.
- **Game mechanics.** The CPU test ran the retail shiny check over 65,536 inputs with a fixed Trainer ID and personality high half. Each version accepted 8 inputs, equivalent to 1 in 8,192. The camera leaves this routine to the game. Timing can still change individual encounters and rolls.

## Original map survey and limitations

The map and crossing files below record the **1.0.0** survey. The targeted FPV 1.1.0 results are listed above. Use `--wide` to repeat the full survey with the current source.

Each game received its own map sweep. [Map samples](results/maps.tsv) retain both the initial result and the final tested position. Each pass required entering the view, turning and leaving it. Of the 421 passes per game, 399 passed initially, 14 at a different spawn, two after dialogue, four with later story conditions and two in Rock Tunnel with Flash active. This includes all 76 outdoor maps. The story and Flash flags were changed only in the test environment.

| Unverified area | Group / map | Why |
| --- | --- | --- |
| Union Room | 0 / 4 | Needs a live link session |
| Champion's room | 1 / 79 | Script took control |
| Hall of Fame | 1 / 80 | Script took control |
| Seven Island house, room 2 | 31 / 1 | Script took control |

[Crossing samples](results/crossings.tsv) cover 82 directed land connections walked backward. Six were also tested walking forward and stepping left and right. Each of the 100 trips per game held the same heading and active view for 195 consecutive frames. These include the Sevii Islands. The crossing test excludes surfing, warps and ferry journeys. A successful sample does not cover every tile, story state, camera angle or visual detail.

## How the four versions fit

The sender contains four builds. Only one is transferred. [The binding table](../tools/bindings.tsv) maps game functions and data to each revision. Each build gets its own generated constants and compiles from the same sources. The [release check](../tests/release/check.py) covers the three program sections, receiver, packed data and full exchange for each version.

The 712-byte receiver loads the selected image. The main program and its session state occupy 16,344 of 16,384 bytes. The fast drawing loop occupies 1,656 of 1,656 bytes, and the read-only area uses 1,060 of 1,104 bytes. The [memory breakdown](HOW-IT-WORKS.md#how-the-scenery-fits-in-ram) explains the changes since 1.0.1. The [manifest](results/manifest.json) records the current sizes and hashes for each revision.

## Reproducing the tests

Use the root of this source checkout. Use Python 3.10 or later and Node.js with module syntax detection. The tests used Node.js 24. Leave Python assertions enabled. The generated file is `dist/Kanto-3D-FPV.html`. Rebuilding the sender and checking its exchange need no game image.

```powershell
python -m pip install ziglang==0.13.0 pyelftools
python build.py
python -m tests.release.check
```

For optional browser tests use Playwright with a locally installed Chrome.

```powershell
npm install --no-save playwright
node tests/sender/browser.cjs
node tests/sender/panel.cjs
```

For the private emulator checks use your own unmodified dump and an mGBA libretro core matching Python's architecture. Replace the example paths below. The tests inspect the mGBA save-state layout, which can vary between core builds.

```powershell
python -m pip install pillow unicorn
$env:MGBA_DLL = 'C:\emulator\mgba_libretro.dll'
python -m tools.verify --wide 'C:\dumps\game.gba'
```

Omit `--wide` to run the release checks, including the pond, rear entrance, plant, gatehouse and Fly tests, without the additional map survey. Multiple dump paths can be passed together. The runner creates a private temporary directory per game for captures and disposable Flash. The extended report goes in `build/<target>/map-checks.tsv` and the crossing data in `build/<target>/cross_0.tsv`. The verifier builds its test fixtures separately from the sender. Test fixtures, ROMs, screenshots and emulators are never sent to the GBA. The ZIP contains source for the fixtures, with no ROMs, captures, saves or emulator included.
