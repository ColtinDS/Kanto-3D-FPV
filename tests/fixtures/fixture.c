#include "target.h"
/* mGBA only. Build a fresh party for an offline test in the grass on Route 1.
 * Never linked to the sender. No save image is needed. */
typedef unsigned int u32;
#define CALL(a) ((void (*)(void))((a) + 1))()
void setup(void) {
    ((void (*)(int))ROM_SetSaveBlocksPointers_THUMB)(0);
    CALL(ROM_ResetMenuAndMonGlobals);
    CALL(ROM_Save_ResetSaveCounters);
    *(unsigned short *)(*(u32 *)RAM_gSaveBlock1Ptr + 0x3a4c) = 0xffbc;
    *(unsigned short *)*(u32 *)RAM_gSaveBlock2Ptr = 0xffbb;
    CALL(ROM_NewGameInitData);
    CALL(ROM_PlayTimeCounter_Start);
    ((void (*)(u32, int, int, int, int, int, int, int))ROM_CreateMon_THUMB)(RAM_gPlayerParty, 7, 9,
                                                                            20, 1, 1, 0, 0);
    *(unsigned char *)RAM_gPlayerPartyCount = 1;
    void (*give)(int, int) = (void *)ROM_AddBagItem_THUMB;
    give(4, 20);
    give(1, 5);
    give(13, 5);
    void (*flag)(int) = (void *)ROM_FlagSet_THUMB;
    flag(0x828);
    flag(0x829);
    flag(0x82f);
#ifdef STORY_COMPLETE
    /* Simulate having completed four introductory scenes. Test copy only. */
    void (*scene)(int, int) = (void *)ROM_VarSet_THUMB;
    scene(0x4076, 5);
    scene(0x4079, 4);
    scene(0x4083, 1);
    scene(0x4089, 1);
#endif
    const unsigned char *spawn = (const unsigned char *)0x08efffe0;
    ((void (*)(int, int, int, int, int))ROM_SetWarpDestination_THUMB)(spawn[0], spawn[1], -1,
                                                                      spawn[2], spawn[3]);
    CALL(ROM_WarpIntoMap);
#ifdef LIT_CAVE
    flag(0x806); // FLAG_SYS_FLASH_ACTIVE on this temporary Rock Tunnel visit
#endif
    ((void (*)(int))ROM_SetMainCallback2_THUMB)(ROM_CB2_LoadMap_THUMB);
}
