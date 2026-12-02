"""Translate the six-point front directly into the first cut of the last stage."""
from check_constructions import Format, stage
import json
from pathlib import Path


def run(copies):
    p=7
    f=Format(p,copies+1)
    L=f.L
    early_stages=copies-2
    assert early_stages>=1
    bulk=stage(p,4)
    word=bulk[:]
    for i in range(1,early_stages):
        word[-1]+=bulk[0]<<i
        word.extend(op<<i for op in bulk[1:])
    # The frontier is now (256+4j)*2^(J-2) if the last exact shift is omitted.
    word.pop()
    bridge=[-79,-48,112,-80,112,-16,-1000,1040,-272]  # eighths
    word.extend((num*L//8)<<early_stages for num in bridge)
    # Old two-binade algorithm C.7 in the final scaled grid. Skip its first
    # operand: the bridge already reaches the corresponding rounded values.
    late=[]
    for c in range(4,-1,-1):
        u=39 if c==4 else -(4*c+1)
        late.extend([u*L,4*c*L+3*L//2,(1 if c else 17)*L])
    word.extend(op<<(copies-1) for op in late[1:])
    xs=[(72+4*j)*L for j in range(6)]
    ys=xs[:]
    for t,op in enumerate(word,1):
        assert f.operand_ok(op)
        z=[v+op for v in ys]
        assert L*L<=z[0] and z[-1]<f.top*L
        ys=[f.nearest(v) for v in z]
        assert L*L<=ys[0] and ys[-1]<f.top*L and len(set(ys))==6
        if t==6*early_stages:
            assert ys==[((256+4*j)*L)<<early_stages for j in range(6)]
        if t==6*early_stages+len(bridge):
            assert ys==[(v*L)<<early_stages for v in [222,230,238,246,254,264]]
    assert ys==[v<<copies for v in xs]
    assert len(word)==6*copies+11
    return dict(p=p,J=copies,K=copies+1,n=6,operations=len(word),final=[s//L for s in ys],
                maximum_length_is_not_a_minimum=True)


if __name__=='__main__':
    results=[run(j) for j in (3,4,8,32,64)]
    Path(__file__).with_name('tight_corridor.json').write_text(json.dumps(results,indent=2)+'\n')
    print('PASS',[(r['J'],r['operations']) for r in results])
