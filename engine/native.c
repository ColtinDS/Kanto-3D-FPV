#include "target.h"
/* Kanto 3D FPV. Native game callbacks own all game state.
 * No save format parsing, no substitute battle mechanics, no flash commands. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef signed char s8;
typedef signed short s16;
typedef int s32;
#define MEM8(a) (*(volatile u8 *)(a))
#define MEM16(a) (*(volatile u16 *)(a))
#define MEM32(a) (*(volatile u32 *)(a))
#define IO(a) MEM16(0x4000000 + (a))
#define IO32(a) MEM32(0x4000000 + (a))
#define CALL(a) ((void (*)(void))((a) + 1))()
#define MAIN RAM_gMain
#define CB1 MEM32(MAIN)
#define CB2 MEM32(MAIN + 4)
#define VC MEM32(MAIN + 12)
#define HELD MEM16(MAIN + 0x2c)
#define FRESH MEM16(MAIN + 0x2e)
#define RAW MEM16(MAIN + 0x28)
#define PRESS MEM16(MAIN + 0x2a)
#define A 1
#define B 2
#define SELECT 4
#define START 8
#define RIGHT 16
#define LEFT 32
#define UP 64
#define DOWN 128
#define R 256
#define L 512
#define FIELD_CB ROM_CB2_Overworld_THUMB
#define FIELD_VBL ROM_VBlankCB_Field_THUMB
#define canary MEM32(RAM_sMapTilesBackup)
#define SAFE __attribute__((section(".adapter"), noinline))
extern u32 __bss_start[], __bss_end[];
static __attribute__((noinline)) void before(void);
static __attribute__((noinline)) void after(void);
static __attribute__((noinline)) void present(void);

/* Preserve the visible sprites across a late VBlank.
 * Code and the ownership test live outside the Help reserve. */
#define VB_IRQ MEM32(RAM_gIntrTable_16)
// Tail word reserved by the linker. Only armed while a visible
// camera is drawing. It never points into save data.
#define HOLD_PAGE MEM32(RAM_IntrMain_Buffer_2040)
static void fast_copy(void *to, const void *from, u32 bytes);
static SAFE void vblank(void);

/* Outside the Help tile buffer. The cartridge's original IRQ dispatcher
 * occupies the start of IntrMain_Buffer. The unused tail holds this.
 * If the error screen needs the Help backup, retire the camera permanently. */
static SAFE __attribute__((noreturn)) void game_loop(void) {
    u32 logo = canary;
    HOLD_PAGE = 0;
    if (VB_IRQ == ROM_VBlankIntr_THUMB)
        VB_IRQ = (u32)vblank;
    int enabled = 1;
    for (;;) {
        CALL(ROM_ReadKeys); // ReadKeys
        if (!MEM8(RAM_gSoftResetDisabled) && (RAW & 15) == 15) {
            CALL(ROM_rfu_REQ_stopMode);
            CALL(ROM_rfu_waitREQComplete);
            CALL(ROM_DoSoftReset);
        }
        if (enabled && canary != logo)
            enabled = 0;
        if (enabled) {
            MEM8(RAM_gHelpSystemEnabled) = 0;
            MEM8(RAM_gHelpSystemToggleWithRButtonDisabled) = 1;
            before();
        }
        u8 link = ((u8 (*)(void))ROM_Overworld_SendKeysToLinkIsRunning_THUMB)();
        MEM8(RAM_gLinkTransferringData) = link;
        CALL(ROM_UpdateLinkAndCallCallbacks); // UpdateLinkAndCallCallbacks
        MEM8(RAM_gLinkTransferringData) = 0;
        if (!link && ((u8 (*)(void))ROM_Overworld_RecvKeysFromLinkIsRunning_THUMB)() == 1) {
            FRESH = 0;
            CALL(ROM_ClearSpriteCopyRequests);
            MEM8(RAM_gLinkTransferringData) = 1;
            CALL(ROM_UpdateLinkAndCallCallbacks);
            MEM8(RAM_gLinkTransferringData) = 0;
        }
        if (enabled && canary == logo)
            after();
        CALL(ROM_PlayTimeCounter_Update); // PlayTimeCounter_Update
        CALL(ROM_MapMusicMain);           // MapMusicMain
        CALL(ROM_WaitForVBlank);          // WaitForVBlank
        HOLD_PAGE = 0;
        if (enabled && canary == logo)
            present();
        else
            enabled = 0;
    }
}
static __attribute__((section(".startup"), noinline)) void initialize(void) {
    for (volatile u32 *p = __bss_start; p < __bss_end; p++)
        *p = 0;
    MEM16(0x05000000) = 0x7fff;
    CALL(ROM_InitGpuRegManager);
    IO(0x204) = 0x4317;
    CALL(ROM_InitKeys);
    CALL(ROM_InitIntrHandlers);
    CALL(ROM_m4aSoundInit);
    CALL(ROM_EnableVCountIntrAtLine150);
    CALL(ROM_InitRFU);
    CALL(ROM_CheckForFlashMemory);
    CALL(ROM_InitMainCallbacks);
    CALL(ROM_InitMapMusic);
    CALL(ROM_ClearDma3Requests);
    CALL(ROM_ResetBgs);
    ((void (*)(u32, u32))ROM_InitHeap_THUMB)(RAM_gHeap, 0x1c000);
    CALL(ROM_SetDefaultFontsPointer);
    CALL(ROM_SetNotInSaveFailedScreen);
    if (MEM32(RAM_gFlashMemoryPresent) != 1)
        CALL(ROM_DoSoftReset);
    for (u32 i = 0; i < 0x680; i += 4)
        MEM32(RAM_IntrMain_Buffer_384 + i) = MEM32(RAM_LoopStage + i);
}
void cold(void) {
    initialize();
    // Reclaim the one-time setup and transient loop together.
    for (u32 i = 0; i < 0x800; i += 4)
        MEM32(RAM_LoopStage + i) = 0;
    game_loop();
}

#include "camera.h"

static SAFE void vblank(void) {
    // A cold texture lookup can cross the VBlank deadline. In that case
    // preserve exactly the displayed OAM, not the partly rendered next view.
    // The retail wait clears gMain.intrCheck bit 0. If it is still set,
    // the renderer has not yet reached the wait (including its prologue).
    u32 page = (MEM16(MAIN + 0x1c) & 1) && VC == FIELD_VBL ? HOLD_PAGE : 0;
    if (page)
        fast_copy((void *)page, (void *)0x07000000, 1024);
    CALL(ROM_VBlankIntr);
    if (page && VC == FIELD_VBL) {
        fast_copy((void *)0x07000000, (void *)page, 1024);
        // Resolve the owning frame even when the live scene changes
        // during a callback. Do not assume a fixed palette or page offset.
        const struct Shot *frame = (const struct Shot *)(page - __builtin_offsetof(struct Shot, held));
        // Start prints into BG0 before the callback returns. Protect the
        // shared 39 tiles even during those intermediate VBlanks.
        if (MEM8(RAM_sStartMenuWindowId) != 255)
            fast_copy((void *)0x0600a7a0, frame->pixels + (FRAME_BYTES - 39 * 32) / 4, 39 * 32);
        for (int i = 1; i < 12; i++)
            MEM16(0x05000000 + i * 32) = frame->sky[i];
    }
}
