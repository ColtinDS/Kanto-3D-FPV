@ The three readers share the same ten-bit metatile ID. IDs 640-1023
@ index the secondary bank. Offsets are checked in view.h.
.pushsection .text.tiles,"ax",%progbits
.syntax unified
.thumb
.global layers, behavior, attributes
.thumb_func
layers:
    movs r1,#0
    b .Lselect
.thumb_func
behavior:
    movs r1,#1
    b .Lselect
.thumb_func
attributes:
    movs r1,#2
.Lselect:
    ldr r2,=sc
    ldr r2,[r2]
    ldr r2,[r2]
    movs r3,#5
    lsls r3,r3,#7
    cmp r0,r3
    blo .Lprimary
    subs r0,r0,r3
    adds r2,#4
.Lprimary:
    ldr r2,[r2,#16]
    lsls r0,r0,#2
    cmp r1,#1
    bhs .Lattr
    ldr r2,[r2,#12]
    lsls r0,r0,#2
    adds r0,r2,r0
    bx lr
.Lattr:
    ldr r2,[r2,#20]
    beq .Lbyte
    ldr r0,[r2,r0]
    bx lr
.Lbyte:
    ldrb r0,[r2,r0]
    bx lr
.ltorg
.popsection
