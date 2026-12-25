# Kanto 3D FPV changelog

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
