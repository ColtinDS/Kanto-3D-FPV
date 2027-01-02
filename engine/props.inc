@ Thumb-1. Build transparent scenery from two live metatiles.
@ Arguments and saved registers stay on the stack through the column loop.
@ [sp] = x, +4 = id, +8 = base (then its texture), +12 = cap, +16 = height.
    push {r0-r7,lr}
    sub sp,#4
    movs r4,r3
    ldr r0,[sp,#8]
    lsls r0,r0,#22
    lsrs r0,r0,#22
    bl layers
    ldrh r6,[r0,#8]
    lsrs r6,r6,#12
    ldr r0,[sp,#8]
    bl texture
    str r0,[sp,#8]
    ldr r0,[sp,#12]
    bl texture
    str r0,[sp,#12]
    ldr r5,=sc
    ldr r5,[r5]
    ldr r1,[sp,#4]
    lsls r0,r1,#10
    ldr r2,=0x8ca8
    adds r0,r0,r2
    ldrb r2,[r5,#8]
    adds r5,r5,r0
    cmp r1,#8
    bne .Lnormal
    movs r6,#12
.Lnormal:
    cmp r2,#0
    bne .Lindoor
    movs r6,#16
.Lindoor:
    movs r0,#0
.Lcol:
    str r0,[sp]
    movs r1,r0
    cmp r6,#16
    beq .Lsource
    ldr r2,[sp,#4]
    subs r2,#3
    cmp r2,#1
    bhi .Lsource
    @ Bicycle extends five pixels onto the neighboring square.
    movs r1,#21
    muls r1,r0
    adds r1,#8
    lsrs r1,r1,#4
    subs r1,#5
.Lsource:
    ldr r7,[sp,#8]
    cmp r1,#0
    bge .Lrows
    adds r1,#16
    ldr r7,[sp,#12]
.Lrows:
    movs r2,#0
.Lpixel:
    cmp r2,#16
    bne .Lrow_index
    ldr r7,[sp,#12]
.Lrow_index:
    movs r0,#15
    bics r0,r2
    lsls r0,r0,#4
    adds r0,r0,r1
    ldrb r0,[r7,r0]
    cmp r6,#16
    beq .Loutside
    lsrs r3,r0,#4
    cmp r3,r6
    bne .Lblank
    @ Preserve highlights on posts that share a floor palette.
    ldr r3,[sp,#4]
    cmp r3,#8
    bne .Lsave
    movs r3,r0
    subs r3,#0xc9
    cmp r3,#3
    blo .Lblank
    b .Lsave
.Loutside:
    lsrs r3,r0,#3
    cmp r3,#1
    beq .Lblank
    cmp r0,#0xbf
    bne .Lsave
    cmp r4,#32
    bne .Lsave
    ldr r3,[sp,#4]
    cmp r3,#8
    bne .Lsave
.Lblank:
    movs r0,#0
.Lsave:
    strb r0,[r5,r2]
    adds r2,#1
    cmp r2,r4
    blo .Lpixel
    movs r0,#63
    strb r4,[r5,r0]
    adds r5,#64
    ldr r0,[sp]
    adds r0,#1
    cmp r0,#16
    blo .Lcol
    add sp,#20
    pop {r4-r7}
    pop {r0}
    bx r0
.ltorg
