"""Check the 3(n-1)-operation exact dilation, its stage invariant, and the two-binade lower certificate."""
from bisect import bisect_left
from pathlib import Path
import json
from check_strengthening import Format, S


def stage_half_operands(R,c,n):
    return (R//2+14 if c==n-2 else -2*(4*c+1),
            8*c+3, 34 if c==0 else 2)


def simulate(p,J):
    fmt=Format(p,J+1)
    n,R,X=fmt.n,fmt.R,fmt.points
    Y=X.copy(); count=0
    for ell in range(J):
        h=1 << ell
        for c in range(n-2,-1,-1):
            for i,half_op in enumerate(stage_half_operands(R,c,n)):
                a_ticks=half_op*h*(S//2)
                s=1<<max(0,abs(a_ticks).bit_length()-p)
                assert not a_ticks%s
                pre=[y*S+a_ticks for y in Y]
                idx=[fmt.nearest(z) for z in pre]
                assert max(idx)<fmt.L*fmt.K and min(idx)>=0
                assert min(pre)>=h*fmt.L*S and max(pre)<2*h*R*S
                Y=[fmt.v[k+2]//S for k in idx]
                assert min(Y)>=h*fmt.L and max(Y)<2*h*R and len(set(Y))==n
                for j,y in enumerate(Y):
                    t=j-c-1
                    if i==0:
                        expected=R-1+4*(j-c) if j<=c else R+4+8*t
                    elif i==1:
                        expected=R+4*j if j<=c else R+4*c+6+8*t
                    else:
                        expected=(R+4*j if j<=c else R+4*c+8+8*t)+(16 if c==0 else 0)
                    assert y==h*expected,(p,ell,c,i,j,y,expected)
                count+=1
        assert Y==[2*h*x for x in X]
    assert count==J*3*(n-1)
    return {'precision':p,'J':J,'K':J+1,'inputs':n,'operations':count,
            'individual_rounded_values_and_exact_pre_round_checks':count*n,
            'diameter_ratio':(Y[-1]-Y[0])//(X[-1]-X[0]),
            'first_last_result':[Y[0],Y[-1]]}


def local_potential(p):
    """Exact 1/16 sampling includes all tie points and open-cell branches for integer gaps.
    Checking rounding and the strongest signed growth over both endpoints."""
    f=Format(p,2)
    # 3 phi, in residue order, avoids floating-point comparisons.
    potential=(0,1,2,0)
    maxcharge=-100; maximum_delta=-100; pairs=0; examples={}
    R=f.R
    # Precise rounded-state promise, admitting the half-tie at L-1/4.
    minimum=f.L*S-S//4
    maximum=2*R*S-S//1 # upper midpoint (excluded)
    rounds={z:f.v[f.nearest(z)+2]//S for z in range(minimum,maximum)}
    for z,x in rounds.items():
        for zp in range(z,maximum,S):
            y=rounds[zp]
            g=(zp-z)//S
            gp=y-x
            change=gp-g
            charge=3*change+potential[gp%4]-potential[g%4]
            assert charge<=4
            if change==2:
                assert g%4==2 and gp%4==0
            maxcharge=max(maxcharge,charge)
            maximum_delta=max(maximum_delta,change)
            key=str(g%4)
            if charge==4 and key not in examples:
                examples[key]=[z,zp,g,gp,charge]
            pairs+=1
    return {'p':p,'pairs':pairs,'maximum_3_charge':maxcharge,
            'maximum_signed_diameter_increment':maximum_delta,'saturating_edges':examples}


def extra_binade(p,J,spare):
    assert p in (6,7)
    f=Format(p,J+1+spare)
    Y=f.points.copy(); np=0
    word = [90,-48] if p==6 else [55,114,-121,126,14,-10,-117,130,-113]
    for ell in range(J):
        h=1<<ell
        if ell+2 < f.K:
            half=[2*a for a in word]
        else:
            half=[a for c in range(f.n-2,-1,-1) for a in stage_half_operands(f.R,c,f.n)]
        for a in half:
            a_ticks=a*h*(S//2)
            assert not a_ticks % (1<<max(0,abs(a_ticks).bit_length()-p))
            Z=[y*S+a_ticks for y in Y]
            assert min(Z)>=f.L*S and max(Z)<f.top*S
            Y=[f.v[f.nearest(z)+2]//S for z in Z]
            assert min(Y)>=f.L and max(Y)<f.top and len(set(Y))==f.n
            np+=1
        assert Y==[2*h*x for x in f.points]
    return dict(p=p,J=J,K=f.K,operations=np,outputs=Y,
                above_two_binade_operands=word,any_minimum_claim=False)


if __name__=='__main__':
    cases=[(6,1),(6,12),(7,1),(7,32),(8,5),(9,3),(10,4),(11,2),(12,2)]
    data={'status':'PASS','test_precision':'all inputs and both real/rounded intermediate quantities, exact units of 1/16',
          'refined_construction':[simulate(p,J) for p,J in cases],
          'local_potential':[local_potential(p) for p in (6,7,8)],
          'extra_binade_examples':[extra_binade(*row) for row in [(6,1,1),(7,1,1),(7,32,0),(7,32,1)]]}
    Path(__file__).with_name('shortest_stage.json').write_text(json.dumps(data,indent=2)+'\n')
    print('pre/post checks',sum(x['individual_rounded_values_and_exact_pre_round_checks'] for x in data['refined_construction']),
          'local gap checks',sum(x['pairs'] for x in data['local_potential']))
