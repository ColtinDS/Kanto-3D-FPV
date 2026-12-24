# How the cartridge version works

[Player guide](../README.md) · [Build and validation](TESTING.md) · [Source credits](../CREDITS.md)

## Why this needs its own sender

The original Kanto 3D work by **decrypt** runs in the PokéLDN environment. The Switch setup can keep additional code in a writable copy of the game image. A stock GBA cartridge has a fixed ROM. A WC3 file can carry normal Wonder Card data, but converting the original gift to that format would leave the rendering code without the memory and startup integration it needs.

The cartridge version uses the Mystery Gift connection to deliver a small, temporary program. The release includes the entire GB-Link sender in one HTML file. The computer supplies the program. The cartridge supplies the game, map data, artwork, characters, music and save.

## From connection to Continue

1. **Identify the game.** The [sender](../sender/camera.js) requests the game's identifying data. The [message parser](../sender/link/mystery-gift.js) checks its size and flags. The sender matches the game code and revision to one of four images. Unsupported identities stop the transfer.
2. **Check available memory.** The receiver checks the cartridge header again and checks for a suitable free block. An unsupported game or insufficient memory stops the session.
3. **Transfer one image.** The GBA reports how many bytes it has received. The sender checks the count after each batch. The receiver also checks the complete data before handing over. A mismatch stops the transfer. The normal Wonder Card storage and post-gift save steps are omitted.
4. **Return to the game.** Startup runs automatically with the FPV program in RAM. Continue loads the ordinary save. FPV waits for the player to enable it on the map. A later reset or power-off discards the program.

The same sender works with original retail cartridges and should work with most GBA flashcarts running a supported English game. ColtinDS tested SuperChis and ChisFlash 1.1. On a flashcart, start the supported English game and enter Mystery Gift as usual. The game's header identifies a version. It cannot establish whether a cartridge is genuine or whether the rest of its ROM was modified. The optional offline verifier can compare a personal dump to the known reference hashes. The browser sender never needs that file.

## What changes in the field

[Input and view management](../engine/lens.h) keep the direction you look separate from the direction you are walking. A backward step becomes a normal direction input relative to your heading. The game decides whether the step is allowed, whether a ledge triggers, whether a script runs and whether a battle starts. This is why walking backward across a route can preserve your view without moving the player directly.

The [renderer](../engine/view.h) reads the current map and its active tiles. It uses the game's art for the ground and visible objects. [Scenery rules](../engine/scenery.h) infer structures from groups of tiles, so a shop roof can slope back and a side wall can span more than one tile. This also explains why a rare building shape can produce an unexpected outline. Characters use their game sprites. Close-up rendering limits magnification to help keep faces visible.

[Gatehouse rendering](../engine/gates.h) uses each layout to line up the entrance with the path, place the exit mats and draw the steps. The openings represent a passage. The next room loads when you cross the threshold. The [TV renderer](../engine/television.h) assembles a single cabinet and selects the front, side or rear for each viewing direction.

The game signals a successful Fly trip as it loads the destination. At that point FPV sets the current and target headings to south before the field becomes visible. Cancelling Fly, walking through a door or crossing a route does not trigger this change.

The view uses 120 × 80 samples at rest and reduces horizontal detail while moving. On complex scenes it can take multiple game frames to finish drawing. Connected routes can keep the previous complete view visible while the next one is prepared.

## What stays with the game

[Field integration](../engine/camera.h) draws the scene while the game is in a compatible field state. The game's text windows, dialogue choices and Start menu remain available. Full-screen pages can release the temporary drawing buffers. The field is rebuilt when control returns.

There is no separate battle simulation. Once the cartridge starts a battle, it draws the transition, combatants, command menus and move effects. Its own code handles encounters, items, experience, shiny checks and saving. Changing timing can change an individual random outcome.

## Why one view

| Use | Space |
| --- | ---: |
| Main program and constants | 16,356 bytes |
| Persistent session state | 24 bytes |
| Space left in the 16 KiB Help reserve | 4 bytes |
| Fast drawing loop | 1,648 of 1,656 bytes |
| Read-only data and routines | 1,100 of 1,104 bytes |
| Temporary scene buffer | 65 KiB |
| Temporary frame and sprite buffer | 15 KiB |

The program stays in memory normally used by Help until the session ends. The larger field buffers are allocated separately when needed. The feature set concentrates on first person, leaving room for field text, the Start overlay and scenery. Normal overhead play remains available with the same toggle.

## Four revisions, one download

Some cartridge routines and data move between releases. [The binding table](../tools/bindings.tsv) records the per-version locations. [The build](../build.py) generates named constants in a separate directory for each revision. The same engine code compiles against each set of constants. [The bundler](../tools/bundle.py) embeds all four images into one offline page. See the [development guide](DEVELOPMENT.md) for the file layout and release comparison.

Version 1.0.1 uses the same four cartridge transfers as Build 15. [The manifest](results/manifest.json) records the sizes and hashes of the compiled sections. [TESTING.md](TESTING.md) separates physical compatibility reports from the automated checks.
