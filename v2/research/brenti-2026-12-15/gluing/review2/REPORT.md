pass

# Second referee report: `GLUING.md` (Lemma E, Plücker identity, Theorem G, Corollary 5.1, Theorem 6.1)

- **File under review:** `../GLUING.md`, sha256 `e14a5f2a931165c6a4796d4a52f471495572ecad288bf89300eb1c48d032b3b9`.
  The hash was taken at the start of the review and again at the end. This verdict applies to that text only.
- **Schema verdict:** `correct`. I re-derived every step. There are no blocking or major defects, and the three
  minor defects below do not affect validity.
- **Evidence boundary:** I did not open attempts, ledgers or chats. I derived §2–§5 myself before reading the
  earlier report `../review/REPORT.md`. I read that report afterwards only to check that its defects D1–D6 are
  repaired.
- **Environment:** Python 3.13.18. `my_check.py` and `neg_check.py` use only the standard library
  (`fractions`). The re-runs used sympy 1.14.0 and python-flint 0.9.0. Every heavy run used `nice` and
  `ulimit -v 4000000`, with at most two processes at a time.

## Target match

There is no `STATEMENT.md` for `gluing/`. The target is Theorem G as the assignment states it and as it appears in
`../../order5/order-kernel/theory/PROOF-DRAFT.md` §5.3 (sha256 `de768012…`, which matches the hash cited in §0):

> for a ≥ m+1, (A) ECT(m,a), (B) G\*(m−1,a+1) and (C) H_{n0−1} > 0 for 3 ≤ n0 ≤ m−1 together imply G\*(m,a).

GLUING Theorem 4.0 states exactly this, under the following conditions:
- m ≥ 2, which the draft leaves implicit;
- the (C) domain D_{n0}, which is "non-integer a < x_1 < … < x_N with x_r < a+n0+r−1", the same as the draft;
- the same Ω, Ω° and G\* as the draft's §1 and L5. The only addition is that the quantifier over l is now
  explicit.

Two further results are proved under the same definitions:
- the necessity statement, for 1 ≤ n0 ≤ m−1;
- Theorem 6.1 = draft Theorem 1, that K_{5,7} ≥ 0 and hence K_{m,7} ≥ 0 for m ≤ 5.

Quantifiers, domains and result kinds all match. Theorem G and Corollary 5.1 are conditional reductions, and
Theorem 6.1 is computer-assisted.

## Claims checked

Each item was re-derived. "OK" means I found no gap.

- **Lemma 2.1 (B-splines).** OK.
  - (i) The induction on the support works, including M_1(0) = 1. This is why Lemma 2.2 needs b ≥ 2.
  - (ii) The pieces agree with M_q almost everywhere.
  - (iii) M_2 is 2-Lipschitz, and M_{q+1}' = M_q − M_q(·−1).
  - (iv) The end pieces follow by integration.
- **Lemma 2.2.** OK.
  - (a) If s_0 ≤ 0, column 0 is zero. If s_l ≥ b+l, then rows 0..l are l+1 vectors supported on l columns.
  - (b) and (c) follow because Ω° is an open set minus finitely many hyperplanes, hence dense in Ω, and K is
    continuous.
- **Lemma 2.3 (closure (i)).** OK. With s_{m−1} ∈ (max(s_{m−2}, a+m−2), a+m−1), column m−1 has a single nonzero
  entry, at the diagonal position, so the cofactor sign is +.
- **Lemma 3.1 (Lemma E) and Corollary 3.2.** OK.
  - Leibniz gives W(φf) = φ^k W(f). Expanding along the column (1,0,…,0) gives W(1,w) = W(v). So the v-system
    meets the hypothesis with m−1 functions in C^{m−2}.
  - The column differences are taken in decreasing order, then multilinearity and Fubini apply.
  - The integrand is continuous on the box and positive on the open box, so the integral is > 0. This is the
    repair of D5.
  - Corollary 3.2: a ≥ m+1 gives C^{a−2} ⊆ C^{m−1}.
- **Lemma 3.3 (Plücker).** OK.
  - f and g descend to Q = R^m/S.
  - Φ vanishes on all three diagonals, so it is alternating, and Φ ≡ 0 because dim Q = 2. When dim S < m−2,
    both f and g vanish.
  - Sorting: moving u and then v (u < v) costs (−1)^{π(u)+π(v)}. Every product carries
    (−1)^{π(i)+π(j)+π(l)}.
- **§4.1 and Lemma 4.1 (membership).** OK. A low entry satisfies p_ι ≤ a ≤ b+ι, with equality only if p_ι = a and
  b = a, which is excluded. The removed values are integers ≥ b ≥ a, and they include a only when b = a.
- **Lemma 4.2 (push).** OK. I recomputed all six rows of the table:
  - the positions of x_r are n0+r−1 in U-configurations and n0+r−2 in U_1-configurations;
  - every required bound equals a+n0+r−1;
  - with the sign pattern (3.1), K(s)·[>0] = [>0][>0] + K(s′)·[>0].
  The edge cases n0 = 1 and N = 1 (row 3 is then a P(0) configuration) and m = 2 (ω = ∅) were checked.
- **Lemma 4.3 (push chain).** OK. The condition 0 < hτ_c < min{1, a−q_{n0−1}} gives max{q_{n0−1}, a−1} <
  j_1 < … < j_{n0} < a. Each push removes the current minimum and inserts j_c above the current maximum. Each
  implication uses only P(N−1) and the next configuration, so there is no circularity. This is the repair of D1.
- **Lemma 4.4 (confluent expansion).** OK. Terms with repeated derivative orders vanish, and distinct orders sum
  to at least C(n,2), with equality only for {0..n−1}. The sign of the column permutation combines with the
  Leibniz formula to give det[y_t^k] = V(y).
- **Lemma 4.5 (S-identity).** OK.
  - The first-row expansion gives cofactors V(z_{≠c}).
  - The relation V(z_{≠c}) = V(z)(−1)^{c−1}/∏_{t≠c}(τ_c−τ_t) holds; I recomputed the sign as
    (−1)^{(n−c)+(n−1)} = (−1)^{c−1}.
  - The partial fractions are correct: A_c = τ_c^{n−1}/∏(τ_c−τ_t), the difference is a polynomial that tends to
    0, and comparing u^r coefficients gives the sum.
  - S = V(z)·h_{A−n}(τ) > 0.
- **Lemma 4.6 (cluster).** OK.
  - Row 0 is (hτ_c)^{a−1}/(a−1)! on the cluster and 0 on the x's. The Laplace signs are (−1)^{c−1}.
  - Lemma 4.4 applies with d = m−1, n = n0−1, d−n = N.
  - The left derivatives of order k ≤ n0−2 ≤ a−4 equal the two-sided ones, by continuity of f^{(k)}.
  - The h^e coefficient is S·H/((a−1)!∏k!) with e = a−1+C(n0−1,2). This is the repair of D2.
- **Lemma 4.7.** OK. H_0 = K_{m−1,a+1}(x) with x ∈ Ω°_{m−1,a+1}. H_1 = K_{m−1,a+1}(a,x), where the value a is kept
  in Ω°_{m−1,a+1} (repair of D4). For n0 ≥ 3 the claim is (C).
- **§4.8 (Theorem G).** OK.
  - P(0) follows from Corollary 3.2.
  - P(N): x ∈ D_{n0}, so H > 0. Lemma 4.6 gives h_1 ≤ 1/τ_1. Take h < min{h_0, h_1}, which gives
    κ(h) = K(s^{(n0)}) > 0, and Lemma 4.3(d) completes the step.
  - Every s ∈ Ω° has ν ≤ m−1 beyond-points.
- **§4.9 (necessity).** OK. Lemma 4.6 does not use (A), (B) or (C), and the cluster configuration lies in Ω°_{m,a}
  by Lemma 4.1.
- **Corollary 5.1.** OK.
  - b(μ) = a+m−μ ≥ μ+1.
  - The (B) hypothesis at stage μ is the conclusion G\*(μ−1, b(μ−1)) of the previous stage.
  - The base case is G\*(1,b) = {M_b > 0 on (0,b)}.
  - Lemma 2.3 is applied m−m′ times.
  - The inventory counts are correct: m(m+1)/2−1 Wronskian items and C(m−2,2) Hermite items, the largest in m−3
    variables.
- **Theorem 6.1.** OK.
  - The chain is (5,7) ← (4,8) ← (3,9) ← (2,10) ← (1,11), and b ≥ μ+1 holds at every stage.
  - The (C) instances and domains are exactly H_2^{(4,8)} on (8,11)∖Z, H_3^{(5,7)} on (7,11)∖Z, and
    H_2^{(5,7)} on {7<x_1<x_2, x_1<10, x_2<11} ∖ Z². The last is the union of the 9 cells (c_1,c_2) with
    c_1 ∈ {7,8,9} and c_1 ≤ c_2 ≤ 10.
  - On diagonal cells H_2 is antisymmetric in (x_1,x_2), so H_2 = (x_2−x_1)·Q. Certifying Q on the open square
    suffices.
  - That makes 14 Wronskian items (W_1 is trivial) and 3 Hermite items. All were re-certified independently
    (below). This is the repair of D6.
- **§7 and §8 factual claims.** Spot-checked against `../stress/logs/summary.json` and
  `../stress/logs/neg_controls.json`:
  - the 20 negative-control pairs;
  - for the chains (6,8), (7,11) and (8,13), every ECT item and every N = 1 item is exact-OK;
  - the N ≥ 2 counts 3/6, 6/10 and 10/15;
  - about 63k direct Ω° points per pair.
  All agree with the text, except the wording in D2 below.

**Earlier defects D1–D6** (from `../review/REPORT.md`). All six are repaired, at the locations given in the
§0 table of GLUING.md: D1 in Lemma 4.3, D2 in §1.6 with Lemmas 4.4 and 4.6(4), D3 in Definition 1.4, D4 in
Definition 1.3 with Lemma 4.1, D5 in Lemma 3.1 step 4, and D6 in the §6 table with `verify.py`.

## Defects

None are blocking or major.

- **D1 (minor; §6, "How the certificates cover the domains", second bullet).**
  - Problem: "exact Sturm root counts" is listed as a positivity certificate on its own. A root count of zero
    shows only that the sign is constant on the open piece; the sign at one point is also needed.
    `indep_sturm.py` does check W(1/2) > 0, so nothing computed is wrong; the sentence is incomplete.
  - Repair: write "exact Sturm root counts together with the sign at one point".
- **D2 (minor; §5, last paragraph; §7, item N).**
  - Problem: the text says (A) fails "in every known negative case with a ≥ m+1". Only 6 of the 20 witnesses are
    independent: 5 come from `hunter/witnesses_final.json` and 1 from `theory/counterex.txt`. The other 14 were
    constructed by `stress/neg_controls.py` itself, as clusters at a point where a Wronskian is negative. For
    those 14 the failure of ECT is built in.
  - Repair: say "6 recorded witnesses plus 14 witnesses constructed from negative Wronskians", and note that this
    is consistency evidence only.
- **D3 (minor; §0, the "What this file does" paragraph).**
  - Problem: the paragraph says the only tools are linear algebra, one-variable calculus and Fubini. Lemma 4.5 also
    uses a rational-function and power-series argument. That argument is elementary and fully given, so this is
    a description issue only.
  - Repair: add "and partial fractions".

## Independent checks

1. **Cited runner.**
   - Command: `python3 -I -B verify.py` in `..`.
   - Output: `verify_rerun.log` (sha256 `1a7aeb09…`), ending `GLUING VERIFY: ALL PASS`; all 10 items PASS.
   - Before and after this run I compared the listing of `../../order5/order-kernel/theory/`, and it was
     unchanged. The author scripts wrote nothing.
   - I read `ect_strict.py`. It accepts a leaf only if its Bernstein coefficients are ≥ 0 and not all 0, and it
     checks the exact value at every leaf endpoint inside (0,a). This is sound.
2. **Earlier referee's runner.**
   - Command: `python3 -I -B verify.py` in `../review/checks`.
   - Output: `review_checks_rerun.log`, `VERIFY: ALL PASS` with 6/6 checks passing.
3. **My own exact check.**
   - Command: `python3 -I -B my_check.py` (sha256 `f605602b…`).
   - Output: `my_check.log` (sha256 `5ad8eba4…`), ending `MY_CHECK: ALL OK`.
   - The code is my own and uses only Fractions. It covers the following.
   - **B-splines.** Truncated-power pieces equal Cox–de Boor pieces for q ≤ 15. C^{q−2} holds at every knot, with
     a jump in order q−1. The end pieces match Lemma 2.1(iv), and E(n,k) = (n+1)! M_{n+2}(k+1) for n < 12.
   - **(A) at all four stages, by Sturm.**
     - Each W_k is a Leibniz determinant of the piece polynomials.
     - On every open unit piece I removed any endpoint roots, counted distinct roots with a Sturm sequence
       (0 roots), and checked a positive value at the midpoint.
     - At every interior knot the left and right values are equal and positive.
     - Result: 14 Wronskians on all pieces of (0,b).
   - **(C), one-variable.**
     - U_1^{(k)}(a) was computed from the left and the right piece; the two agree (two-sided derivatives).
     - Sturm counts plus a midpoint sign give H_2^{(4,8)} > 0 on (8,9), (9,10), (10,11) and H_3^{(5,7)} > 0 on
       (7,8), …, (10,11).
   - **(C), H_2^{(5,7)}.**
     - Method: my own tensor-Bernstein certifier, which correctly handles interior edges under subdivision.
     - Diagonal cells: I did not use polynomial division. Instead I replaced the x_2 column by the exact divided
       difference (P(x_2)−P(x_1))/(x_2−x_1). This is a different route from both earlier codes, and I checked it
       against H/(x_2−x_1) at a sample point.
     - Result: all 9 cells certified without subdivision.
   - **Lemma 4.2.** 84 random exact configurations on (3,9), (4,8), (5,7) and (6,8), with every n0 and with
     integer below-points. The six-bracket identity holds exactly, all five auxiliary configurations lie in the
     claimed Ω°, and the brackets have the claimed signs.
   - **Lemmas 4.5–4.6.** 16 exact h-expansions over (4,8), (5,7), (6,8) and (5,6), with every n0. All coefficients
     below h^e vanish, the h^e coefficient equals S·H/((a−1)!∏k!) exactly, and S equals both the defining sum and
     V(z)h_{a−n0}(τ).
   - **G\*(5,7) spot check.** 400 exact Ω° points, with K ≤ 0 at none.
4. **Non-vacuity controls.**
   - Command: `python3 -I -B neg_check.py`. Output: `neg_check.log`, `NEG_CHECK: ALL CONTROLS BEHAVE`.
   - The same routines reject ECT(6,7) (W_6, 2 roots on (1,2)) and ECT(5,6) (W_5, 2 roots on (1,2)).
   - W_6(13/8) < 0 at a = 7, and W_5(59/40) < 0 at a = 6.
   - K_{6,7}(4/3, 3/2, 5/3, 11/6, 2, 13/6) = −1.43e−31.
   - The bivariate certifier rejects two polynomials that are negative inside the box. It accepts a positive one
     that needs subdivision.

## Status boundary

- **Verdict scope.** The verdict covers only `../GLUING.md` at sha256 `e14a5f2a…b3b9`. It covers Lemmas 2.1–2.3,
  3.1–3.3, 4.1–4.7, Theorem 4.0 with its necessity statement, Corollary 5.1 and Theorem 6.1.
  - Theorem G is a correct conditional reduction.
  - Theorem 6.1 (K_{5,7} ≥ 0 on all ordered s, hence K_{m,7} ≥ 0 for m ≤ 5; G\*(2,10), G\*(3,9), G\*(4,8) and
    G\*(5,7)) is correct as a computer-assisted result. Its 17 finite inputs were certified by three
    independent codes, including mine.
- **Not covered.** R1, L1–L4, Schoenberg–Whitney, strictness (S1/S2), C3 (Mao, arXiv:2608.29224, Thm 2.5), the
  draft's Theorems 2–3, `small_D.py`, the order-6 addendum, and the stress scripts beyond the summary claims
  spot-checked above.
- **Orders ≥ 6.** This review proves nothing about them. Corollary 5.1 still needs the following certificates:
  - for (6,8): 3 Hermite items with N ≥ 2;
  - for (7,11): 6 such items, up to 4 variables;
  - for (8,13): 10 such items.
  The 1-D chain checks cited from `../stress/` were not re-run here. Whether orders ≥ 7 are "cheap" is not
  assessed. By §4.9, any strictly negative Hermite value at the top stage forces K_{m,a} < 0.
- **Formalisation and independence.** There is no Lean formalisation; the certificates are exact rational
  Python. This review is by a fresh session under the same operator. Acceptance on a shared ledger still needs
  review by a different GitHub owner.
