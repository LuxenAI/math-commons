# checker-c: a second independent exact checker (C + GMP) for the order-kernel certificates

## Verdict (pinned before any comparison with other checkers)

**VERIFIED.** All four certificates pass every check below. All negative controls are rejected,
each by the intended check. Run log: `checker-c/run_all_out.txt`.

| certificate | tops | split nodes | leaves | max level | leaf minors | zero minors | all-zero leaves | max entry bits | Hadamard bound |
|---|---|---|---|---|---|---|---|---|---|
| `cert_m2_a1.json` | 3 | 0 | 3 | 0 | 6 | 3 | 1 | 1 | 2^2 |
| `cert_m3_a4.json` | 56 | 4 | 65 | 2 | 7,936 | 4,302 | 8 | 16 | 2^46 |
| `cert_m4_a5.json` | 330 | 17 | 375 | 2 | 686,610 | 387,642 | 55 | 23 | 2^89 |
| `cert_m5_a7.json` | 3003 | 18 | 3068 | 1 | 200,121,493 | 113,713,348 | 455 | 30 | 2^149 |

No leaf minor is negative. Wall time for `cert_m5_a7` is about 14 s on one core.

Counts are computed by this checker from the tree. The informational `stats` block in the
JSON files is never read. Before pinning the verdict I saw `stats` only for the two small
files, while inspecting the JSON format. For `cert_m3_a4`, `stats.minors` = 8156 differs from
the 7936 leaf minors counted here. This matches defect D4 noted by the earlier referee.

## How to reproduce

From `order-kernel/` on a machine with gcc and GMP (`apt-get install -y libgmp-dev`):

    checker-c/run_all.sh > checker-c/run_all_out.txt 2>&1     # about 1-2 minutes

`run_all.sh` builds `kcheck` (`checker-c/build.sh`). It then checks the four certificates. For
m <= 4 it cross-checks every minor with GMP; for m = 5 it cross-checks every 997th. Finally it
runs the negative controls. It exits 0 and prints `RUN_ALL: all four certificates VERIFIED and
all negative controls REJECTED` only if everything passes. A single certificate:

    checker-c/build.sh && checker-c/kcheck certifier/cert_m5_a7.json   # last line VERIFIED, exit 0

`checker-c/full_xcheck_m5.sh` is an optional slower run (about 7 minutes; run `build.sh`
first). It recomputes all 200,121,493 leaf minors of `cert_m5_a7` a second time by GMP Bareiss
elimination and compares them with the fast values. It also checks the leaf identity exactly at
two points of every one of the 3068 leaves (400,242,986 terms). Its log,
`checker-c/full_xcheck_m5_out.txt`, ends with `VERIFIED` and `exit=0`: every minor agreed and
the identity held at every leaf.

Shared-machine settings used: `nice`, `ulimit -v 4000000`, at most two processes.

## Claim checked

Theorem A of `certifier/README.md`. Before the verdict was pinned I read only sections 1-3 of
that file (the statement, the method and leaf identity, and the certificate format). The claim:
for (m,a) in {(2,1), (3,4), (4,5), (5,7)},

    K_{m,a}(s) = det[ M_{a+i}(s_l) ]_{0<=i,l<m} >= 0   for all real s_0 < s_1 < ... < s_{m-1},

M_q = cardinal B-spline of order q, knots 0..q: M_1 = 1_[0,1), M_{q+1}(x) = int_{x-1}^{x} M_q.

## What the program checks (one `[PASS]` line per check)

The checklist was written before the code (C0-C6). The code is `checker-c/kcheck.c`, and it was
written from the definitions. I did not open `gen.py`, `bbcore.py`, `check.py`,
`strict_check.py`, `checker/verify.py` or any referee script.

**C0. B-spline pieces (exact, GMP mpq).** The pieces are built from the convolution recursion,
cell by cell: on [c,c+1), M_{q+1}(x) = [A_c(x) - A_c(c)] + [A_{c-1}(c) - A_{c-1}(x-1)], where
A_c is an antiderivative of the M_q piece on cell c. This differs from both the
truncated-power method of the generator and the Cox-de Boor method of `check.py`. Self-tests:

* `selftest.eulerian`: (N+1)! M_{N+2}(k+1) = E(N,k) for 0 <= k <= N+1, N <= 12, from both
  adjacent pieces. E is computed by the descent recurrence A(n,k) = (k+1)A(n-1,k) +
  (n-k)A(n-1,k-1), and E = 0 for k > N.
* `selftest.truncpower`: agreement with (1/(q-1)!) sum_i (-1)^i C(q,i) (x-i)_+^{q-1} at 1080
  rational points, q = 2..16.
* `selftest.unity`: sum_{c<q} M_q(t+c) = 1 as a polynomial identity.
* `selftest.support`: the piece on every cell c >= q is the zero polynomial.
* `selftest.k33witness`: K_{3,3}(31/32, 33/32, 9/8) = -112868489/105553116266496 < 0 exactly.
* `selftest.wedge`: the 256-bit determinant routine equals GMP Bareiss on 20,000 integer
  matrices (m = 1..5, entries up to 2^48 - 1, including extreme and singular cases).

**C1. Domain reduction.** For q <= a+m-1, M_q vanishes on x < 0 (definition) and on
x >= q (`selftest.support`). So if some s_l lies outside [0, a+m-1), column l is zero and
K = 0. Otherwise every s_l lies in a cell [c,c+1) with c in {0..D}, D = a+m-2, and ordering
makes the cell tuple nondecreasing. `C1.header` checks D = a+m-2. `C1.tops` checks that
`tops` is exactly the list of all C(D+m,m) nondecreasing tuples of {0..D}^m, in lexicographic
order, with nothing missing or extra. It also checks that `tree` has one code list per top.

**C2. Tree parse and cover.** Rules for each code list (preorder):

* -1 is a leaf.
* l in [0,m) splits the maximal run of equal intervals that contains position l.
* The children are visited in the order k = r, r-1, ..., 0, where child k has the first k
  points of the group in the left half.

Checks:

* `C2.tree`: every code is an integer in [-1, m-1], and every list is consumed exactly.
* `C2.pattern`: every node is a valid pattern. Consecutive intervals are equal or strictly
  ordered, and all lie inside the top cells.
* `C2.children`: child k has exactly k left-half points, which come first; k runs over {0..r}
  exactly once; positions outside the group are unchanged.

*Lemma (cover).* Let the parent region be {s strictly increasing : s_l in I_l}. The two halves
of the group interval I are disjoint, and the left half lies entirely to the left of the right
half. Take s in the parent region and let k be the number of group points in the left half.
Because s is increasing, those points are the first k. So s lies in child k and in no other
child, and each child region lies inside the parent region. By induction the leaves partition
each top region. `C2.gridcount` is an implementation sanity check. On a grid of G points per
unit cell, it checks that for every top, the sum over its leaves of the number of increasing
grid tuples equals the top's own count.

The proof does not depend on whether this reading of the format matches the generator's
intent. Any code list that parses under these rules and whose leaves all pass is a proof.

**C3. Leaf identity.** On a dyadic interval I = [lo, lo+h), with t = (x-lo)/h in [0,1),
f = (M_a, ..., M_{a+m-1}) = sum_{j<=D} b^I_j B^D_j(t). For a leaf with groups g of sizes r_g,
multilinearity and alternation inside groups give:

    K(s) = sum_J det[b^{I_0}_{j_0}, ..., b^{I_{m-1}}_{j_{m-1}}] * prod_g det[B^D_{j_k}(t_l)]_{k,l in g},

where J is strictly increasing inside each group. For 0 <= t_1 < ... < t_r < 1 and
j_1 < ... < j_r, the Bernstein collocation minor is >= 0. It equals
prod C(D,j_k) prod (1-t_l)^D times the generalized Vandermonde det[x_l^{j_k}], with
x = t/(1-t) in [0,inf) increasing. That Vandermonde is > 0 if x_1 > 0. If x_1 = 0 it is 0, or
it reduces to a smaller one with x > 0. So "all det[b_J] >= 0" implies K >= 0 on the leaf.
Checks:

* `C3.bernstein`: Bernstein coefficients come from Taylor composition plus the conversion
  t^k = sum_{j>=k} C(j,k)/C(D,k) B^D_j. For every leaf interval and row they are checked against:
  * direct evaluation at 6 rational t;
  * de Casteljau halving of the parent interval's coefficients.
* `C3.scaling`: each b^I_j is replaced by a primitive integer vector V^I_j = mult * b^I_j with
  mult > 0, re-verified exactly. This preserves the sign of every minor.
* `C3.identity`: end-to-end exact test of the displayed identity, with K(s) evaluated directly
  from the pieces and the right side from V, mult and exact Bernstein minors. It runs at two
  points per tested leaf, one of them with t = 0. Coverage: every leaf for m <= 4, every 31st
  leaf for m = 5 by default, and every leaf in `full_xcheck_m5.sh`.

**C4. Leaf minors.** For every leaf, every J (strictly increasing inside groups) has its
det[V_J] computed by the exterior-product (Laplace) recursion in Z/2^256.

* *Exactness argument:* the recursion is a polynomial identity over Z, so the result is
  congruent to det[V_J] mod 2^256. The program checks with GMP that the Hadamard bound
  (max column norm)^m is < 2^255 (it is <= 2^149 for m = 5). So the signed residue equals the
  determinant. Entries are checked to be < 2^48 in absolute value.
* `C4.count`: the number of minors at each leaf equals prod_g C(D+1, r_g).
* `C4.minors`: every minor is >= 0. Otherwise it reports the first negative minor and the
  count of negative minors, and rejects.
* `C4.crosscheck`: the same minors are recomputed by GMP Bareiss fraction-free elimination and
  must be equal. This covers all minors for m <= 4, every 997th minor for m = 5 in `run_all.sh`
  (200,724 minors), and all minors in `full_xcheck_m5.sh`.

**C5. Report.** The summary line gives leaves, minors, zero minors, split nodes, maximum level
and entry size. The table above is copied from `run_all_out.txt`.

**C6. Negative controls** (`run_all.sh`). Each must exit non-zero with `REJECTED`, and the first
`[FAIL]` line must be the stated check.

| control | expected check | observed |
|---|---|---|
| (a) (m,a)=(3,3), the 35 top patterns as leaves | C4.minors | rejected: 5 of 2300 minors negative (first: top (0,0,1), J=(3,4,2), det=-1) |
| (b) cert_m5_a7, split node 0 (top 286 = (0,1,1,1,1)) made a leaf, subtree removed | C4.minors | rejected: 11 negative minors (first det = -10488) |
| (c) cert_m5_a7, split code 0 overwritten by -1, subtree left | C2.tree | rejected: list not consumed |
| (d1) cert_m5_a7, last top removed | C1.tops | rejected |
| (d2) cert_m5_a7, first two tops swapped | C1.tops | rejected |
| (e) cert_m5_a7, extra code in tree[0] | C2.tree | rejected |

Control (a) must fail for every covering certificate: K_{3,3} < 0 at an exact point
(`selftest.k33witness`), and the leaf test is sufficient for K >= 0. Supplementary sweep: each
split node of each certificate was turned into a leaf, one at a time. All 4 (m3), 17 (m4) and
18 (m5) such copies are rejected by C4.minors, so no split in the certificates is redundant.
I also tested the checker's own code by mutation, in throwaway copies that are not part of
`run_all.sh`. I made three mutants: one reverses the sample order inside a group, one omits
dividing by the multiplier, and one uses the wrong Laplace sign. They are rejected by
C3.identity (a negative Bernstein minor), C3.identity (K(s) mismatch) and selftest.wedge.

## Assumptions (not checked by the program)

1. Correctness of gcc, GMP 6.3, the C runtime and the hardware. The two arithmetic paths
   (256-bit ring arithmetic and GMP Bareiss) agree on every minor that was cross-checked.
2. Classical facts used in the argument above:
   * multilinearity and alternation of the determinant;
   * positivity of generalized Vandermonde determinants det[x_l^{j_k}] for 0 < x_1 < ... and
     integer exponents 0 <= j_1 < ...;
   * the Bernstein identity t^k = sum_j C(j,k)/C(D,k) B^D_j(t). This identity is also tested
     indirectly by direct evaluation.
3. The definition of M_q as the q-fold convolution of 1_[0,1) is the "cardinal B-spline of
   order q with knots 0..q" of the target statement. It is cross-checked against the
   truncated-power formula and against E(N,k) = (N+1)! M_{N+2}(k+1).
4. The half-open convention at cell and dyadic boundaries matches M_1 = 1_[0,1). It matters
   only for a = 1, that is for (m,a) = (2,1). All other M_q are continuous.

## Scope: what is not covered

The checker covers only Theorem A for the four (m,a). It does not check:

* Theorem B (strictness, S1/S2);
* the representation R1 / L3 (Andreief);
* L4 (total positivity of the B-spline collocation G and the Schoenberg-Whitney strictness);
* the Fekete-type reduction C3 of PROOF.md;
* that these four (m,a0) are the cases R1 needs.

Those links are needed to get from Theorem A to the order-5 Brenti statement.

## Files

| file | role |
|---|---|
| `kcheck.c` | the checker, also the generator of the corrupted copies (`--top-only`, `--mutate`) |
| `build.sh` | `gcc -O2 -std=gnu11 -Wall -Wextra kcheck.c -lgmp` |
| `run_all.sh`, `run_all_out.txt` | full reproduction and its log |
| `full_xcheck_m5.sh`, `full_xcheck_m5_out.txt` | optional run: all m5 minors through GMP, identity at every leaf |
| `manifest.json` | sha256 of the sources and inputs, and the verifier command |

## Comparison with the first checker (done after the verdict above was pinned)

I read `checker/VERIFIER.md` and `checker/verify_out.txt` only after this verdict was written.
I did not open `checker/verify.py`.

* **Same inputs.** The certificate sha256 values in `run_all_out.txt` equal those printed in
  `checker/verify_out.txt`.
* **Same counts.** Leaves, leaf minors, all-zero leaves and maximum dyadic level agree exactly
  for all four certificates:

  | certificate | leaves | leaf minors | all-zero leaves | max level |
  |---|---|---|---|---|
  | (2,1) | 3 | 6 | 1 | 0 |
  | (3,4) | 65 | 7936 | 8 | 2 |
  | (4,5) | 375 | 686610 | 55 | 2 |
  | (5,7) | 3068 | 200121493 | 455 | 1 |

  The first checker's "sum of minors" depends on its own integer scaling, so it is not
  comparable with mine.
* **Witnesses.** The first checker's (3,3) witness is K_{3,3}(15/16, 1, 9/8) = -75/1073741824.
  My independent truncated-power evaluation gives the same value. My own witness is
  (31/32, 33/32, 9/8).
* **What differs.**
  * Language: C with GMP here, Python `Fraction` in the first checker.
  * B-spline pieces: the convolution recursion here, the truncated-power formula there.
  * Minor arithmetic: the 2^256 ring with a Hadamard bound, plus GMP Bareiss on every minor in
    the full run, here; Python big integers there.
  * Split-node controls: every split node here (4/17/18), only top-level splits there (2/10/15).
  * Bernstein data: also checked against de Casteljau halving here.
  * Domain-reduction premise (support of M_q): checked as zero polynomials here, at test points
    there.
