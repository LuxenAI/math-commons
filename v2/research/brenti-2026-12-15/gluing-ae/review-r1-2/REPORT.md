minor

# Referee report, lens 2 (analysis and algebra): `gluing-ae/GLUING-AE.md`

- **File reviewed:** `gluing-ae/GLUING-AE.md`, sha256 `fe475b76d66e39a76bb748d4e139fabbb011ab75a0998004df091007d5e11e5a`.
  The hash was the same at the start and at the end of this review.
- **Inputs read** (hashes checked against GLUING-AE §8 and found equal): `gluing/GLUING.md` (`e14a5f2a…b3b9`),
  `order7plus/ADDENDUM.md` (`5276a8cb…128b`), `order7plus/README.md` §8, and the certificates
  `order7plus/certs/chain_m{5_a7,6_a8,6_a7,7_a11,8_a13}.json`, `chain_m10_a17_leafc.json` and
  `leafc_m10_a17_P_part{10-4,9-3}.json`. The author's points files and logs in `gluing-ae/checks/logs/` were read as
  data only. Their sha256 values equal those in §8.
- **Independence.** I did not read any earlier referee report of this file. I did not open the author's scripts
  (`ae_checks.py`, `replay_points.py`, `explore_r10.py`). My checks were written from the definitions in GLUING §1.
  This is still a same-operator review, not review by a different GitHub owner.
- **Verdict: minor.** Every lens-2 claim was re-derived by hand. None of them is wrong. The exact checks that I
  wrote and ran agree with every number in the file that I tested. The defects are one incomplete hypothesis list
  (D1, which belongs to lens 1 but was found here) and wording points (D2–D4). None of them changes a statement of
  Theorem 4.1, Corollary 5.1 or Lemmas 3.2–3.5, or the idea of a proof.

## 1. Re-derivation, claim by claim (lens 2)

### 1.1 Smoothness and one-sided versus two-sided derivatives at the knot a

- GLUING Lemma 2.1(iii) gives M_q ∈ C^{q−2}. So M_{a+1+i} ∈ C^{a−1+i} ⊆ C^{a−1}.
- H uses derivatives of order k ≤ n0−2 ≤ m−3. Since a ≥ m+1, k ≤ a−4 < a−1. For f ∈ C^k that agrees with the
  polynomial P on [a−1, a], f^{(k)}(a) = lim_{y→a−} P^{(k)}(y) = P^{(k)}(a). Hence P^{(k)}(a) = U_1^{(k)}(a), the
  two-sided derivative. This is the claim in the preamble of §3 and in Lemma 3.3(c). Correct.
- Check A2 confirms it exactly for q ≤ 27: at every knot, derivatives of order ≤ q−2 agree from both sides, and the
  order q−1 jumps. Check A3 shows that the order-a derivative of M_{a+1} really jumps at a. So the bound k ≤ a−1 is
  sharp, and H never reaches it.

### 1.2 Lemma 3.2 (H ≥ 0 from K_{m−1,a+1} ≥ 0 at ordered points)

I re-derived each step.
- **Degenerate cases.** If two x's are equal, or if n0 ≥ 2 and x_1 = a, two columns of H are equal. If n0 = 1,
  then H_0 = K_1(x) with x ordered.
- **Choice of y.** y_t = t−n−1 gives V(y) = ∏_{t<t′}(t′−t) = ∏_{k=1}^{n−1} k! = ∏_{k<n} k!.
- **The ordered tuple.** For 0 < h < 1/n we have a−1 < a−hn ≤ a+hy_t < a ≤ x_1. So p(h) is ordered, and its first n
  entries lie in the piece [a−1, a].
- **Applying GLUING Lemma 4.4.** It applies with d = m−1, n = n0−1 ≤ d and d−n = N. The h^{C(n,2)} coefficient is
  V(y)/∏k! · det[P(a), …, P^{(n−1)}(a), B] = H(x), by 1.1 with n−1 = n0−2.
- **Sign.** If H(x) < 0, then D(h) = h^{C(n,2)}(H(x) + hψ(h)) < 0 for small h > 0, which contradicts K_1(p(h)) ≥ 0.

The conclusion holds on the whole closed set {a ≤ x_1 ≤ … ≤ x_N}, with no upper bound on x_N, as stated. The
hypothesis follows from G_ae(m−1,a+1) by Lemma 2.1, since b = a+1 ≥ 2. Correct.

### 1.3 Remark 3.2′ (the Q form)

- **Antisymmetry.** Swapping y_t and y_t′ swaps two columns of Φ_x. So Φ_x is alternating.
- **Divisibility by V.** For t < t′, regard Φ_x as a polynomial in y_t′ over R[the other y's]. It has the root
  y_t′ = y_t, so (y_t′ − y_t) divides it. These linear forms are pairwise non-associate primes of the UFD R[y], so
  their product V(y) divides Φ_x. The file compresses this into one sentence (D2).
- **Positivity.** Q_x ≥ 0 on {a−1 < y_1 < … < y_n < a}, because Φ_x = K_1(y,x) ≥ 0 and V > 0 there. By continuity
  Q_x(a,…,a) ≥ 0.
- **The value at (a, …, a).** V(a+hy) = h^{C(n,2)}V(y), and Q_x(a+hy) = Q_x(a,…,a) + O(h). Comparing h^{C(n,2)}
  coefficients with Lemma 4.4 gives V(y)Q_x(a,…,a) = V(y)H/∏k!. So Q_x(a,…,a) = H(x)/∏_{k<n} k! for any direction
  y with distinct entries. Correct.
- **Exact check (confluent).** This was checked in 51 cases over (4,8), (5,7), (6,8), (7,11) and (8,13), for every
  n0 ≥ 2, with x in D and also with x at integer points of the closed set. For each case:
  - D(h) was obtained as an exact polynomial, by interpolating at deg+1 integer nodes, with deg = n(a+m−2);
  - it has no term below h^{C(n,2)};
  - its h^{C(n,2)} coefficient is V(y)H(x)/∏k!;
  - the quotient by V(y) is the same for the file's direction y_t = t−n−1 and for a random second direction;
  - the interpolated D(h_0) equals K_{m−1,a+1}, computed directly with truncated powers, at the ordered tuple;
  - H ≥ 0 and D(h_0) ≥ 0.

  There were 0 failures.

### 1.4 Lemma 3.3 (cells, components, polynomiality)

- **(a) Shape of the cells.** If c_r < c_{r+1}, then x_r < c_r+1 ≤ c_{r+1} < x_{r+1}. So the order between groups is
  automatic, and C_c is the product, over the groups, of the open simplices {c < x_r < … < x_{r+g−1} < c+1}. Each
  such simplex is nonempty, open and convex.
- **(b) Decomposition of D.** The floor map sends D into 𝒞, because x_r < b+n0+r−1 and c_r is an integer, so
  c_r ≤ b+n0+r−2. Conversely C_c ⊆ D, because x_r < c_r+1 ≤ b+n0+r−1 and the x_r are not integers. The floor vector
  determines the cell. The cells are disjoint, open and connected, and they cover D. So each is closed in D, and they
  are exactly the components of D.
- **(c) Polynomiality.** On [c_r, c_r+1], U_1 = P^{(c_r)} holds on the closed interval, since all orders are ≥ 2.
  The derivative columns are constant and rational.
- **The several-x-per-interval case** is handled correctly: the only extra constraint is the strict order inside a
  group.
- **Checks.**
  - *Count formula.* #𝒞 = C(2N+n0−1,N) − C(2N+n0−1,N−1) holds for 85 pairs (n0, N), including all n0, N ≤ 7. It is
    independent of b.
  - *Decomposition.* 50,727 random points of D have their floor vector in 𝒞 and lie in that cell. A point of every
    cell lies in D and in no other cell.
  - *Polynomiality.* H = Ĥ_c holds exactly at a point of every cell of every n0 ≥ 2 item of (4,8), (5,7), (6,8) and
    (7,11), and at closure points with integer coordinates and ties (840 points). Ĥ_c was built from pieces
    constructed by repeated integration (the definition). H was built from truncated powers and two-sided
    derivatives.

### 1.5 Lemma 3.4 and the certification remarks

- **"Not identically zero."** If H(p) ≠ 0 at some p ∈ C_c, then trivially H ≢ 0 on C_c. The content of the lemma is
  the converse direction used in Lemma 3.5: on the connected open set C_c, H is the single polynomial Ĥ_c. So one
  nonzero value makes Ĥ_c a nonzero polynomial, and by M1 its zero set is null.
- **Positivity.** H(p) > 0 follows only under the lemma's hypothesis K_{μ−1,b+1} ≥ 0 at ordered points (see D3).
  Correct.
- **Schwartz–Zippel remark.**
  - The degree bound deg Ĥ_c ≤ N(b+μ−2) is right. The pieces of M_{b+μ−1} have degree b+μ−2.
  - I checked (check `grid`) that all 23,646 recorded first points lie on a product grid inside C_c. In a group of
    size g, the k-th coordinate is taken from {c + (k−1)/g + t/(1009g) : 1 ≤ t ≤ 1008}. So the description "product
    grid ∏ S_r ⊂ C_c with |S_r| = 1008" is accurate.
  - The probability statement is heuristic, because the seeds are fixed. It is not a proof step and is not used as
    one.

### 1.6 Lemma 3.5 (H ≥ 0 on D and H > 0 a.e. on D)

- **n0 = 1.** D_1 ⊆ Ω_{m−1,a+1}: the bound at index r−1 is (a+1)+(r−1) = a+r, which is the D_1 bound. On D_1,
  H_0 = K_1. So Z_H^1 lies inside the null set of (B_ae).
- **n0 ≥ 2.** Z_H ∩ C_c = {Ĥ_c = 0} ∩ C_c, which is null by (C_ae) and M1. D is a finite union of cells.
- **Measurability.** H ≥ 0 comes from Lemma 3.2 through Lemma 2.1, so Z_H = {H = 0} is relatively closed in the open
  set D, hence Borel. Correct.
- **The n0 = 2 remark.** H_1(x) = K_1(a,x) is the restriction of K_1 to the null hyperplane {p_0 = a}. So (B_ae)
  says nothing directly there, and the inclusion of n0 = 2 in (C_ae) is the right repair. The phrase "gives nothing"
  is informal (D4).

### 1.7 Theorem 4.1: the lens-2 parts

- **Part 3.** It follows from Lemmas 3.2 and 3.5 and does not use (A). Correct.
- **Equivalent forms.** Given (B_ae), the following are equivalent for each n0 ≥ 2:
  - (C_ae) for that n0;
  - Ĥ_c ≠ 0 for every c ∈ 𝒞;
  - H > 0 a.e. on D_{n0};
  - one point with H ≠ 0 in every cell.

  Each implication uses only 1.4–1.6, and H ≥ 0 from (B_ae). Correct.
- **Rest of the proof (read in passing).** I also read the strata, Lemmas 4.2–4.4, the quantifier order and the
  descending pushes. I found no error apart from D1. A small exact check (`misc`) of identity (4.1) with free j
  satisfying (4.2) agrees: the tuples T2_c, T3_c, T4_c and T6_c, their memberships and their signs, over 36 chains
  and 93 pushes on (4,8), (5,7) and (6,8). So does the Lemma 2.3 factorisation K_{m,a}(s,t) = M_{a+m−1}(t)K_{m−1,a}(s).
  The detailed audit of the measure argument belongs to lens 1.

### 1.8 Corollary 5.1: bookkeeping

- **Offsets.** b(μ) = a+m−μ, so b(μ)+1 = b(μ−1). Then (B_ae) at stage μ is G_ae(μ−1, b(μ−1)), which is the
  induction hypothesis. Also b(μ) ≥ 2m+1−μ ≥ μ+1, so Theorem 4.1 applies at every stage μ ≥ 2.
- **Ranges of n0.** Stage μ needs (C_ae) for exactly 2 ≤ n0 ≤ μ−1. Stage μ = 2 needs none. n0 = 1 is never a gate
  item: it is covered generically by (B_ae) in Lemma 3.5.
- **Number of items.** Σ_{μ=3}^{m}(μ−2) = C(m−1,2). This exceeds the strict count C(m−2,2) by m−2, namely the n0 = 2
  items. Correct.
- **The m′ < m statement.** (c) applies Lemma 2.3 m−m′ times. Each application keeps the offset a and needs only
  a ≥ 2, so G_ae(m′,a) holds for every m′ ≤ m, followed by Lemma 2.1. Theorem 7.1 uses (c) in exactly this way, with
  the same θ for every m ≤ r.
- **(d).** It is Lemma 3.2 at stage μ, with input (a) at stage μ−1. For μ = 2 it reads M_{b(1)} ≥ 0. Correct.
- **Cell totals** (check `cells`), exactly from the formula, which was checked against direct enumeration up to
  m = 10 by the gate runs:

  | m | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
  |---|---|---|---|---|---|---|---|---|
  | cells | 37 | 126 | 422 | 1,422 | 4,853 | 16,786 | 58,775 | 208,000 |

  All of them equal the file's values. The value 208,000 is exact, not rounded.
- **Item 3,432.** The 3,432 cells of H^(10,17)_2 (N = 7, n0 = 3) agree: C(16,7) − C(16,6) = 3,432.

### 1.9 Section 4.7: (A) cannot be dropped

All of these were recomputed exactly (check `gate67`):
- W_6(M_7, …, M_12) < 0 at 57/32 and at 7/4, while W_1, …, W_5 are > 0 at 7/4.
- K_{6,7} at the recorded witness is < 0, it equals the stored value, and the witness lies in Ω_{6,7}. All its
  coordinates are < 7, so it lies in the stratum Ω^0, where only (A) acts. This is consistent with the theorem.
- In `chain_m6_a7.json`, every item with μ ≤ 5 passes and ECT(6,7) is recorded as failing.
- My own gate on the (6,7) chain gives H > 0 at a point of every one of its 126 cells.

## 2. Exact checks

Everything is in `ref_checks.py` (stdlib only, int/Fraction, no floating point). The pieces of M_q are built from
the definition by repeated integration, and the values by the truncated-power formula. The two agree (A1). H is
evaluated in two ways: by Fraction elimination, and by integer Bareiss after positive row scaling by (q−1)!·L^{q−1}.
The two give the same sign (A4, and every 10th or 50th cell in the large gates).

Run, one process, about 70 s:

    cd gluing-ae/review-r1-2 && nice python3 -I -B ref_checks.py A cells confluent census7 census census10 \
        gate67 controls misc grid gate gate10 replay > ref_checks.log 2>&1

Result: 72 checks, 0 failures, `REFEREE CHECKS: ALL PASS`.

| file | sha256 |
|---|---|
| `ref_checks.py` | `1c0a5c5221fb54f9fe03ab17aa559e739c10c46bc01a0a74493689659c735963` |
| `ref_checks.log` | `4534e3821cc590e4f48deb985e61ba5f3d1df4f9514607decc4bcec8aa5916e7` |

| check | result |
|---|---|
| A1–A3 | pieces equal truncated powers (1,131 comparisons). At every knot, derivatives of order ≤ q−2 are two-sided and order q−1 jumps (6,903 matches, 403 jumps). M_{a+1}^{(a)} jumps at a |
| cells | count formula; b-independence; D = ⊔ C_c; H = Ĥ_c on cells and closures; chain totals for m = 5..12 (§1.4, §1.8) |
| confluent | Lemma 3.2 and Remark 3.2′, 51 cases, 0 failures (§1.3) |
| census7 | strict-census agreement for (7,11) (§3) |
| census, census10 | the same for (5,7), (6,8) and (8,13). The total of 328,200,627 minors for (8,13) matches ADDENDUM §3.4. For (10,17), 27 strict items have a census, whose `tops` equal my cells and which pass with neg = 0. The only strict item without a census is H^(10,17)_2, as the file says |
| gate (own points) | denominator 1013, own seeds and my own cell enumeration. H > 0 at one point of every cell: (5,7) 37, (6,8) 126, (7,11) 422, (8,13) 1,422, (9,15) 4,853, (10,17) 16,786. 0 exact zeros, 0 negatives. For (5,7)…(8,13), Ĥ_c(p) = H(p) at every one of these points |
| replay | the author's 23,646 recorded points, evaluated with my evaluator. The item list equals Corollary 5.1. The recorded cells equal my enumeration. Every point is in D and in its cell, with H > 0 |
| grid | the recorded points lie on the product grid described in the Lemma 3.4 remark |
| gate67 | §1.9 |
| controls | on the 10 strict items of (7,11): with U_1′(b) negated, every item shows negative values; with U_1′(b) replaced by U_1(b), H ≡ 0 at all points. So the gate can fail |
| misc | Lemma 2.3 factorisation (59 cases); push identity (4.1) with free j (93 pushes) |

## 3. Strict-census agreement for (7,11)

Source: `order7plus/certs/chain_m7_a11.json` (sha256 `4982271e…c10c`).
- **Items.** Its (C) items are exactly the strict items {(μ, 18−μ, n0) : 4 ≤ μ ≤ 7, 3 ≤ n0 ≤ μ−1}. There are 10 of
  them, which is C(5,2).
- **Per item**, each of the following holds:
  1. `pass` is true and `failures` is empty;
  2. the certificate's `tops` equal my enumeration of 𝒞;
  3. the certificate's derivative block `F` equals, row by row up to a positive factor, the two-sided derivative
     columns U_1^{(k)}(b), k ≤ n0−2, computed here from truncated powers. So the census decided the same function H as
     the gate;
  4. my H is > 0 at an own point of every cell, as the census implies.

| item | N | cells = tops | census minors (zero) |
|---|---|---|---|
| H^(4,14)_2 | 1 | 3 | 51 (18) |
| H^(5,13)_2 | 2 | 9 | 2,142 (1,039) |
| H^(5,13)_3 | 1 | 4 | 68 (19) |
| H^(6,12)_2 | 3 | 28 | 85,850 (47,274) |
| H^(6,12)_3 | 2 | 14 | 3,434 (1,412) |
| H^(6,12)_4 | 1 | 5 | 85 (20) |
| H^(7,11)_2 | 4 | 90 | 3,403,179 (2,001,829) |
| H^(7,11)_3 | 3 | 48 | 156,468 (75,967) |
| H^(7,11)_4 | 2 | 20 | 5,015 (1,818) |
| H^(7,11)_5 | 1 | 6 | 102 (21) |

- **Total.** The total is 3,656,394 minors, equal to ADDENDUM §3.4.
- **n0 = 2 items.** The five n0 = 2 items of (7,11) have no census:
  - H^(3,15)_1: 2 cells;
  - H^(4,14)_1: 5 cells;
  - H^(5,13)_1: 14 cells;
  - H^(6,12)_1: 42 cells;
  - H^(7,11)_1: 132 cells.

  The gate covers them, and my own evaluation is positive on all of them. Together with the 227 strict cells this
  gives 422.

## 4. Defects

**D1 (minor; Lemma 4.4, line 400).**
- *Problem.* The hypothesis line reads "Assume (B_ae) and P_ae(N−1)", but the conclusion "E_2 is null" needs
  Z_H^{n0} to be null. The proof gets that from Lemma 3.5, which also assumes (C_ae) for n0 ≥ 2. Without (C_ae) the
  claim is false in general: if H ≡ 0 on a cell, E_2 has positive measure.
- *Effect.* Theorem 4.1 assumes (C_ae), so it is not affected.
- *Repair.* Add "(C_ae)" (or "the hypotheses of Theorem 4.1") to the assumptions of Lemma 4.4. Alternatively, state
  E_2 null "under (C_ae), by Lemma 3.5".

**D2 (minor, wording; Remark 3.2′, line 216).**
- *Problem.* The step "vanishes on every hyperplane …, and since R[y] is a UFD, Φ_x = V(y)Q_x" skips two facts.
  First, vanishing on {y_t = y_t′} gives the factor (y_t′ − y_t), by the factor theorem in y_t′ over the other
  variables. Second, these linear forms are pairwise non-associate primes, so their product divides Φ_x.
- *Also.* The coefficient comparison needs V(y) ≠ 0, which holds for distinct y.
- *Repair.* Add one sentence. The remark is not used by Lemma 3.2's proof.

**D3 (minor, wording; §0 item 3, line 33).**
- *Problem.* "The value is then automatically > 0" is true only under the hypothesis of Lemma 3.4, that
  K_{μ−1,b+1} ≥ 0 at ordered points. In the chain that hypothesis is supplied by the stage below. The gate computation
  itself does not use it, so a positive value is a consistency check, not a consequence of the evaluation.
- *Repair.* Write "> 0 (given the lower stage, Lemma 3.4)".

**D4 (minor, wording; lines 257 and 296).**
- *Cell-count formula.* The file says the formula was "observed and checked … not proved". It is the classical ballot
  number, and it can be proved in one line. Put c′_r = c_r − b. The sequences 0 ≤ c′_1 ≤ … ≤ c′_N with
  c′_r ≤ r + (n0−1) − 1 are counted by the reflection principle as C(2N+k,N) − C(2N+k,N−1), with k = n0−1. The file
  may cite or prove it, or keep the caveat. It is used only in cost estimates.
- *"Gives nothing".* "For n0 = 2, (B_ae) alone gives nothing" is an informal statement about the method. Better:
  "(B_ae) gives no information on the null hyperplane {p_0 = a}, so it does not yield H_1 ≢ 0 on cells".

No blocking or major defect was found in lens 2.

## 5. Status boundary

**Established by this review**, for the text with sha256 `fe475b76…e11e5a`:
- the lens-2 arguments are correct, up to D1–D4. These are:
  - the confluent limit (antisymmetry, divisibility by V, Q(a,…,a) = H/∏k!, left versus two-sided derivatives,
    smoothness orders);
  - the exact description of the cells, their being the components of D, and polynomiality of H on cells, including
    groups of several x_r in one unit interval;
  - the one-point certificate;
  - H ≥ 0 from (B_ae) and H > 0 a.e. from (B_ae) + (C_ae);
  - the bookkeeping of Corollary 5.1.
- An independent evaluator, written here from the definitions, confirms (C_ae) on every cell of the chains (5,7),
  (6,8), (7,11), (8,13), (9,15) and (10,17), at its own points and at the author's recorded points.
- The strict census agrees for (7,11), and also for (5,7), (6,8), (8,13) and the 27 censused items of (10,17).

**Not established by this review:**
- A full audit of the measure-theoretic step (§4.3–4.5; lens 1), beyond the reading and small checks reported in
  §1.7.
- The TP_r assembly: Proposition 7.2, Theorem 7.3, ADDENDUM §5, and C1–C3.
- S2(10,17), and the ECT certificates at any order. These were not re-run.
- Corollaries 7.4 and 7.5 as theorems.
- Anything at order ≥ 11.

This review ran in the same operator's environment. It is not review by a different GitHub owner, and it is not a
Lean formalisation.
