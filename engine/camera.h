#include "support.h"
#include "field.h"
#define LOCKED MEM8(RAM_sLockFieldControls)
#define ACTIVE(task) (((u8 (*)(u32))ROM_FuncIsActiveTask_THUMB)(task))
// The game locks walking before it creates the Start window. Track the
// opening and input tasks, including the native save prompts.
static int field(void) {
    return CB2 == FIELD_CB && CB1 == ROM_CB1_Overworld_THUMB && VC == FIELD_VBL &&
           (!LOCKED ||
            ((MEM8(RAM_sGlobalScriptContextStatus) < 2 || ACTIVE(ROM_task50_startmenu_THUMB) ||
              ACTIVE(ROM_Task_StartMenuHandleInput_THUMB)) &&
             !ACTIVE(ROM_Task_BattleStart_THUMB))) &&
           !(MEM8(RAM_gPaletteFade_7) & 128) && MEM8(RAM_gQuestLogState) < 2;
}
#include "view.h"
#include "lens.h"
static void before(void) {
    // Start can spend several VBlanks preparing the menu before the next
    // camera update. Protect the live palette and OAM during callbacks too.
    if (visible)
        HOLD_PAGE = (u32)SHOT->held;
    lens_input();
}
// No battle hooks. Only prepare map graphics while the field owns the display.
__attribute__((minsize)) static void after(void) {
    if (wanted)
        prepare_view();
}
static void present(void) {
    if (VB_IRQ != (u32)vblank)
        return;
    if (sc)
        display_view();
    // Keep the native menu visible over the backdrop on the way back from
    // a full screen, until the first complete camera frame replaces it.
    if (!visible && CB2 == FIELD_CB) {
        if (wanted && MEM8(RAM_sStartMenuWindowId) != 255 &&
            (sc || (MEM8(RAM_gPaletteFade_7) & 128)))
            REG_DISPCNT = 0x140;
        else if (REG_DISPCNT == 0x140)
            REG_DISPCNT = GAME_REGS[0];
    }
}
