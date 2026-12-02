import json
from pathlib import Path
from check_constructions import Format

P=(0,13,10,7,4,1,0,0,8,5,2,0,0,9,6,3)
edges=[]
for residue in range(16):
    for delta in range(-8,9):
        target=(residue+delta)%16
        if delta==8 and not (residue==8 and target==0):continue
        if delta in (6,7) and target%8!=0:continue
        if delta==5 and target%4!=0:continue
        edges.append((residue,delta,target,3*delta+P[target]-P[residue]))
maximum=max(e[-1] for e in edges)
first=max(e[-1] for e in edges if e[0]==4 and e[1]<=2)
last=max(e[-1] for e in edges if e[2]==8 and e[1]<=2)
assert (maximum,first,last)==(16,2,14)

def exhaustive(p):
    f=Format(p,4);lo=8*f.L-2;hi=8*f.top-32
    ys=[None]*hi
    for z8 in range(lo,hi):ys[z8]=f.nearest(z8*(f.L//8))//f.L
    count=0
    for z8 in range(lo,hi):
        for zz8 in range(z8,hi,8):
            g=(zz8-z8)//8;gp=ys[zz8]-ys[z8];d=gp-g
            assert d!=8 or (g%16==8 and gp%16==0)
            assert d not in (6,7) or gp%8==0
            assert d!=5 or gp%4==0
            assert 3*d+P[gp%16]-P[g%16]<=16
            count+=1
    return count

counts={p:exhaustive(p) for p in (6,7)}
Path(__file__).with_name('wide_charge.json').write_text(json.dumps(dict(maximum=maximum,first=first,last=last,pairs=counts),indent=2)+'\n')
print('PASS',sum(counts.values()),'endpoint pairs')
