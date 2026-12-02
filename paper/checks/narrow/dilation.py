"""Verify the constructed rank-preserving dilation using integer eighths."""
import json
from bisect import bisect_left
from functools import lru_cache


def rn(z,p):
    g=1 << max(0,abs(z).bit_length()-p)
    k,s=divmod(abs(z),g)
    return (-1 if z<0 else 1)*(k+(2*s>g or (2*s==g and k%2==1)))*g


@lru_cache(None)
def finite_oracle(p,k):
    # Includes lower neighbor and upper corridor boundary. Only for small k.
    L=1<<(p-1)
    return sorted({(4<<j)*s for j in range(k+2) for s in range(L,2*L)})


def lookup(z,p,k):
    vals=finite_oracle(p,k)
    j=bisect_left(vals,z)
    if vals[j]==z: return z
    a,b=vals[j-1:j+1]
    return (a if (a//(b-a))%2==0 else b) if z-a==b-z else (a if z-a<b-z else b)


def test(p,levels,mode):
    R=1<<p
    L=R//2
    K=levels+1
    X=list(range(8*(L+8),8*(3*R//4),32))
    Y=X.copy()
    m=0
    def step(a):
        nonlocal Y,m
        assert a==rn(a,p)
        Z=[x+a for x in Y]
        assert 8*L <= min(Z) and max(Z) < 8*L*(1<<K),(p,levels,min(Z),max(Z))
        Y=[rn(z,p) for z in Z]
        if K<=8:
            assert Y==[lookup(z,p,K) for z in Z]
        assert len(set(Y))==len(X)
        assert 8*L<=min(Y) and max(Y)<8*L*(1<<K)
        m+=1
    for t in range(levels):
        h=1<<t
        A=Y[0]
        if mode=="right_to_left":
            step(8*(R//4+8)*h)
            for cut in range(len(X)-1,0,-1):
                old=Y.copy()
                assert old[cut-1]==8*R*h and old[cut]>=8*(R+4)*h
                last=(cut==1)
                for a in (-8*h,-8*h,-8*h,8*(19 if last else 7)*h):
                    step(a)
                delta=8*(16 if last else 4)*h
                assert Y==[y+delta for y in old[:cut]]+[y+delta+32*h for y in old[cut:]]
            assert Y==[x<<(t+1) for x in X]
            continue
        for cut in range(1,len(X)):
            for _ in range(1 if mode in ("integer","integer_short") else 2):
                old=Y.copy()
                if mode in ("integer","integer_short"):
                    shift=8*R*h-Y[cut-1]
                    packet=(-8*h,-8*h,-8*h,24*h) if mode=="integer_short" else (-8*h,-8*h,-8*h,-8*h,32*h)
                    delta=32*h
                elif mode=="positive_exponents":
                    shift=8*R*h-Y[cut]
                    packet=(9*h,9*h,-18*h)
                    delta=16*h
                else:
                    shift=8*R*h-Y[cut]
                    packet=(9*h,-7*h,-2*h)
                    delta=16*h
                for a in (shift,*packet,-shift):
                    step(a)
                assert Y==old[:cut]+[y+delta for y in old[cut:]]
        step(A)
        assert Y==[x<<(t+1) for x in X]
    assert m==levels*((4 if mode=="right_to_left" else 6 if mode=="integer_short" else 7 if mode=="integer" else 10)*(len(X)-1)+1)
    return dict(mode=mode,p=p,K=K,levels=levels,rank=len(X),m=m,checked_state_updates=m*len(X),diameter_multiplier=1<<levels)


if __name__=='__main__':
    runs=[test(p,t,mode) for mode in ("right_to_left","integer_short","integer","positive_exponents","original") for p,t in ((6,1),(6,7),(7,4),(8,7),(9,5),(10,3),(7,32))]
    print(json.dumps(runs,indent=2))
