@ One Mystery Gift buffer contains this entry plus the resident receiver.
@ Keep r0 (param), r1 (SaveBlock2), r2 (SaveBlock1) and lr intact.
.syntax unified
.arm
.global _start
.type _start,%function
_start:
    push {r4,r5}
    adr r3,body
    ldr ip,=0x0201c400
    mov r4,#960
1:  ldr r5,[r3],#4
    str r5,[ip],#4
    subs r4,r4,#4
    bne 1b
    pop {r4,r5}
    ldr pc,=0x0201c400
.ltorg
.org 64
body:
