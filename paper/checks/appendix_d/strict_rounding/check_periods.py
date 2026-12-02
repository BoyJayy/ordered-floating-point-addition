"""Dyadic lattices, strict growth and explicit paths, using neighbour lookup."""
from bisect import bisect_left
from math import gcd
from random import Random
from pathlib import Path
import json

T=32
def domain(p,k):
    lo=1<<(p-1)
    return [T*lo-T//2]+[T*(j<<b) for b in range(k) for j in range(lo,2*lo)]+[T*(lo<<k)]

def strict(z,nodes):
    j=bisect_left(nodes,z)
    if nodes[j]==z:
        return z
    lower,upper=nodes[j-1:j+1]
    d1,d2=z-lower,upper-z
    return None if d1==d2 else (lower if d1<d2 else upper)

def check(p,k):
    r=1<<p; H=1<<(k-1); h=H//2; lo=r//2; top=lo<<k
    nodes=domain(p,k)
    def cell(phase):
        pairs=[(x*T+phase, strict(x*T+phase,nodes)) for x in range(lo,top)]
        return [(z,y//T) for z,y in pairs if y is not None and y<top*T]
    pairs=0; peak=0; charge=0
    rng=Random(100*p+k)
    for offset in (0,T//4,T//2,3*T//4):
        cells=cell(offset)
        if p==6 and k<=4:
            ids=((i,j) for i in range(len(cells)) for j in range(i,len(cells)))
        else:
            ids=(sorted((rng.randrange(len(cells)),rng.randrange(len(cells)))) for _ in range(5000))
        for i,j in ids:
            u,a=cells[i]; v,b=cells[j]; g=(v-u)//T; new=b-a
            crossings=sum(u<T*(lo<<bit)<v for bit in range(1,k))
            stepcost=abs(new-g)+gcd(g,H)-gcd(new,H)
            tick=(new+h-1)//h-(g+h-1)//h
            assert stepcost<=crossings*H and tick<=1,(p,k,u,v,g,new)
            charge=max(charge,stepcost);peak=max(peak,tick);pairs+=1
    # Denser grid cannot in general replace the strict spacing H.
    boundary=lo*H
    input_grid=range(3*boundary//4,boundary,h)
    op=boundary*T//4+h*T//2
    assert op% (1<<max(0,op.bit_length()-p))==0
    outs=[strict(x*T+op,nodes) for x in input_grid]
    assert all(y is not None for y in outs)
    assert all((b-a)//T in (0,H) for a,b in zip(outs,outs[1:]))
    return dict(p=p,K=k,tested_endpoint_pairs=pairs,max_ceiling_increment=peak,
                largest_observed_charge=charge,denser_grid_exceptional_gaps=len(outs)-1)

def wave(p,k):
    r=1<<p; lo=r//2; h=1<<(k-2)
    a=lo+8;b=3*r//4-4;D=b-a; nodes=domain(p,k)
    boundary=r*h
    word=[(boundary-b)*T]+[33*h]*(D//h)+[(2*a-boundary)*T]
    for op in word:
        assert op % (1<<max(0,abs(op).bit_length()-p))==0
    count=0
    for x in range(a,b+1,4):
        y=x*T
        for op in word:
            z=y+op;y=strict(z,nodes)
            assert y is not None and lo*T<=min(z,y)<=max(z,y)<T*(lo<<k)
            count+=1
        assert y==2*x*T
    return dict(p=p,K=k,n=D//4+1,length=len(word),marker_steps=count)
if __name__=='__main__':
    data=dict(geometry=[check(p,k) for p,k in [(6,2),(6,3),(6,4),(7,5),(8,6),(8,8),(9,7)]],
              waves=[wave(p,k) for p in range(6,13) for k in (3,4)])
    Path(__file__).with_name('period_results.json').write_text(json.dumps(data,indent=2)+'\n')
    print('PASS',sum(x['tested_endpoint_pairs'] for x in data['geometry']),'pairs;',sum(x['marker_steps'] for x in data['waves']),'strict wave steps')
