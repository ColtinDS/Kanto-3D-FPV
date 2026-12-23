from probe import *
if 'fixture' in sys.argv:
    run(320)
    run(4,'R SEL')
    run(150)
    run(100,'DOWN')
    run(80,'UP')
    run(120,'DOWN')
    run(200)
    run(5,'A')
    run(350)
    run(5,'A')
    run(340)
else:
    assert 'stock' in sys.argv
    dll.retro_get_memory_data.restype=c.c_void_p
    flash=(Path(os.environ['TEST_TMP'])/'fusion-test.flash').read_bytes()
    assert len(flash)==131072
    c.memmove(dll.retro_get_memory_data(0),flash,len(flash))
    run(230)
    for f in (130,90,105,200,400):run(5,'A');run(f)
    run(5,'B')
    run(170+90+138+90)
    for i in range(2300):
        run(1,'UP' if (i//96)%2==0 else 'DOWN')
        if u32(snapshot(),I+0x30f4)==0x8011115:break
    for _ in range(14):
        run(100)
        x=snapshot()
        if u32(x,E+0x23bc8)==1 and x[E+0x22bc4]==18:break
        run(3,'A')
    run(200)
# Check native video mode, callback and original battler positions.
video=set()
for j in range(600):
    run(1)
    x=snapshot()
    assert u32(x,I+0x30f4)==0x08011115 and u32(x,I+0x30fc)==0x08011709
    assert not (x[0x400]&7) and ('stock' in sys.argv or not x[I+0x3d7c])
    assert not u16(x,0x4ba)&0x8000
    # The displayed battle terrain has no per-frame panning and
    # native battler coordinates do not drift during this decision.
    sprites=[E+0x2063c+68*x[E+0x23d44+k] for k in range(2)]
    video.add((x[0x41c:0x420],*(x[a+32:a+40] for a in sprites)))
# The game itself animates the active Pokemon's y2 offset by 0..2 pixels.
assert len({(regs,player[:6],foe) for regs,player,foe in video})==1
motion={struct.unpack_from('<h',player,6)[0] for regs,player,foe in video}
print('Native field offsets and player idle motion',motion)
assert motion=={0,1,2}
print('Fixed horizontal positions and terrain across 600 command frames.')
