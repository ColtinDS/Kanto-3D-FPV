@ Entry after the final receipt. Equivalent to a cold boot except for the
@ camera image and the game-loop adapter, both already in EWRAM.
.syntax unified
.arm
.section .entry,"ax"
.global boot
.type boot,%function
boot:
    ldr sp,=0x03007f00
    mov r0,#0xfe
    swi 0x010000
    mov r0,#0x02000000
    ldr r1,=0x0203b174
    mov r2,#0
1:  str r2,[r0],#4
    cmp r0,r1
    blo 1b
    add r0,r1,#0x4000
    @ The temporary loop copy runs to 0x0203fbb0. The read-only
    @ tables above it stay resident after cold copies the loop to IWRAM.
    ldr r1,=0x0203f530
2:  str r2,[r0],#4
    cmp r0,r1
    blo 2b
    ldr r0,=cold
    bx r0
.ltorg
