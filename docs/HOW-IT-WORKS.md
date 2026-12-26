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

The [renderer](../engine/view.h) reads the current map and its active tiles. The game supplies the art for the ground, walls and objects. [Scenery rules](../engine/scenery.h) combine pieces that belong together, such as a plant and its pot. The round pond in Celadon uses twelve flat tiles, so turning sideways keeps the rim on the ground. Characters use their game sprites. Close-up rendering limits magnification to help keep faces visible.

The [building table](../engine/buildings.h) tells the renderer where a building starts and ends. Earlier versions often estimated the shape from a door. An apartment with no entrance could go unrecognized, and the two doors of the Department Store could produce two separate buildings. The updated renderer can give both doors a single roof and keep the apartments next door separate.

The [drawing loop](../engine/rays.s) uses the original frontage when you face the entrance. For a side or back, it selects a section of wall clear of the doorway. Some windows span two tiles, so the loop can read part of each to draw one complete window. A separate rear entrance position puts a door back only where you can use one. In Cerulean and Fuchsia, that position can differ from the front door by a tile.

[Gatehouse rendering](../engine/gates.h) uses each layout to line up the entrance with the path, place the exit mats and draw the steps. The openings represent a passage. The next room loads when you cross the threshold. The [TV renderer](../engine/television.h) assembles a single cabinet and selects the front, side or rear for each viewing direction.

[Interior rules](../engine/interiors.h) check which graphics the room uses before choosing a height or a side view. A PC in the overhead game can have its top, screen and feet painted on three different squares. FPV combines those parts into one cabinet, keeps the screen on the front and leaves the floor clear. Staircases use the direction of the game's transition to put the slope beside the landing.

Outdoors, [the terrain rules](../engine/features.h) separate overlapping artwork. A tree can have a few leaves painted over a fence on the next square. FPV draws the full tree from its own tiles and uses the fence height on the shared square. The same principle keeps paths flat even when the game blocks a step beyond an exit.

The game signals a successful Fly trip as it loads the destination. At that point FPV sets the current and target headings to south before the field becomes visible. Cancelling Fly, walking through a door or crossing a route does not trigger this change.

The view uses 120 × 80 samples at rest and reduces horizontal detail while moving. On complex scenes it can take multiple game frames to finish drawing. Connected routes can keep the previous complete view visible while the next one is prepared.

## What stays with the game

[Field integration](../engine/camera.h) draws the scene while the game is in a compatible field state. The game's text windows, dialogue choices and Start menu remain available. Full-screen pages can release the temporary drawing buffers. The field is rebuilt when control returns.

There is no separate battle simulation. Once the cartridge starts a battle, it draws the transition, combatants, command menus and move effects. Its own code handles encounters, items, experience, shiny checks and saving. Changing timing can change an individual random outcome.

## How the scenery fits in RAM

The GBA has a fixed amount of RAM. FPV uses the 16 KiB normally set aside for Help as its main workspace. In 1.1.0, only 40 bytes remained there. The main change in 1.2.0 is where the renderer keeps information that stays the same throughout a session.

### Six bytes per building record

The first three bytes of each [building record](../engine/buildings.h) identify the area, left edge and front row. The fourth stores the width and rear door position. The fifth gives the height in pixels. The sixth pairs the wall column with a rule for reading the artwork.

The **185 records across 41 layouts** still take **1,110 bytes**. FPV moved them out of the main program into two small areas of RAM that are available while it runs. The first holds 74 records and the second holds 111, along with smaller tables for ports and trees. When a map loads, FPV prepares up to 24 records for the view and reuses spare rows in the height table for walls and doorways.

### Reusing space as you play

The code that sets up the session runs once from temporary storage. After copying the fast drawing loop to its working address, [startup](../engine/native.c) clears that temporary space. The game can use it again during play.

The renderer still uses a **65 KiB scene buffer** and a **15 KiB frame and sprite buffer**. A house never needs an outdoor cliff and an indoor staircase at the same time. FPV can use the same part of the scene buffer for both, and does the same for computer cabinets and table edges. Full-screen menus can release these buffers. The cartridge's save storage is separate.

### Memory use in 1.2.0

| Region | Capacity | Used | Free |
| --- | ---: | ---: | ---: |
| Help memory, including 24 bytes of session state | 16,384 B | 16,328 B | 56 B |
| Building records, first bank | 444 B | 444 B | 0 B |
| Building records and scenery data, second bank | 748 B | 748 B | 0 B |
| Read-only data and routines | 2,196 B | 2,172 B | 24 B |
| Fast drawing loop | 1,656 B | 1,656 B | 0 B |
| One-time setup, cleared before play | 384 B | 264 B | 120 B |

The read-only area grew from 1,104 to 2,196 bytes by using storage reserved for a library allocator that these games leave unused. The new rules use most of the space freed in the main program. The [linker](../engine/link.ld) checks each region separately. A free byte in one region cannot extend another.

The [packaging script](../tools/pack.py) compresses each program for transfer. The [packed images](TESTING.md#offline-tests-for-fpv-120) are 2,484 to 2,488 bytes larger than in 1.1.0. The table shows the space the program uses after unpacking.

## Four revisions, one download

Some cartridge routines and data move between releases. [The binding table](../tools/bindings.tsv) records the per-version locations. [The build](../build.py) generates named constants in a separate directory for each revision. The same engine code compiles against each set of constants. [The bundler](../tools/bundle.py) embeds all four images into one offline page. See the [development guide](DEVELOPMENT.md) for the file layout and release comparison.

[The manifest](results/manifest.json) records the sizes and hashes of the compiled sections. [TESTING.md](TESTING.md) separates physical compatibility reports from the automated checks.
