# Kanto 3D FPV 1.0.0 · Compatibility and testing

## Physical hardware

**Only the English releases of FireRed and LeafGreen were tested and verified.** No other language release was tested on hardware or in the emulator.

ColtinDS confirmed Build 12 working on all four English cartridge revisions with GB-Link. Version 1.0.0 packages the same four transfers under the public release name. The release checks compare the transfer data with that hardware-tested build. Browser labels, documentation and packaging have changed.

ColtinDS also tested FPV on **SuperChis** and **ChisFlash 1.1** with GB-Link. Based on those results, ColtinDS expects FPV to work on most GBA flashcarts running a supported English game. Game revisions for those individual sessions were not recorded. The four-version result above applies to the original retail cartridges. The counts, specific scenarios and memory measurements below come from separate automated tests. Individual hardware sessions were not instrumented, and the hands-on report did not include separate results for every menu or map.

## Offline tests

| Game | Target | Packed transfer | Maps with a verified sample | Land crossings | Incompatible receivers rejected |
| --- | --- | ---: | ---: | ---: | ---: |
| FireRed 1.0 | BPRE0 | 18,024 bytes | 421 / 425 | 100 / 100 | 3 / 3 |
| FireRed 1.1 | BPRE1 | 18,024 bytes | 421 / 425 | 100 / 100 | 3 / 3 |
| LeafGreen 1.0 | BPGE0 | 18,028 bytes | 421 / 425 | 100 / 100 | 3 / 3 |
| LeafGreen 1.1 | BPGE1 | 18,028 bytes | 421 / 425 | 100 / 100 | 3 / 3 |

## What ran

- **Identification.** The local verifier checked the 16 MiB size, code, revision and SHA-1 of each supplied image against the [pret/pokefirered reference list](https://github.com/pret/pokefirered#readme). The sender only sees the cartridge's reported identity. The receiver independently checks the game header. These checks cannot authenticate a physical cartridge.
- **Sender.** The Node test replayed the camera server from the bundled page and compared the installer and transfer bytes with independent builds. All 40 cases passed, covering four accepted identities, malformed data, unsupported games, languages and revisions, allocation failure and a mismatched receipt. The LeafGreen 1.1 installer, image and successful exchange matched the original Build 12. Chrome tests used a simulated USB adapter and status events for firmware refusal, connect, waiting, disconnect, progress and all four labels. The checklist kept separate notes and exported them at 390 and 1,050 pixels wide.
- **Startup.** mGBA ran an in-memory test copy with the cartridge's own Mystery Gift interpreter and simulated link replies. The title sequence ran with the camera installed and off. The tests rejected a damaged transfer, insufficient RAM and each of the other three receivers on every game.
- **Field.** The test party stopped at the Pallet Town water boundary without Surf. Other checks covered leaving a house, a cave, four close-up directions, sprite depth, repeated toggling and held movement. The Start test checked 2,487 active frames per game, including the party, Bag, Trainer Card, Options, save cancellation and closing the menu. A separate check returned from the Pokédex. The 8,490-frame conversation test covered a sign, multi-page dialogue, both healing responses, PC and shop interaction.
- **Battles and saving.** Each version reached the native battle transition and commands, opened the Bag and party, ran attack animations, used a Potion, won a fight and showed the experience reward. A separate replay caught a Pokémon, saved a two-member party to blank emulated Flash, then loaded it through Continue with and without the camera. Audio checks measured signal activity and timing in the field and battle. The command view held its horizontal positions for 600 frames with and without the camera. No personal saves were used.
- **Game mechanics.** The CPU test ran the retail shiny check over 65,536 inputs with a fixed Trainer ID and personality high half. Each version accepted 8 inputs, equivalent to 1 in 8,192. The camera leaves this routine to the game. Timing can still change individual encounters and rolls.

## Coverage and limitations

Each game received its own map sweep. [Map samples](results/maps.tsv) retain both the initial result and the final tested position. Each pass required entering the view, turning and leaving it. Of the 421 passes per game, 399 passed initially, 14 at a different spawn, two after dialogue, four with later story conditions and two in Rock Tunnel with Flash active. This includes all 76 outdoor maps. The story and Flash flags were changed only in the test environment.

| Unverified area | Group / map | Why |
| --- | --- | --- |
| Union Room | 0 / 4 | Needs a live link session |
| Champion's room | 1 / 79 | Script took control |
| Hall of Fame | 1 / 80 | Script took control |
| Seven Island house, room 2 | 31 / 1 | Script took control |

[Crossing samples](results/crossings.tsv) cover 82 directed land connections walked backward. Six were also tested walking forward and stepping left and right. Each of the 100 trips per game held the same heading and active view for 195 consecutive frames. These include the Sevii Islands. The crossing test excludes surfing, warps and ferry journeys. A successful sample does not cover every tile, story state, camera angle or visual detail.

## How the four versions fit

The sender contains four builds. Only one is transferred. [The binding table](../tools/bindings.tsv) maps game functions and data to each revision. Each build gets its own generated constants and compiles from the same sources. The [release check](../tests/release/check.py) covers the two program sections, receiver, packed data and full exchange for each version.

The 712-byte receiver loads 16,352 bytes of camera code and constants plus 28 bytes of state into a 16,384-byte reserve, leaving four bytes. The fast loop occupies 1,648 of 1,656 bytes in a separate region. The field also uses temporary scene and frame buffers. The [build manifest](results/manifest.json) records sizes and hashes. The extra browser entries do not increase the GBA camera footprint.

## Reproducing the tests

Use the root of this source checkout. The tagged v1.0.0 ZIP includes its original instructions and file layout. Use Python 3.10 or later and Node.js with module syntax detection. The tests used Node.js 24. Leave Python assertions enabled. The generated file is `dist/Kanto-3D-FPV.html`. Rebuilding the sender and checking its exchange need no game image.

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

Omit `--wide` for the shorter run. Multiple dump paths can be passed together. The runner creates a private temporary directory per game for captures and disposable Flash. The extended report goes in `build/<target>/map-checks.tsv` and the crossing data in `build/<target>/cross_0.tsv`. The verifier builds its test fixtures separately from the sender. Test fixtures, ROMs, screenshots and emulators are never sent to the GBA. The ZIP contains source for the fixtures, with no ROMs, captures, saves or emulator included.
