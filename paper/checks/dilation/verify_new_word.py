"""Enumerate format neighbours for the new one-stage minimum and the scaled word."""
from bisect import bisect_left
from json import dumps
from pathlib import Path

def run(p,J):
    R=1<<p
    L=R//2
    marks=tuple(range(L+8,3*R//4,4))
    n=len(marks)
    # Numerators in units of 1/2. Store each candidate with its true tie parity.
    grid=[(2*s*(1<<e), s%2) for e in range(J+1) for s in range(L,R)]
    grid.append((2*L*(1<<(J+1)),0))
    vals,parity=zip(*grid)
    states=[2*x for x in marks]
    length=0
    for ell in range(J):
        h=1<<ell
        for c in reversed(range(n-1)):
            triple=[(R//2+14 if c==n-2 else -2*(4*c+1))*h,
                    (8*c+3)*h,(34 if c==0 else 2)*h]
            for op in triple:
                assert abs(op).bit_length()-(abs(op)&-abs(op)).bit_length()+1 <= p
                for i,v in enumerate(states):
                    z=v+op
                    assert 2*L*h<=z<4*R*h
                    j=bisect_left(vals,z)
                    if vals[j]==z:
                        picked=z
                    else:
                        picked=min((j-1,j),key=lambda k:(abs(vals[k]-z),parity[k]))
                        picked=vals[picked]
                    assert 2*L*h<=picked<4*R*h
                    states[i]=picked
                assert all(x<y for x,y in zip(states,states[1:]))
                length+=1
        assert states==[2*x*(2*h) for x in marks]
    assert length==3*(n-1)*J
    return {'p':p,'J':J,'inputs':n,'length':length,'state_additions':n*length}

rows=[run(p,j) for p,j in [(6,1),(7,1),(7,32),(8,5),(9,4),(10,2),(11,2),(12,1)]]
assert rows[1]['length']==15 and rows[2]['length']==480
out={'status':'PASS','unit':'half of lower-binade spacing','cases':rows,
     'state_additions':sum(r['state_additions'] for r in rows)}
Path(__file__).with_name('verify_new_word.json').write_text(dumps(out,indent=2)+'\n')
print(dumps(out))
