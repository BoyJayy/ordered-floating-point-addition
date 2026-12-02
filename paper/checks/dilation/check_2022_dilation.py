"""Recheck a consequence of Casacuberta et al., arXiv:2207.10635v2, App. C.1.

Represent numbers in units 1/L, where L=2**(p-1). Round every exact
sum to nearest, ties to even, by integer quotient and remainder. There are
no floating arithmetic operations, no formula for the transition substituted
for the round, and no dependency on the manuscript's test implementation.
"""

import json


def rounded_units(z, p):
    # Nonnegative input, normal in the unbounded-exponent test format.
    discarded = max(0, z.bit_length() - p)
    spacing = 1 << discarded
    lo, rem = divmod(z, spacing)
    midpoint = 2 * rem == spacing
    return (lo + int(2 * rem > spacing or (midpoint and lo % 2))) * spacing


def run_word(x, word, p, lo, hi):
    L = 1 << (p - 1)
    y = x * L
    for a in word:
        assert rounded_units(abs(a), p) == abs(a)
        exact = y + a
        assert lo * L <= exact < hi * L
        y = rounded_units(exact, p)
        assert lo * L <= y < hi * L
    return y


def check():
    rows = []
    for p in range(6, 11):
        L = 1 << (p - 1)
        R = 2 * L
        n = R // 16 - 2
        marks = list(range(L + 8, 3 * R // 4, 4))
        assert n == len(marks)
        D = 4 * (n - 1)
        constant = L + 1  # Units 1/L; value 1+1/L.
        full = [constant] * L
        # The endpoint 2L of the historical grid maps to 4L.
        for x in range(L, 2 * L + 1):
            assert run_word(x, full, p, L, 4 * L + 1) == 2 * x * L
        compact = [(R - marks[-1]) * L] + [constant] * (D - 1) + [35 * L // 2]
        assert len(compact) == D + 1
        for x in marks:
            assert run_word(x, compact, p, L, 2 * R) == 2 * x * L
        # Concatenating scaled copies gives a single word for all marks.
        J = 3
        scaled = [a << j for j in range(J) for a in compact]
        for x in marks:
            assert run_word(x, scaled, p, L, R << J) == (x * L) << J
        rows.append(dict(p=p, n=n, historical_full_grid_inputs=L + 1,
                         historical_steps=L, compact_steps=len(compact),
                         tight_two_binade_steps_from_manuscript=3 * (n - 1),
                         scaled_stages=J))
    return dict(status="pass", rows=rows)


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
