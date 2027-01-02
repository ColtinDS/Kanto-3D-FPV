@ Thumb-1, r0 = 1024-byte grid, r1 = bank stream, r2 = active tag,
@ r3 = dictionary. Keep the painter above in its own copied section.
.section .text.surfaces,"ax",%progbits
.thumb
.balign 2
.global unpack_surfaces
.type unpack_surfaces,%function
.thumb_func
unpack_surfaces:
    push {r4-r7}
    movs r4,#0
    movs r5,#1
    lsls r5,r5,#10
.Lzero:
    subs r5,#4
    str r4,[r0,r5]
    bne .Lzero
.Lbank:
    ldrb r4,[r1]
    ldrb r5,[r1,#1]
    cmp r5,#0
    beq .Lfinish
    adds r1,#2
    adds r5,r1,r5
    movs r6,r0
    cmp r4,#0
    beq .Ltoken
    cmp r4,r2
    bne .Lskip
    cmp r4,#96                @ Sea Cottage also uses primary tiles.
    beq .Ltoken
    movs r4,#5
    lsls r4,r4,#7
    adds r6,r6,r4
.Ltoken:
    ldrb r4,[r1]
    adds r1,#1
    movs r7,#7
    ands r7,r4
    adds r6,r6,r7
    lsrs r4,r4,#3
    bne .Lshort
    ldrb r4,[r1]
    adds r1,#1
    b .Lspec
.Lshort:
    ldrb r4,[r3,r4]
.Lspec:
    cmp r4,#160
    blo .Lrun
    subs r4,#152
    adds r6,r6,r4
    b .Lnext
.Lrun:
    movs r7,#3
    ands r7,r4
    lsrs r4,r4,#2
.Lemit:
    strb r4,[r6]
    adds r6,#1
    subs r7,#1
    bpl .Lemit
.Lnext:
    cmp r1,r5
    blo .Ltoken
.Lskip:
    movs r1,r5
    b .Lbank
.Lfinish:
    pop {r4-r7}
    bx lr
.size unpack_surfaces,.-unpack_surfaces
