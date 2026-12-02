"""Enumerate tie-free binary floating add/subtract pairs in two adjacent binades.

Integer units and sorted representable neighbors implement RN. A midpoint is
rejected before an output is chosen. No scientific-package dependencies.
"""
from bisect import bisect_left
from pathlib import Path
import json

def verify(p):
    radius = 1 << p
    low = radius // 2
    unit = 2 * radius
    # In integer units, exponent -2 has spacing one.
    numbers = sorted({mantissa << (e+2) for e in range(-2,p+2)
                      for mantissa in range(low,radius)})
    increments = [0] + [v for a in numbers if a <= 2*radius*unit for v in (a,-a)]
    chain = [v for v in numbers if low*unit <= v < 2*radius*unit]
    tests = valid = exact_and_rounded = 0
    profiles = {}
    def nearest(z):
        i=bisect_left(numbers,z)
        if numbers[i]==z:
            return z
        left,right=numbers[i-1],numbers[i]
        if z-left==right-z: return None
        return left if z-left<right-z else right
    for start in chain:
        x = start//unit
        predicted={0}
        if 3*radius//4 < x <= radius: predicted.add(-1)
        if 3*radius//4+1 < x < radius: predicted.add(1)
        relaxed=set()
        strict=set()
        for a in increments:
            s=start+a
            if s<(low-1)*unit or s>=2*radius*unit: continue
            tests+=1
            r=nearest(s)
            if r is None or not low*unit <= r < 2*radius*unit: continue
            y=r-a
            z=nearest(y)
            if z is None or not low*unit<=z<2*radius*unit: continue
            assert (z-start)%unit==0
            valid+=1
            diff=(z-start)//unit
            relaxed.add(diff)
            if low*unit<=s<2*radius*unit and low*unit<=y<2*radius*unit:
                exact_and_rounded+=1
                strict.add(diff)
        assert strict==relaxed==predicted,(p,x,predicted,strict,relaxed)
        key=','.join(str(d) for d in sorted(predicted))
        profiles[key] = profiles.get(key,0)+1
    return {'p':p,'input_count':len(chain),'candidate_pairs_after_range_filter':tests,
            'admissible_without_midpoints_rounded_state_corridor':valid,
            'admissible_without_midpoints_exact_and_rounded_corridor':exact_and_rounded,
            'number_of_inputs_by_attainable_displacements':profiles}

if __name__ == '__main__':
    result={'comparison':'all representable corridor inputs, signed finite operands of magnitude in [1/4,2R] plus zero; smaller magnitudes always fix every initial state, larger operands are inadmissible','rows':[verify(p) for p in range(6,10)]}
    Path(__file__).with_name('roundtrips.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
