"""Reproduce the strict-rounding checks in integer ticks (1/32). Python 3.10+."""
from bisect import bisect_left, bisect_right
from itertools import combinations, permutations
from pathlib import Path
import json
import random
import struct

S = 32


def neighbors(z, p):
    """Two enclosing binary floats in tick units, or one if z is exact."""
    a = abs(z)
    step = 1 << max(0, a.bit_length() - p)
    lo = a - a % step
    hi = lo if a == lo else lo + step
    return (lo, hi) if z >= 0 else (-hi, -lo)


def rnd(z, p):
    lo, hi = neighbors(z, p)
    if lo == hi:
        return lo, False
    dl, dh = z-lo, hi-z
    return (lo if dl < dh or (dl == dh and (lo//(hi-lo))%2 == 0) else hi), dl == dh


def exact(z, p):
    return neighbors(z, p) == (z, z)


def grid(p):
    r = 1 << p
    return list(range(r//2+8, 3*r//4, 4))


def paint(p, thresholds):
    r = 1 << p
    b = r//4-4
    prev = 0
    ops = []
    for j, t in enumerate(thresholds):
        d = j % 2
        q = r+1+d-t
        e = S//4 if d == 0 else -S//4
        ops.extend([(b-prev)*S+e, (q-b)*S-e])
        prev = q
    return ops + [-prev*S] if ops else []


def fixed_multiset(p, order):
    k = len(order)
    r = 1 << p
    ops, cuts = [], []
    for j,i in enumerate(order):
        s = 3*r//16+4*i
        t = 15*r//16+4*k*(j+1)
        d = j%2
        rad = (r+1+d-t)*S + (S//16 if d else -S//16)
        ops.extend([s*S,rad,-rad,-s*S])
        cuts.append(t-s)
    return ops,cuts


def replay(p, marks, ops, target, zero=True):
    r = 1 << p
    assert all(exact(a,p) for a in ops)
    if zero:
        assert sum(ops) == 0
    steps = 0
    for x in ([0] if zero else []) + marks:
        y = x*S
        for a in ops:
            z = y+a
            y, tie = rnd(z,p)
            assert not tie, (p, x, a, z)
            if x:
                assert r*S//2 <= min(z,y) <= max(z,y) < 2*r*S
            steps += 1
        assert y == (target(x) if x else 0)*S, (p,x,ops,y)
    return steps


def paint_cases():
    gen = random.Random(20261201)
    out = []
    for p in (6,7,8,9,10,12):
        marks = grid(p)
        if p <= 8:
            subsets = (q for k in range(len(marks)+1) for q in combinations(marks,k))
        else:
            subsets = [[], marks, marks[1::2], marks[::2]] + [
                sorted(gen.sample(marks, gen.randrange(min(18,len(marks))+1))) for _ in range(120)]
        families = steps = 0
        for q in subsets:
            ops = paint(p,q)
            assert not q or len(ops) == 2*len(q)+1
            steps += replay(p, marks, ops, lambda x: x-bisect_right(q,x)%2)
            families += 1
        out.append(dict(p=p, markers=len(marks), blocks=families, strict_steps_including_zero=steps))
    return out


def permutation_cases():
    out = []
    for k in range(1,8):
        p = (256*k*k-1).bit_length()
        A = 3*(1<<p)//4
        marks = [A+4*i for i in range(1,k*k+1)]
        bag = None
        seen = set()
        steps = 0
        for order in permutations(range(k)):
            ops, cuts = fixed_multiset(p, order)
            if bag is None:
                bag = sorted(ops)
            assert len(set(ops)) == 4*k and sorted(ops) == bag
            steps += replay(p,marks,ops,lambda x: x-bisect_right(cuts,x)%2)
            c = tuple(cuts)
            assert c not in seen
            seen.add(c)
        out.append(dict(k=k,p=p,orders=len(seen),strict_steps_including_zero=steps))
    return out


def dilation_word(p):
    r = 1 << p
    a,b = r//2+8, 3*r//4-4
    return [(r-b)*S] + [33]*(b-a-1) + [35*S//2]


def dilation_cases():
    results = []
    for p in range(6,13):
        r = 1 << p
        a,b = r//2+8,3*r//4-4
        ops = dilation_word(p)
        assert len(ops) == b-a+1
        steps = replay(p,list(range(a,b+1)),ops,lambda x:2*x,zero=False)
        # With unrepresentable real constants, merge alignment and first drift.
        # Every rounded output, including at the first step, is still unambiguous.
        bad = [(r-b)*S+33]+ops[2:]
        assert not exact(bad[0],p)
        for x in range(a,b+1):
            y = x*S
            for op in bad:
                y,t = rnd(y+op,p)
                assert not t
            assert y == 2*x*S
        results.append(dict(p=p,diameter=b-a,length=len(ops),all_integer_input_steps=steps,
                            unrepresentable_first_operand_ticks=bad[0],real_operand_length=len(bad)))
    return results


def geometry():
    records = []
    # Enumerate ordered exact endpoint pairs with a common fractional part.
    # All real cells are represented: for integer gaps the only internal
    # rounding breakpoints in the offset modulo one are 0 and 1/2.
    for p in (6,7,8):
        r = 1<<p
        num = cross = 0
        peak = -99
        example = None
        for frac in [0,S//4,S//2,3*S//4]:
            endpoints = []
            for v in range(r//2,2*r):
                z=v*S+frac
                y,t=rnd(z,p)
                if not t and r*S//2<=y<2*r*S:
                    endpoints.append((z,y//S))
            for i,(l,u) in enumerate(endpoints):
                for h,v in endpoints[i:]:
                    g=(h-l)//S
                    gp=v-u
                    crosses=l<r*S<h
                    charge=abs(gp-g)+(gp%2)-(g%2)
                    assert charge<=(2 if crosses else 0)
                    assert abs(gp-g)<=1
                    if charge>peak:
                        peak=charge
                        example=[l,h,g,gp]
                    num+=1
                    cross+=crosses
        records.append(dict(p=p,pairs=num,strict_crossings=cross,maximum_charge=peak,example_ticks=example))
    return records


def pairs():
    out=[]
    for p in (6,7,8):
        r=1<<p
        marks=grid(p)
        admissible=0
        for a in range((r//2-marks[0])*S,(2*r-marks[-1])*S):
            if not exact(a,p):
                continue
            ys=[]
            for x in marks:
                z=x*S+a
                y,t=rnd(z,p)
                z2=y-a
                f,t2=rnd(z2,p)
                if t or t2 or not (r*S//2<=min(z,y,z2,f)<=max(z,y,z2,f)<2*r*S):
                    break
                ys.append(f)
            else:
                admissible += 1
                assert ys == [x*S for x in marks]
        out.append(dict(p=p,admissible_pair_words_on_tick_grid=admissible))
    return out


def native_checks():
    # Binary16/32 values embedded exactly into binary64 for these examples.
    # For p=53 the addition itself is a binary64 addition.
    out=[]
    for p,code in [(11,'e'),(24,'f'),(53,'d')]:
        r=1<<p
        start,end=r//2+8,3*r//4-4
        marks=sorted({start,start+4,start+8,end-4,end,start+4*((end-start)//8)})
        sets=[marks, marks[::2], [start], [end]]
        cases=[]
        for q in sets:
            cases.append((marks,paint(p,q),q))
        k=min(3,int((r//256)**0.5))
        for order in permutations(range(k)):
            ops,cuts=fixed_multiset(p,order)
            cases.append(([3*r//4+4*i for i in range(1,k*k+1)],ops,cuts))
        for m,ops,q in cases:
            for x in [0]+m:
                y=float(x)
                for op in ops:
                    a=op/S
                    assert struct.unpack(code,struct.pack(code,a))[0]==a
                    y=struct.unpack(code,struct.pack(code,y+a))[0]
                assert y==(x-bisect_right(q,x)%2 if x else 0)
        out.append(dict(p=p,library_format=code,blocks=len(cases),outputs=sum(len(m)+1 for m,_,_ in cases)))
    return out


if __name__ == '__main__':
    data={}
    for fn in (dilation_cases,geometry,pairs,paint_cases,permutation_cases,native_checks):
        data[fn.__name__]=fn()
        print('PASS',fn.__name__,flush=True)
    Path(__file__).with_name('results.json').write_text(json.dumps(data,indent=2)+'\n')
