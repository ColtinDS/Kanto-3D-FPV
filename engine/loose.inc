@ Thumb-1. r0 = tile, r1 = room rule, r2 = top layer. Return a
@ texture in the low byte and the surface profile in the high byte.
    push {r4-r6,lr}
    movs r4,r0
    @ Profile 0xc0 marks the fallen furniture and leaves on the floor.
    movs r5,#192
    cmp r1,#31
    blo .Lstanding
    beq .Lsurface
    @ Rear openings retain both bands of native artwork. Only the
    @ dark cutout shows sky in the upper band and a path in the sill.
    bl texture
    lsls r6,r4,#28
    asrs r6,r6,#31
    adr r5,.Lvista
    movs r1,#255
.Lday:
    ldrb r2,[r0,r1]
    subs r2,#1
    lsls r2,r2,#28
    bne .Lskip
    lsrs r3,r1,#4
    ands r3,r6
    movs r2,#15
    ands r2,r1
    subs r2,#8
    bpl .Labs
    negs r2,r2
.Labs:
    adds r2,#6
    cmp r3,r2
    movs r2,#7
    bhs .Lcolor
    ldrb r2,[r5,r3]
.Lcolor:
    strb r2,[r0,r1]
.Lskip:
    subs r1,#1
    bpl .Lday
    movs r0,r4
    movs r5,#31
    b .Lsurface
    .balign 4
.Lvista:
    .byte 9,9,9,9,9,10,11,11,12,12,12,11,11,12,12,11
.Lstanding:
    @ Upright chairs share slots 9 and 10. A palm uses 6 and
    @ joins the full canopy to its base before caching the floor.
    ldr r6,=sc
    ldr r6,[r6]
    adds r6,r6,r4
    adds r6,#212
    adds r6,#212
    cmp r1,#29
    beq .Lpalm
    movs r5,#1
    ands r5,r2
    adds r5,#9
    movs r2,r4
    movs r3,#16
    b .Lcache_prop
.Lpalm:
    movs r5,#6
    ldr r2,=0x28e
    movs r3,#32
.Lcache_prop:
    ldrb r0,[r6]
    cmp r0,#0
    bne .Lbase
    movs r0,r5
    movs r1,#1
    lsls r1,r1,#11
    orrs r1,r4
    bl prop
    movs r0,#0
    strb r0,[r6]
.Lbase:
    movs r0,#1
    lsls r0,r0,#10
    orrs r0,r4
.Lsurface:
    bl tex
    lsls r5,r5,#8
    orrs r0,r5
    pop {r4-r6}
    pop {r1}
    bx r1
.ltorg
