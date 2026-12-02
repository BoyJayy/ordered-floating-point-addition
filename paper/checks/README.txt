Numerical checks for Appendices C and D of
Information bounds and exact indices for ordered floating-point addition, v1.4

To reproduce Appendix C, run the following command from this directory using Python 3.10 or newer.

    python3 -B run_checks.py

The runner uses the Python standard library. It copies the scripts to a temporary
directory, runs each script, and compares the entire resulting JSON object with
the matching reference under expected/. A mismatch or failed assertion gives a
nonzero exit status. The individual checks use explicit parameter ranges and,
where applicable, fixed random seeds. Run without Python's -O flag so the
arithmetic assertions execute. The binary64 comparisons assume IEEE binary64
addition rounded to nearest, ties to even.

What the scripts check

  dilation/verify_new_word.py
    Finds adjacent representable numbers and checks the three-addition
    construction for every mark at every prefix in eight parameter settings
    (326,124 individual state additions).
  dilation/check_2022_dilation.py
    Reconstructs the doubling mechanism in Casacuberta et al., Theorem 5.17,
    Appendix C.1 (https://arxiv.org/abs/2207.10635v2). Checks the interior
    marks as well as the endpoints and the adapted word of length 4(n-1)+1.
  geometry/check_strengthening.py
    Exercises the strict 3h/4 threshold and the one-step diameter expansion
    bound as a function of surviving rank, with scanned intervals, endpoint
    pairs and paths in small formats.
  geometry/shortest_stage.py
    Checks each intermediate mark against the stage formulas, the local
    potential used in the two-binade lower bound, and the shorter
    three-binade examples. Imports Format and S from check_strengthening.py.
  narrow/check.py and narrow/enumerative.py
    Test both encoding branches and compare a decoder using only its payload
    and public parameters against a direct fold. Cover 14,941 admissible
    blocks, 100,402 queries, 81 long blocks and K as large as 1,024.
  narrow/verify_span.py and narrow/dilation.py
    Independent checks of local width and surviving rank; also reproduce the
    earlier 672-addition construction for six marks doubled 32 times.
  wide/check_bounds.py
    Checks the variation, support and path history on all inputs of the 29
    example progressions (292,400 individual state additions).
  wide/independent_oracle.py
    Checks a second implementation on small-format grids and selected
    binary64 marks. Includes a deliberately broken constant-offset
    construction and checks its first counterexample.

The counts describe numerical checks with overlapping examples; they should
not be added together as independent replications. The lower bounds in
Appendix C are proved for the stated parameter ranges.

Earlier sections

The v1.2.0 artifact at https://doi.org/10.5281/zenodo.24403356 contains the
previously released source, test data and checks for the binary transfer
families, corridor gap bounds, full-format and inverse indices, exact merge
and general-radix construction, including the native example for Corollary 9.2.
Its documented entry points are verify_release.py and run_quick_checks.py.

Appendix D

    python3 -B run_appendix_d.py

Requires Python 3.10+ and clang++ with C++17. The runner copies source into a
temporary directory, runs 15 programs, and compares each complete JSON result
with its reference in expected/appendix_d/. It returns a nonzero exit status
on failure. The rounded arithmetic uses exact dyadic computations; the search
compares two independent C++ implementations. See Appendix D for the proof
that the finite searches at precision seven cover the claimed continuous
offsets and permitted exponent range.

  appendix_d/strict_rounding/   Thresholds, order permutations, tie-free
                                diameter, the six-marker example and rigidity.
  appendix_d/geometry/          Round trips and gap charges on small formats.
  appendix_d/dilation/          Single and repeated dilation, representability
                                of operands, and shortest-word certificates.
