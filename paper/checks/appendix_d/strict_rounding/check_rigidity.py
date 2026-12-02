"""Verify equality edges and joint midpoint counts in the published shortest word."""
import json
from pathlib import Path

from check_strict import S, exact, rnd


def equality_edges():
    potential = (0, 1, 2, 0)
    edges = []
    for residue in range(4):
        for gain in range(-2, 3):
            if gain == 2 and residue != 2:
                continue
            new = (residue + gain) % 4
            charge = 3 * gain + potential[new] - potential[residue]
            assert charge <= 4
            if charge == 4:
                edges.append((residue, new, gain))
    assert edges == [(0, 1, 1), (1, 2, 1), (2, 0, 2)]
    return edges


def check_word(p):
    R = 1 << p
    L = R // 2
    n = R // 16 - 2
    ends = [(L + 8) * S, (3 * R // 4 - 4) * S]
    original = list(ends)
    common_ties = 0
    for c in reversed(range(n - 1)):
        word = ((R // 4 + 7 if c == n - 2 else -(4*c + 1)) * S,
                4*c*S + 3*S//2,
                (17 if c == 0 else 1) * S)
        for operand, target_gain in zip(word, (1, 1, 2)):
            assert exact(operand, p)
            outputs = [rnd(z + operand, p) for z in ends]
            values = [value for value, tie in outputs]
            common_ties += int(all(tie for value, tie in outputs))
            assert (values[1] - values[0]) - (ends[1] - ends[0]) == S * target_gain
            ends = values
    assert common_ties == n - 1 and ends == [2*x for x in original]
    return dict(p=p, markers=n, steps=3*(n-1), joint_midpoint_steps=common_ties)


if __name__ == "__main__":
    result = dict(edges=equality_edges(), words=[check_word(p) for p in range(6, 18)])
    Path(__file__).with_name("rigidity.json").write_text(json.dumps(result, indent=2) + "\n")
    print("PASS equality edges and joint midpoint counts for p=6 through p=17")
