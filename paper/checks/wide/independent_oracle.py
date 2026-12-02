"""Independent checks of two periodic binary constructions. Standard library only."""
from bisect import bisect_left
import json
from pathlib import Path


def sorted_grid_oracle(p, K):
    """Enumerate all nonnegative integer-valued floats in the needed interval."""
    L = 2 ** (p - 1)
    points = list(range(L))
    for j in range(K + 1):
        step = 2**j
        points.extend(range(L * step, 2 * L * step, step))

    def round_nearest(z):
        if z < 0:
            return -round_nearest(-z)
        k = bisect_left(points, z)
        upper = points[k]
        if upper == z:
            return z
        lower = points[k - 1]
        gap = upper - lower
        dl, du = z - lower, upper - z
        if dl == du:
            return lower if lower // gap % 2 == 0 else upper
        return lower if dl < du else upper

    return round_nearest


def run(p, K, cycles, mode, dense):
    L, H, Q = 2 ** (p - 1), 2 ** (K - 1), 2**K
    T = L * H
    a = (2 ** (2 * (K // 2)) - 1) // 3
    probes = [3 * L * 2 ** (j - 1) for j in range(3, K - 1)]
    signs = [1 if j % 2 else -1 for j in range(3, K - 1)]
    points = list(range(probes[0], probes[-1] + 1, Q)) if dense else probes
    indices = [points.index(x) for x in probes]
    state = points.copy()
    native = p == 53
    round_nearest = None if native else sorted_grid_oracle(p, K)
    zero = 0
    word_checks = 0
    for r in range(cycles):
        if mode == "symmetric":
            b = T if r % 2 else T - H // 2
            word = [a, a, -2 * a, b, -b]
        elif mode == "fixed":
            word = [a, a, -2 * a, T - H // 2, H // 4, H // 4, -T]
        elif mode == "broken":
            b = T - H // 2
            word = [a, a, -2 * a, b, -b]
        else:
            raise ValueError(mode)
        assert sum(word) == 0
        for op in word:
            assert all(L <= v + op < 2 * T for v in (state[0], state[-1]))
            if native:
                assert op == int(float(op))
                state = [int(float(v) + float(op)) for v in state]
                zero = int(float(zero) + float(op))
            else:
                assert round_nearest(op) == op
                state = [round_nearest(v + op) for v in state]
                zero = round_nearest(zero + op)
            assert all(L <= v < 2 * T for v in (state[0], state[-1]))
            assert all(v <= w for v, w in zip(state, state[1:]))
            word_checks += len(points)
        assert zero == 0
        if mode == "fixed":
            expected = [x - (r + 1) * H * int(s < 0) for x, s in zip(probes, signs)]
        else:
            expected = [x + (r + 1) * s * H // 2 for x, s in zip(probes, signs)]
        observed = [state[k] for k in indices]
        if mode == "broken" and expected != observed:
            return {"first_failure_after_cycles": r + 1, "x": probes, "expected": expected,
                    "observed": observed, "K": K, "p": p}
        assert expected == observed

    errors = [y - x for x, y in zip(points, state)]
    variation = sum(abs(y - x) for x, y in zip(errors, errors[1:]))
    assert variation >= (K - 5) * cycles * H
    strict_deficits = None
    support_lower = ((K - 4) // 2) * ((cycles + 1) // 2)
    if dense:
        strict_deficits = sum(w - v < Q for v, w in zip(state, state[1:]))
        assert strict_deficits >= support_lower
    return {"p": p, "K": K, "cycles": cycles, "mode": mode, "dense": dense,
            "satisfies_conservative_L_ge_8_times_cycles_plus_2_times_H": L >= 8 * (cycles + 2) * H,
            "points": len(points), "state_operations": word_checks,
            "observed_variation_on_checked_points": variation, "lower": (K - 5) * cycles * H,
            "strict_deficit_gaps_if_dense": strict_deficits, "support_lower": support_lower}


def main():
    results = []
    for K in range(6, 10):
        p = K + 4
        for r in (1, 2, 3, 8, 13):
            for mode in ("symmetric", "fixed"):
                results.append(run(p, K, r, mode, True))
    for K in (6, 7, 8):
        for mode in ("symmetric", "fixed"):
            results.append(run(K + 8, K, 13, mode, True))
    for K in (6, 9, 12, 19, 26, 37, 45):
        for r in (1, 2, 5, 17, 63):
            for mode in ("symmetric", "fixed"):
                results.append(run(53, K, r, mode, False))
    data = {"all_pass": True, "cases": len(results), "checked_state_operations": sum(
        row["state_operations"] for row in results), "runs": results,
        "failed_constant_five_word_control": run(10, 6, 2, "broken", True)}
    Path(__file__).with_name("independent_results.json").write_text(json.dumps(data, indent=2) + "\n")
    print(data["cases"], data["checked_state_operations"], data["failed_constant_five_word_control"])


if __name__ == "__main__":
    main()
