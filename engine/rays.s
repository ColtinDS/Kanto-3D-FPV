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
    @ Keep the original roof in the grid for the facade, but sample sand under it.
    cmp r5,#128
    moveq r4,#209
    ldr r1,[r12,#52]
    add r4,r1,r4,lsl #8
    @ Both foot bits with a zero-height profile mark ground relief.
    cmp r5,#192
    beq .relief
    ands r5,r5,#63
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
    push {r4-r10}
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
    @ Pewter museum. Start one tile south and skip the nine rows of
    @ pavement and steps. Keep the upper seven rows of the arch upright.
    cmp r2,#0x2c00
    addeq r7,r7,#9
    mov r7,r7,lsl #12
    sub r10,r10,lr
    mlas r7,r10,r6,r7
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
    pop {r4-r10}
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
.alpha:
    cmp r4,r6,lsl #12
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
    @ lr is the last unpainted row. If even the highest roof projects
    @ below it, every remaining sample is sky. Only check cache misses.
    @ Saved props are still composited at .done.
    rsb r3,lr,#39
    ldr r10,[r12,#76]
    mul r3,r10,r3
    ldr r10,[r12,#120]
    cmp r3,r10
    bgt .sky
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
    @ Only unflagged profile 7 is short grass. Awning panels have
    @ bit 15 set and use the same low six profile bits at any distance.
    mov r0,r0,lsr #8
    cmp r0,#7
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
    ldr r2,[r12,#116]                 @ minimum prop height for sprite occlusion
    cmp r1,r2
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
    @ Keep the first two rows at full scale. Fit the upper floors
    @ of tall blocks and the roof into half their overhead height.
    cmp r5,#119
    blo .low_rise
    mov r5,r5,lsr #1
    add r5,r5,#16
    mvn r2,#0
    str r2,[r12,#104]
    b .vertical
.low_rise:
    cmp r5,#80
    bhs .vertical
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
    @ Table and seat tops use the original plan view. A separate shallow
    @ apron faces the room on all four edges.
    cmp r2,#0x1400
    cmpne r2,#0x1700
    moveq r8,#0x50000
    addeq r8,r8,#135
    beq .face_setup
    @ Reverse the flank sample for westbound interior stair flights.
    cmp r2,#0x1500
    cmpne r2,#0x1600
    addeq r2,r2,#0x2800
    eoreq r0,r0,#0xf0000
    @ Cliffs (30) and gates (60..62) both start with the texture ID
    @ stored in the cell, then continue through consecutive bands.
    cmp r2,#0x1e00
    moveq r2,#0x3c00
    sub r3,r2,#0x3c00
    cmp r3,#0x300
    bhs .normal_face
.bands:
    and r8,r0,#255
    @ For a paired gate the foot bits select one half of the reveal.
    tst r0,#0x8000
    movne r0,r0,lsr #1
    tstne r0,#0x2000
    orrne r0,r0,#0x80000
    add r8,r8,#0x50000
    @ Profiles 61/62 use their skirt on north/south faces and the
    @ same repeating risers on the approach. 60 always adds zero.
    ldr r2,[r12,#80]
    cmp r2,#0
    addeq r8,r8,r3,lsr #7
    b .face_setup
.normal_face:
    @ Site records supply a fixed foot for every row of the building.
    @ Side and rear samples stay in a door-free bay unless this
    @ southbound ray is lined up with a real rear entrance.
    cmp r2,#0x2000
    blo .other_face
    ldr r3,[r12,#84]
    add r3,r3,r2,lsr #8
    ldrb r4,[r3]
    cmp r4,#0
    beq .face_setup
    ldrb r8,[r3,#64]
    ldr r2,[r12,#80]
    cmp r2,#0
    bne .wall_bay
    ldr r2,[r12,#12]
    cmp r2,#0
    ble .face_setup
    ldrb r2,[r3,#176]
    cmp r2,r9
    bne .wall_bay
    @ Northern exits at Cerulean x31 and Fuchsia x39 are a tile
    @ east of their front door. Map the frame onto the exit itself.
    cmp r9,#38
    cmpne r9,#46
    subeq r9,r9,#1
    b .face_setup
.wall_bay:
    mov r9,r4
    ldrb r4,[r3,#128]
    @ Some windows straddle the seam between two 16px metatiles.
    @ Start halfway into the first and wrap into the next.
    cmp r4,#14
    blo .single_bay
    beq .double_bay
    tst r0,#0x80000
    addne r9,r9,#1
    eor r0,r0,#0x80000
    b .face_setup
    .pushsection .tables.bays,"ax",%progbits
    .balign 4
.double_bay:
    @ Two metatiles of glass and trim fill one complete panel.
    tst r0,#0x80000
    addne r9,r9,#1
    and r4,r0,#0x70000
    bic r0,r0,#0xf0000
    orr r0,r0,r4,lsl #1
    orrne r0,r0,#0x10000
    b .face_setup
.single_bay:
    @ Reflect the unlettered half of the panel. Keep signs and
    @ protruding chimney tiles on the front of the building.
    cmp r4,#13
    bne .fixed_sample
    tst r0,#0x80000
    eorne r0,r0,#0xf0000
    b .face_setup
.fixed_sample:
    cmp r4,#0
    bicne r0,r0,#0xf0000
    orrne r0,r0,r4,lsl #16
    b .face_setup
    .popsection
.other_face:
    @ Celio's machine. Keep the glass on the front and sample a
    @ single plain panel on each flank, below the lid.
    cmp r2,#0x1b00
    moveq r8,#12
    @ A northbound ray sees the facade. Preserve the height code in r2.
    ldr r3,[r12,#80]
    cmp r3,#0
    ldreq r3,[r12,#12]
    cmp r3,#0
    bgt .nonfront
    cmp r2,#0x1800
    moveq r8,#0x50000
    addeq r8,r8,#129
    b .face_setup
.nonfront:
    cmp r2,#0x1b00
    cmpne r2,#0x1d00
    moveq r9,#20
    moveq r8,#12
    beq .face_setup
    @ Tower sides and rear share the solid window bay west of the
    @ entrance. Restore the ray's original x and y at .wall_end.
    cmp r2,#0x1c00
    moveq r9,#23
    @ Field rows 1..13 in town and 81..93 on the route. Convert
    @ bit 6 to an 80-tile offset, then anchor at the front steps.
    andeq r8,r8,#64
    addeq r8,r8,r8,lsr #2
    addeq r8,r8,#13
    beq .face_setup

    @ CRT terminals and two-tile wall screens. Only front hits ever
    @ read the artwork. Side and rear hits use a case or a blank wall.
    cmp r2,#0x1a00
    moveq r8,#0x50000
    addeq r8,r8,#209
    beq .face_setup
    cmp r2,#0x1800
    cmpne r2,#0x1900
    moveq r8,#0x50000
    addeq r8,r8,#131
    beq .face_setup
    @ Indoor TV.
    and r4,r0,#255
    cmp r4,#117
    bne .ordinary_side
    mov r8,#0x50000
    cmp r3,#4
    addeq r8,r8,#118
    addne r8,r8,#119
    b .face_setup
.ordinary_side:
    ldr r3,[r12,#84]
    ldrb r2,[r3,r2,lsr #8]
    cmp r2,#0
    addne r8,r2,#0x20000
    b .face_setup
.roof:
    ldr r2,[r12,#104]
    cmp r2,#0
    beq .regular
    blt .upper_floors
    mov r6,r2
    ldr r7,[r12,#108]
    mul r2,r6,lr
    sub r7,r7,r2
    cmp r7,#0x20000
    movlt r7,#0x20000
    b .finish_roof
.upper_floors:
    mov r6,r6,lsl #1
    mov r7,r7,lsl #1
    sub r7,r7,#0x20000
.finish_roof:
    mov r2,#0
    str r2,[r12,#104]
    b .regular
.profile:
    cmp r8,#0x50000
    andhs r0,r8,#255
    addhs r0,r0,r7,lsr #16
    bhs .draw_stack
    @ Pick a rib of a terminal roof once, keeping that sample for
    @ the entire vertical strip, including the pier door frame.
    @ Only the two port profiles reach this path. Latch the selected
    @ column via bit 6 so that the next band uses the same sample.
    tst r8,#64
    bne .ordinary
    and r3,r4,#7
    tst r8,#1
    beq .door
    cmp r3,#1
    rsbls r3,r3,#3
    addls r8,r8,r3
    b .rib
.door:
    cmp r4,#0
    cmpne r4,#15
    addeq r8,r8,#3
    sub r3,r4,#7
    cmp r3,#1
    addls r8,r8,#4
.rib:
    orr r8,r8,#64
.ordinary:
    and r4,r8,#15
    @ Port roofs are 78 pixels tall, occupying exactly five bands.
    mov r0,r7,lsr #16
    cmp r0,#4
    movhi r0,#4
    add r0,r0,#204
    b .draw_stack

@ The fallen chairs and plant stay aligned to the map. Sample the
@ original two layers at half-pixel intervals from near to far. Only
@ palette zero is raised. Palette 3 (rug) and 5 (boards) stay at z=0.
.relief:
    push {r6-r9}
    cmp r7,r6
    movlt r5,r7
    movge r5,r6
    ldr r1,[r12,#76]
    str r5,[r12,#76]
    ldm r12,{r6-r9}
    lsl r6,r6,#10
    lsl r7,r7,#10
    ldr r10,[r12,#56]
    add r1,r1,#512
.relief_sample:
    cmp r1,r5
    bge .ground_end
    mla r0,r8,r1,r6
    mla r2,r9,r1,r7
    and r0,r0,#0xf00000
    and r2,r2,#0xf00000
    orr r0,r0,r2,lsl #4
    ldrb r3,[r4,r0,lsr #20]
    add r0,r1,#512
    mov r0,r0,lsr #10
    add r0,r10,r0,lsl #1
    ldrh r0,[r0]
    cmp r3,#12
    adr r2,.Lrise
    ldrbls r2,[r2,r3]
    movhi r2,#11
    mul r0,r2,r0
    add r0,r0,#0x2800              @ horizon 40 in Q8
    add r1,r1,#512
.relief_fill:
    cmp lr,r0,lsr #8
    ble .relief_sample
    strb r3,[r11],#-1
    tst lr,#7
    subeq r11,r11,#56
    sub lr,lr,#1
    b .relief_fill

@ Eye (11) minus height by foreground color. Shadows stay flat.
@ Separated chair legs rise slightly above the tipped seat. The
@ brightest leaves sit above the stem and the pot.
.Lrise:
    .byte 11,10,11,7,5,7,7,11,9,8,11,7,4
