"""Find a strict word that doubles the end marks while coalescing interior marks."""
from pathlib import Path
import json
from check_strict import rnd, exact, S

def run():
    p=7;lo=64;top=4096
    marks=list(range(72,93,4))
    # Restrict exploration to eighths; one witness suffices.
    ops=[i for i in range(-top*S,top*S,4) if exact(i,p)]
    rounds={}
    for z in range(lo*S,top*S,4):
        y,t=rnd(z,p)
        if not t and lo*S<=y<top*S: rounds[z]=y
    start=(72*S,92*S)
    target=(144*S,184*S)
    seen={start:()}
    frontier=seen.copy()
    for _ in range(3):
        after={}
        for (u,v),word in frontier.items():
            for a in ops:
                uu=rounds.get(u+a);vv=rounds.get(v+a)
                if uu is None or vv is None or uu==vv:continue
                pair=uu,vv
                if pair in seen or pair in after:continue
                candidate=word+(a,)
                # Only small shifts from a target-adjusting operand are necessary.
                if abs((vv-uu)-(target[1]-target[0]))<2*S:
                    mid=target[0]-uu
                    for tail in range(mid-S+4,mid+S,4):
                        if exact(tail,p) and rounds.get(uu+tail)==target[0] and rounds.get(vv+tail)==target[1]:
                            block=candidate+(tail,)
                            trace=[marks.copy()]
                            for op in block:
                                updates=[rnd(y*S+op,p) for y in trace[-1]]
                                assert all(not tie for _,tie in updates)
                                assert all(64*S<=y*S+op<2048*S for y in trace[-1])
                                trace.append([v//S for v,_ in updates])
                            return dict(precision=p,search_K=6,witness_K=5,operands_in_eighths=[op//4 for op in block],states=trace,
                                        all_trajectories_strict=True,
                                        interior_correct=[y==2*x for x,y in zip(marks,trace[-1])],
                                        minimum_length_claim=False)
                after[pair]=candidate
        seen.update(after);frontier=after
    raise AssertionError('no short witness')
if __name__=='__main__':
    data=run()
    Path(__file__).with_name('missing_markers.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)
