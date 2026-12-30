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
#ifdef TEST_FLY
    const int species = 16, level = 19; // Pidgey
#else
    const int species = 7, level = 9;
#endif
    ((void (*)(u32, int, int, int, int, int, int, int))ROM_CreateMon_THUMB)(RAM_gPlayerParty, species, level,
                                                                            20, 1, 1, 0, 0);
    *(unsigned char *)RAM_gPlayerPartyCount = 1;
    void (*give)(int, int) = (void *)ROM_AddBagItem_THUMB;
    give(4, 20);
    give(1, 5);
    give(13, 5);
    void (*flag)(int) = (void *)ROM_FlagSet_THUMB;
#ifdef TEST_CARD
    give(355, 1); // Card Key
    flag(0x192); // Collected on 5F
#endif
    flag(0x828);
    flag(0x829);
    flag(0x82f);
#ifdef TEST_FLY
    // Temporary party only. Give Fly, the Thunder Badge and map markers.
    ((void (*)(u32, int, int))ROM_SetMonMoveSlot_THUMB)(RAM_gPlayerParty, 19, 0);
    flag(0x822);
    for (int i = 0x890; i <= 0x8a1; i++)
        flag(i);
#endif
#ifdef STORY_COMPLETE
    /* Simulate having completed four introductory scenes. Test copy only. */
    void (*scene)(int, int) = (void *)ROM_VarSet_THUMB;
    scene(0x4076, 5);
    scene(0x4079, 4);
    scene(0x4083, 1);
    scene(0x4089, 1);
    flag(0x26d); // The Game Corner staircase is open in both directions.
#endif
    const unsigned char *spawn = (const unsigned char *)0x08efffe0;
    ((void (*)(int, int, int, int, int))ROM_SetWarpDestination_THUMB)(spawn[0], spawn[1], -1,
                                                                      spawn[2], spawn[3]);
    CALL(ROM_WarpIntoMap);
    // Signed warp coordinates cannot reach the south end of Route 23.
    // Set the disposable spawn in the full-sized position fields.
    if (spawn[3] > 127) {
        unsigned short *xy = (unsigned short *)*(u32 *)RAM_gSaveBlock1Ptr;
        xy[0] = spawn[2];
        xy[1] = spawn[3];
    }
#ifdef LIT_CAVE
    flag(0x806); // FLAG_SYS_FLASH_ACTIVE on this temporary Rock Tunnel visit
#endif
    ((void (*)(int))ROM_SetMainCallback2_THUMB)(ROM_CB2_LoadMap_THUMB);
}
