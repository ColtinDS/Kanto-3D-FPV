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

If Mystery Gift is missing, unlock it through the game's normal questionnaire at a Poké Mart, save the game and return to the title menu. Do that before attempting an FPV session.

## Using a flashcart

FPV should work on most GBA flashcarts. The two tested models are SuperChis and ChisFlash 1.1. Launch your own unmodified English FireRed or LeafGreen 1.0 or 1.1 on the flashcart, then follow the usual Mystery Gift steps. If a transfer stalls, report the flashcart model, the game revision shown by the sender and whether the GBA reached the title screen after the transfer.

## Receiving FPV

**The game asks me to discard a card.** Cancel. The FPV transfer does not install a card. Confirm you opened the dedicated Kanto 3D FPV page and closed other sender tabs. Do not upload the ZIP or HTML to the normal WC3 form.

**The game is unsupported or the version looks wrong.** Stop. Check the label in the connection log. BPRE identifies English FireRed and BPGE identifies English LeafGreen. Only revisions 0 and 1 are supported. There is no manual override.

**The progress bar stops or the receipt fails.** Keep the tab in the foreground until the sender finishes. A full progress bar alone does not confirm startup. If a communication error appears, note the last message, disconnect GB-Link on the page and restart the GBA outside of any save. Refresh the page and repeat the transfer. If the problem persists, record the game code, revision and firmware from the log.

**The game restarted.** This is expected immediately after the transfer. Let it reach the title screen by itself. Choose Continue, finish the recap, stand still in an ordinary field area, hold R, tap SELECT and release both. A second manual reset clears FPV.

## Playing

**I am still looking down at the map.** FPV starts off. Wait until a dialogue box, script, fade or menu finishes, then try the toggle from a normal outdoor position. Release R after toggling. If you reset after receiving the transfer, send it again.

**I landed facing a Pokémon Center door.** Check for **v1.0.1** at the top of the sender. An older copy of the HTML file still sends its original version. Finish any save in progress, restart normally and send FPV from the updated page. The south-facing view applies when you finish a flight with FPV on.

**The view pauses in a menu or battle.** Full-screen pages and battles use the original display. Returning to Start can briefly show a black background while the field redraws. If the view stays unavailable, try a normal outdoor area. In Rock Tunnel, the darkness effect can prevent FPV until Flash is active.

**The game looks or behaves unexpectedly.** Stop without saving. Once any save operation has finished, reset to return to the ordinary game. If the problem remains, check the cartridge normally before attempting another transfer.

## Reporting a reproducible problem

[Open a GitHub issue](https://github.com/ColtinDS/Kanto-3D-FPV/issues/new/choose) with the game, revision, console model, GB-Link firmware and browser. Include the exact message or location, which direction you faced, the buttons you pressed and what happened next. Mention whether the same thing happens after a normal restart without FPV.

The optional [offline checklist](../sender/Cartridge-tests.html) is included in the release ZIP. Open it locally and download or copy your notes before closing the tab. Review any log or screenshot for personal information. Please do not attach ROMs or saves.
