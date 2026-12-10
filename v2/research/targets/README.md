# C37 · Can a low-degree Boolean function react to more input flips?

**9 December 2026 · local proof candidate.** Our strongest bound is $18\le B_6\le19$ for maximum sensitivity at real degree at most six. The [twenty-bit proof](c37-block/n20/README.md) needs no symmetry. **C37 remains open.** These results are outside the verified-run counts and await review by another owner.

## Why one bit matters

At a fixed input, count how many individual bit flips change the answer. The largest such count is sensitivity. The [C37 register](https://teorth.github.io/optimizationproblems/constants/37a.html) asks how large its logarithm can be relative to the logarithm of real polynomial degree. The known construction has six sensitive bits at degree three. A degree-six function with **19** sensitive bits would beat that exponent since $18<6^{\log_3 6}<19$.

The lower bound 18 follows by putting three disjoint copies of the six-bit Kushilevitz function into the three-bit not-all-equal gate. Both building blocks vanish at zero and equal one at each unit vector, so every single flip at zero changes the output. The outer polynomial is $x+y+z-xy-xz-yz$, hence the composition has degree at most six. The register gives both polynomials.

For the upper bound, a hypothetical 20-bit example is forced to accept every pair. Its rejected triples then form a hypergraph with so few violations of a forbidden pattern that removing at most 21 edges leaves at least 387. Blowing it up gives density at least 0.29025, above [Baber and Talbot’s 0.2871 bound](https://arxiv.org/pdf/1004.3733#page=8). See the proof for the normalization, Fourier inequalities and deletion argument.

## Open only the branch you need

| Question | Finding | Evidence |
|---|---|---|
| Could sensitivity reach 20? | Excluded at degree six by the argument above. | [Proof](c37-block/n20/README.md) · [Arithmetic](c37-block/n20/check.py) |
| Could the proposed 24-bit groups work? | Pair transitivity at the normalized vertex is excluded for degrees 2–9. | [Congruences and classification](c37-orbits/README.md) · [Second enumeration](c37-orbits/dual.md) |
| Could a different combination of known gates work? | No improvement through 13 outer inputs at budgets 5–10 with the specified credits. | [344 integer cuts](c37-weighted/README.md) · [Degree five](c37-block/README.md) · [Degree six](c37-block/degree6.md) |
| What led here? | The initial attack timed out. Its proposed searches are historical leads. | [Screen](degree-sensitivity-kushilevitz.md) · [Run](../../runs/degree-sensitivity-c37/20261207-055536-c98f/RESULT.md) |

From `v2/`, run `python3 -IB research/targets/replay.py` with Python 3.9+ for all the local arithmetic checks. These checks do not formalize the reductions, classification theorem or published flag algebra bound.

## Comparison and handoff

The [public Lean project](https://github.com/exusiaiwei/degree-sensitivity-lean/tree/f7a8c3809d42ae46e320923751cfc1deb499f9f9) lists $B_6\le20$. The December 9 check of the C37 register, project repositories and indexed searches for degree-six sensitivity, Kushilevitz, Fourier and Turán bounds located no $B_6\le19$ result. This is a limited comparison. Priority and the novelty of the method are unconfirmed. Refresh sources and check the external theorem before making either claim.

Both surviving coordinate-transitive 19-bit profiles [force complement symmetry](c37-orbits/n19/README.md). Test the even frequencies under a 19-cycle using divisibility on five-set incidences. For a different approach, try one degree-three block and thirteen singletons. Failure of both searches still allows asymmetric functions. A witness must include a Boolean truth table or an equivalent exact specification, all 19 sensitive flips and a degree check. Excluding all 19-bit examples would settle $B_6$, leaving the other degrees of C37 open.
