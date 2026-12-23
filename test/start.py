"""Start, list navigation, return from full screens and the explicit toggle."""
from maps import *
import run as video
frames=0
def read(a):
    assert v(a,'wanted') and v(a,'visible') and u16(a,0x400)==0x1541
    assert pos(a)==loc and pose(a)[6]==head and scene(a)==cam
    assert not any(a[E+0x3b174+j]!=first[j] for j in range(16))
def step(n,pad=''):
    global frames
    for _ in range(n):
        run(1,pad)
        a=snapshot()
        read(a)
        frames+=1
def hit(pad,n=35):step(4,pad);step(n)
def check_background(a):
    p=shot(a)
    assert pose(a)[7:]==(120,0)
    assert a[p:p+9600]==a[0x9700:0x9700+9600]
def windows():
    a=snapshot()
    read(a)
    check_background(a)
    assert a[I+0xf9c]
    count=0
    for j in range(1,5):
        w=E+0x204b4+12*j
        if a[w]!=0:continue
        px=ptr(u32(a,w+8))
        x,y,width,height=a[w+1:w+5]
        for k in range(width*height):
            q=0x10800+64*(y+k//width)+2*(x+k%width)
            index=u16(a,q)&1023
            assert not 0x38<=index<0x164 and not 0x2c0<=index<0x2c8
            row=0x9000+index*32
            assert a[row:row+32]==a[px+k*32:px+k*32+32],(j,k,index)
            count+=1
    return count
def begin(g,m,x,y):
    global loc,cam,head
    load(g,m,x,y)
    run(405);run(4,'R SEL');run(125)
    a=snapshot()
    loc=pos(a);cam=scene(a);head=pose(a)[6]
    assert loc==(x,y,g,m) and verify(a,1)=='on'
    check_background(a)
begin(3,0,7,14)
capture('b12before')
# The sky in this stationary fixture must not blink or pick up menu pixels.
band=video.frame[0][:video.frame[3]*28]
for f in range(75):
    step(1,'START' if f<4 else '')
    stride=video.frame[3]
    assert all(video.frame[0][y*stride:y*stride+310]==band[y*stride:y*stride+310] for y in range(28)),f
assert windows()==241
capture('b12open')
menu=snapshot()
for idx in range(7):
    if idx:hit('DOWN',15)
    assert snapshot()[E+0x370f4]==idx and windows()==241
    capture('b12cursor'+str(idx))
hit('A',60)
assert verify(snapshot(),1)=='on'
check_background(snapshot())
capture('b12exit')
for key in ['B','START']:
    restore(menu)
    hit(key,68)
    assert verify(snapshot(),1)=='on'
    check_background(snapshot())
restore(menu)
for i in range(4):hit('DOWN',10)
hit('A',390)
assert windows()==150
capture('b12save')
hit('B',130)
assert windows()==241
hit('B',60)
assert verify(snapshot(),1)=='on'
check_background(snapshot())
# Re-enter from party, Bag, Trainer Card, and options. A full-screen return
# can temporarily have two non-contiguous free heap regions.
for idx in [1,2,3,5]:
    restore(menu)
    cam=scene(menu)
    for _ in range(idx):hit('DOWN',10)
    run(4,'A');run(160)
    a=snapshot()
    assert v(a,'wanted') and not v(a,'visible') and u32(a,I+0x30f4)!=0x080565c9
    capture('b12full'+str(idx))
    run(4,'B');run(200)
    cam=scene(snapshot())
    assert windows()==241
    capture('b12return'+str(idx))
    hit('B',125)
    assert verify(snapshot(),1)=='on'
    check_background(snapshot())
print('Full menus returned. Start, Exit, Save, cancel and cursor checks passed.',frames,flush=True)
for g,m,x,y in [(3,1,8,27),(5,4,7,4),(3,17,8,11),(1,1,8,34)]:
    begin(g,m,x,y)
    hit('START',85)
    assert windows()==241
    capture('b12menu_%d_%d'%(g,m))
    hit('B',100)
    check_background(snapshot())
    run(4,'R SEL');run(85)
    a=snapshot()
    assert not v(a,'wanted') and not v(a,'mode') and u16(a,0x400)&7==0
    run(4,'START');run(88)
    assert u16(snapshot(),0x400)&7==0 and snapshot()[I+0xf9c]
    run(4,'B');run(80);run(4,'R SEL');run(125)
    assert verify(snapshot(),1)=='on'
    print('Toggle and menu in both views',loc,flush=True)
print('Continuous active frames',frames)
