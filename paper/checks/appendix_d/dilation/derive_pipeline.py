"""Fuse consecutive exact shifts between successive h=4 doubling stages."""
from check_constructions import Format, stage
import json
from pathlib import Path


def verify(p, copies):
    f = Format(p, copies+3)
    L = f.L
    xs = [x*L for x in range(L+8, 3*L//2, 4)]
    ys = xs[:]
    plain = stage(p, 4)
    word = plain[:]
    for i in range(1, copies):
        word[-1] += plain[0] << i
        word.extend(op << i for op in plain[1:])
    for op in word:
        assert f.operand_ok(op)
        zs = [y+op for y in ys]
        assert L*L <= zs[0] <= zs[-1] < f.top*L
        ys = [f.nearest(z) for z in zs]
        assert L*L <= ys[0] <= ys[-1] < f.top*L and len(set(ys)) == len(xs)
    assert ys == [x << copies for x in xs]
    assert len(word) == len(xs)*copies+1
    return dict(p=p,J=copies,K=copies+3,n=len(xs),operations=len(word))


if __name__ == '__main__':
    results = [verify(p,j) for p,j in [(6,2),(7,32),(8,17),(10,9),(12,3)]]
    Path(__file__).with_name('pipeline.json').write_text(json.dumps(results,indent=2)+'\n')
    print('PASS', results)
