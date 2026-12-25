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

The game signals a successful Fly trip as it loads the destination. At that point FPV sets the current and target headings to south before the field becomes visible. Cancelling Fly, walking through a door or crossing a route does not trigger this change.

The view uses 120 × 80 samples at rest and reduces horizontal detail while moving. On complex scenes it can take multiple game frames to finish drawing. Connected routes can keep the previous complete view visible while the next one is prepared.

## What stays with the game

[Field integration](../engine/camera.h) draws the scene while the game is in a compatible field state. The game's text windows, dialogue choices and Start menu remain available. Full-screen pages can release the temporary drawing buffers. The field is rebuilt when control returns.

There is no separate battle simulation. Once the cartridge starts a battle, it draws the transition, combatants, command menus and move effects. Its own code handles encounters, items, experience, shiny checks and saving. Changing timing can change an individual random outcome.

## How the scenery fits in RAM

The GBA keeps FPV in three separate areas during a session. The biggest is the 16 KiB normally used by Help. The other two hold the fast drawing loop and read-only data and routines. Each has its own size limit.

### Six bytes per building record

The new layout replaces much of the code that tried to infer a building's shape at run time. The first three bytes of each record identify the area, left edge and front row. The fourth byte stores the width in its lower four bits and the rear door position in its upper four bits. The fifth byte gives the height in pixels. The sixth pairs the wall column with a rule for reading the artwork.

The **185 records use 1,110 bytes** of the main program for **41 map layouts**. Some describe attached buildings or a section visible across a map boundary. When a map loads, FPV prepares up to 24 records for the current view. It puts wall and doorway information into unused rows of the existing height table. The cartridge supplies the tiles, so FPV can draw different sides of a building without carrying a separate set of pictures for each one.

### Memory use by release

| Region | Capacity | 1.0.1 used | 1.1.0 used | 1.1.0 free |
| --- | ---: | ---: | ---: | ---: |
| Help memory, including session state | 16,384 B | 16,380 B | 16,344 B | 40 B |
| Read-only data and routines | 1,104 B | 1,100 B | 1,060 B | 44 B |
| Fast drawing loop | 1,656 B | 1,648 B | 1,656 B | 0 B |

The **16,344 bytes** in Help memory include 16,320 bytes of program code and constants plus 24 bytes of session state. Both the Help area and the read-only area had four bytes free in 1.0.1. The two free spaces are separate. A change must fit in the region where it runs.

The field still uses a temporary **65 KiB scene buffer** and a **15 KiB frame and sprite buffer**. Full-screen menus can give this space back to the game. The cartridge's save storage is separate.

During the build, the [packaging script](../tools/pack.py) compresses the program for each game revision. The [bundler](../tools/bundle.py) embeds all four compressed images in the offline sender, which transfers only the one that matches the cartridge. The packed image shrank by 200 to 204 bytes depending on the game. The table above shows what the program occupies after it is unpacked. See the [linker limits](../engine/link.ld) and [per-game sizes](TESTING.md#offline-tests-for-fpv-110).

## Four revisions, one download

Some cartridge routines and data move between releases. [The binding table](../tools/bindings.tsv) records the per-version locations. [The build](../build.py) generates named constants in a separate directory for each revision. The same engine code compiles against each set of constants. [The bundler](../tools/bundle.py) embeds all four images into one offline page. See the [development guide](DEVELOPMENT.md) for the file layout and release comparison.

[The manifest](results/manifest.json) records the sizes and hashes of the compiled sections. [TESTING.md](TESTING.md) separates physical compatibility reports from the automated checks.
