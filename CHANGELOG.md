# Kanto 3D FPV changelog

## [1.5.0 (final)](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.5.0)

### Exploring in first person

- **Pokémon Centers and waiting areas.** The two halves of the blue couch upstairs now line up above the floor. Blue and yellow cushions sit slightly below the couch and half as high as the tables. You can still walk across them. The fix covers 228 cushion tiles and 80 sofa sections, including seating at Indigo Plateau, Silph Co., Celadon Hotel and Condominiums, Cinnabar Lab, One Island and Two Island’s Joyful Game Corner.
- **Pewter Museum of Science.** The front arch used to look squashed because part of it was drawn on the ground. The full arch and both column bases now stand upright, with level steps leading to the entrance.
- **Three rear exits.** The hole in the wall of Cerulean’s burgled house keeps its broken plaster and rubble. The other Cerulean house and the Fuchsia house each have a single, intact doorframe. You can see daylight and a path through all three openings. The game loads the outside map when you step through.
- **Bookcase and drawers.** The green bookcase in the burgled house now fits below the ceiling. Its shelves line up and the scattered books stay on the floor. The brown cabinet beside it sits on the floor with its bottom drawer visible. You can still walk past it.
- **Overturned chairs.** All four chairs lie on their sides around the table. Their seats and legs have different heights, and the blue rug shows between them as you turn.
- **Fallen plant.** The pot, stem and leaves now lie together across two floor tiles. The plant stays in place when you look at it from the other end of the room.

### Memory and transfer size

I moved repeated checks for tables, home PCs and terminal trim into the room rules. The indoor and outdoor rules now share more short codes, and the renderer stores each surface as it selects it. I grouped escalator tiles by layout and used one color table for both directions.

I shortened the drawing loop by two ARM instructions to make room for the museum arch. The new cushion height fits in existing padding. The three rear exits use the game’s own wall artwork, and the drawers share the routine that assembles computer terminals.

The overturned chairs and fallen plant share one drawing routine that reads the original artwork from the cartridge. To make room for it, I combined three tile lookups, rewrote the furniture code in Thumb assembly and removed the old drawing shortcuts. That freed 168 bytes in the main program. Moving a four-byte color table to read-only memory freed another four. The new code and its alignment used all 172 bytes.

Compared with 1.4.3, the main program uses **8 more bytes**. The other memory regions and both drawing buffers are the same size. **5 bytes remain free during play**, down from 13. Four are in the read-only region and one is in the first scenery bank.

The packed transfer is **21,824 bytes for FireRed 1.0, FireRed 1.1 and LeafGreen 1.1**, and **21,828 bytes for LeafGreen 1.0**.

[Release notes](docs/releases/v1.5.0.md) · [Compare with 1.4.3](https://github.com/ColtinDS/Kanto-3D-FPV/compare/v1.4.3...v1.5.0)

## [1.4.3](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.4.3)

### Exploring in first person

- **Chairs and stools.** Seats that looked flat or blended into a table now stand upright. You can see the floor around their legs. This covers 283 seats in 73 rooms, including the upstairs lookouts on Routes 11, 12, 15, 16 and 18.
- **Pokémon Mansion.** An orange strip of roof used to run along the beach behind the Mansion. The roof edge now stays on the building. The sand stays clear as you walk behind the Mansion from Route 21.
- **Safari Zone plants.** Leaves that appeared on the floor now sit above their pots. I fixed 26 plants across the Fuchsia City office, the entrance, all four rest houses and the Secret House.
- **Poké Mart registers.** The top of the register was cut off, and a strip of floor showed through its base. All 12 Poké Marts now show the upper casing and a continuous counter underneath, from the aisle and from the side.

### Memory and transfer size

I packed the tile rules more tightly, rewrote the routine that reads them in Thumb assembly and simplified how the renderer finds buildings. Chairs and plants reuse graphics space available in those rooms. The renderer now reads their colors directly from the cartridge.

The main program and read-only data use **12 fewer bytes** together. The drawing loop and scenery data use **5 more bytes**, leaving **13 bytes free** during play, up from 6 in 1.4.2. Those bytes are split across three areas. Both drawing buffers stay the same size.

The packed transfer dropped from 21,664 bytes to **21,648 bytes for FireRed and LeafGreen 1.0** and **21,652 bytes for 1.1**.

[Release notes](docs/releases/v1.4.3.md) · [Compare with 1.4.2](https://github.com/ColtinDS/Kanto-3D-FPV/compare/v1.4.2...v1.4.3)

## [1.4.2](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.4.2)

### Exploring in first person

- **Silph Co. and Icefall Cave.** The view could keep showing a closed shutter after you used the Card Key, or solid ice after you cracked it. You can now see the open hallway when the message closes and the crack when you step back onto solid ground.
- **Pokémon Mansion.** Walking up to either drop on 3F could turn the whole screen black. The edge and the wall behind it now stay visible. All five approach tiles still lead to their original destinations.
- **Cinnabar Island.** Turning near the Pokémon Center and Poké Mart could leave the view stuck on the previous direction. The renderer now skips scenery that’s completely hidden. In the same mGBA test on LeafGreen 1.1, the view settled 26–33 frames after the player released the D-pad, down from 66–95.

### Movement and interactions

- **Switching views near stairs.** Pressing R just before SELECT could move you sideways and send you downstairs. FPV now gives SELECT a short window to register. Press **R + SELECT** together and release both to switch views. Hold **R** briefly on its own to step right.
- **Talking after a step.** Backing up or sidestepping past someone and tapping A could start a conversation behind you. FPV now ignores an early press while your Trainer is still turning. Face the person and press **A** again.
- **Quick turns.** You can switch directly from Left to Right or Right to Left without a pause. Holding one direction still gives you one quarter turn.

### Memory and testing

I rewrote the tile drawing code to put pixels directly into the texture cache, simplified how FPV positions characters on screen and reused a spare field to track changes to the map. I also removed repeated checks and memory copies.

The parts of the engine that grew added **120 bytes**, and the parts I streamlined saved **116 bytes**. All six fixes together use **4 more bytes of RAM** during play than 1.4.1. That leaves **6 bytes free** across two separate regions. Both drawing buffers stay the same size. Each compressed transfer is **21,664 bytes**, up 28 bytes.

The offline cartridge checklist now has 67 checks. The new mGBA tests cover both Card Key shutters, cracked ice, all five Mansion approaches, the Cinnabar turns and the new input timing on all four English revisions.

[Release notes](docs/releases/v1.4.2.md) · [Compare with 1.4.1](https://github.com/ColtinDS/Kanto-3D-FPV/compare/v1.4.1...v1.4.2)

## [1.4.1](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.4.1)

### Cave exits and connected maps

- **Cave exits.** Standing on the last tile facing out could turn the whole screen black. The stone sides of the opening now stay visible up close, including in Rock Tunnel with Flash.
- **Cinnabar Island from Route 20.** Fixed the repeating walls and roof sections on the Gym and Poké Mart when you Surf west toward town.
- **Seven Island from Trainer Tower.** The Pokémon Center now has one continuous roof and side wall on the approach from the north.
- **Five Island from Five Isle Meadow.** Removed the block of cliff that covered the end of the Pokémon Center and restored the shoreline beside it.

### Furniture and walls

- **Cinnabar Pokémon Lab.** Lowered the two benches in the Research Room and the one in the Experiment Room so you can see across them.
- **S.S. Anne cabins.** Fixed the tables in all seven first-floor cabins. The tops sit level and the legs reach the floor.
- **S.S. Anne B1F.** Brought the floating bin beside the stairs back down to the floor.
- **Power Plant.** Closed the black gap in the west wall near Zapdos, including the smaller gaps where the wall meets the ceiling.
- **Pokémon Mansion.** Kept the rubble below the window on 3F and fixed the mismatched strips at the end of the partition on 2F.

### Roads, rooftops and the summit

- **Cycling Road.** Reassembled the lamps and railings on both sides of Route 17. Each lamp has one upright post, and the grass stays on the ground.
- **Cerulean City.** The shrubs now hide the officer when they block your view. Step onto the path and you can see the officer again.
- **Rooftops.** Lowered the outer walls at Celadon Department Store, Celadon Condominiums and Trainer Tower so you can see the sky. The stairs, tables and rooftop structures stay in place.
- **Navel Rock Summit.** Replaced the cave ceiling and tall walls with open sky and a clear view over the rocky edge.

### Memory and testing

I moved the forest and Safari Zone tree rules into the same compressed table as the other outdoor scenery. When you turn, the renderer looks up which parts of each tree or post to show. Two choices fit in each byte, so all 112 choices take just 56 bytes. I also simplified the code that draws building faces and cave arches and moved small tables between the existing memory regions.

Together, the 13 fixes and these optimizations use **3 more bytes of RAM** during play than 1.4.0. That leaves **10 bytes free** across three separate regions. Both drawing buffers stay the same size. The compressed program sent to each English revision is **21,636 bytes**, up 4 bytes.

The offline cartridge checklist now has 60 checks. In mGBA, I compared 89 viewpoints and checked 49 cave transitions on each of the four English revisions.

[Release notes](docs/releases/v1.4.1.md) · [Compare with 1.4.0](https://github.com/ColtinDS/Kanto-3D-FPV/compare/v1.4.0...v1.4.1)

## [1.4.0](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.4.0)

### Vermilion City and the S.S. Anne

- **Vermilion ferry pier.** Fixed the white column that rose through the tent behind the sailor. The striped canopy now spans a flat walkway, and both posts stay visible up close. The same fix covers the eastern pier and the S.S. Anne side of the boarding area.
- **S.S. Anne cabins.** Lowered the beds on 1F and 2F so the pillows and blankets no longer stand upright against the wall.
- **S.S. Anne kitchen.** Brought the plates and fittings on the south counter down to counter height.

### Openings, exits and stairs

- **Pokémon Mansion 3F.** You can see both drops before you jump. The three tiles on the left lead to 1F and the two on the right lead to 2F. Also lowered the loose rubble beside the desk in the northeast room.
- **Safari Zone Center.** Cleared the roof tiles that made the south exit look like a solid wall.
- **Power Plant.** Fixed the black bars at the west exit near Zapdos and the patch of black and repeated red mat above the south entrance.
- **Saffron City and Route 2 gates.** The entrances on Routes 5 and 6 now show one wide opening into Saffron City. The same fix removes the extra center post from the double doorways on Route 2.
- **Indigo Plateau and Route 23.** Removed the black blocks above the cliffs when looking back down the steps toward Route 23.

### Museum displays, fountains and coastal approaches

- **Pewter Museum.** Fixed the shuttle’s doubled tail and the repeated ends of display cases when viewed from the side. The fossil trays sit flat, and the cases on both floors have solid sides.
- **Silph Co. 1F.** Each lobby fountain now has one spout, even when you stand between the pools.
- **Route 21 South and Cinnabar Island.** The Gym and Pokémon Mansion keep their shape as you approach over water and cross onto the island.
- **Water Labyrinth and Five Island.** Restored the shoreline beneath the Pokémon Center and fixed the upright strip of cliff beside it when looking south from the water.

### Sevii Islands

- **All nine island harbors.** The water now reaches the horizon behind the ferry. This fixes the black gap at the seven main islands, Birth Island and Navel Rock.
- **Cliff edges.** Fixed corners that rose into isolated pillars at Treasure Beach, Birth Island, Memorial Pillar and the western shore of Five Island. Also corrected the cliff along Bond Bridge’s eastern beach.
- **Kindle Road and Mt. Ember.** Lowered the strip of sand behind the stairs, separated the rocks offshore and fixed the seam where loose rocks meet the summit ledge.
- **Memorial Pillar.** The monument stays in one piece from either side. The stones behind it no longer create two extra copies.

### Memory and testing

The renderer now stores 100 of its 191 building positions in two bytes each. That saves 100 bytes compared with storing all 191 in three bytes each. The ferry canopy uses the game’s own artwork and borrows space normally used for grass and flowers. Both drawing buffers stay the same size.

The compressed program is **21,632 bytes** on all four English revisions, 144 to 152 bytes larger than in 1.3.0. The offline cartridge checklist now includes 50 checks. The new pier tests check all three boarding lanes in both views, including the return trip.

[Release notes](docs/releases/v1.4.0.md) · [Compare with 1.3.0](https://github.com/ColtinDS/Kanto-3D-FPV/compare/v1.3.0...v1.4.0)

## [1.3.0](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.3.0)

### Escalators, stairs and doorways

- **Pokémon Centers.** Fixed a turn that could send you straight back down the escalator when you held **↑**. You now face into the room when you step off, whether you’re going upstairs or downstairs. This covers all 19 Pokémon Centers in Kanto and the Sevii Islands.
- **Staircases and other exits.** FPV now follows the direction the game gives your Trainer on arrival. This fixes the same problem on stairs that reverse direction between floors, including those in the Rocket Hideout and Celadon Department Store. Doorways and directional exits use the same correction. Walking backward or sideways across a connected route still keeps your view steady.

### Cerulean City, fences and coastal paths

- **House exteriors.** Fixed two Cerulean houses with windows across the front. The roof and windows stay level, and the fence beside the eastern house ends below the wall. The fence used to pull part of the house upward and leave a strip of grass through the middle.
- **Bicycle Shop.** Separated the red and yellow bicycles so the rows no longer stack on top of each other. Restored the wheels and handlebars, put both toolboxes on the floor and lined up the tools on the back wall. Fixed the ends of the display racks and the extra wall strips above the plant and register.
- **Viridian Forest and the Sevii Islands.** Separated the north gate from the adjoining fence posts. Fixed patches of coastal grass that could rise above fences and roofs, including on Green Path on Six Island.

### Power Plant, Trainer Tower and Celadon Game Corner

- **Power Plant.** Fixed 190 boulders and 70 barrels that could stack into walls. The barrels have individual lids, the rows stay separate and the wall behind them no longer has black gaps. Items behind a barrel no longer appear on its front.
- **Trainer Tower.** Fixed all 144 white posts across the eight challenge floors on Seven Island. Each post has a single rounded top. Trainers behind the posts no longer show through them.
- **Celadon Game Corner.** Fixed 30 slot machine positions. The two sides of each row line up, the tops stay at cabinet height and the aisles stay clear when you look down them.

### Memory and testing

Removed 43 bytes of unused room data and changed how the compiler groups frequently used values in RAM. The renderer reuses space for outdoor scenery to draw indoor objects. Both drawing buffers stay the same size. The compressed program sent to the game is **72 to 76 bytes larger** than in 1.2.4, depending on the revision.

The offline cartridge checklist now includes 44 checks. The emulator tests cover 162 directions of travel on escalators and stairs, including the rooftop exit at Celadon Department Store.

[Release notes](docs/releases/v1.3.0.md) · [Compare with 1.2.4](https://github.com/ColtinDS/Kanto-3D-FPV/compare/v1.2.4...v1.3.0)

## [1.2.4](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.2.4)

### Route 23 and Indigo Plateau

- **Route 23 walls.** Fixed the long stretches of wall beside the paths and water. The stone caps, gold panels and orange columns now line up along both banks. The roof tiles used to stretch into vertical stripes, especially when approaching a gate with Surf.
- **Indigo Plateau steps.** Restored the two Kangaskhan statues at the foot of the stairs and stopped their faces from repeating along the railings. The rails stay low on both sides of the map boundary. The overhead arches are left out of first person so their artwork no longer covers the steps.
- **Pokémon League lobby.** Removed a strip of wall trim that blocked the view through the north doorway between the statues.

### Indoor statues

- **Gyms and the Pokémon League.** Reassembled the figures and pedestals in all eight Gyms, the Pokémon League Reception Gate, the Indigo Plateau lobby and Lance’s room. The floor and walls behind them stay clear as you walk around them.
- **Pokémon Tower and Trainer Tower.** Restored the tops of the statues on the fluted columns on Pokémon Tower 7F. On Seven Island, the two statues built into the Trainer Tower counter now appear whole, with the passage open between them.

### Pokémon Centers and other counters

- **Pokémon Centers.** Fixed the counter ends and flower arrangements that stretched to the ceiling. The healing desk, upstairs counters and shop counter at Indigo Plateau now stay level. The healing machine and terminals remain visible above the desks.
- **Other service desks.** Corrected raised ends, corners and wall strips at the Bicycle Shop, Pewter Museum, Celadon Department Store, Game Corners and Underground Path entrances. The same fixes cover desks at Silph Co., Cinnabar Lab, Pokémon Tower, Trainer Tower, the Safari Zone and the Celadon café. Checked all 12 Poké Marts and kept their existing counter and register heights.

### Buildings and interior walls

- **Cerulean Gym.** Fixed the gap under the west wall and removed the extra piece of the Gym sign from the grass.
- **Rocket Hideout.** Closed the black gap where the floor meets the wall beside the plants on B1F.
- **Silph Co.** Fixed floor tiles running up office partitions and gaps around Card Key doors. Locked doors show a metal shutter and open doorways stay clear.

### Memory and testing

The renderer now stores shared rules for indoor and outdoor tiles in a compact format. When you enter a map, it unpacks just the rules needed there. Indoors, it uses space normally reserved for outdoor trees. Both drawing buffers stay the same size. The compressed program sent to the game is **4 to 16 bytes smaller** than in 1.2.3, depending on the revision.

The offline cartridge checklist includes 39 checks. The emulator tests cover 38 indoor statues, 41 statues along Route 23 and at Indigo Plateau, and 730 counter tiles across 89 maps.

[Release notes](docs/releases/v1.2.4.md) · [Compare with 1.2.3](https://github.com/ColtinDS/Kanto-3D-FPV/compare/v1.2.3...v1.2.4)

## [1.2.3](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.2.3)

### Gym walls and doorways

- **Saffron City Gym.** Fixed the broken outer walls and corners in all nine rooms. The black space around each room in the overhead view could show up as part of a wall or a nearby object in first person. The dividers now meet cleanly, and the warp pads and exit stay visible.
- **Viridian and Cinnabar Gyms.** Fixed the sides and ends of partitions so you can follow the maze in Viridian and see where the green walls end in Cinnabar. The spinning tiles work as before.
- **Indoor exits.** Fixed black edges beside doorways across Kanto and the Sevii Islands, including the exits in the Tanoby Chambers on Seven Island. The renderer now draws the doorway separately from the wall on either side.

### Route 23 and Indigo Plateau

- **Statues.** Fixed the rows of duplicate statues along the badge gates and restored the missing statue beside the shrubs. Each statue now stays on its own pedestal when you look along a wall or step sideways.
- **Underpasses.** Removed the tall green strip beside the path and the rail graphics that appeared on the ground and water beneath the six spans. The game still handles badge checks, movement and Surf.

### Memory and testing

To fit the statues in memory, I reused the space for a sign that never appears on Route 23 or at Indigo Plateau. Both drawing buffers stay the same size. The packed program grew by **32 to 36 bytes** compared with 1.2.2, depending on the game revision.

The cartridge checklist now includes Route 23 and Indigo Plateau. The new emulator checks cover all nine Saffron Gym rooms, all 39 statue positions and both approaches to each of the six badge gates.

[Release notes](docs/releases/v1.2.3.md) · [Compare with 1.2.2](https://github.com/ColtinDS/Kanto-3D-FPV/compare/v1.2.2...v1.2.3)

## [1.2.2](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.2.2)

### Rock Tunnel

- **Both Route 10 entrances.** You can see the dark opening in the cliff from either end of the tunnel, including the narrow approach beside the fence.
- **Walls and corners.** Fixed the strips of floor and broken rock patterns that ran up the walls on both floors. The stone now wraps around corners, and small rocks stay low.
- **Ladders.** Ladders going up have a full set of rungs against the rock. Ladders going down stay at floor level so you can tell the two apart.

### Caves across Kanto and the Sevii Islands

- **Entrances and exits.** Open passages now appear recessed into the rock, with the opening aligned to the tile you can walk onto. This includes Diglett’s Cave, Mt. Moon, Seafoam Islands, Cerulean Cave, Three Isle Path, Lost Cave, Tanoby Key and Navel Rock.
- **Water and drops.** Fixed false openings along the water in Seafoam Islands and stray ladder graphics in Ember Spa. Holes in the floor remain visible from the approach.
- **Mt. Ember and Dotted Hole.** Fixed the stone posts, tablets and pedestals that could stretch into walls. The Ruby Path and Dotted Hole entrances appear open once you unlock them in the game.

The game still controls where you can walk and when a passage opens. **Flash still works the same way.** In a dark Rock Tunnel, the game uses the overhead view until you light it up.

### Memory and testing

The camera now stores only the angles it uses for turns and the skyline. I also grouped frequently used camera data together so the GBA can reach it with shorter instructions. The packed program is **68 to 72 bytes smaller** than in 1.2.1, depending on the cartridge revision. Both drawing buffers stay the same size.

The cartridge checklist now covers the Route 10 entrances, cave walls and ladder directions. The emulator tests add 14 cave views to the 27 Gym and landmark views checked across all four English revisions.

### Player notes for v1.2.2

**Sideways movement.** In first person, press **L** to step left or **R** to step right without turning. Use **←** and **→** on the D-pad to turn.

**Fixed in [v1.2.3](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.2.3).** In v1.2.2, some outer walls inside Saffron City Gym could show visual glitches in first person where the overhead view showed black tiles.

[Release notes](docs/releases/v1.2.2.md) · [Compare with 1.2.1](https://github.com/ColtinDS/Kanto-3D-FPV/compare/v1.2.1...v1.2.2)

## [1.2.1](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.2.1)

### Gyms

- **All eight Gym exits.** The blue mat now leads to a visible doorway. You can turn around after walking in and see the way back out.
- **Fuchsia Gym.** Koga's invisible walls are invisible again. The maze still stops you in the same places as the overhead game.
- **Vermilion Gym.** The trash cans in Lt. Surge's puzzle now look like individual round bins. You can see down the rows as you search for the switches.

### Bridges, fences and cliffs

- **Nugget Bridge.** The rails stay low on both sides of the crossing between Cerulean City and Route 24. Grass and bridge planks no longer rise into walls at the join.
- **Cycling Road.** Fixed the red posts that stretched above the guardrails along Route 17.
- **Fuchsia City.** Lowered the rails, corner posts and caps around the zoo enclosures so you can see the Pokémon inside.
- **Bond Bridge.** Fixed a lone pillar on the eastern beach of Three Island where the cliff meets the sand.

### Ships and the Sevii Islands

- **S.S. Anne.** The west exit on 3F now opens onto an outdoor deck with sky, sea, low rails and crates. The doorway back inside is visible across both tiles.
- **Ferry harbors.** All nine island harbors now show open water beyond the piers. Fixed the railings, terminal doorways and the size of the ferry at the waterline.
- **One Island.** The panels of Celio's Network Machine line up across the front. You see vents and lights when you walk around the side.

### Caves and waterfalls

- **Cave openings.** Fixed exits that looked like solid rock in Mt. Moon, Lost Cave and the Tanoby Chambers. In all 14 Lost Cave rooms, the openings line up with the paths you can take in each direction.
- **Icefall Cave.** The waterfall rises in front of you from the lower pool on Four Island. From the upper pool, you can see the water flow over the edge. The view updates as you cross it.

### Making room in RAM

Many buildings share the same shape. FPV now stores that information once and lets each building refer to it. The same **185 placements** take **826 bytes**, down from **1,110 bytes**. That saved **284 bytes** for other scenery data. I also moved more of the one-time setup into temporary storage and precomputed the cloud outlines and ceiling colors. The scene and frame buffers stay the same size.

### Sender and testing

The offline cartridge checklist now has **30 checks**. Six new entries cover caves, Gyms, railings and cliffs, the S.S. Anne, island ferries and island landmarks. The new emulator tests check all eight Gym exits and 19 other first-person views across the four supported English revisions.

[Release notes](docs/releases/v1.2.1.md) · [Compare with 1.2.0](https://github.com/ColtinDS/Kanto-3D-FPV/compare/v1.2.0...v1.2.1)

## [1.2.0](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.2.0)

### Pokémon Centers and stairs

- **PCs.** The screen, controls and base now form one cabinet. The screen appears only on the front. Walk around it and you'll see the side panels and back. The floor in front of the PC stays clear.
- **Escalators.** The steps, sloping sides and landings line up on both floors. You can ride up and back down from the same spots you use in the overhead view.
- **Other staircases.** Interior stairs follow the direction they rise or descend. The steps sit beside the landing, leaving the approach open. The side trim follows the slope in gatehouses and Pokémon Tower.

### Poké Marts and the Celadon Department Store

- **At the checkout.** The counter comes up off the floor to table height, and the register sits on top. The clerk stays visible across the counter.
- **Along the aisles.** Shelves keep their height when you turn to look down the aisle. Glass display cases have a low top and a shallow edge when viewed from either end.
- **Department Store.** Adjusted the shelves and registers inside and the table on the roof.

### Houses and other interiors

- **Tables and seats.** Glass, wood and blue tables now show a tabletop with a narrow edge from the side. Fixed oversized tables in Vermilion City's Pokémon Fan Club and the house next door, the Route 2 gatehouses, island homes, the café, offices and S.S. Anne cabins. The upstairs gatehouse tables also have a recessed edge.
- **Walls and corners.** Fixed black wedges, repeated wall trim and floor tiles that stood upright in Pokémon Centers, shops and homes across Kanto and the Sevii Islands. Also corrected walls in the Underground Paths, Pokémon Mansion and aboard the S.S. Anne.
- **Room details.** Fixed the floor trim around TVs. Adjusted the height of beds, seats, potted plants, lab cases and desks with monitors or papers. Corrected the side views of home PCs and wall screens, the equipment in the Sea Cottage and the desk in the Warden's house.

### Trees and paths across Kanto and the Sevii Islands

- **Route 12.** Fixed the tall green columns beside the fence and the pier. The fence stays level and the rock face meets the shore under the trees.
- **Overlapping scenery.** Where treetops share a tile with grass, a path, water, a fence or a building, FPV now separates the tree from the scenery underneath. This keeps the mailbox in Pallet Town, tree bases on Route 14 and stonework on Route 23 distinct from the leaves above them.
- **Saffron City.** Moved a roof one tile so it meets the trees at the edge of the building in the alternate city layout.
- **Wider trees.** The broad trees in Viridian Forest, the Safari Zone, Berry Forest and Pattern Bush now draw across their full width. Fixed the trees flanking forest entrances and the lone tree by the dock on Birth Island.
- **Paths at exits.** A strip of path beyond an exit can be off limits in the overhead game. FPV keeps it at ground level instead of turning it into a wall. The game still decides where you can walk.

### Making room in RAM

FPV now keeps the building list in two small areas of RAM that the game leaves available during play. That frees up **1,110 bytes** in the main program for the new scenery rules. Indoors, furniture and stairs reuse space that holds outdoor scenery on other maps. The compressed program is about **2.4 KiB larger** than in 1.1.0. The scene and frame buffers stay the same size, and FPV still runs entirely in temporary memory.

### Sender and testing

The offline cartridge checklist now has **24 checks**, including new ones for PCs, stairs, shops, furniture, Route 12 and forest paths. The automated tests now check both directions of all 19 Pokémon Center escalators, all 12 Poké Mart checkouts, indoor object placement and outdoor tree tiles across all four supported English revisions.

[Release notes](docs/releases/v1.2.0.md) · [Compare with 1.1.0](https://github.com/ColtinDS/Kanto-3D-FPV/compare/v1.1.0...v1.2.0)

## [1.1.0](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.1.0)

### Making more room in RAM

A front door used to be the starting point for drawing a building. That worked for a small house, but it could split the Celadon Department Store at its two entrances or miss an apartment block with no door at all.

In 1.1.0, a compact building list replaces much of the code that tried to work out each building's shape from its doors. Each entry uses **six bytes** to describe the position, size, wall artwork and any rear entrance. One entry can cover a whole row of attached buildings. All **185 entries across 41 map layouts** fit in **1,110 bytes**.

When you enter an area, FPV uses spare rows in its scenery height table to hold the wall and doorway details for that view. It reads the artwork directly from the game. That saves the space a second table or extra copies of the graphics would take.

Even with the extra scenery, FPV now uses less RAM. The main program now has **40 bytes free**, up from **4** in 1.0.1. The separate space for tables and drawing routines has **44 bytes free**, also up from **4**. The fast drawing loop uses its full allocation. The compressed program sent to each game is **200–204 bytes smaller**, depending on the revision.

### Buildings across Kanto and the Sevii Islands

- **Sides and backs.** Walls now draw from a section of the building without a front door. This keeps shop signs, chimneys and entrance details from repeating around the building. Windows that span two tiles line up across the seam.
- **Rear entrances.** The rear entrances of Celadon Mansion, two houses in Cerulean City and one in Fuchsia City line up with the squares you can enter. Two of those doors sit one tile over from the entrance on the other side.
- **Roofs and upper floors.** Tall buildings keep the ground floor at its usual scale. The upper floors take less vertical space, bringing more of the roof into view from across the street. Fixed misplaced roof sections, upside-down wall details and patches of scenery appearing on buildings.
- **Pewter and Vermilion.** The Pewter Museum's windows and roof follow the full width of the building, with the entrance steps out front. The yellow roofs in Vermilion City end at the ridge.

### Celadon City

- **Department Store and apartments.** The store has a continuous front with both entrances. The apartments near the Gym and around the city have complete windows, walls and rooflines when viewed from behind.
- **Round pond.** The rim and water stay together at ground level from all four directions. Looking east or west used to show two upright halves of the pond.
- **Fenced pond.** Fixed the raised fence corners and the repeated roof and wall sections on the house beside the water.

### Lavender Town and Pokémon Tower

- **From town and Route 10.** The tower's walls, windows and entrance now line up whether you approach from town or look back from the route.
- **Inside the tower.** The stairs and landings form one opening on each floor. The outer walls continue around the room, with headstones drawn separately.
- **Rock walls.** Fixed cliffs that rose too high or showed a second rim near the Pokémon Center and tower. The same correction applies wherever those cliff tiles meet paths and water, including on the Sevii Islands.

### Along the way

- **Indoor plants.** The leaves and pot now appear together, with the room's own wall or floor visible around them. This covers both plant placements found in homes, gatehouses and other interiors.
- **Routes 13 and 14.** Fixed the tall fence sections near the Route 14 sign pointing west to Fuchsia City and the extra tree section above the canopy. The rails continue around the bend between routes.
- **Route 4 and the Safari Zone.** The corner of the jump ledge sits level with the rest of the ledge. The lakeside hedge in the Safari Zone follows the shoreline in a single row.
- **S.S. Anne and ferry terminals.** The boarding ramp lies flat between low rails. Look south from the pier while the ship is docked to see it ahead of you. Ferry terminal roofs and entrances now line up with their piers, including the view from Treasure Beach.

### Sender and testing

- Added four checks to the offline cartridge checklist for the two Celadon ponds, the skyline and building backs. The sender and exported test notes show **v1.1.0**.
- Added emulator tests for indoor plants, the Route 13 and 14 fence, the round pond from all four directions and all four rear entrances. The release check compares six files per game, including the complete simulated transfer.

[Release notes](docs/releases/v1.1.0.md) · [Compare with 1.0.1](https://github.com/ColtinDS/Kanto-3D-FPV/compare/v1.0.1...v1.1.0)

## [1.0.1](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.0.1)

### Gatehouses

- **Entrances and exits.** Doorways now line up with the paths outside. Walls, windows and roofs form a continuous building. Inside, the red exit mats meet the openings, and you can see the guard across the counter.
- **Stairs and landings.** You can see the steps rise from the side and the low rails around the upstairs landing. Both passages on Route 16 have their own entrances.
- **Upstairs tables.** You can see across both tables on Routes 11, 12, 15, 16 and 18, even when standing next to them. The single-story gates on Route 2 keep their original table height.

The gatehouse fixes cover both Viridian Forest gates, the east gate on Route 2, all four Saffron gates, the five two-story gates and Pokémon League Reception. The game's normal guard checks still apply.

### Around Kanto and the Sevii Islands

- **Route 15.** The fence post on the walk west into Fuchsia City now sits level with the rest of the rail.
- **Ledges.** Fixed the green strips and raised end posts near the Fuchsia Gym and Pokémon Center. The stone face now continues around the corners wherever those ledge tiles appear. Mt. Ember keeps its own rock texture.
- **TVs.** Fixed the doubled screen and the cabinet that stretched toward the ceiling. Each of the 27 TVs has a defined top edge, a single front screen, plain sides and a vented back. The console in your Pallet Town bedroom stays on the floor.

### After using Fly

- **Landing direction.** If you fly in first person, you now face south as soon as the view returns. You can walk away from the Pokémon Center without turning around first.
- Cancelling Fly keeps your previous direction. Flying in the overhead view leaves first person off.

### Sender and testing

- The offline sender and exported hardware notes identify version 1.0.1. The checklist includes the gatehouses, furniture, Route 15, ledges, TVs and Fly.
- Added emulator tests for those locations and actions. The release comparison now checks the read-only tables alongside the other program sections and the complete transfer for each game.

[Release notes](docs/releases/v1.0.1.md) · [Compare with 1.0.0](https://github.com/ColtinDS/Kanto-3D-FPV/compare/v1.0.0...v1.0.1)

## [1.0.0](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.0.0)

The first public release brought first-person exploration to English FireRed and LeafGreen 1.0 and 1.1 over GB-Link. It included the **R + SELECT** toggle, dialogue and the Start menu in first person, with the game's original battles and saving.

[Original release notes](docs/releases/v1.0.0.md)
