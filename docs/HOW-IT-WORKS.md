# How the cartridge version works

[Player guide](../README.md) · [Cartridge compatibility](TESTING.md) · [Source credits](../CREDITS.md)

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

[Input and view management](../engine/lens.h) keep the direction you look separate from the direction you are walking. In first person, press **L** to step left or hold **R** briefly to step right without turning. Use **←** and **→** on the D-pad to turn. The game receives each backward or sideways step as a normal direction input relative to your heading. The game decides whether the step is allowed, whether a ledge triggers, whether a script runs and whether a battle starts. This is why walking backward across a route can preserve your view without moving the player directly.

**R + SELECT** switches views. To keep a slightly early R press from making you step sideways, FPV waits up to 15 field input ticks for SELECT. A very short tap of R alone can be ignored. The turn control remembers which direction you held, so switching directly to the opposite direction starts a new turn. Holding a direction still turns you only once. If you press A before your Trainer has turned back to face the view, FPV ignores that press. Face the person or object and press A again.

When an escalator, stairway or ordinary doorway loads another map, the game can turn the Trainer before handing back control. FPV waits for the game to choose the landing direction, then uses it for both the first view and the next step. This happens once per arrival. Crossing a continuous route boundary keeps the old heading. Fly still faces south on arrival.

The [renderer](../engine/view.h) reads the current map and its active tiles. The game supplies the art for the ground, walls and objects. [Scenery rules](../engine/scenery.h) combine pieces that belong together, such as a plant and its pot. The round pond in Celadon uses twelve flat tiles, so turning sideways keeps the rim on the ground. Characters use their game sprites. Close-up rendering limits magnification to help keep faces visible.

FPV normally reuses the scenery around you when you stand still. A field script can change that scenery while you read a message. The camera uses a spare field to remember that it needs a fresh view when the game returns control. That lets both halves of a Card Key shutter disappear without making you move first. Icefall Cave also refreshes its entrance and first-floor tiles as you change rows and when the view settles, since a step can crack the ice without a message.

On Pokémon Mansion 3F, the two drops use a dark floor at the edge so you can see the wall beyond. The game still chooses where you land. On Cinnabar Island, the renderer checks how much of each column is already covered before loading more terrain. When even the tallest remaining roof would be hidden, it skips that work and still draws visible objects.

The [building table](../engine/buildings.h) tells the renderer where a building starts and ends. Earlier versions often estimated the shape from a door. An apartment with no entrance could go unrecognized, and the two doors of the Department Store could produce two separate buildings. The updated renderer can give both doors a single roof and keep the apartments next door separate.

The [drawing loop](../engine/rays.s) uses the original frontage when you face the entrance. For a side or back, it selects a section of wall clear of the doorway. Some windows span two tiles, so the loop can read part of each to draw one complete window. A separate rear entrance position puts a door back only where you can use one. In Cerulean and Fuchsia, that position can differ from the front door by a tile.

[Gatehouse rendering](../engine/gates.h) uses each layout to line up the entrance with the path, place the exit mats and draw the steps. The openings represent a passage. The next room loads when you cross the threshold. The [TV renderer](../engine/television.h) assembles a single cabinet and selects the front, side or rear for each viewing direction.

[Interior rules](../engine/interiors.h) check which graphics the room uses before choosing a height or a side view. A PC in the overhead game can have its top, screen and feet painted on three different squares. FPV combines those parts into one cabinet, keeps the screen on the front and leaves the floor clear. Staircases use the direction of the game's transition to put the slope beside the landing.

Rows of objects can overlap in the overhead artwork. The [scenery code](../engine/scenery.h) combines the wheels and handlebars of each bicycle and gives each barrel, boulder, post and slot machine its own outline. The drawing code uses the distance to nearby objects to hide items or Trainers behind them. Separate wall tiles fill the space behind the rows at the Power Plant.

Indoor statues often span several tiles in the overhead view. The [room rules](../engine/rooms.def) locate the base and separate the figure from the floor or wall behind it. At Pokémon Tower, the column belongs to the statue. At Trainer Tower, the end of the counter supports it. At Pokémon Centers, flower tiles belong to the low desktop even when the game treats them as obstacles. The equipment behind the nurse has its own height.

Outdoors, [the terrain rules](../engine/terrain.def) separate overlapping artwork. A tree can have a few leaves painted over a fence on the next square. FPV draws the full tree from its own tiles and uses the fence height on the shared square. The same principle keeps paths flat even when the game blocks a step beyond an exit.

In Saffron City Gym, black tiles in the overhead view mark the space outside a room. FPV draws a wall there and keeps those tiles out of the graphics for neighboring objects. The [wall panels](../engine/gates.h) use the current Gym’s own colors. The center of a doorway stays separate from its two sides.

On Route 23, the overhead view paints the top of a statue on the pillar, grass or rock behind its pedestal. The [scenery code](../engine/scenery.h) combines the two halves and draws the statue once at the base. It also keeps the rails above each passage out of the ground texture. Route 23 and Indigo Plateau have no two-piece signs, so the renderer can reuse a sign slot for the statue on both maps.

The stairway crosses the boundary between Route 23 and Indigo Plateau. The lower pair of statues uses different artwork from the other League statues. The renderer separates the two bases from the railings, draws a low rail along each side and uses only the underlying stair tiles beneath the arches. The arches themselves remain visible in the overhead view.

Celadon’s two rooftops, the top of Trainer Tower and Navel Rock Summit use the local tileset for objects and the outdoor sky for the background. On the roofs the renderer lowers the outside wall while preserving the stair landings, furniture and access buildings. On the summit the surrounding rock stays at ground level.

Some outdoor spaces, including the S.S. Anne deck and island harbors, use indoor map types. FPV recognizes those layouts and draws sky and level water beyond the rails. In Icefall Cave, crossing the waterfall refreshes the view so the water meets the pool on the correct side of the drop.

The [cave rules](../engine/view.h) use rock from the current tileset to draw the wall. This keeps bits of the floor and neighboring rocks out of the wall texture. The renderer places an arch or the rungs of an upward ladder behind the tile that triggers the transition. The tile itself stays clear. The stone sides of the inner arch extend far enough into view that you can still see them from the exit tile. Downward ladders and holes are drawn on the floor. Outdoors, the terrain rules distinguish an open cave mouth from a sealed entrance.

The game signals a successful Fly trip as it loads the destination. At that point FPV sets the current and target headings to south before the field becomes visible. Cancelling Fly, walking through a door or crossing a route does not trigger this change.

The view uses 120 × 80 samples at rest and reduces horizontal detail while moving. On complex scenes it can take multiple game frames to finish drawing. Connected routes can keep the previous complete view visible while the next one is prepared.

## What stays with the game

[Field integration](../engine/camera.h) draws the scene while the game is in a compatible field state. The game's text windows, dialogue choices and Start menu remain available. Full-screen pages can release the temporary drawing buffers. The field is rebuilt when control returns.

There is no separate battle simulation. Once the cartridge starts a wild encounter or a battle against an in-game Trainer, it draws the transition, combatants, command menus and move effects. Its own code handles encounters, items, experience, shiny checks and saving. Changing timing can change an individual random outcome.

## How the scenery fits in RAM

FPV uses the 16 KiB normally set aside for Help as its main workspace. In 1.2.0 the building list moved out of that space into two smaller areas of RAM. Since 1.2.1 those areas have held the same buildings in fewer bytes, leaving room for more scenery data.

### Sharing building shapes

The [building table](../engine/buildings.h) lists **195 placements across 44 layouts**. Many buildings share the same width, height, wall sample and rear door position. The [packing script](../tools/sites.py) stores each distinct shape once.

For 102 placements, both coordinates fit in six bits and the building uses one of the 12 most common eligible shapes. The remaining four bits in those two bytes identify the shape. The other 93 placements use a third byte for the shape so larger coordinates and less common buildings still fit. The build checks every decoded record against the source.

| Data | Count | Bytes each | Total |
| --- | ---: | ---: | ---: |
| Area and length in bytes | 44 | 2 | 88 B |
| Shared shapes | 67 | 3 | 201 B |
| Compact building positions | 102 | 2 | 204 B |
| Extended building positions | 93 | 3 | 279 B |

The table uses **772 bytes**, up 15 bytes from 1.4.0. Four more positions cover the Cinnabar Gym and Poké Mart from Route 20 and the Pokémon Centers seen from Five Isle Meadow and Trainer Tower. The position list grew by 10 bytes. One more area header uses 2 bytes and one more shared shape uses 3 bytes. Storing the 102 common positions in two bytes saves 102 bytes compared with using three bytes for every position. FPV prepares up to 24 building records for the current view.

### Reusing space as you play

More of the [one-time setup](../engine/launch.s) now runs from temporary storage. After copying the fast drawing loop to its working address, [startup](../engine/native.c) clears that temporary space. The game can use it again during play.

The renderer still uses a **65 KiB scene buffer** and a **15 KiB frame and sprite buffer**. A house never needs an outdoor cliff and an indoor staircase at the same time. FPV can use the same part of the scene buffer for both, and does the same for computer cabinets and table edges. Full-screen menus can release these buffers. The cartridge's save storage is separate.

The [angle table](../engine/support.h) now stores 33 samples per quarter turn, down from 65. Turns and the skyline already use only those 33 positions. Grouping frequently accessed fields near the start of the camera structure also lets the GBA use shorter instructions to read them.

### Sharing tile rules

The [surface packer](../tools/surfaces.py) reads the indoor and outdoor rules at compile time. It stores runs of tiles with the same behavior, skips gaps and gives common runs a short code. On map entry, the [Thumb decoder](../engine/surfaces.inc) expands the shared rules and the ones specific to the current tileset. It can then look up a tile directly while drawing.

The packer uses three bits to count up to seven empty cells before each run. A skip can now use those same bits, so longer gaps often need fewer instructions. The skip lengths are 8, 23, 38 and 96 cells. Common combinations share a 32-byte dictionary across indoor and outdoor tiles. The decoder expands one set of rules on map entry.

The [scenery code](../engine/scenery.h) shares tree rules between forests and the Safari Zone. It stores eight rows of 14 artwork selections in **56 bytes**. Each selection takes four bits. A zero leaves that part of the view transparent.

Indoors, the 1,024 tile entries fit in the space normally used for an outdoor tree. This leaves the scene and frame buffers at their existing sizes. The space available after the program loads is separate from the size of the compressed transfer.

On the two Vermilion dock maps, the renderer borrows three grass and flower slots for the ferry tent. It draws the roof and posts from the game’s own tiles and leaves the paving flat. The outer edge of the connected Route 6 map keeps its ground texture so the borrowed slots cannot draw tent panels in the grass.

The [copy routine](../engine/support.h) uses the GBA’s built-in fast copy for whole 32-byte blocks. Other sizes still use the word loop. This shortens the program while keeping the same buffer sizes.

The [tile painter](../engine/paint.s) now decodes each 8 × 8 section straight into the texture cache. It writes the rows 16 bytes apart, skips empty overlays and avoids copying a temporary row into place. The [sprite code](../engine/lens.h) copies pairs of attributes together when sorting people by distance. It also reuses earlier size checks and fixed camera values. The frame and scene buffers keep their previous sizes.

### Chairs, plants, roof edges and registers

The [indoor renderer](../engine/interiors.h) separates a chair from the floor beneath it. It reuses two graphics slots for the two chair orientations in rooms where the Game Corner machines are absent. A third slot holds the lower and upper halves of a Safari Zone plant together. The renderer reads the palette from the cartridge tile when it builds the object. This replaces a separate list of palette numbers.

At the back of Pokémon Mansion, the top row of roof tiles crosses onto Route 21. Both maps now include that fifth row when drawing the building. The [ray renderer](../engine/rays.s) samples sand underneath, using a graphics slot that is available on those maps. The building search walks the list of active buildings directly.

The [Poké Mart rules](../engine/rooms.def) keep the five rows of pixels at the top of the register together with its lower tile. The [texture routine](../engine/view.h) fills the four rows below the indicator lights with the existing counter trim. These changes leave the original collision and interaction tiles in place.

### Seating, rear exits and the museum

The [room rules](../engine/rooms.def) give blue and yellow cushions a height of 4. The couch is 5 units high and tables and counters are 8. These heights affect the first-person view only. The game still decides which seats you can walk across.

In the burgled house, the [drawing loop](../engine/rays.s) samples the two original tile layers at half-pixel intervals. The four chairs and the plant share one rule. A small color table gives the chair legs, fabric, pot and leaves different heights. Shadows, floorboards and the rug stay flat. The extra detail can make turns take a little longer in this room.

The [furniture code](../engine/interiors.h) joins the green bookcase at the wall. It reuses the computer terminal routine to draw the brown cabinet. The bottom part of a terminal uses eight rows of pixels from the tile below it. The drawers use ten, leaving the six rows of floor out of the cabinet face. You can still walk up to it.

For each [rear opening](../engine/loose.inc), the renderer preserves the wall above the threshold and replaces just the dark opening with sky, grass and a path. That keeps both intact doorframes and the ragged hole in the burgled house. The view outside is painted. The game loads the next map when you step through.

At Pewter Museum, the column bases and the lower arch share a tile with the steps. The renderer draws seven rows upright and leaves the other nine rows on the ground.

### Memory use in 1.5.0

| Region | Capacity | Used | Free |
| --- | ---: | ---: | ---: |
| Help memory, including 20 bytes of session state | 16,384 B | 16,384 B | 0 B |
| Area headers, shared shapes and other data | 444 B | 443 B | 1 B |
| Building positions and other scenery data | 748 B | 748 B | 0 B |
| Read-only data and routines | 2,196 B | 2,192 B | 4 B |
| Fast drawing loop | 1,656 B | 1,656 B | 0 B |
| **Total during play** | **21,428 B** | **21,423 B** | **5 B** |
| One-time setup, cleared before play | 384 B | 344 B | 40 B |

Compared with 1.4.3, the main program grew by 8 bytes. The other regions use the same space. The [linker](../engine/link.ld) checks each region separately. The largest remaining space is four bytes. The 40 unused setup bytes are temporary.

The [tile readers](../engine/tiles.inc) share the calculation that selects a tileset. The [scenery sampler](../engine/props.inc) and [indoor routines](../engine/loose.inc) use compact Thumb instructions. The renderer now caches each surface as it selects it. Two instructions that prepare a new cell run only when that cell is missing from the cache. The fast drawing loop uses the space for the fallen furniture check.

The [packaging script](../tools/pack.py) compresses the program for transfer. FireRed 1.0, FireRed 1.1 and LeafGreen 1.1 each use **21,824 bytes**. LeafGreen 1.0 uses **21,828 bytes**. The separate receiver is still 712 bytes. Transfer size and memory in use during play can change independently.

## Four revisions, one download

Some cartridge routines and data move between releases. [The binding table](../tools/bindings.tsv) records the per-version locations. [The build](../build.py) generates named constants in a separate directory for each revision. The same engine code compiles against each set of constants. [The bundler](../tools/bundle.py) embeds all four images into one offline page. See the [development guide](DEVELOPMENT.md) for the file layout and release comparison.

[The manifest](results/manifest.json) records the sizes and hashes of the compiled sections. [TESTING.md](TESTING.md) lists the cartridge results and explains the hardware checklist.
