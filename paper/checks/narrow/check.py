"""Check the two compression arguments on binary formats. Fixed-point units are eighths."""
import json
from collections import Counter
from itertools import product
from pathlib import Path
from random import Random
from enumerative import encode, decode


def rounded(z, p):
    a = abs(z)
    u = 1 << max(0, a.bit_length() - p)
    q, r = divmod(a, u)
    up = 2*r > u or (2*r == u and q % 2 == 1)
    return (q + int(up)) * u * (-1 if z < 0 else 1)


def evaluate(p, k, block, counts):
    R = 1 << p
    X = tuple(range(8*(R//2+8), 8*(3*R//4), 32))
    lower, upper = 8*(R//2), 8*(R//2)*(1 << k)
    m, n = len(block), len(X)
    Y = list(X)
    pieces = [(0, n, 2)]
    first_coarse = severe = None
    for t, a in enumerate(block):
        assert rounded(a,p) == a
        Z = [y+a for y in Y]
        N = [rounded(z,p) for z in Z]
        if N[0] < lower or N[-1] >= upper:
            counts['rejected_prefixes'] += 1
            return
        D = Y[-1] - Y[0]
        # The lowest rounding regime includes the fringe down to L-1/4.
        levels = [1 << max(0, z.bit_length()-1-(p+2)) for z in Z]
        h = levels[-1]
        assert N[-1]-N[0] <= D+8*h
        if first_coarse is None:
            assert D*4 < 8*3*R and levels[0]*2 >= h
            if 2*m*h >= R:
                first_coarse = t
                assert len(set(N)) <= 3*m+3
            else:
                cuts = [i for i in range(1,n) if levels[i] != levels[i-1]]
                assert len(cuts) <= 1
                next_pieces = []
                for l, r, old_h in pieces:
                    boundaries = [l]+[i for i in cuts if l < i < r]+[r]
                    for left,right in zip(boundaries,boundaries[1:]):
                        next_pieces.append((left,right,max(old_h,levels[left])))
                pieces = next_pieces
        if severe is None:
            if 8*h > 2*D:
                severe = t
                assert len(set(N)) <= 3
            else:
                assert N[-1]-N[0] <= 3*D
                assert abs(a) <= 8*4*R**2*3**t
        if Z[0] < lower:
            counts['lower_fringe_steps'] += 1
        if min(Z) <= 2*lower <= max(Z):
            counts['steps_touching_first_boundary'] += 1
        Y = N
    if severe is not None:
        assert len(set(Y)) <= 3
        counts['severe_branch'] += 1
    else:
        # Independent decoder receives just the retained operands, then the query.
        for x,out in zip(X,Y):
            for a in block:
                x = rounded(x+(a if abs(a) >= 2 else 0), p)
            assert x == out
        counts['bounded_operand_branch'] += 1
    if first_coarse is None:
        assert len(pieces) <= m+1
        for l, r, h in pieces:
            base, period = Y[l], h//2
            end = min(period,r-l)
            cuts = [next((i for i in range(end) if Y[l+i] >= base+8*h*j),end)
                    for j in (1,2)]
            for i in range(r-l):
                q, v = divmod(i,period)
                assert Y[l+i] == base+8*h*(2*q+sum(v >= z for z in cuts))
        counts['staircase_branch'] += 1
    else:
        records = [(i,out) for i,out in enumerate(Y) if not i or out != Y[i-1]]
        assert len(records) <= min(n,3*m+3)
        if len(records) >= 4:
            counts['constant_branch_with_at_least_four_values'] += 1
        for i in range(n):
            assert next(out for start,out in reversed(records) if start <= i) == Y[i]
        counts['constant_branch'] += 1
    assert all(y%8 == 0 for y in Y)
    expected = [y//8 for y in Y]
    payload,used = encode(p,k,m,expected,pieces if first_coarse is None else None)
    assert payload.bit_length() <= used
    assert decode(p,k,m,payload) == expected
    counts['enumerative_round_trips'] += 1
    counts['valid_blocks'] += 1
    counts['decoded_queries'] += n


def main():
    counts = Counter()
    # Exhaustive over this stated alphabet, with representability enforced first.
    for p,k,m in [(6,2,3),(6,5,3),(7,3,3),(7,8,2),(8,4,2)]:
        R = 1 << p
        limits = [0,1,2,4,8,16,8*(R//4),8*(R//2-1),8*R,
                  8*(R+2),8*R*(1 << (k-2))]
        vals = sorted({s*y for y in limits for s in (-1,1) if rounded(y,p) == y})
        for block in product(vals,repeat=m):
            evaluate(p,k,block,counts)
    rng = Random(568013)
    for _ in range(2600):
        p = rng.randint(6,11)
        k = rng.choice((2,3,5,8,12,24,100,1024))
        m = rng.randint(1,16)
        R = 1 << p
        block = []
        while len(block) < m:
            if rng.randrange(4) == 0 and len(block)+2 <= m:
                lift = (8*R) << rng.randrange(k-1)
                block.extend([lift,-lift])
            else:
                block.append(rounded(rng.randrange(-8*R//16,8*R//8),p))
        evaluate(p,k,block,counts)
    for p in range(6,13):
        # Start the first query exactly at the bottom after one step, then hit L-1/4.
        evaluate(p,8,[-64,-2,1,0],counts)
    long_cases = 0
    for p in (7,8,10):
        R = 1 << p
        for k in (3,12,1024):
            for m in (R,2*R+1,5*R):
                # Exact cancelling pairs, one-binade excursion, or a final large lift.
                for pair,tail in [((8,-8),0),((8*(R//2),-8*(R//2)),0),
                                  ((8,-8),(8*R) << (k-2))]:
                    ops = (list(pair)*((m-1)//2))
                    ops += [0]*(m-len(ops)-1)+[tail]
                    before = counts['valid_blocks']
                    evaluate(p,k,ops,counts)
                    assert counts['valid_blocks'] == before+1
                    long_cases += 1
    assert all(counts[k] > 0 for k in ('lower_fringe_steps','severe_branch',
               'bounded_operand_branch','staircase_branch','constant_branch'))
    settings = {'unit':'1/8 lower-binade ulp', 'seed':568013,
                'random_blocks_attempted':2600,'extra_long_blocks':long_cases,'max_K':1024,
                'exhaustive_sets':'Cartesian products of the signed alphabets in main()'}
    data = {'status':'PASS','settings':settings,'counts':dict(sorted(counts.items()))}
    Path(__file__).with_name('checks.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(data['counts'],sort_keys=True))


if __name__ == '__main__':
    main()
