# Blind checker return value (workflow wf_8f63387d-a4e)

Structured return of the checker agent. It read only the certificate and the format section of the order-5 README. Same operator.

## verdict

PASS

## details

The certificate is valid. The checker rejected nothing, and the claim K_{6,8}(s) >= 0 for all real s_0 < ... < s_5 follows from it. The step from "all leaf minors >= 0" to "K >= 0" uses two lemmas proved by hand in VERIFIER.md, not checked by computer: the multilinear/antisymmetrisation identity and positivity of the generalized Vandermonde minors. The final run of `python3 -I -B verify/verify.py` printed VERIFIED and exited 0 after 245 s.

Evidence boundary: I read only the certificate JSON and sections 2–3 of the order5 certifier README. I wrote the checklist in VERIFIER.md before any code. I opened no generator or checker code. One `ps` listing showed me the command line of the other workflow's process, but I opened none of its files; README.md records this.

What I built:
- **C + GMP checker (kcheck.c):** derives the B-spline pieces from the convolution definition M_{q+1}(x) = ∫_{x-1}^{x} M_q, puts them in Bernstein form on dyadic intervals by a Taylor shift, and computes every leaf minor exactly. For speed it uses fixed-width integer arithmetic mod 2^{64W}, but only where the bound k!·2^{bk} < 2^{64W-1} guarantees the result is the true value. It never needed the GMP fallback; entries have at most 45 bits.
- **Python stdlib + Fraction driver (verify.py):** a second implementation of the structural checks. It builds Bernstein columns by a different route (Cox–de Boor values plus exact interpolation), recomputes some minors itself, runs the C sweep in 2 niced processes under a 4 GB memory limit, and runs the negative controls.

Results:
- **Top patterns:** exactly the 18,564 nondecreasing tuples in {0..12}^6, in order. Both parsers consume every tree code list exactly. Each split halves the whole group of equal intervals and lists all children k = r..0. There are 18,734 leaves and 41 internal nodes; the deepest dyadic level is 2.
- **Leaf minors:** all 29,615,323,530 are exactly >= 0, with 0 negative. Of these, 12,532,847,715 are positive, 7,957,668,927 evaluated to zero, and 9,124,806,888 were skipped as zero because every smaller minor on their leading columns vanishes. This tally agrees with the certificate's own stats field, which the proof does not use.
- **K = 0 region:** every column is zero for s_l < 0 or s_l >= 13, so K = 0 there. 3,060 leaves have all minors exactly 0 and pass.
- **Self-tests (all pass):**
  - E(N,k) = (N+1)! M_{N+2}(k+1) for N <= 12, in both C and Python.
  - The pieces agree with the truncated-power formula.
  - The Bernstein forms agree with direct evaluation.
  - The fast minors equal GMP minors on 16.75M minors and Bareiss determinants on 2,400.
  - K at 89 random rational points of random leaves equals the leaf expansion built from the sweep's own minors.
  - The Python route found all 30,888 minors of the 18 leaves with all six points in one interval, plus 2,000 random minors, to be >= 0.
- **Negative controls (all rejected):**
  - The all-top-leaves certificate for (6,7) is rejected. Its first negative minor is at top 12, J = (8,9,10,11,6,7), value -24660, and Python confirms it is negative.
  - All 41 copies with one split node turned into a leaf (subtree removed, so they still parse) are rejected. Each is rejected by a negative minor that Python re-confirms.
  - Malformed copies are rejected: an orphaned subtree, a missing top, the wrong a, and a duplicate key.
- **Mutation tests:** four deliberately broken checker builds all fail the self-tests (logs/mutation.txt).

Deviations and limits:
- The exhaustive check is in C, as this task required, not in a pure-Python verify.py. verify.py is the stdlib-only entry point that drives it.
- There was no existing manifest, so I created verify/manifest.json with verifier.path "verify/verify.py", command ["python3", "-I", "-B", "verify/verify.py"] and run_id null.
- Nothing is formalized in Lean. This covers (6,8) only; the (6,7) run shows the coarse certificate fails, not that K_{6,7} ever goes negative.
- I did not git commit or push, and I did not modify the certificate (sha256 8af0bc51… unchanged).

## command

cd /home/user/math-commons/v2/research/brenti-2026-12-15/order6-kernel && python3 -I -B verify/verify.py

