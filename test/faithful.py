"""Capture native field audio, transitions, menu interactions and animation state."""
from probe import *
import run as live
assert 'audio' in sys.argv
def press(key,count=60):
    run(3,key)
    run(count)
def music(label):
    levels.clear()
    start=snapshot()
    run(90)
    x=snapshot()
    clocks=[u32(z,I+0x730c) for z in (start,x)]
    live=sum(v>100 for v in levels)
    print(label, 'BGM',hex(u32(x,I+0x7300)),hex(u32(x,I+0x7304)),clocks,'signal',live,'of',len(levels),flush=True)
    assert x[I+0x5080]==0 and clocks[1]>clocks[0] and live>len(levels)//2
def loadsave():
    dll.retro_get_memory_data.restype=c.c_void_p
    flash=(Path(os.environ['TEST_TMP'])/'fusion-test.flash').read_bytes()
    assert len(flash)==131072
    c.memmove(dll.retro_get_memory_data(0),flash,len(flash))
    run(230)
    for f in (130,90,105,200,400):run(5,'A');run(f)
    run(5,'B')
    run(170)
if 'fixture' not in sys.argv: loadsave()
else:run(320)
stock='stock' in sys.argv
def phase(x):return (v(x,'mode'),v(x,'visible'))
print('start',pos(snapshot()))
music('field')
start=snapshot()
for i,key in enumerate([''] if stock else ['','R SEL']):
    restore(start)
    press(key,140)
    x=snapshot()
    capture('before%d'%i)
    print(i,phase(x),v(x,'mode'),v(x,'visible'))
    press('START')
    capture('startMenu%d'%i)
    a=snapshot()
    assert a[I+0xf9c] and (a[0x400]&7)==i and phase(a)==(i,i)
    press('B',135)
    capture('back%d'%i)
    x=snapshot()
    if not stock:assert phase(x)==(i,i)
restore(start)
press('' if stock else 'R SEL',135)
music('first-person')
capture('atGrass')
previous=None
seen=set()
for i in range(2300):
    here=pos(snapshot())
    direction='UP' if (i//96)%2==0 else 'DOWN'
    run(1,direction)
    x=snapshot()
    cur=(u32(x,I+0x30f4),u32(x,I+0x30fc),x[I+0xf9c],x[0x400]&7,phase(x))
    if i==0 or cur!=previous:
        print(i,here,*map(hex,cur[:2]),*cur[2:])
        previous=cur
    if cur[2] or cur[0]!=0x80565c9:
        if i%12==0:capture('transition%d'%i)
        seen.add(hash(live.frame[0]))
    if cur[0]==0x8011115:
        break
print('transition',len(seen),pos(snapshot()))
assert len(seen)>15
def command(x):
    return u32(x,I+0x30f4)==0x8011115 and u32(x,E+0x23bc8)==1 and x[E+0x22bc4]==18
for j in range(14):
    run(100)
    if command(snapshot()):break
    run(3,'A')
run(80,'','wildCmd')
music('battle')
run(30)
choice=snapshot()
assert command(choice)
reference=bytearray()
def battle_frame():
    run(1)
    x=snapshot()
    assert x[0x400]&7==0 and u32(x,I+0x30fc)==0x8011709
    assert (stock or not x[I+0x3d7c]) and not u16(x,0x4ba)&0x8000
    reference.extend(hashlib.sha256(live.frame[0]).digest())
    return x
for _ in range(600):assert command(battle_frame())
print('600 normal command frames', flush=True)
restore(choice)
press('A',20)
for _ in range(120):assert battle_frame()[E+0x22bc4]==20
print('120 normal move-selection frames',flush=True)
digest=hashlib.sha256(reference).hexdigest()
print('screen sequence',digest,flush=True)
print('terrain crop',hashlib.sha256(live.frame[0][:live.frame[3]*47]).hexdigest(),flush=True)

print('command',phase(choice),choice[0x400]&7,choice[E+0x22bc4])
for k,name in [('RIGHT','Bag'),('DOWN','Pokemon')]:
    restore(choice)
    press(k,6)
    press('A',105)
    capture(('stock' if stock else '')+'battle'+name)
    assert u32(snapshot(),I+0x30f4)!=0x8011115
    press('B',115)
    capture('from'+name)
    assert command(snapshot())
restore(choice)
press('A',20)
run(3,'A')
frames=[]
for i in range(740):
    run(1)
    x=snapshot()
    if x[E+0x37ee1]:
        frames.append((i,x[0x400]&7,hash(live.frame[0])))
        if len(frames)%8==2:capture('anim%d'%i)
print('animation',len(frames),set(k[1] for k in frames),len(set(k[2] for k in frames)))
assert len(set(k[2] for k in frames))>4 and set(k[1] for k in frames)=={0}
capture('nextturn')
restore(choice)
press('RIGHT',5)
press('DOWN',5)
press('A',275)
for i in range(6):
    x=snapshot()
    if u32(x,I+0x30f4)==0x80565c9:break
    press('A',90)
run(200,'','escape')
print('returned',phase(snapshot()),pos(snapshot()))
assert stock or phase(snapshot())==(1,1)
