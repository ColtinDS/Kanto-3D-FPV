"""Rock Tunnel with Flash in effect. Keep the initial dark-room check."""
import sys
sys.argv.append('lit')
from maps import *
with open('build/light.tsv','w') as log:
    for i,n,x,y,t in maps():
        if (i,n) not in [(1,81),(1,82)]:continue
        result=check(i,n,x,y,t)
        print(i,n,x,y,t,*result,sep='\t',file=log,flush=True)
        print('Rock Tunnel',n,result)
        run(4,'R SEL')
        run(110,'','lit'+str(n))
