"""Integer payloads for the two cases of the image-size bound, on X*."""
from math import comb


def width(count):
    return (count-1).bit_length()


def subset_rank(vals):
    return sum(comb(v,j) for j,v in enumerate(vals,1))


def subset_decode(code, count, size):
    vals = [0]*count
    for j in range(count,0,-1):
        lo, hi = j-1,size
        while hi-lo>1:
            mid = (lo+hi)//2
            if comb(mid,j) <= code:
                lo = mid
            else:
                hi = mid
        vals[j-1] = lo
        code -= comb(lo,j)
        size = lo
    assert code == 0
    return vals


def alphabet(p,k,m,d):
    if d <= 3:
        return k
    R = 1 << p
    # ceil(log2(8R/d)) and ceil(12m/d), plus both boundary binades.
    return min(k,width((8*R+d-1)//d)+(12*m+d-1)//d+2)


def fp_rank(y,L):
    j = y.bit_length()-L.bit_length()
    return j*L+(y >> j)-L


def from_rank(i,L):
    j,frac = divmod(i,L)
    return (L+frac) << j


class Writer:
    def __init__(self):
        self.code = self.size = 0

    def put(self,value,count):
        assert 0 <= value < count
        self.code |= value << self.size
        self.size += width(count)


class Reader:
    def __init__(self,code):
        self.code = code

    def get(self,count):
        w = width(count)
        value = self.code % (1 << w)
        self.code >>= w
        assert value < count
        return value


def encode(p,k,m,Y,pieces):
    R,L,n = 1<<p,1<<(p-1),len(Y)
    starts = ([i for i in range(1,n) if Y[i] != Y[i-1]] if pieces is None
              else [l for l,r,h in pieces if l])
    q = 1+len(starts)
    limit = min(n,3*m+3)
    w = Writer()
    w.put(int(pieces is None),2)
    w.put(q-1,limit)
    w.put(subset_rank([i-1 for i in starts]),comb(n-1,q-1))
    anchors = [Y[i] for i in [0]+starts]
    if pieces is None:
        size = alphabet(p,k,m,q)*L
        ranks = [fp_rank(y,L) for y in anchors]
        assert ranks[-1] < size
        w.put(subset_rank(ranks),comb(size,q))
    else:
        w.put(fp_rank(anchors[0],L),k*L)
        span = [y-anchors[0]+j for j,y in enumerate(anchors[1:])]
        w.put(subset_rank(span),comb(R+q-1,q-1))
        emax = max(1,(max(1,(R-1)//(2*m))).bit_length()-1)
        for (l,r,h),base in zip(pieces,anchors):
            w.put(h.bit_length()-2,emax)
            T = min(h//2,r-l)
            for j in (1,2):
                cut = next((i for i in range(T) if Y[l+i] >= base+j*h),T)
                w.put(cut,T+1)
    return w.code,w.size


def decode(p,k,m,code):
    R,L,n = 1<<p,1<<(p-1),(1<<p)//16-2
    rd = Reader(code)
    constant = rd.get(2)
    q = 1+rd.get(min(n,3*m+3))
    cuts = subset_decode(rd.get(comb(n-1,q-1)),q-1,n-1)
    ends = [0]+[i+1 for i in cuts]+[n]
    Y = []
    if constant:
        size = alphabet(p,k,m,q)*L
        ranks = subset_decode(rd.get(comb(size,q)),q,size)
        for rank,l,r in zip(ranks,ends,ends[1:]):
            Y.extend([from_rank(rank,L)]*(r-l))
    else:
        base = from_rank(rd.get(k*L),L)
        vals = subset_decode(rd.get(comb(R+q-1,q-1)),q-1,R+q-1)
        anchors = [base]+[base+v-j for j,v in enumerate(vals)]
        emax = max(1,(max(1,(R-1)//(2*m))).bit_length()-1)
        for anchor,l,r in zip(anchors,ends,ends[1:]):
            h = 1 << (1+rd.get(emax))
            P = h//2
            T = min(P,r-l)
            a,b = rd.get(T+1),rd.get(T+1)
            for i in range(r-l):
                z,v = divmod(i,P)
                Y.append(anchor+h*(2*z+int(v>=a)+int(v>=b)))
    assert rd.code == 0
    return Y
