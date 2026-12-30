# Kanto 3D FPV 1.4.2 · Compatibility and testing

## Physical hardware

**ColtinDS tested FPV v1.4.2 on all four English cartridge revisions on real hardware.** These are FireRed 1.0 and 1.1 and LeafGreen 1.0 and 1.1. Only the English releases have been tested and verified.

In earlier flashcart testing, ColtinDS also confirmed **SuperChis** and **ChisFlash 1.1**. The game revisions used in those two sessions were not recorded. Most GBA flashcarts running a supported, unmodified game are expected to work.

## Gameplay checks in 1.4.2

The [new mGBA tests](../tests/field/campaign.py) ran on all four revisions from disposable starting positions. All **26 additional captures** matched across the four games. These were targeted tests. They did not repeat the entire story.

- **Changing tiles.** The game ran the Card Key event on Silph Co. 2F and 3F. The test checked the view before turning, compared it with a fresh redraw and walked through the opening. At Icefall Cave, both starting positions showed cracked ice after backing up and led to B1F on the next crossing. Seven more approaches from the side passed on LeafGreen 1.1.
- **Switching views.** Pressing R zero to 15 frames before SELECT kept the same position and heading beside the Pallet bedroom stairs and in open space. Holding R alone for 9, 12, 15, 18 or 24 frames produced a right step. In six LeafGreen 1.1 route cases the right step crossed the boundary on frame 23 and the left step on frame 8. A very short tap of R can be ignored.
- **Talking.** The test tried A at 14 timings after a backward step and after a step to either side. None started a conversation out of view. Facing the Viridian nurse and pressing A still worked.
- **Pokémon Mansion.** The edge remained visible at both 3F drops. The five approach tiles led to their expected destinations on 1F or 2F.
- **Cinnabar Island.** A separate timing run measured 96 turns across the four games. In the six LeafGreen 1.1 timing variations at (15, 17), the second turn settled 26–33 frames after the player released the D-pad, compared with 66–95 in 1.4.1. These are emulator measurements of the redraw at this location.
- **Quick turns.** Both Left to Right and Right to Left returned to the starting heading with zero or one frame between presses. Holding either direction turned the view only once.

**Rendering and memory.** On LeafGreen 1.1, 224 unchanged terrain views matched 1.4.1 with tile animations paused for the comparison. The new tile painter matched the earlier code and a separate pixel reference in 16,384 combinations of palettes, flips and overlays. Each revision completed 60 cycles of switching views, turning and using the menu. The heap returned to the same layout after each exit. Party data, emulated save memory and the five loaded regions stayed unchanged.

## Cave exits, map boundaries and rooftops

- **Cave transitions in 1.4.1.** A separate mGBA run checked 49 transitions per revision. At 35 south-facing exits, the test stopped at the opening, checked that the screen still showed part of the arch and turned before leaving. The other 14 approaches faced north. Destinations matched the overhead checks, including two paths in Lost Cave that return to the same room. Rock Tunnel checks used Flash.
- **Scenery in 1.4.1.** I compared 89 viewpoints across all four games, including the Route 20 approach to Cinnabar, Seven Island from Trainer Tower and Five Island from Five Isle Meadow. The checks also covered the Cerulean officer, the Celadon and Trainer Tower rooftops and Navel Rock Summit. The images matched between revisions.
- **[Furniture and walls](../tests/maps/placements.py).** The scan checked 18 lab bench tiles, 42 table tiles in the seven first-floor cabins, two bin tiles, three west wall panels at the Power Plant and 135 wall ends in Pokémon Mansion. On [Cycling Road](../tests/maps/landmarks.py), the test checked the red post, its transparent background and the rails on both sides.
- **On cartridge.** Stop on the last tile before a cave exit and face out. Look for stone on both sides of the dark opening, turn and walk out. At the Celadon Department Store, check the view over the edge and take the stairs back inside.

## Piers, exits and scenery

- **[Vermilion City and the S.S. Anne](../tests/maps/ferry.py).** The emulator checked the main pier, both sides of the eastern canopy and the return approach from the ship. It checked for two posts, open space under the middle panel and a flat deck. It also looked north from Vermilion toward the Route 6 grass.
- **Boarding lanes.** Each test walked the same paths with FPV on and off. The three outbound lanes lead to the same arrival tile. On the way back, only the center lane is passable. Both views agreed on where the Trainer stopped. The eastern pier also allowed passage in both views. These checks start at the pier and leave story and ticket requirements to the game.
- **[Indoor scenery](../tests/maps/placements.py).** The scan covered the five shaft edges and nearby rubble on Pokémon Mansion 3F, both Power Plant exits, the museum cases and trays, the Silph Co. fountains, 36 cabin bed tiles and 28 galley counter tiles on the S.S. Anne.
- **[Shoreline](../tests/maps/trees.py).** The test checked the same six tiles along the roof of the Five Island Pokémon Center and the adjoining bank from both Five Island and Water Labyrinth.
- **Additional LeafGreen 1.1 checks in 1.4.0.** The emulator checked the four compass directions and returned to the overhead view at 73 locations. It also compared 25 walks with FPV on and off. Each pair ended on the same map and tile. These included all five Mansion drops, the Power Plant exits, the Saffron gates, the Safari Zone and the crossings between Route 21 South and Cinnabar. At the Safari Zone’s south gate, the west and middle lanes led out. The east lane stopped at the wall in both views.
- **On cartridge.** Face south toward the sailor in Vermilion. Step left and right to see the tent posts. On the islands, check the horizon behind the ferries and walk around Memorial Pillar to see it from the side.

## Escalators, stairs and scenery

- **[Stair and escalator arrivals](../tests/field/landings.py).** In mGBA, the test held **↑** through 162 trips on each of the four revisions. These included 38 escalator rides, 123 stair approaches and the Celadon Department Store rooftop exit. The test checked the destination, the Trainer’s facing direction and both the camera and movement directions. Five landings on the S.S. Anne and in Pokémon Tower face a corner where you need to turn to continue. A separate 21-trip sample on each revision checked what happens when you release **↑** during travel.
- **[Bicycle Shop and other displays](../tests/maps/shops.py).** The 12 camera positions cover the Bicycle Shop, the eastern Cerulean house and its fence, the Power Plant, eight Trainer Tower floors and Celadon Game Corner. The [placement checks](../tests/maps/placements.py) covered eight bicycle overlaps, 190 rocks, 70 barrels, 225 wall tiles behind them, 144 posts and 30 slot machine positions.
- **On cartridge.** Hold **↑** as you ride a Pokémon Center escalator in each direction. Check that you walk away from the steps when you arrive. In Cerulean, look along the fence toward the house, then view the bicycles from both ends of the shop.

## Statues, service desks and walls

- **[Indoor statues](../tests/maps/statues.py).** The test located 34 figures in the eight Gyms, the League reception gate, Lance’s room and the Indigo Plateau lobby. Six more views cover the four figures on Pokémon Tower 7F and at the Trainer Tower counter. Together these checks cover 38 statues across 13 maps.
- **[Counter heights](../tests/maps/placements.py).** The renderer checks covered all 730 positions with the game’s counter behavior on 89 maps. Registers, statues and openings have their own expected heights. The test also checked 41 Pokémon Center counter ends, 45 other counter ends and 228 tiles around the equipment. One counter can span several tiles.
- **[Walls and doorways](../tests/maps/boundaries.py).** The 30 offline captures include Cerulean Gym, Rocket Hideout B1F, Silph Co. 3F and the passage in the Indigo Plateau lobby. For the Card Key door, the test checked the locked shutter and temporarily restored the open tiles in emulator memory. It checked movement from both sides in each state. The new [Card Key test](../tests/field/campaign.py) also runs the unlock event in the game.
- **On cartridge.** Walk up the steps from Route 23 and face back down the stairs. Check each statue from the side. Inside, look toward the north doorway, then move sideways along the healing desk and the shop counter. Compare the same positions with the overhead view.

## Saffron City Gym and Route 23

- **[Gym walls](../tests/maps/walls.py).** The emulator looked north, south, east and west in each of the nine rooms. The 36 views and four captures before and after using a warp pad and the exit matched across all four games. The placement checks covered 48 divider tiles and 30 warp pads in Saffron, along with partition edges in Viridian and Cinnabar Gyms.
- **[League statues](../tests/maps/league.py).** The test located 35 pedestals on Route 23 and six at Indigo Plateau, including the two at the foot of the stairs. It checked 41 views, the tiles behind the statues and all 54 path and water tiles beneath the six spans. The [outdoor scan](../tests/maps/trees.py) also checked 896 wall tiles, 16 rail tiles and 27 path tiles on the steps. A separate set of 12 movement checks crossed the map boundary in all three lanes, walking forward and backward from both sides.
- **On cartridge.** In Saffron, look along a divider and step sideways with **L** or **R**. On Route 23, approach from both sides and check the statues by the shrubs and water. Press **R + SELECT** to compare the same spot from overhead.

## Offline tests for FPV 1.4.2

The following results come from separate automated tests using the offline sender, a simulated adapter and local copies of the four games. The packed image is the compressed program for one cartridge. The receiver and link messages are separate.

| English game | Target | Packed image | Change from 1.4.1 | Indoor statues | League views | Walls and doors | Shop and furniture views |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FireRed 1.0 | BPRE0 | 21,664 B | +28 B | 40 / 40 | 41 / 41 | 30 / 30 | 37 / 37 |
| FireRed 1.1 | BPRE1 | 21,664 B | +28 B | 40 / 40 | 41 / 41 | 30 / 30 | 37 / 37 |
| LeafGreen 1.0 | BPGE0 | 21,664 B | +28 B | 40 / 40 | 41 / 41 | 30 / 30 | 37 / 37 |
| LeafGreen 1.1 | BPGE1 | 21,664 B | +28 B | 40 / 40 | 41 / 41 | 30 / 30 | 37 / 37 |

The regular test suite compared **253 camera views**. For each view, the capture matched across all four English revisions. In addition to the 148 shown in the table, the tests compared 21 views at the Vermilion piers and Route 6 border, 40 views in and around Saffron Gym, 14 in and around caves, 27 at Gym exits and other landmarks, two on Route 12 and one in a Pokémon Center for the indoor placement scan.

### Rock Tunnel and other caves

- **[Cave checks](../tests/maps/tunnels.py).** All four revisions produced identical images for the same 14 views. Four cover Rock Tunnel with Flash, including both floors and both ladder directions. Five cover entrances from outside, including both ends of Route 10. Five cover exits inside Diglett’s Cave, Three Isle Path, Tanoby Key, Navel Rock and Mt. Ember. The checks also verify that the tile leading to the opening stays at floor level.
- **Additional visual review for FPV 1.2.2 on LeafGreen 1.1.** The review covered 292 first-person views, including samples from 93 cave and Underground Path maps and 35 exterior approaches. Some approaches lead to ordinary doors or paths. The emulator used temporary game states to check areas that change with story progress.
- **Additional travel checks for FPV 1.2.2 on LeafGreen 1.1.** All 15 walks reached the expected map. These included entering and leaving Rock Tunnel at both ends, taking ladders between floors, and crossing thresholds at Mt. Moon, Diglett’s Cave, Icefall Cave, Dotted Hole, Tanoby Key and Mt. Ember. Entering an unlit Rock Tunnel leaves the game in the overhead view. Flash makes first person available inside.

### Gyms, landmarks and map coverage

- **[Image comparison](../tests/maps/landmarks.py).** All four revisions produced identical images for each of the 27 views. The tests checked the door beyond each Gym mat, the Fuchsia maze, the Vermilion bins, Nugget Bridge, Cycling Road, Fuchsia's enclosures, Bond Bridge, the S.S. Anne, a ferry harbor, the Network Machine, cave exits and both levels of the Icefall Cave waterfall. The tests also checked the renderer's memory against the compiled files.
- **[Building records](../tools/sites.py).** Decoding the 67 shared shapes and their position records recovered all 195 entries from the source, in order across 44 layouts. The build checks both record lengths.
- **Wider survey on LeafGreen 1.1.** The emulator entered FPV, turned and returned to the overhead view on 421 of 425 maps. Some samples needed another starting point, later story progress or Flash. Of the 421 successful checks, 399 passed at the first position, 14 at a different position, two after dialogue, four with later story progress and two with Flash. The [four unverified locations](#original-map-survey-and-limitations) were the same as in the original survey. All 100 route crossing cases and 66 gatehouse transitions passed.

The wider survey checks whether the camera works on each map. It cannot confirm every detail from every angle.

### Interiors and trees

The indoor placement, tree, gatehouse, escalator, shop, exterior, plant and ledge checks ran on all four English revisions.

- **[Pokémon Centers](../tests/maps/interiors.py).** In mGBA, the player rode all 19 escalators in both directions. Each trip checked the starting steps, the destination floor, the landing position and whether FPV stayed on.
- **[Shops and furniture](../tests/maps/shops.py).** The tests checked all 12 Poké Mart counters and registers, including the parcel event in Viridian. Another 13 views covered the Vermilion Fan Club and neighboring house, PC cabinets, shelves, cases, the Department Store, desks, a ship cabin, Pokémon Mansion and both Underground Paths. The 12 additional views are listed [above](#escalators-stairs-and-scenery).
- **[Indoor placement](../tests/maps/placements.py).** Of 262 maps marked as interiors, 11 use exterior layouts. The tests checked the other 251 rooms, including 101 regular staircases, 45 PC cabinets and their floor tiles, three home PCs, 84 counter and display tiles and 166 shelf positions. The table checks included 188 glass, 56 wood and 160 blue table sections.
- **[Trees and paths](../tests/maps/trees.py).** Two mGBA views checked the fence and pier on Route 12. The scan sorted all 425 maps by type and inspected 126,161 tiles on 77 maps using outdoor graphics. These include the 76 outdoor maps and the S.S. Anne approach. It checked 23,723 tree-related positions across 49 maps and 207 path edges.

The placement scans use Unicorn to run the compiled rendering rules on the games' map data with a starting state from mGBA. They check which object and height the renderer chooses. The counts above describe tile positions and selected camera views. They cannot establish how every object looks from every angle.

### Buildings, water and scenery

- **[Pond and rear entrances](../tests/maps/exteriors.py).** The test views Celadon's round pond from all four directions and checks that the twelve tiles stay at ground level. It walks toward the rim from the east and west and checks where the player stops. It then enters Celadon Mansion, the two Cerulean houses and the Fuchsia house from the north and checks that FPV resumes in the correct room.
- **[Plants and Route 14](../tests/maps/plants.py).** The test checks the two ways the game places a potted plant. It checks the leaf and pot artwork in sample rooms and runs the placement rules on 376 plants across 142 maps. It also checks the fence and tree by the Route 14 sign and the connecting rails on Route 13.

### Field and gatehouse checks

- **[Fly and table height](../tests/field/arrival.py).** A temporary party selects Fly through the game menus. The first visible frame faces south on arrival in Viridian, Pewter and Pallet, including a return trip to the current town. Cancelling keeps the old direction. Flying from the overhead view leaves FPV off. The room checks cover the table profiles on all five upper floors and in the three single-story Route 2 halls.
- **[Gatehouses](../tests/maps/gates.py).** The 66 transitions cover 13 gates, both passages on Route 16 and both directions on five staircases. Each test starts close to an entrance and checks the destination, FPV state and direction. The League exit test starts past the badge checkpoint.
- **[Scenery](../tests/maps/details.py).** The test finds all 27 TV rooms and checks the cabinet from four sides in the Pallet Town bedroom. It verifies the rendering rules for 961 outdoor ledge and corner tiles across 31 maps, samples a view on each map and walks from the Route 15 gate into Fuchsia. The tile count measures rule coverage, not 961 separate screenshots.

## Other release checks

- **Identification.** The local verifier checked the 16 MiB size, code, revision and SHA-1 of each supplied image against the [pret/pokefirered reference list](https://github.com/pret/pokefirered/blob/master/README.md). The sender only sees the cartridge's reported identity. The receiver independently checks the game header. These checks cannot authenticate a physical cartridge.
- **Sender.** The Node test replayed the camera server from the bundled page and compared the installer and transfer bytes with independent builds. All 40 cases passed, covering four accepted identities, malformed data, unsupported games, languages and revisions, allocation failure and a mismatched receipt. Chrome tests used a simulated USB adapter and status events for firmware refusal, connect, waiting, disconnect, progress and all four labels. The 67-item checklist kept separate notes for each game and exported a report marked v1.4.2 at 390 and 1,050 pixels wide.
- **Startup.** mGBA ran an in-memory test copy with the cartridge's own Mystery Gift interpreter and simulated link replies. The title sequence ran with the camera installed and off. The tests rejected a damaged transfer, insufficient RAM and each of the other three receivers on every game.
- **Field.** The test party stopped at the Pallet Town water boundary without Surf. Other checks covered leaving a house, a cave, four close-up directions, sprite depth, repeated toggling and held movement. The Start test checked 2,487 active frames per game, including the party, Bag, Trainer Card, Options, save cancellation and closing the menu. A separate check returned from the Pokédex. The 8,490-frame conversation test covered a sign, multi-page dialogue, both healing responses, PC and shop interaction.
- **Battles and saving.** Each version reached the native battle transition and commands, opened the Bag and party, ran attack animations, used a Potion, won a fight and showed the experience reward. A separate replay caught a Pokémon, saved a two-member party to blank emulated Flash, then loaded it through Continue with and without the camera. Audio checks measured signal activity and timing in the field and battle. The command view held its horizontal positions for 600 frames with and without the camera. No personal saves were used.
- **Game mechanics.** The CPU test ran the retail shiny check over 65,536 inputs with a fixed Trainer ID and personality high half. Each version accepted 8 inputs, equivalent to 1 in 8,192. The camera leaves this routine to the game. Timing can still change individual encounters and rolls. The route and battle scripts time their inputs to keep the crossing on the field and to let the test party take damage before using a Potion.

## Original map survey and limitations

The map and crossing files below record the **1.0.0** survey. The [1.4.2 survey](#gyms-landmarks-and-map-coverage) is summarized above. Use `--wide` to repeat the full survey with the current source.

Each game received its own map sweep. [Map samples](results/maps.tsv) retain both the initial result and the final tested position. Each pass required entering the view, turning and leaving it. Of the 421 passes per game, 399 passed initially, 14 at a different spawn, two after dialogue, four with later story conditions and two in Rock Tunnel with Flash active. This includes all 76 outdoor maps. The story and Flash flags were changed only in the test environment.

| Unverified area | Group / map | Why |
| --- | --- | --- |
| Union Room | 0 / 4 | Needs a live link session |
| Champion's room | 1 / 79 | Script took control |
| Hall of Fame | 1 / 80 | Script took control |
| Seven Island house, room 2 | 31 / 1 | Script took control |

[Crossing samples](results/crossings.tsv) cover 82 directed land connections walked backward. Six were also tested walking forward and stepping left and right. Each of the 100 trips per game held the same heading and active view for 195 consecutive frames. These include the Sevii Islands. The crossing test excludes surfing, warps and ferry journeys. A successful sample does not cover every tile, story state, camera angle or visual detail.

## How the four versions fit

The sender contains four builds. Only one is transferred. [The binding table](../tools/bindings.tsv) maps game functions and data to each revision. Each build gets its own generated constants and compiles from the same sources. The [release check](../tests/release/check.py) covers the six compiled sections, receiver, packed data and full exchange for each version.

The receiver uses 712 bytes on each revision. The main program and its session state occupy all 16,384 bytes in the Help buffer. The fast drawing loop uses 1,652 bytes. The two placement banks use 442 and 748 bytes, and the read-only area uses 2,196 bytes. The 344-byte setup routine runs once in temporary storage. The [memory breakdown](HOW-IT-WORKS.md#how-the-scenery-fits-in-ram) explains how building shapes are shared. The [manifest](results/manifest.json) records the current sizes and hashes for each revision.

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

Omit `--wide` to run the release checks, including the gameplay checks above, the Vermilion ferry, statue, counter, wall, Saffron Gym, Route 23, Indigo Plateau, cave, landmark, interior, tree, pond, rear entrance, plant, gatehouse, escalator, stair landing and Fly tests, without the additional map survey. Multiple dump paths can be passed together. The runner creates a private temporary directory per game for captures and disposable Flash. The extended report goes in `build/<target>/map-checks.tsv` and the crossing data in `build/<target>/cross_0.tsv`. The verifier builds its test fixtures separately from the sender. Test fixtures, ROMs, screenshots and emulators are never sent to the GBA. The ZIP contains source for the fixtures, with no ROMs, captures, saves or emulator included.
