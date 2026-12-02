"""Drop operand representability only. Check both ends of all fused words."""
from pathlib import Path
import json
from check_constructions import Format
from check_strict import strict_nearest


def verify(p,k):
    f=Format(p,k)
    L=f.L
    xs=[x*L for x in range(L+8,3*L//2,4)]
    a,b=xs[0]//L,xs[-1]//L
    d=b-a
    step=1<<(k-2)
    B=2*L*step
    incr=step*L+step
    # Fuse the exact alignment with the first biased increment. This removes
    # precisely the restriction used in the ordinary first-step lower bound.
    if k==2:
        word=[(B-b)*L+incr]+[incr]*(d-2)+[(2*a-B)*L+3*L//2]
    else:
        word=[(B-b)*L+incr]+[incr]*(d//step-1)+[(2*a-B)*L]
    assert not f.operand_ok(word[0])
    assert all(f.operand_ok(op) for op in word[1:])
    ys=xs[:]
    for op in word:
        zz=[y+op for y in ys]
        assert L*L<=zz[0] and zz[-1]<f.top*L
        ys=[strict_nearest(f,z) for z in zz]
        assert all(y is not None for y in ys) and len(set(ys))==len(xs)
    assert ys==[2*x for x in xs]
    assert len(word)=={2:d,3:2*len(xs)-1,4:len(xs)}[k]
    return dict(p=p,K=k,n=len(xs),operations=len(word),midpoints=0)


if __name__=='__main__':
    rows=[verify(p,k) for p in range(6,13) for k in (2,3,4)]
    Path(__file__).with_name('real_operands.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('PASS',len(rows),'real-operand words')
