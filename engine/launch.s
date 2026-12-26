@ Entry after the final receipt. Equivalent to a cold boot except for the
@ camera image and the game-loop adapter, both already in EWRAM.
.syntax unified
.arm
.section .entry,"ax"
.global boot
.type boot,%function
boot:
    b cold_start
.section .startup,"ax"
.arm
cold_start:
    ldr sp,=0x03007f00
    mov r0,#0xfe
    swi 0x010000
    mov r0,#0x02000000
    ldr r1,=0x0201d000
    mov r2,#0
1:  str r2,[r0],#4
    cmp r0,r1
    blo 1b
    @ Skip the staged fast loop and startup in the decompression scratch area.
    @ The packed core already zeroed the gaps between placement banks.
    add r0,r1,#0x800
    ldr r1,=0x0203b174
2:  str r2,[r0],#4
    cmp r0,r1
    blo 2b
    ldr r0,=cold
    bx r0
.ltorg
