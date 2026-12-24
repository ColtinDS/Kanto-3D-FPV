# Kanto 3D FPV changelog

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
