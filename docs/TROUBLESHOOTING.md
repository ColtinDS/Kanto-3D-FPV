# Setup and troubleshooting

[Back to the guide](../README.md) · [Supported versions](../README.md#cartridge-compatibility)

Before retrying a failed transfer, let any in-progress save finish. If you see an unexpected save, party or location, stop without saving.

## Connecting to GB-Link

| What you see | What to check |
| --- | --- |
| USB access unavailable | Extract the release and open `Kanto-3D-FPV.html` directly in desktop Chrome or Edge. A ZIP viewer or GitHub preview cannot connect to the adapter. |
| No adapter in the picker | Close other GB-Link pages. Check the USB data cable, reconnect the adapter and choose **Connect GB-Link** again. |
| Connection stopped | Read the message under the button. The sender requires GB-Link firmware 3.0.0 or newer. If you canceled the browser picker, choose the adapter again. |
| Check the link cable | Use a Game Boy Color link cable between GB-Link and the GBA. Check both ends. |
| Waiting for game | On the title menu choose **Mystery Gift → Wonder Cards → Receive → Wireless Communication**. Use Receive if shown. |

## Unlocking Mystery Gift

If **Mystery Gift** is missing from the title menu, unlock it before sending FPV.

1. Once you have the Pokédex, go to any Poké Mart and press **A** at the questionnaire on the counter.
2. Select the four words **LINK TOGETHER WITH ALL** in that order and confirm your answer.
3. After the clerk confirms that Mystery Gift is available, save your game. Wait for the save to finish, then restart the game and select **Mystery Gift** from the title menu.

## Using a flashcart

FPV should work on most GBA flashcarts. The two tested models are SuperChis and ChisFlash 1.1. Launch your own unmodified English FireRed or LeafGreen 1.0 or 1.1 on the flashcart, then follow the usual Mystery Gift steps. If a transfer stalls, report the flashcart model, the game revision shown by the sender and whether the GBA reached the title screen after the transfer.

## Receiving FPV

**The game asks me to discard a card.** Cancel. The FPV transfer does not install a card. Confirm you opened the dedicated Kanto 3D FPV page and closed other sender tabs. Do not upload the ZIP or HTML to the normal WC3 form.

**The game is unsupported or the version looks wrong.** Stop. Check the label in the connection log. BPRE identifies English FireRed and BPGE identifies English LeafGreen. Only revisions 0 and 1 are supported. There is no manual override.

**The progress bar stops or the receipt fails during the GB-Link transfer.** Keep the tab in the foreground until the sender finishes. A full progress bar alone does not confirm startup. If a communication error appears, note the last message, disconnect GB-Link on the page and restart the GBA outside of any save. Refresh the page and repeat the transfer. If the problem persists, record the game code, revision and firmware from the log.

**The game restarted.** This is expected immediately after the transfer. Let it reach the title screen by itself. Choose Continue, finish the recap, stand still in an ordinary field area, press **R + SELECT** together and release both. A second manual reset clears FPV.

## Playing

**I am still looking down at the map.** FPV starts off. Wait until a dialogue box, script, fade or menu finishes, then try the toggle from a normal outdoor position. Release R after toggling. If you reset after receiving the transfer, send it again.

**I ride straight back on the escalator.** Check for **v1.5.0** in the sender and send it again after a normal restart. Hold **↑** to walk forward as you step off. Try releasing the button during the ride, too. On some Pokémon Tower and S.S. Anne landings, the path turns immediately. Use **←** or **→** to face the open path. In the rear stairwell at Celadon Condominiums, release **↑** on the floor you want because the next staircase is only one step away.

**I landed facing a Pokémon Center door.** Check for **v1.5.0** at the top of the sender. An older copy of the HTML file still sends its original version. Finish any save in progress, restart normally and send FPV from the updated page. The south-facing view applies when you finish a flight with FPV on.

**How do I move sideways?** In first person, press **L** to step left or hold **R** briefly to step right without turning. Use **←** and **→** on the D-pad to turn. If you just used **R + SELECT**, release both buttons before pressing **R** again. A very quick tap of R can be ignored while FPV waits for SELECT. Once a step begins, SELECT cannot cancel it.

**A didn’t start a conversation.** After backing up or stepping sideways, give your Trainer a moment to turn back toward the person. Press **A** again. FPV ignores an early press to keep you from talking to somebody behind you.

**A Card Key door still looks locked or the ice looks solid.** In **v1.5.0**, wait for the message to close at Silph Co. In Icefall Cave, step onto fresh ice once and back up to solid ground. If the view still looks wrong, compare it with the overhead view and note the floor and direction you were facing.

**I see repeated statues, stripes along Route 23 or a counter that reaches the ceiling.** Check for **v1.5.0** at the top of the sender. If you still have an older version in memory, finish saving, restart normally and send the new version. Look at the object from the front and side with **L** or **R**, then press **R + SELECT** to compare the same spot from overhead. Include both views and the nearest landmark or building floor in your report.

**The arches above the Indigo Plateau steps are missing.** The first-person view shows a clear path with low rails and one statue on either side at the bottom. The arches are visible in the overhead view. This is intentional.

**The ferry tent looks blocked.** Check for **v1.5.0** in the sender. At the Vermilion pier, you should see two posts and a clear path beneath the roof. When returning from the S.S. Anne, use the middle lane. The game still controls ticket checks, boarding and access to the ship.

**A building repeats as I approach town.** Check which side of the map boundary you’re on. For Cinnabar, Five Island and Seven Island, include the route or area you came from, whether you were using Surf and what you saw after crossing.

**A roof, wall or pond looks wrong.** Check for **v1.5.0** in the sender header. The connection log shows the game revision separately as 1.0 or 1.1. Step back to see the roof, then use **R + SELECT** to compare the same spot from overhead. If you see an extra door, a repeated pond rim or a wall cutting across a path, include both views and the direction you faced in your report.

**The screen goes black at a cave exit.** In **v1.5.0** you should see stone along both sides of the dark opening when you stop on the last tile. Try turning around, then face the opening and walk out. In Rock Tunnel, use Flash first. If the whole screen stays black, note the cave, floor and which way you were looking.

**A cave entrance looks like solid rock.** Check for **v1.5.0** at the top of the sender and resend FPV if needed. Some entrances stay sealed until you open them in the game. Use **R + SELECT** to compare the same spot from overhead. If a usable opening is missing in first person, include the location, floor, direction and both views in your report.

**The view pauses in a menu or battle.** Full-screen pages and battles use the original display. Returning to Start can briefly show a black background while the field redraws. If the view stays unavailable, try a normal outdoor area. In Rock Tunnel, the darkness effect can prevent FPV until Flash is active.

**The game looks or behaves unexpectedly.** Stop without saving. Once any save operation has finished, reset to return to the ordinary game. If the problem remains, check the cartridge normally before attempting another transfer.

**The cushions look flat or the museum arch looks squashed.** Check that the sender says **v1.5.0 (final)**. Finish saving, restart the game and send FPV again. The cushions should sit below the couch. The steps at Pewter Museum should stay level.

**I see a regular door in the broken wall.** Open the v1.5.0 sender and transfer FPV again. The hole in Cerulean’s burgled house should have torn edges and rubble. The view through it is painted into the opening. Step through to load the outdoor map.

**Turning near the overturned chairs takes a moment.** The chairs and fallen plant have extra depth in this room. Let the view finish turning before your next step. Press **R + SELECT** to compare with the overhead view.

**I see flat chairs, leaves on the floor in the Safari Zone, a chopped-off register or a strip of roof on the beach.** Extract the new ZIP and open the sender marked **v1.5.0 (final)**. Finish saving, restart and send FPV again. See [other scenery to check](TESTING.md#other-scenery-to-check) for the locations and viewing angles.

**Objects stack up or change shape when I turn.** Check that you're using **v1.5.0**. Compare the object from the front and side, then press **R + SELECT** to show the same position from overhead. Include the town or route, the building and floor if indoors, and the direction you were looking.

## Reporting a reproducible problem

[Open a GitHub issue](https://github.com/ColtinDS/Kanto-3D-FPV/issues/new/choose) with the game, revision, console model, GB-Link firmware and browser. Include the exact message or location, which direction you faced, the buttons you pressed and what happened next. Mention whether the same thing happens after a normal restart without FPV.

To use the optional offline checklist, extract the [v1.5.0 release ZIP](https://github.com/ColtinDS/Kanto-3D-FPV/releases/download/v1.5.0/Kanto-3D-FPV-v1.5.0.zip). Open `Cartridge-tests.html` in the same folder as `Kanto-3D-FPV.html`. The **Open GB-Link sender** link works when those two files are together.

Download or copy your notes before closing the tab. Review any log or screenshot for personal information. Please do not attach ROMs or saves.
