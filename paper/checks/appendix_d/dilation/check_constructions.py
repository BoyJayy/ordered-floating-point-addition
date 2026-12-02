"""Independent integer/bisection oracle for the words and residue potentials."""
from bisect import bisect_left
import json
from pathlib import Path


class Format:
    def __init__(self, p, k):
        self.p = p
        self.L = 1 << (p - 1)
        self.top = self.L << k
        self.den = self.L
        self.nodes = [(self.L*self.den) - self.den//2]
        for bit in range(k):
            width = 1 << bit
            self.nodes += [q*width*self.den for q in range(self.L, 2*self.L)]
        self.nodes.append(self.top*self.den)

    def nearest(self, value):
        i = bisect_left(self.nodes, value)
        left, right = self.nodes[i-1:i+1]
        dl, dr = value - left, right - value
        return left if dl < dr or (dl == dr and (left//(right-left)) % 2 == 0) else right

    def operand_ok(self, op):
        return op % (1 << max(0, abs(op).bit_length() - self.p)) == 0


def stage(p, k):
    L = 1 << (p-1)
    R = 2*L
    a, b = L + 8, 3*R//4 - 4
    d = b - a
    if k == 3:
        B = 2*R
        return [(B-b)*L] + [2*L+2]*(d//2-1) + [(2*a-B+3)*L]
    if k == 4:
        B = 4*R
        return [(B-b)*L] + [4*L+4]*(d//4) + [(2*a-B)*L]
    raise ValueError(k)


def verify(p, k, copies, word=None):
    f = Format(p, k + copies - 1)
    L = f.L
    xs = [x*L for x in range(L+8, 3*L//2, 4)]
    ys = xs[:]
    word = stage(p, k) if word is None else [x*L for x in word]
    for i in range(copies):
        for op in word:
            op <<= i
            assert f.operand_ok(op)
            zs = [y+op for y in ys]
            assert L*L <= zs[0] <= zs[-1] < f.top*L
            ys = [f.nearest(z) for z in zs]
            assert L*L <= ys[0] <= ys[-1] < f.top*L and len(set(ys)) == len(xs)
        assert ys == [x << (i+1) for x in xs]
    return dict(p=p, K=k+copies-1, n=len(xs), copies=copies,
                operations=len(word)*copies, individual_state_updates=len(word)*copies*len(xs))


def charge(p):
    f = Format(p, 3)
    phi = (0,5,2,0,4,1,0,3)
    lo = 8*f.L - 2
    hi = 8*f.top - 16
    ys = {z:f.nearest(z*(f.L//8))//f.L for z in range(lo,hi)}
    count, maximum = 0, -100
    for z, left in ys.items():
        for z2 in range(z,hi,8):
            g = (z2-z)//8
            gp = ys[z2]-left
            delta = gp-g
            assert delta != 3 or gp % 4 == 0
            assert delta != 4 or (g % 8 == 4 and gp % 8 == 0)
            q = 3*delta + phi[gp%8] - phi[g%8]
            assert q<=8
            maximum=max(maximum,q)
            count+=1
    return dict(p=p,pairs=count,maximum_charge=maximum)


def main():
    cases = [verify(p,k,1) for p in range(6,13) for k in (3,4)]
    cases += [verify(7,k,32) for k in (3,4)]
    witnesses = [verify(6,3,1,[90,-48]),
                 verify(7,3,1,[55,114,-121,126,14,-10,-117,130,-113])]
    check = dict(words=cases,known_witnesses=witnesses,
                 endpoint_geometry=[charge(p) for p in (6,7,8)])
    Path(__file__).with_name('arithmetic.json').write_text(json.dumps(check,indent=2)+'\n')
    print('PASS',sum(x['individual_state_updates'] for x in cases+witnesses),'state transitions;',
          sum(x['pairs'] for x in check['endpoint_geometry']),'endpoint pairs')

if __name__ == '__main__':
    main()
