.syntax unified
.arm
    .section .live, "ax", %progbits
    .global hot_paint
    .type hot_paint, %function
    .align 2
.macro MIRROR v
    mov     \v, \v, ror #16
    and     r12, r4, \v, lsr #8
    and     \v, \v, r4
    orr     \v, r12, \v, lsl #8
    and     r12, r5, \v, lsr #4
    and     \v, \v, r5
    orr     \v, r12, \v, lsl #4
.endm
.macro SPREAD to, from, palette                 @ four pixels, a byte each; r12 = F0 where there is one
    mov     \to, \from, lsl #16
    mov     \to, \to, lsr #16
    orr     \to, \to, \to, lsl #8
    and     \to, \to, r4
    orr     \to, \to, \to, lsl #4
    and     \to, \to, r5
    add     r12, \to, r5
    bic     r12, r12, r5
    rsb     r12, r12, r12, lsl #4
    and     lr, r12, \palette
    orr     \to, \to, lr
.endm
hot_paint:
    push    {r4-r11, lr}
    ldr     r4, .Lbytes
    ldr     r5, .Lnibbles
    ldr     r12, .Lpal
    mov     r6, r2, lsr #12
    and     r6, r6, #15
    mul     r6, r12, r6
    mov     r7, r2, lsr #28
    mul     r7, r12, r7
    bic     r2, r2, #0x300                      @ the tile number's bits count the 16 groups of pixels
    bic     r2, r2, #0xFF
    tst     r2, #0x800
    addne   r0, r0, #28
    tst     r2, #0x8000000
    addne   r1, r1, #28
.Lrow:
    tst     r2, #0x800
    ldreq   r8, [r0], #4
    ldrne   r8, [r0], #-4
    tst     r2, #0x8000000
    ldreq   r9, [r1], #4
    ldrne   r9, [r1], #-4
    tst     r2, #0x400
    beq     1f
    MIRROR  r8
1:  tst     r2, #0x4000000
    beq     .Lhalf
    MIRROR  r9
.Lhalf:
    SPREAD  r10, r8, r6
    @ No foreground pixels left in this row. Keep the base unchanged.
    cmp     r9, #0
    beq     .Lwrite
    SPREAD  r11, r9, r7
    orr     r12, r12, r12, lsr #4
    bic     r10, r10, r12
    orr     r10, r10, r11
.Lwrite:
    str     r10, [r3], #4
    mov     r8, r8, lsr #16
    mov     r9, r9, lsr #16
    add     r2, r2, #0x10
    tst     r2, #0x10
    bne     .Lhalf
    add     r3, r3, #8                         @ skip the other half of the 16px row
    tst     r2, #0x100
    beq     .Lrow
    pop     {r4-r11, lr}
    bx      lr
.Lbytes:
    .word   0x00FF00FF
.Lnibbles:
    .word   0x0F0F0F0F
.Lpal:
    .word   0x10101010
    .if (. - hot_paint) != 320
    .error "Update PAINT_WORDS before changing the painter size"
    .endif

.include "engine/surfaces.inc"
