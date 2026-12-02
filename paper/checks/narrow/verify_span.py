"""Independent ordered rounding oracle in integer eighths; no production imports."""
from bisect import bisect_left
from collections import Counter
from random import Random
import json


def oracle(p, k):
    # The lower neighbor of L and the representable upper boundary are included.
    r = 2**p
    lo = r//2
    hi = lo * (2**k)
    values = sorted({(4 << j) * s for j in range(k+2) for s in range(lo, r)})
    ranks = {v:i for i,v in enumerate(values)}
    lower_cell = 8*lo-2
    stop = 8*hi - 4*(2**(k-1))

    def nearest(z):
        j = bisect_left(values, z)
        if values[j] == z:
            return values[j]
        a,b=values[j-1:j+1]
        if z-a==b-z:
            return a if (a//(b-a))%2==0 else b
        return a if z-a < b-z else b

    def spacing(z):
        # Compute only the local lattice selection. The rounding above enumerates floats.
        return 1 << max(0,z.bit_length()-(8*lo).bit_length())

    by_z = {z:nearest(z) for z in range(lower_cell,stop)}
    return lo,hi,ranks,by_z,spacing


def windows(p,k):
    lo,hi,ranks,ys,hfun = oracle(p,k)
    first=min(ys)
    seen=Counter()
    first_three = None
    for end,y in ys.items():
        h=hfun(end)
        for numerator,denominator,label in [(1,2,"half"),(3,4,"three_quarters")]:
            # Maximal eighth-integer span strictly below threshold; monotonicity
            # reduces ALL shorter windows with this right endpoint to this one.
            max_d=(8*numerator*h-1)//denominator
            start=max(first,end-max_d)
            distinct=ranks[y]-ranks[ys[start]]+1
            assert distinct<=2,(p,k,start,end,h,distinct,label)
            seen[label]+=end-start+1
        # Testing the stronger non-strict formulation exposes a tie at the lower midpoint.
        start=max(first,end-6*h)
        if ranks[y]-ranks[ys[start]]+1>=3 and first_three is None:
            first_three=dict(start_eighths=start,end_eighths=end,
                             h=h,outputs_eighths=sorted({ys[z] for z in range(start,end+1)}))
    for v in ranks:
        if 8*lo<=v<8*hi:
            for delta in (-1,0,1):
                assert ys[v+delta]==v
                seen["tiny_replacement"]+=1
    return seen, first_three


def all_short_paths(p,k,depth):
    """Exhaustive with respect to this stated finite operand alphabet."""
    lo,hi,ranks,ys,hfun=oracle(p,k)
    r=2*lo
    # Signed quarter integer test alphabet. Representability uses packed significand.
    # Add +/-1/8 to exercise the tiny-zero class.
    def representable(a):
        n=abs(a)
        return not n or (n>>(n.bit_length()-p)<<(n.bit_length()-p)==n if n.bit_length()>p else True)
    words=[a for a in range(-8*hi,8*hi+1,2) if representable(a)]
    words+= [-1,1]
    initial=tuple(range(8*(lo+8),8*(3*r//4),32))
    current={(initial, False)}
    seen=Counter()
    first=min(ys); stop=max(ys)+1
    for t in range(1,depth+1):
        nxt=set()
        for states,has_collapsed in current:
            d=states[-1]-states[0]
            for a in words:
                if not first<=states[0]+a or states[-1]+a>=stop:
                    continue
                h8=8*hfun(states[-1]+a)
                out=tuple(ys[s+a] for s in states)
                rcount=len(set(out))
                if rcount>=4:
                    assert (rcount-3)*h8 <= 2*d
                    seen["local_cardinality_r_ge_4"]+=1
                collapse=has_collapsed or h8>2*d
                if collapse: assert len(set(out))<=2
                if not collapse:
                    assert out[-1]-out[0] <= 3**t*(initial[-1]-initial[0])
                    assert abs(a) <= 8*r*r*3**t
                if abs(a)<2: assert out==states
                seen["transitions"]+=1
                seen["after_or_at_collapse" if collapse else "before_collapse"]+=1
                nxt.add((out,collapse))
        seen[f"states_at_{t}"]=len(nxt)
        current=nxt
    return dict(seen)


def long_paths():
    rng=Random(121141)
    counts=Counter()
    for p,k in ((7,4),(7,7),(8,5),(8,8)):
        lo,hi,ranks,ys,hfun=oracle(p,k)
        r_base=2*lo
        first=min(ys)
        stop=max(ys)+1
        words=[]
        for a in range(-8*hi,8*hi+1,2):
            n=abs(a)
            shift=max(0,n.bit_length()-p)
            if (n>>shift)<<shift == n: words.append(a)
        words=sorted(set(words+[-1,1]))
        initial=tuple(range(8*(lo+8),8*(3*r_base//4),32))
        for j in range(360):
            states=initial
            depth=rng.randint(3,64)
            observed=[]
            for _ in range(depth):
                lower, upper=first-states[0],stop-states[-1]
                # Mix small steps with occasional visits to high exponent ranges.
                if rng.randrange(7-j%6):
                    lower=max(lower,-8*r_base//8)
                    upper=min(upper,8*r_base//8+1)
                a=words[rng.randrange(bisect_left(words,lower),bisect_left(words,upper))]
                h8=8*hfun(states[-1]+a)
                before=states[-1]-states[0]
                states=tuple(ys[y+a] for y in states)
                observed.append((before,h8,states[-1]-states[0],len(set(states))))
            final_r=len(set(states))
            counts["paths"]+=1
            if final_r<4:
                counts["terminal_r_below_four"]+=1
                continue
            counts["terminal_r_at_least_four"]+=1
            a=final_r-3
            b=final_r-1
            d0=initial[-1]-initial[0]
            for t,(d,hspan,after,local_r) in enumerate(observed,1):
                assert local_r>=final_r and a*hspan<=2*d
                assert after*a**t<=d0*b**t and hspan*a**t<=2*d0*b**(t-1)
                counts["terminal_rank_prefix_checks"]+=1
            log_ceiling=( (r_base+final_r-1)//final_r - 1).bit_length()
            ceiling=r_base*(4+log_ceiling+12*((depth+final_r-1)//final_r))
            assert ranks[states[-1]]-ranks[8*lo]+1<=ceiling
    return dict(counts)


def main():
    totals=Counter()
    examples=[]
    for p in (4,5,6,7,8):
        for k in (2,3,4,5,6):
            counts, example=windows(p,k)
            totals.update(counts)
            if p==6 and k==4: examples.append(example)
    paths=[dict(p=p,K=k,depth=2,counts=all_short_paths(p,k,2)) for p,k in ((6,3),(7,3),(7,7))]
    print(json.dumps(dict(units="1/8",windows=dict(totals),equality_witness=examples,short_paths=paths,long_paths=long_paths()),indent=2))


if __name__=="__main__":
    main()
