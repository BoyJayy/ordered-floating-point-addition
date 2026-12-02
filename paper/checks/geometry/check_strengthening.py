"""Fresh checks using explicitly enumerated floating-point neighbours. Uses sixteenths."""
from bisect import bisect_left
from fractions import Fraction as F
from math import ceil
from pathlib import Path
import json
import random

S = 16


class Format:
    def __init__(self, p, K):
        self.R = R = 1 << p
        self.L = L = R//2
        self.p, self.K = p, K
        self.top = L << K
        self.v = [(L-1)*S, L*S-S//2]
        self.v += [i*S*(1<<j) for j in range(K) for i in range(L,R)]
        self.v += [self.top*S, (self.top+(1<<K))*S]
        self.n = R//16-2
        self.points = list(range(L+8,3*R//4,4))

    def nearest(self,z):
        """z in units of 1/16. Returns rank in corridor or negative/outside."""
        i=bisect_left(self.v,z)
        if i==len(self.v):
            return len(self.v)-2
        if not i:
            return -2
        dl,dr=z-self.v[i-1],self.v[i]-z
        lo=(dl<dr or (dl==dr and (i-1)%2==0))
        return (i-1 if lo else i)-2

    def spacing(self, z):
        return 1 << max(0, z.bit_length()-1-(self.L*S).bit_length()+1)


def windows(f):
    """All integer lattice samples in sixteenths, including both tied endpoints."""
    equal_example=None
    seen=[0,0,0]
    top=f.v[-2]
    # Exact maximum is a whole binade or is in its lower fringe. The open-window
    # lower endpoint is one tick above the limiting 3h/4 distance.
    for hi in range(f.L*S-S//4,top):
        rh=f.nearest(hi)
        if rh<0 or rh>=f.L*f.K:
            continue
        h=f.spacing(hi)*S
        lo=max(f.L*S-S//4,hi-3*h//4+1)
        assert rh-f.nearest(lo)<=1, (f.p,f.K,lo,hi)
        seen[0]+=1
        edge=hi-3*h//4
        if edge>=f.L*S-S//4:
            delta=rh-f.nearest(edge)
            assert delta<=2
            seen[1]+=1
            if delta==2:
                seen[2]+=1
                if equal_example is None:
                    equal_example=[str(F(edge,S)),str(F(hi,S)),h//S,
                                   [v//S for v in f.v[f.nearest(edge)+2:rh+3]]]
    # For ALL cases of possible real endpoint intervals use exact cell bounds,
    # which account for supremum when an endpoint is open. Choose the largest
    # possible surviving rank <= n; every smaller d follows by monotonicity.
    pairs=0
    sharp={}
    vals=[v//S for v in f.v[2:-2]]
    for i,u in enumerate(vals):
        for j in range(i+2,len(vals)):
            d=min(f.n,j-i+1)
            if d<3:
                continue
            v=vals[j]; delta=v-u
            a=vals[i+1]-u; b=v-vals[j-1]
            assert (a+b)*d<=3*delta
            if (a+b)*d==3*delta and d not in sharp:
                sharp[d]=[u,v,a,b,str(F(2*delta,2*delta-a-b))]
            pairs+=1
    return dict(p=f.p,K=f.K,windows=seen,all_endpoint_pairs=pairs,
                equality_witness=equal_example,sharp_by_rank=sharp)


def representable_in_sixteenths(p,a):
    v=abs(a)
    return not (v% (1<<max(0,v.bit_length()-p)))


def actual_paths(f):
    """Exhaust depth 2 over all operands in the stated 1/16 fixed-point set.
    Extremal supports and halo include all admissible such operands."""
    ops=[a for a in range(-f.top*S, f.top*S+1) if representable_in_sixteenths(f.p,a)]
    x0=tuple(v*S for v in f.points)
    states={x0:()}
    checked=rank_checked=0
    maxratio=F(0)
    witness=None
    depth_counts=[]
    for depth in range(2):
        nxt={}
        for X,word in states.items():
            D=X[-1]-X[0]
            for a in ops[bisect_left(ops,f.L*S-S//4-X[0]):bisect_left(ops,f.v[-2]-X[-1])]:
                hi=X[-1]+a
                Y=tuple(f.nearest(x+a) for x in X)
                if Y[-1] >= f.L*f.K or Y[0] < 0: continue
                Z=tuple(f.v[i+2] for i in Y)
                d=len(set(Z)); h=f.spacing(hi)*S
                if 4*D < 3*h: assert d<=2
                checked+=1
                if d>=3:
                    assert (2*d-3)*(Z[-1]-Z[0]) <= 2*d*D
                    rank_checked+=1
                    ratio=F(Z[-1]-Z[0],D)
                    if ratio>maxratio:
                        maxratio=ratio
                        witness={'word':[str(F(v,S)) for v in word+(a,)],'from':[str(F(v,S)) for v in X],
                                 'to':[str(F(v,S)) for v in Z],'distinct':d}
                if depth==0: nxt.setdefault(Z,word+(a,))
        states=nxt
        depth_counts.append(len(nxt) if depth==0 else None)
    return dict(p=f.p,K=f.K,depth=2,operands=len(ops),distinct_first_states=depth_counts[0],
                admissible_edges=checked,rank_at_least_three=rank_checked,
                greatest_observed_expansion=str(maxratio),example=witness)


def verify_wide_and_dilation():
    # Adversarial parameter boundaries and permutations of an independent
    # set of input markers. Neighbour-table lookup tests exact sums and states.
    wide=[]
    for p,K in [(6,6),(7,7),(8,6),(9,8),(10,7)]:
        f=Format(p,K)
        H=1<<(K-1); Q=2*H; T=f.L*H; r=1<<(p-K)
        a=((1<<(2*(K//2)))-1)//3
        marks=[3*f.L*(1<<j)//2 for j in range(3,K-1)]
        X=list(range(marks[0],marks[-1]+1,Q)); Y=list(X)
        for t in range(r):
            b=T if t%2 else T-H//2
            for z in (a,a,-2*a,b,-b):
                assert all(f.L<=y+z<f.top for y in Y)
                Y=[f.v[f.nearest((y+z)*S)+2]//S for y in Y]
        for j,x in enumerate(marks,3):
            assert Y[(x-X[0])//Q]==x+((-1)**(j+1))*r*H//2
        gaps=[b-a for a,b in zip(Y,Y[1:])]
        variation=sum(abs(g-Q) for g in gaps); supp=sum(g!=Q for g in gaps)
        assert variation >= (K-5)*r*H
        assert supp >= ((K-4)//2)*((r+1)//2)
        wide.append([p,K,r,len(X),variation,supp])
    dil=[]
    for p,J in [(6,1),(7,1),(7,9),(8,4),(9,5),(11,2)]:
        f=Format(p,J+1)
        Y=list(f.points)
        for ell in range(J):
            h=1<<ell
            word=[h*(f.R//4+8)]+[-h,-h,-h,7*h]*(f.n-2)+[-h,-h,-h,19*h]
            for z in word:
                assert all(f.L<=y+z<f.top for y in Y)
                Y=[f.v[f.nearest((y+z)*S)+2]//S for y in Y]
                assert len(set(Y))==len(Y)
            assert Y==[(1<<(ell+1))*x for x in f.points]
        dil.append([p,J,len(word)*J,len(Y)])
    return dict(wide=wide,dilation=dil)


if __name__=='__main__':
    result={'method':'Newly written nearest-neighbour oracle; all positive corridor ranks and adjoining neighbours; common sixteenths fixed-point test operand set.',
            'windows_and_envelopes':[windows(Format(p,k)) for p,k in [(6,2),(7,3),(8,7),(9,6)]],
            'paths':[actual_paths(Format(p,k)) for p,k in [(6,4),(7,3),(8,2)]],
            'witnesses':verify_wide_and_dilation()}
    Path(__file__).with_name('new_checks.json').write_text(json.dumps(result,indent=2)+'\n')
    print('pairs',sum(q['all_endpoint_pairs'] for q in result['windows_and_envelopes']),
          'windows',sum(q['windows'][0] for q in result['windows_and_envelopes']),
          'edges',sum(q['admissible_edges'] for q in result['paths']))
