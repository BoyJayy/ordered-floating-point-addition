"""Small-format pairwise audit of the strict gap-charge lemma in scaled units.

A common addend makes the exact endpoints share a fractional part. Testing
all numerator residues modulo eight covers both open-cell branches on either
side of every integer/half-integer midpoint as well as the lower fringe.
The exhaustive pairs include pairs that need not be jointly reachable.
"""
from bisect import bisect_left, bisect_right
from math import gcd
from pathlib import Path
import json

def verify(p, K):
    R=1<<p; L=R//2; H=1<<(K-1); top=R*H
    states=sorted(q*step for step in (1<<i for i in range(K)) for q in range(L,R))
    points=[8*L-4]+[8*x for x in states]+[8*top]
    cuts=[8*(L<<i) for i in range(1,K)]
    def strict(x):
        j=bisect_left(points,x)
        if points[j]==x: return points[j]//8 if 8*L<=x<8*top else None
        a,b=points[j-1:j+1]
        if x-a==b-x: return None
        z=a if x-a < b-x else b
        return z//8 if 8*L<=z<8*top else None
    potential=[H-gcd(H,g) for g in range(top+1)]
    checked=0; peaks={}
    for frac in range(8):
        rows=[]
        for i in range(L-1,top):
            x=8*i+frac
            if x<=8*L-4: continue
            y=strict(x)
            if y is not None:
                rows.append((i,y,bisect_right(cuts,x),bisect_left(cuts,x)))
        for j,(i0,z0,b0,_) in enumerate(rows):
            for i1,z1,_,b1 in rows[j:]:
                cuts_inside=max(0,b1-b0)
                g=i1-i0; updated=z1-z0
                charge=abs(g-updated)+potential[updated]-potential[g]
                assert charge<=cuts_inside*H,(p,K,i0,i1,frac,z0,z1,charge)
                assert not (cuts_inside==0 and g%H==0 and updated!=g)
                peaks[cuts_inside]=max(peaks.get(cuts_inside,0),charge)
                checked+=1
    return dict(p=p,K=K,pairs=checked,maximum_charge_by_strictly_crossed_boundaries=peaks)
if __name__=='__main__':
    rows=[verify(6,k) for k in range(2,6)]
    print(rows)
    Path(__file__).with_name('gap_charge.json').write_text(json.dumps(rows,indent=2)+'\n')
