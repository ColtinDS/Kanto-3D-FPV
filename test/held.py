"""Continuous motion starting one tile back, plus the scripted Oak interruption."""
from maps import *
for n,x,y,k,hold,target in [(0,12,1,'DOWN',58,19),(19,12,38,'UP',56,0),
                            (1,1,18,'R',53,41),(41,46,8,'L',49,1)]:
    load(3,n,x,y)
    run(405)
    run(4,'R SEL')
    run(100)
    a=snapshot()
    initial=scene(a)
    assert verify(a,1)=='on' and pos(a)[3]==n
    for f in range(240):
        run(1,k if f<hold else '')
        a=snapshot()
        assert v(a,'visible') and pose(a)[6]==16384 and scene(a)==initial
        assert u16(a,0x400)==0x1541 and u16(a,0x40c)==0x1b8b
        if f in (0,60,90,215):capture(f'held{n}_{f}')
    assert pos(a)[3]==target
    if n==19:assert a[I+0xf9c] and a[E+0x3709c]
    print(n,k,target,pos(a),pose(a)[6])
