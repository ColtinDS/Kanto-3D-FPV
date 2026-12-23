"""Compare completed, distinct camera angles/positions during continuous movement."""
from maps import *
from collections import Counter
import run as video
def move(mode,key):
    load(3,0,4,16)
    run(390)
    run(4,'R SEL')
    run(120)
    if mode=='walk':
        run(3,'LEFT')
        run(120)
    shots=[]
    changed=[]
    previous=pose(snapshot())
    n={'walk':112,'rotate':240}[mode]
    black=0
    for i in range(n):
        run(1,key)
        x=snapshot()
        assert v(x,'visible')
        if not any(video.frame[0][:480]):black+=1
        p=pose(x)
        if v(x,'complete'):
            shots.append(i)
            if p[:7]!=previous[:7]:changed.append(i)
            previous=p
    print(mode,n,'initial black lines',black,'end',pos(x),len(shots),'published',len(changed),'new poses',Counter(b-a for a,b in zip(changed,changed[1:])),flush=True)
move('walk','UP')
