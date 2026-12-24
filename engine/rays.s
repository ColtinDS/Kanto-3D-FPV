@ First-person field renderer. Cast one grid ray front-to-back into a transposed
@ 120 x 80 tile surface. Positions and crossings are in 22.10 map pixels.
@ The caller supplies absolute cell coordinates and increments for both axes.
.syntax unified
.arm
.section .ray,"ax",%progbits
.global ray
.type ray,%function
ray:
    push {r4-r11,lr}
    mov r12,r0
    ldr r11,[r12,#60]
    mov lr,#79
    ldr r9,[r12]
    ldr r8,[r12,#4]
    asr r9,r9,#14
    asr r8,r8,#14
    ldr r7,[r12,#32]
    ldr r6,[r12,#36]
    mov r0,#0
    str r0,[r12,#76]
.next:
    ldr r10,[r12,#48]
    @ Common case: the cached cell needs no branch to a helper or stack traffic.
    and r2,r9,#63
    and r3,r8,#63
    orr r2,r2,r3,lsl #6
    add r2,r10,r2,lsl #1
    ldrh r0,[r2]
    cmp r0,#0
    beq .newcell
.loaded:
    and r4,r0,#255
.tile:
    mov r5,r0,lsr #8
    cmp r5,#64
    moveq r4,#9
    ldr r1,[r12,#52]
    add r4,r1,r4,lsl #8
    and r5,r0,#0x3f00
    lsrs r5,r5,#8
    beq .floor
    ldr r1,[r12,#76]
    cmp r5,#15
    blo .decor
    cmp r1,#0
    beq .floor
    @ Resolve the horizontal sample once. Keep it above the 16-bit cell.
    ldr r2,[r12,#80]
    add r3,r12,r2
    ldr r10,[r3,#8]
    ldr r3,[r3]
    mov r3,r3,lsl #10
    mla r3,r1,r10,r3
    and r3,r3,#0xf00000
    orr r0,r0,r3,lsr #4
.height:
    @ Sample the top outline of this column, including overhanging
    @ cap pixels above the last collidable tile of a roof.
    ldr r10,[r12,#84]
    add r10,r10,r5,lsl #4
    @ Round the facade corners across X only. Use full height at a
    @ side hit, so the front rounding cannot notch a long side wall.
    cmp r2,#0
    movne r3,#0x800000
    ldrb r5,[r10,r3,lsr #20]
    @ Wall as seen on entry. Stack metatiles up the face from the foot.
    ldr r3,[r12,#44]
    cmp r5,r3
    ldrge r2,[r12,#64]
    cmpge r2,r1
    strgt r1,[r12,#64]
    b .project
.projected:
    cmp r2,lr
    bge .floor
    push {r4-r8,r10}
    mov r5,r2
    mov r3,r0,lsl #16
    add r8,r8,r3,lsr #30
    b .choose_face
.face_setup:
    mov r4,r0,lsr #16
    add r6,r1,r1,lsl #1
    add r6,r6,r6,lsr #8
    mov r6,r6,lsr #6
    ldr r7,[r12,#44]
    mov r7,r7,lsl #12
    sub r10,r10,lr
    mla r7,r10,r6,r7
    cmp r7,#0
    movlt r7,#0
.stack:
    cmp r7,#0x20000
    bge .roof
.regular:
    cmp r8,#0x20000
    bge .profile
    mov r0,r9
    sub r1,r8,r7,asr #16
    ldr r10,[r12,#48]
    push {lr}
    bl .fetch
    pop {lr}
.draw_stack:
    and r0,r0,#255
    ldr r2,[r12,#52]
    add r0,r2,r0,lsl #8
    add r0,r0,r4
    mov r2,r7,lsr #16
.wall:
    mvn r1,r7,lsr #8
    and r1,r1,#240
    ldrb r1,[r0,r1]
    strb r1,[r11],#-1
    tst lr,#7
    subeq r11,r11,#56
    subs lr,lr,#1
    bmi .wall_end
    cmp lr,r5
    ble .wall_end
    add r7,r7,r6
    cmp r2,r7,lsr #16
    beq .wall
    b .stack
.wall_end:
    pop {r4-r8,r10}
    cmp lr,#0
    blt .done
.floor:
    cmp r7,r6
    movlt r0,r7
    movge r0,r6
    str r0,[r12,#76]
    ldr r1,[r12,#44]
    subs r1,r1,r5
    ble .advance
    ldr r2,[r12,#56]
    add r0,r0,#512
    movs r0,r0,lsr #10
    moveq r0,#1
    add r0,r2,r0,lsl #1
    ldrh r0,[r0]
    mul r0,r1,r0
    ldr r3,[r12,#40]
    add r0,r3,r0,asr #8
    cmp r0,lr
    bge .advance
    push {r6-r9}
    mov r6,r1
    mov r5,r0
    sub r2,r2,r3,lsl #1
    ldm r12,{r7-r10}
    lsl r7,r7,#8
    lsl r8,r8,#8
.plane:
    add r0,r2,lr,lsl #1
    ldrh r0,[r0]
    mul r0,r6,r0
    mla r1,r9,r0,r7
    mla r3,r10,r0,r8
    and r1,r1,#0x3c0000
    and r3,r3,#0x3c0000
    orr r1,r1,r3,lsl #4
    ldrb r1,[r4,r1,lsr #18]
    strb r1,[r11],#-1
    tst lr,#7
    subeq r11,r11,#56
    subs lr,lr,#1
    bmi .ground_end
    cmp lr,r5
    bgt .plane
.ground_end:
    pop {r6-r9}
.advance:
    cmp lr,#0
    blt .done
    ldr r0,[r12,#76]
    cmp r0,#0x46000
    bge .sky
    cmp r7,r6
    ldrlt r0,[r12,#16]
    ldrge r0,[r12,#20]
    ldrlt r1,[r12,#24]
    ldrge r1,[r12,#28]
    addlt r7,r7,r0
    addge r6,r6,r0
    addlt r9,r9,r1
    addge r8,r8,r1
    movlt r0,#4
    movge r0,#0
    str r0,[r12,#80]
    b .next
.sky:
    ldr r2,[r12,#92]
1:  cmp lr,#40
    sublo r0,lr,#8
    movhs r0,#31
    cmp lr,#16
    movlo r0,lr,lsr #1
    ldrb r1,[r2,r0]
2:  strb r1,[r11],#-1
    tst lr,#7
    subeq r11,r11,#56
    subs lr,lr,#1
    bpl 1b
.done:
    @ Composite cutouts back to front. Remember the previous lower
    @ boundary at each hit, so nearer ground still occludes the foot.
    ldr r9,[r12,#96]
    ldr r8,[r12,#100]
.layer:
    cmp r9,r8
    beq .finish
    ldmdb r9!,{r0,r1,r2}
    mov r3,r2,lsr #24
    bic r2,r2,#0xff000000
    orr r2,r2,#0x02000000
    rsb r4,r3,#40
    mov r5,#0xb000
    mlas r4,r1,r4,r5
    movlt r4,#0
    ldrb r6,[r0,#63]
    mov r6,r6,lsl #12
.alpha:
    cmp r4,r6
    bhs .layer
    ldrb r5,[r0,r4,lsr #12]
    cmp r5,#0
    strbne r5,[r2]
    sub r2,r2,#1
    tst r3,#7
    subeq r2,r2,#56
    add r4,r4,r1
    subs r3,r3,#1
    bpl .alpha
    b .layer
.finish:
    pop {r4-r11,lr}
    bx lr
.pushsection .text,"ax",%progbits
@ Same 64x64 grid used by the vertical and horizontal lookups. An empty
@ entry is populated from the retail map by a Thumb helper once per cell.
.newcell:
    mov r0,r9
    mov r1,r8
    push {lr}
    bl .load
    pop {lr}
    b .loaded
.popsection
.fetch:
    and r2,r0,#63
    and r3,r1,#63
    orr r2,r2,r3,lsl #6
    add r2,r10,r2,lsl #1
    ldrh r3,[r2]
    cmp r3,#0
    movne r0,r3
    bxne lr
.load:
    push {r2,r3,r12,lr}
    ldr r3,[r12,#68]
    mov lr,pc
    bx r3
    pop {r2,r3,r12,lr}
    strh r0,[r2]
    bx lr
@ Cut through the middle of an outdoor cell along the main viewing
@ axis. The ray may enter through either edge. Test the plane against
@ both bounds before sampling, avoiding repeated, stretched side faces.
.decor:
    ldr r2,[r12,#88]
    ldr r10,[r2,r5,lsl #2]
    mov r5,#0
    cmp r10,#0
    beq .floor
    ldr r2,[r12,#72]
    cmp r2,#0
    ldreq r3,[r12,#20]
    subeq r3,r6,r3,lsr #1
    ldrne r3,[r12,#16]
    subne r3,r7,r3,lsr #1
    cmp r3,r1
    cmpge r3,#4096
    blt .floor
    cmp r3,#0x5000
    bhs 3f
    ldr r0,[r12,#88]
    ldr r0,[r0,#28]
    cmp r0,r10
    beq .floor
3:
    cmp r3,r6
    cmplt r3,r7
    bge .floor
    add r2,r12,r2
    ldr r0,[r2]
    ldr r1,[r2,#8]
    mov r0,r0,lsl #10
    mla r0,r1,r3,r0
    @ Round-off at a grid crossing can put the intersection one
    @ texel outside its own half of a tree. Clamp in that cell.
    cmp r2,r12
    subeq r0,r0,r9,lsl #24
    subne r0,r0,r8,lsl #24
    cmp r0,#0
    movlt r0,#0
    cmp r0,#0x1000000
    movge r0,#0xf00000
    and r0,r0,#0xf00000
    add r0,r10,r0,lsr #14
    ldrb r1,[r0,#63]
    cmp r1,#0
    beq .floor
    cmp r1,#30
    ldrge r2,[r12,#64]
    cmpge r2,r3
    strgt r3,[r12,#64]
    ldr r10,[r12,#96]
    ldr r1,[r12,#100]
    sub r1,r10,r1
    cmp r1,#120
    bhs .floor
    add r1,r3,r3,lsl #1
    add r1,r1,r1,lsr #8
    mov r1,r1,lsr #6
    bic r2,r11,#0xff000000
    orr r2,r2,lr,lsl #24
    stmia r10!,{r0,r1,r2}
    str r10,[r12,#96]
    b .floor

@ These paths run once per visible wall, outside the hot inner loop.
.section .text,"ax",%progbits
.arm
.project:
    mov r2,#0
    str r2,[r12,#104]
    and r2,r0,#0x3f00
    ldr r3,[r12,#84]
    ldrb r3,[r3,r2,lsr #8]
    cmp r3,#0
    beq .vertical
    push {r0,r1,r12,lr}
    mov r0,r12
    mov r2,r5
    ldr r3,[r12,#112]
    mov lr,pc
    bx r3
    mov r2,r0
    pop {r0,r1,r12,lr}
    ldr r10,[r12,#40]
    b .projected
.vertical:
    ldr r3,[r12,#44]
    add r2,r1,#512
    movs r2,r2,lsr #10
    moveq r2,#1
    ldr r10,[r12,#56]
    add r2,r10,r2,lsl #1
    ldrh r2,[r2]
    sub r3,r3,r5
    mul r2,r3,r2
    ldr r10,[r12,#40]
    add r2,r10,r2,asr #8
    b .projected
.choose_face:
    and r2,r0,#0x3f00
    @ Gate faces have contiguous bands, independent of the tiles behind them.
    sub r3,r2,#0x3c00
    cmp r3,#0x300
    bhs .normal_face
    and r8,r0,#255
    add r8,r8,#0x50000
    @ Profiles 61/62 use their skirt on north/south faces and the
    @ same repeating risers on the approach. 60 always adds zero.
    ldr r2,[r12,#80]
    cmp r2,#0
    addeq r8,r8,r3,lsr #7
    b .face_setup
.normal_face:
    cmp r2,#0x1d00
    moveq r8,#0x40000
    beq .face_setup
    cmp r2,#0x1e00
    moveq r8,#0x30000
    beq .face_setup
    @ A northbound ray sees the facade. Select a siding profile on other faces.
    ldr r2,[r12,#80]
    cmp r2,#0
    ldreq r2,[r12,#12]
    cmp r2,#0
    ble .face_setup
    @ Indoor TV. The northbound face above keeps the original screen.
    @ Side crossings use the case, the southbound view the vented back.
    and r3,r0,#255
    cmp r3,#117
    bne .not_tv
    mov r8,#0x50000
    cmp r2,#4
    addeq r8,r8,#118
    addne r8,r8,#119
    b .face_setup
.not_tv:
    and r2,r0,#0x3f00
    ldr r3,[r12,#84]
    ldrb r2,[r3,r2,lsr #8]
    cmp r2,#0
    addne r8,r2,#0x20000
    b .face_setup
.roof:
    ldr r2,[r12,#104]
    cmp r2,#0
    beq .regular
    mov r6,r2
    ldr r7,[r12,#108]
    mul r2,r6,lr
    sub r7,r7,r2
    cmp r7,#0x20000
    movlt r7,#0x20000
    mov r2,#0
    str r2,[r12,#104]
    b .regular
.profile:
    cmp r8,#0x50000
    andhs r0,r8,#255
    addhs r0,r0,r7,lsr #16
    bhs .draw_stack
    cmp r8,#0x40000
    movhs r0,r7,lsr #16
    addhs r0,r0,#121
    bhs .draw_stack
    cmp r8,#0x30000
    movhs r0,r7,lsr #16
    addhs r0,r0,#124
    bhs .draw_stack
    @ Pick a rib of a terminal roof once, keeping that sample for
    @ the entire vertical strip, including the pier door frame.
    sub r0,r8,#0x20000
    cmp r0,#9
    blo .ordinary
    cmp r0,#10
    bhi .ordinary
    mov r1,r4
    and r3,r4,#7
    cmp r0,#9
    bne .door
    cmp r3,#0
    addeq r8,r8,#3
    cmp r3,#1
    addeq r8,r8,#2
    b .rib
.door:
    cmp r1,#0
    cmpne r1,#15
    addeq r8,r8,#3
    cmp r1,#7
    cmpne r1,#8
    addeq r8,r8,#4
.rib:
    orr r8,r8,#64
.ordinary:
    tst r8,#16
    moveq r4,#0
    cmp r4,#14
    movhs r8,#0x20000
    bic r8,r8,#16
    and r4,r8,#15
    mov r0,r7,lsr #16
    cmp r0,#4
    movhi r0,#4
    add r0,r0,#204
    b .draw_stack
