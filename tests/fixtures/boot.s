@ Emulator test only. Execute the actual retail client and allocator.
@ Substitute a decoded GB-Link transcript only at the RFU send/recv boundary.
.syntax unified
.arm
.include "target.inc"
.global _start
.macro thumb_call address
    ldr r3,=\address
    mov lr,pc
    bx r3
.endm
_start:
    ldr r0,=0x04000208
    mov r1,#0
    str r1,[r0]
    ldr sp,=0x03007600
    ldr r0,=0x02000000
    ldr r1,=0x1c000
    thumb_call ROM_InitHeap_THUMB
    ldr r0,=0x08effffc
    ldr r0,[r0]        @ stand-in for unrelated menu/adapter state
    thumb_call ROM_Alloc_THUMB
    ldr r0,=0x03005008
    ldr r1,=0x0202552c
    str r1,[r0]
    ldr r1,=0x02024588
    str r1,[r0,#4]
    mov r2,#255
    strb r2,[r1]
    thumb_call ROM_MysteryGiftClient_Create_THUMB
    ldr r4,=0x0203f3c0
    ldr r4,[r4]
    ldr r5,=0x08f00000
    ldr r6,=0x03006000
    ldr r7,=1032
next:
    ldr r0,[r4,#8]
    cmp r0,#2
    beq incoming
    cmp r0,#3
    beq outgoing
    mov r0,r6
    thumb_call ROM_MysteryGiftClient_Run_THUMB
    cmp r0,#6
    beq fail
    b next
incoming:
    ldrh r0,[r4,#42]
    ldr r1,[r5]
    cmp r0,r1
    bne fail
    add r0,r5,#8
    ldr r1,[r4,#24]
    mov r2,#1024
copy:
    ldr r3,[r0],#4
    str r3,[r1],#4
    subs r2,r2,#4
    bne copy
    b advance
outgoing:
    ldrh r0,[r4,#50]
    ldr r1,[r5]
    cmp r0,r1
    bne fail
    ldrh r1,[r4,#56]
    ldr r2,[r5,#4]
    cmp r1,r2
    bne fail
    ldr r1,[r4,#20]
    cmp r0,#19
    bne check_game
    ldr r2,[r1]
    ldr r3,[r5,#8]
    cmp r2,r3
    bne fail
    tst r2,#0x80000000
    bne stopped
    b advance
check_game:
    cmp r0,#17
    bne advance
    ldr r2,[r1,#92]
    ldr r3,=GAME_CODE
    cmp r2,r3
    bne fail
    ldrb r2,[r1,#96]
    cmp r2,#GAME_REVISION
    bne fail
advance:
    add r5,r5,r7
    mov r0,#4
    str r0,[r4,#8]
    b next
stopped:
    ldr r1,=0x03e0
    b display
fail:
    mov r1,#31
display:
    mov r0,#0x04000000
    mov r3,#0
    strh r3,[r0]
    mov r0,#0x05000000
    strh r1,[r0]
    b .
.ltorg
