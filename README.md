# Kanto 3D FPV

Explore **Kanto and the Sevii Islands in first person** on a Game Boy Advance with an English copy of **Pokémon FireRed or LeafGreen**. Walk through the front door of your house, look down the road to Route 1, talk to the people you pass and step into the tall grass. Wild encounters and battles against in-game Trainers work as usual.

**Tested and verified on English releases only.** The sender supports FireRed 1.0, FireRed 1.1, LeafGreen 1.0 and LeafGreen 1.1. [Cartridge compatibility](#cartridge-compatibility) includes the tested flashcarts.

**[Download version 1.4.2 (final)](https://github.com/ColtinDS/Kanto-3D-FPV/releases/download/v1.4.2/Kanto-3D-FPV-v1.4.2.zip)** · [Release notes](https://github.com/ColtinDS/Kanto-3D-FPV/releases/tag/v1.4.2) · [Changelog](CHANGELOG.md) · [Setup help](docs/TROUBLESHOOTING.md) · [Test results](docs/TESTING.md)

Extract the release ZIP and open **`Kanto-3D-FPV.html`** in desktop Chrome or Edge. The sender runs locally and includes all four versions. If you're updating, check for **v1.4.2** at the top of the page and send FPV again. Keep using your existing save.

## What's new in 1.4.2

Version 1.4.2 is the **final planned feature release** for Kanto 3D FPV.

- **Silph Co. and Icefall Cave.** See the hallway open when you use the Card Key and the crack in the ice when you step back.
- **Pokémon Mansion and Cinnabar Island.** You can see the edge of both drops on 3F. The view turns faster near the Pokémon Center and Poké Mart.
- **Movement.** Pressing R just before SELECT gives you time to switch views without stepping onto the stairs. You can reverse a turn immediately, and tapping A after backing up won’t start a conversation behind you.
- **Memory.** I saved 116 bytes elsewhere in the engine, so all six fixes together only needed 4 more bytes of RAM.

**One control change to remember.** Press **R + SELECT** together to switch views. Hold **R** briefly to step right. See the [full changelog](CHANGELOG.md) for details.

## Why I made this

I first saw **[decrypt's Kanto 3D for PokéLDN](https://github.com/Decryptu/pokeldn/tree/19cf1e7fb335ac5e041e3540537d775347248298/asm/rom)** and wanted to walk through that same world on my original LeafGreen cartridge. I started by trying to convert the exported `.pokegift` into a `.wc3` for the GB-Link Wonder Card sender.

The file format was only part of the problem. The original version could put its drawing code in writable memory in the Switch environment. An original retail GBA cartridge keeps the game in read-only memory. Changing the file format couldn't give the renderer a place to run.

I adapted the renderer to fit in the GBA's temporary memory and built a dedicated sender using the **[GB-Link team's work](https://github.com/GB-Link/gblink-wondercards)**. Mystery Gift delivers the program, then the game restarts and you choose your own save. The program reads the current map, graphics and characters directly from the cartridge as you play.

The GBA has very little memory to spare. I chose to focus on **one first-person view** so there was room for buildings, trees, signs, people and the game's own menus. You can switch back to the familiar overhead view whenever you have control on the map.

## What you need

- A **Game Boy Advance or GBA SP** and one of the English game versions listed below, with a save and Mystery Gift unlocked. Use an original retail cartridge or a compatible GBA flashcart.
- A **GB-Link** adapter running firmware **3.0.0 or newer**, a **Game Boy Color link cable** between the adapter and the GBA, and a USB data connection to the computer.
- Desktop **Chrome or Edge** and the extracted release ZIP.

On a flashcart, launch your own unmodified copy of the game and use Mystery Gift from its title menu. The computer sends FPV through GB-Link. It never needs a game file.

## Cartridge compatibility

FPV is single-player only. Trying to trade, battle or link with another player results in a communication error.

The sender identifies the game and revision automatically. I tested **FPV v1.4.2** on all four English cartridge revisions on real hardware. The [test report](docs/TESTING.md) also covers the separate emulator checks. The version at the top of the sender identifies FPV. The connection log also shows your game revision.

| English cartridge | Game code | Revision | Cartridge tested with FPV 1.4.2 |
| --- | --- | --- | --- |
| FireRed 1.0 | BPRE | 0 | Working |
| FireRed 1.1 | BPRE | 1 | Working |
| LeafGreen 1.0 | BPGE | 0 | Working |
| LeafGreen 1.1 | BPGE | 1 | Working |

**Flashcart compatibility.** I expect FPV to work on most GBA flashcarts running an unmodified copy of one of the English releases above. I previously tested the full GB-Link transfer on **SuperChis** and **ChisFlash 1.1**. Use the same setup steps as for a retail cartridge.

## Start your first session

> [!IMPORTANT]
> **Back up your save and verify the backup first.** Try the first session without saving. The sender cannot restore a save. Cancel any request to discard a Wonder Card. Never reset or power off during a save.

1. **Connect the hardware.** Close any other GB-Link tabs. Connect your GBA to the adapter with the Game Boy Color link cable, then plug the adapter into your computer.
2. **Open the sender.** Open `Kanto-3D-FPV.html`, click **Connect GB-Link** and choose the adapter in the browser prompt.
3. **Start the transfer.** On the GBA title menu choose **Mystery Gift → Wonder Cards → Receive → Wireless Communication**. If the game skips the Receive prompt, go straight to Wireless Communication.
4. **Wait for the automatic restart.** Check that the sender shows the correct game and version. Keep the page open until it says **FPV transfer confirmed**. Let the game restart on its own.
5. **Choose Continue.** Finish any recap. Check your usual location and party. The overhead view at this point is expected.
6. **Enter first person.** Stand still on the map, press **R + SELECT** together and release both buttons. Give the first view a moment to draw.

If the wrong game or save appears, stop without saving. See [troubleshooting](docs/TROUBLESHOOTING.md) for transfer, startup and display issues.

## Controls

| Button | While exploring in first person |
| --- | --- |
| **R + SELECT** | Switch between first person and the overhead view |
| **← / →** | Turn left or right a quarter turn per press |
| **↑ / ↓** | Walk forward or backward |
| **L** | Step left without turning |
| **R** | Hold briefly to step right without turning |
| **A** | Talk, read a sign or interact |
| **START** | Open the regular Start menu over the scene |
| **B** | Back out of menus and dialogue as usual |

Face the person or sign before pressing **A**. If you pressed it while turning or backing up, press it again once you’re facing forward. Dialogue, choices and route names appear over the scene. You can walk backward across a connected route boundary and keep looking in the same direction.

## Battles, saving and resets

The cartridge still controls where you can walk, when you need Surf, where you can jump a ledge and which encounters occur. Single-player battles use the game's own transitions, music, move animations, Bag and party screens. You can catch Pokémon, earn experience and use items. The original shiny check is unchanged. Timing can still affect the outcome of an individual encounter.

**R + SELECT** turns the view on or off for this session. A subsequent **reset or power-off** clears FPV from RAM. To use it again, repeat the transfer. A normal in-game save writes your progress to the cartridge as usual. It does not save the FPV program or create a permanent Wonder Card.

## What to expect

- FPV builds the view from a flat map. Walls can repeat a window pattern, and tall roofs can go out of view up close. Unusual corners, overlapping characters and scenery near map edges can still look imperfect.
- The view can take longer to draw in busy areas. Full-screen menus, warps and scripted scenes may briefly show the original display. FPV resumes when the field is available.
- The Help feature is unavailable while the program is loaded. In dark areas such as Rock Tunnel, use Flash to make the first-person view available.
- The [test report](docs/TESTING.md) covers 253 regular views and 26 new gameplay captures that matched across all four English revisions and the wider LeafGreen 1.1 survey. It lists the four locations that remain unverified.

## Documentation and support

- [Troubleshooting and reporting issues](docs/TROUBLESHOOTING.md)
- [Source layout and development guide](docs/DEVELOPMENT.md)
- [How the cartridge version works](docs/HOW-IT-WORKS.md)
- [Compatibility, test results and build instructions](docs/TESTING.md)
- [Report a problem](https://github.com/ColtinDS/Kanto-3D-FPV/issues/new/choose)

The optional `Cartridge-tests.html` checklist in the release ZIP runs offline. It lets you record each revision separately and export a Markdown report. Please leave ROMs, saves and private data out of any issue you submit.

## Credits and licenses

- **decrypt (Decryptu)** created the original Kanto 3D renderer for [PokéLDN](https://github.com/Decryptu/pokeldn). That work made this cartridge edition possible.
- The **[GB-Link team](https://github.com/GB-Link/gblink-wondercards)** developed the Wonder Card sender and link code used for this transfer.
- **[pret](https://github.com/pret/pokefirered)** documented the game's structures and routines. **[mGBA](https://mgba.io/)** supported the offline checks.
- **[ColtinDS](https://github.com/ColtinDS)** adapted the first-person experience for original GBA cartridges, integrated the sender and tested the four English revisions.

See [credits and source history](CREDITS.md), the [renderer license](engine/LICENSE) and the [sender license](sender/LICENSE). The release includes the source for both components. It contains no game ROMs, saves or extracted game artwork. This is an independent fan project unaffiliated with Nintendo, The Pokémon Company, PokéLDN or GB-Link.

## AI assistance

This project used AI assistance during development and documentation. The hardware results reported here come from hands-on testing.
