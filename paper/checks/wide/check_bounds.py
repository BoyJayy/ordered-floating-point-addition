"""Verify final support, final deviation, and history over every edge of each test grid."""
from itertools import pairwise
from pathlib import Path
import json


def nearest(z, p):
    a = abs(z)
    step = 1 << max(0, a.bit_length()-p)
    q, r = divmod(a,step)
    k = q + (2*r > step or (2*r == step and q%2 == 1))
    return (-1 if z<0 else 1)*k*step


def inspect(p,K,cycles,kind):
    L,H,Q = 1 << (p-1),1 << (K-1),1 << K
    T = L*H
    a = ((1 << (2*(K//2)))-1)//3
    probes = [3*L*(1 << j)//2 for j in range(3,K-1)]
    X = list(range(probes[0],probes[-1]+1,Q))
    Y = X.copy()
    cumulative = peak = 0
    for t in range(cycles):
        b = T-H//2
        if kind == 'drift':
            if t%2: b = T
            ops = (a,a,-2*a,b,-b)
        else:
            ops = (a,a,-2*a,b,H//2,-T)
        assert sum(ops) == 0 and all(nearest(v,p)==v for v in ops)
        zero = 0
        for v in ops:
            Z = [y+v for y in Y]
            Y1 = [nearest(z,p) for z in Z]
            assert L <= Z[0] <= Z[-1] < 2*T
            assert L <= Y1[0] <= Y1[-1] < 2*T
            old_gaps = (r-l for l,r in pairwise(Y))
            new_gaps = (r-l for l,r in pairwise(Y1))
            cumulative += sum(abs(g1-g0) for g0,g1 in zip(old_gaps,new_gaps))
            Y = Y1
            zero = nearest(zero+v,p)
        assert zero == 0
        support = sum(r-l != Q for l,r in pairwise(Y))
        var = sum(abs(r-l-Q) for l,r in pairwise(Y))
        peak = max(peak,var)
        if kind == 'reset':
            assert X == Y and cumulative >= (t+1)*(K-5)*H
        else:
            assert all(Y[(x-X[0])//Q]-x == (1 if j%2 else -1)*(t+1)*H//2
                       for j,x in enumerate(probes,3))
            assert var >= (K-5)*(t+1)*H
            assert support >= ((K-4)//2)*((t+2)//2)
        assert var <= cumulative <= Q*(K-1)*len(ops)*(t+1)
    return {'K':K,'p':p,'cycles':cycles,'inputs':len(X),'mode':kind,
            'final_support':support,'final_variation':var,'history':cumulative,
            'operations':cycles*len(ops),'peak_end_of_cycle_variation':peak}


def main():
    cases = [inspect(p,k,r,'drift')
             for k in range(6,10) for p in (k,k+2,k+4)
             for r in sorted({1,1 << (p-k)})]
    cases.extend(inspect(k,k,r,'reset') for k in range(6,10) for r in (1,37))
    cases.append(inspect(12,8,8,'drift'))
    out = {'status':'PASS','cases':cases,
           'validated_additions_on_grid':sum(row['operations']*row['inputs'] for row in cases)}
    Path(__file__).with_name('checks.json').write_text(json.dumps(out,indent=2)+'\n')
    print(len(cases),out['validated_additions_on_grid'],cases[-1])


if __name__ == '__main__':
    main()
