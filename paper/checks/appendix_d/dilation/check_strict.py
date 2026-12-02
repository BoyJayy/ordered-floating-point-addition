"""Independent checks of the first/last charges, all-step certificates and upper words without midpoint contacts."""
from bisect import bisect_left
import json
from pathlib import Path
from check_constructions import Format, stage


def strict_nearest(f,z):
    i=bisect_left(f.nodes,z)
    lo, hi=f.nodes[i-1:i+1]
    if z-lo==hi-z:
        return None
    return lo if z-lo<hi-z else hi


def strict_word(p,k):
    f=Format(p,k)
    L=f.L
    xs=[x*L for x in range(L+8,3*L//2,4)]
    a,b=xs[0]//L,xs[-1]//L
    d=b-a
    if k==3:
        B=4*L
        word=[(B-b)*L]+[2*L+2]*(d//2)+[(2*a-B)*L]
    else:
        word=stage(p,4)
    ys=xs[:]
    for op in word:
        assert f.operand_ok(op)
        zs=[v+op for v in ys]
        assert L*L<=zs[0] and zs[-1]<f.top*L
        ys=[strict_nearest(f,z) for z in zs]
        assert all(y is not None for y in ys)
        assert len(set(ys))==len(xs)
    assert ys==[2*x for x in xs]
    assert len(word)==(2*len(xs) if k==3 else len(xs)+1)
    return dict(p=p,K=k,n=len(xs),operations=len(word),midpoints=0)


def strict_geometry(p,k):
    f=Format(p,k)
    L=f.L
    H=1<<(k-1)
    xs=list(range(L+8,3*L//2,4))
    U=H//2
    def potential_value(g):
        return U*((g+U-1)//U)
    lo,hi=8*L-2,8*f.top-4*H
    vals=[None]*hi
    for z8 in range(lo,hi):
        y=strict_nearest(f,z8*(L//8))
        if y is not None:
            vals[z8]=y//L
    cases=first=last=0
    maxcharge=-999
    for z8 in range(lo,hi):
        a=vals[z8]
        if a is None:
            continue
        for zz8 in range(z8,hi,8):
            b=vals[zz8]
            if b is None:
                continue
            g=(zz8-z8)//8
            gp=b-a
            charge=potential_value(gp)-potential_value(g)
            assert charge<=U
            cases+=1
            maxcharge=max(maxcharge,charge)
            if a==2*xs[0] and b==2*xs[-1]:
                assert charge<=0
                last+=1
        op=(z8-8*xs[0])*(L//8)
        if not f.operand_ok(op):
            continue
        idxes=[z8+8*(x-xs[0]) for x in xs]
        if idxes[-1]>=hi:
            continue
        yy=[vals[ix] for ix in idxes]
        if None not in yy and len(set(yy))==len(yy):
            assert yy[-1]-yy[0]==xs[-1]-xs[0]
            first+=1
    assert first and last and maxcharge==U
    return dict(p=p,K=k,all_strict_pairs=cases,valid_first_placements=first,
                last_endpoint_placements=last,max_charge=maxcharge)


if __name__=='__main__':
    result=dict(words=[strict_word(p,k) for p in range(6,13) for k in (3,4)],
                geometry=[strict_geometry(p,k) for p in (6,7) for k in (3,4)])
    Path(__file__).with_name('strict_geometry.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS',sum(row['all_strict_pairs'] for row in result['geometry']),'strict endpoint pairs')
