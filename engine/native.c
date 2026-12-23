/* Kanto 3D Native. BPGE 1.1. Native game callbacks own all game state.
 * No save format parsing, no substitute battle mechanics, no flash commands. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef signed char s8;
typedef signed short s16;
typedef int s32;
#define MEM8(a) (*(volatile u8*)(a))
#define MEM16(a) (*(volatile u16*)(a))
#define MEM32(a) (*(volatile u32*)(a))
#define IO(a) MEM16(0x4000000+(a))
#define IO32(a) MEM32(0x4000000+(a))
#define CALL(a) ((void (*)(void))((a)+1))()
#define MAIN 0x030030f0
#define CB1 MEM32(MAIN)
#define CB2 MEM32(MAIN+4)
#define VC MEM32(MAIN+12)
#define HELD MEM16(MAIN+0x2c)
#define FRESH MEM16(MAIN+0x2e)
#define RAW MEM16(MAIN+0x28)
#define PRESS MEM16(MAIN+0x2a)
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
#define FIELD_CB 0x080565c9
#define FIELD_VBL 0x08056a29
#define canary MEM32(0x0203b174)
#define SAFE __attribute__((section(".adapter"),noinline))
extern u32 __bss_start[],__bss_end[];
static __attribute__((noinline)) void before(void);
static __attribute__((noinline)) void after(void);
static __attribute__((noinline)) void present(void);

/* Preserve the visible sprites across a late VBlank.
 * Code and the ownership test live outside the Help reserve. */
#define VB_IRQ MEM32(0x03003550)
// Tail word reserved by the linker. Only armed while a visible
// camera is drawing. It never points into save data.
#define HOLD_PAGE MEM32(0x03003d78)
static void fast_copy(void *to,const void *from,u32 bytes);
static SAFE void vblank(void) {
    // A cold texture lookup can cross the VBlank deadline. In that case
    // preserve exactly the displayed OAM, not the partly rendered next view.
    // The retail wait clears gMain.intrCheck bit 0. If it is still set,
    // the renderer has not yet reached the wait (including its prologue).
    u32 page=(MEM16(MAIN+0x1c)&1) && VC==FIELD_VBL?HOLD_PAGE:0;
    if(page)fast_copy((void*)page,(void*)0x07000000,1024);
    CALL(0x08000738);
    if(page && VC==FIELD_VBL){
        fast_copy((void*)0x07000000,(void*)page,1024);
        // Start prints into BG0 before the callback returns. Protect the
        // shared 39 tiles even during those intermediate VBlanks.
        if(MEM8(0x0203abe0)!=255)
            fast_copy((void*)0x0600a7a0,(void*)(page-2848),39*32);
        for(int i=1;i<12;i++)MEM16(0x05000000+i*32)=MEM16(page+1024+i*2);
    }
}

/* Outside the Help tile buffer. The cartridge's original IRQ dispatcher
 * occupies the start of IntrMain_Buffer. The unused tail holds this.
 * If the error screen needs the Help backup, retire the camera permanently. */
static SAFE __attribute__((noreturn)) void game_loop(void) {
    u32 logo=canary;
    HOLD_PAGE=0;
    if(VB_IRQ==0x08000739) VB_IRQ=(u32)vblank;
    int enabled=1;
    for(;;) {
        CALL(0x080005fc); // ReadKeys
        if(!MEM8(0x03003530) && (RAW&15)==15){
            CALL(0x081e0a20);
            CALL(0x081e0944);
            CALL(0x080008ec);
        }
        if(enabled && canary!=logo)enabled=0;
        if(enabled) {
            MEM8(0x03005ecc)=0;
            MEM8(0x0203f175)=1;
            before();
        }
        u8 link=((u8(*)(void))0x080582f5)();
        MEM8(0x030030e4)=link;
        CALL(0x080004c4); // UpdateLinkAndCallCallbacks
        MEM8(0x030030e4)=0;
        if(!link && ((u8(*)(void))0x08058289)()==1){
            FRESH=0;
            CALL(0x08007364);
            MEM8(0x030030e4)=1;
            CALL(0x080004c4);
            MEM8(0x030030e4)=0;
        }
        if(enabled && canary==logo)after();
        CALL(0x08054880); // PlayTimeCounter_Update
        CALL(0x08071960); // MapMusicMain
        CALL(0x080008a4); // WaitForVBlank
        HOLD_PAGE=0;
        if(enabled && canary==logo)present();
        else enabled=0;
    }
}
void cold(void) {
    for(volatile u32 *p=__bss_start;p<__bss_end;p++) *p=0;
    MEM16(0x05000000)=0x7fff;
    CALL(0x0800097c);
    IO(0x204)=0x4317;
    CALL(0x080005d4); CALL(0x0800069c);
    CALL(0x081dd080); CALL(0x080005ac);
    CALL(0x080f8714); CALL(0x0804bff8);
    CALL(0x080004d8); CALL(0x0807194c);
    CALL(0x08000c10); CALL(0x0800103c);
    ((void(*)(u32,u32))0x08002b95)(0x02000000,0x1c000);
    CALL(0x080f7a18); CALL(0x080f5144);
    if(MEM32(0x03005004)!=1)CALL(0x080008ec);
    for(u32 i=0;i<0x680;i+=4) {
        MEM32(0x03003700+i)=MEM32(0x0203f980+i);
        MEM32(0x0203f980+i)=0;
    }
    game_loop();
}

#include "camera.h"
