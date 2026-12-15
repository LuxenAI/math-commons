pass

# Referee report: Lemma E, Plücker identity (5.2), Theorem G (5.3) and Theorem 1 (§7) of the order-kernel theory draft

- **File under review:** `../../order5/order-kernel/theory/PROOF-DRAFT.md`
  - sha256 `de768012a54f6827887ed4c1d551a5cf02a6be65e950963bdbc58cd2aa93f85f`
  - last commit touching it: `34ba4a8`
  - This verdict applies only to that text.
- **Sections in scope:**
  - §1 definitions;
  - §2 L5 (zero block, Ω, closure (i));
  - §5.1 Lemma E;
  - §5.2 Plücker identity;
  - §5.3 Theorem G, including the "Necessity" remark;
  - §7 Theorem 1 and its proof;
  - the §6 certificates that Theorem 1 uses.
- **Schema verdict:** `correct`. Every step was re-derived, and nothing at blocking or major level was found. Six
  minor presentation defects are listed below; none of them affects validity.
- **Evidence boundary:** I did not open author attempts, ledgers, chats or prior reviews.

## Target match

The assignment names these targets: Lemma E (ECT ⇒ strict positivity), the Plücker identity, and Theorem G
(gluing). Theorem G says: for a ≥ m+1, (A) ECT(m,a), (B) G\*(m−1,a+1) and (C) H_{n0−1}(x) > 0 for
3 ≤ n0 ≤ m−1 together imply G\*(m,a), meaning K_{m,a} > 0 on Ω°_{m,a}. The assignment also covers the
definitions and the Theorem 1 chain.

The draft states exactly these results:
- Lemma E: lines 284–296.
- (5.2): lines 305–317.
- Theorem G: lines 321–331. It assumes m ≥ 2 and a ≥ m+1 and lists (A), (B) and (C). (C) has the explicit
  domain "non-integer a < x_1 < … < x_N, x_r < a + n0 + r − 1".
- Theorem 1: line 416. It states K_{5,7} ≥ 0 on all ordered points, hence K_{m,7} ≥ 0 for m ≤ 5.

The definitions the results depend on are:
- Ω_{m,a} = {0 < s_0 < … < s_{m−1}, s_l < a+l};
- Ω° = Ω with the hyperplanes {s_l = a+t}, 0 ≤ t ≤ m−1, removed;
- ECT(m,a): W_k = W(M_a..M_{a+k−1}) > 0 on (0,a) for k ≤ m;
- G\*(m,a): K_{m,a} > 0 on Ω°_{m,a}.

These definitions are used consistently in §5.3 and §7. Quantifiers, domains and the result kind match the
assignment. The theorem is a conditional reduction, and Theorem 1 is computer-assisted.

Theorem 1 alone is not Brenti's order-5 statement. That also needs R1, L4/SW, strictness and C3, which are not
in this review.

## Claims checked

Notation for the rest of the report:
- U = (M_a..M_{a+m−1}) and U_1 = (M_{a+1}..M_{a+m−1});
- K = det U(·) and K_1 = det U_1(·).

**C0. Definitions (§1, L5).**
- M_q is supported on [0,q], polynomial on unit pieces and C^{q−2}. I checked this exactly for q ≤ 13 with
  independently built splines (`checks/mybs.py`); the (q−1)-st derivative jumps at every knot.
- Ω is open and convex. Ω° is Ω minus finitely many hyperplanes, so it is open and dense in Ω.
- Ω° keeps integer points below a. For the (m−1, a+1) system it also keeps the point a itself.
  - Step 2 relies on this when a below-point is an integer.
  - Step 4 (n0 = 2) relies on it as well. See D4.

**C1. Lemma E.** Correct.
- Step 2: W(u_0 w_0, …) = u_0^k W(1, w_1, …). Expanding along the column (1, 0, …, 0)ᵀ gives W(v_1..v_{k−1}).
  So the v-system consists of m−1 functions in C^{m−2} with nested Wronskians W_k/u_0^k > 0. This is the
  induction hypothesis.
- Step 3: subtracting columns in decreasing order gives row 0 = (1, 0, …, 0). The entries become
  w_i(s_l) − w_i(s_{l−1}) = ∫ v_i. Multilinearity then gives the iterated integral of det[v_i(y_l)].
- Step 4: the integrand is continuous on the box ∏[s_{l−1}, s_l]. It is positive on the open box, where the
  y_l are strictly increasing. So the integral is positive. (The intervals share endpoints, so "disjoint" is
  imprecise; see D5.)

**C2. Application to B-splines.**
- For a ≥ m+1 every M_{a+i} is in C^{a−2} ⊆ C^{m−1}. This is exactly the hypothesis Lemma E needs on I = (0,a).
- This is the only essential use of a ≥ m+1.
- Two other conditions it implies are also needed:
  - n0 − 2 ≤ a − 1, so that the derivatives in H exist and are two-sided;
  - a ≥ n0, so that h_{a−n0} is defined and S > 0.

**C3. Plücker identity (5.2).** Correct for any position of i < j < l relative to ω, and for any deleted row.
- If ω is dependent, every term vanishes. Otherwise f(x,y) = det[ω,x,y] and g(z) = det_{α′}[ω,z] both vanish
  when an argument lies in span ω, so they descend to Q = R^m/span ω, which has dimension 2.
- Φ is trilinear and alternating (I checked the swaps x↔y and y↔z). Hence Φ ≡ 0, which gives
  f(i,l)g(j) = f(i,j)g(l) + f(j,l)g(i).
- Sorting signs: moving x and then y (with x < y) past the elements of ω above them costs (−1)^{π(x)+π(y)}.
  Every term therefore carries (−1)^{π(i)+π(j)+π(l)}.
- Exact check: 300 random integer matrices with a random deleted row (`checks/check_gluing.py`, Part C).
- A second exact check used actual B-splines along 600 pushing chains (Part B).

**C4. Theorem G Step 1 (N = 0).** All points lie in (0,a), so Lemma E applies with (A). Correct. Points at
integers in (0,a) and s_0 close to 0 are covered, because I = (0,a) is open.

**C5. Step 2 bookkeeping.** All entries check.
- Setup: s = (q_0 < … < q_{n0−1} | x_1 < … < x_N) with N ≥ 1, q's in (0,a), and x_r non-integer with
  a < x_r < a+n0+r−1.
- There is no point at a: q < a, and a is a removed hyperplane.
- The table uses j ∈ (q_{n0−1}, a).
- Ω_{m,a} requires x_r < a + index. Ω_{m−1,a+1} requires x_r < a+1+index.

| term | system | points | #below a | index of x_r | bound required | vs. given a+n0+r−1 |
|---|---|---|---|---|---|---|
| K(s) | U | s | n0 | n0+r−1 | a+n0+r−1 | = |
| K_1(ω∪j) | U_1 | q_1..q_{n0−1}, j, x_2..x_N | n0 | n0+r−2 | a+n0+r−1 | = |
| K(s, x_1→j) | U | q_0..q_{n0−1}, j, x_2..x_N | n0+1 | n0+r−1 | a+n0+r−1 | =, N−1 beyond |
| K_1(s∖q_0) | U_1 | q_1..q_{n0−1}, x_1..x_N | n0−1 | n0+r−2 | a+n0+r−1 | = |
| K(s′) | U | q_1..q_{n0−1}, j, x_1..x_N | n0 | n0+r−1 | a+n0+r−1 | =, N beyond |
| K_1(s∖x_1) | U_1 | q_0..q_{n0−1}, x_2..x_N | n0 | n0+r−2 | a+n0+r−1 | = |

Further points:
- The first coordinate is always positive.
- The removed sets are {a..a+m−1} for U and {a+1..a+m−1} for U_1. No point hits them: j and the q's lie
  below a, and the x's are non-integers.
- The identity reads K(s)·(>0) = (>0)·(>0) + K(s′)·(>0). Hence K(s) > 0 whenever K(s′) ≥ 0.
- The induction on N is over all configurations with N−1 beyond-points and any n0. If n0+1 = m it reduces to
  Step 1.
- Exact check: 1920 random chains for 2 ≤ m ≤ 9 and m+1 ≤ a ≤ m+6. Integer below-points and x's near the Ω
  bounds were included. Every membership held (Part A).

**C6. Iterated pushes, choice of h, circularity.** Correct, with D1 (h is left implicit).
- Push c removes the current smallest below-point q_{c−1} and inserts j_c = a − hτ_c. This needs:
  - j_1 > q_{n0−1}, i.e. hτ_1 < a − q_{n0−1};
  - j_c > j_{c−1}, i.e. τ decreasing;
  - j_c < a.
- Step 3 also needs hτ_1 < 1.
- There is no circularity. The chain is s^{(0)} → … → s^{(n0)} = (a − hτ; x), with a single h used throughout.
  K(s^{(n0)}) > 0 is proved directly in Steps 3–4 for all small h. The implications then unwind: each
  K(s^{(c−1)}) > 0 uses only K(s^{(c)}) ≥ 0 and the N−1 induction hypothesis.

**C7. Step 3 (cluster limit).** Correct.
- For 0 < hτ_1 < 1, every cluster point lies in (a−1, a). On that interval each M_{a+i} is a single polynomial
  piece, so K(a − hτ; x) is a polynomial in h.
- Row 0 is M_a(a − y) = M_a(y) = y^{a−1}/(a−1)! for y ∈ [0,1], and M_a vanishes at x > a.
- Laplace expansion along row 0, with columns ordered j_1 < … < j_{n0} (z = −τ increasing), gives cofactor sign
  (−1)^{c−1}.
- Each cofactor column is U_1(a + hz) = Σ_k (hz)^k/k! · U_1^{(k)}(a⁻), a finite sum.
  - In the multilinear expansion, terms with repeated orders vanish.
  - Distinct orders have total at least C(n0−1, 2), with equality only for the order set {0, …, n0−2}.
  - Summing over bijections gives V(z_{≠c}) · det[U_1(a), …, U_1^{(n0−2)}(a), U_1(x)]/∏k!.
  - Here n0−2 ≤ a−4, so the one-sided derivatives in the leading term are two-sided. Derivatives of order ≥ a,
    where M_{a+1}^{(a)} jumps, appear only at higher powers of h.
- Hence K = h^e S(τ) H(x)/((a−1)! ∏_{k≤n0−2} k!) + O(h^{e+1}).
- The sign of S: S = (−1)^{a−1} (−1)^{n0−1} (−1)^{a−n0} V(z) h_{a−n0}(τ) = V(z) h_{a−n0}(τ) > 0. The total
  exponent 2a−2 is even, V(z) > 0 because z is increasing, and h_r > 0 at positive arguments.
- The leading coefficient vanishes only if H(x) = 0.
- Exact checks:
  - S = V(z)h_{a−n0}(τ) symbolically for n0 ≤ 5 and n0 ≤ a ≤ n0+6;
  - 50 exact h-expansions over (m,a) ∈ {(4,8), (5,7), (5,6), (6,7), (6,8), (3,4), (4,5)} and every
    1 ≤ n0 ≤ m−1. All coefficients below h^e are 0, and the h^e coefficient equals the formula exactly.

**C8. Step 4.**
- n0 = 1: H_0(x) = K_{m−1,a+1}(x), with x_r at index r−1 and bound a+r. This is the Ω_{m,a} bound, so (B)
  applies.
- n0 = 2: H_1(x) = K_{m−1,a+1}(a, x). The point a sits at index 0 and is not removed in Ω°_{m−1,a+1}; x_r sits
  at index r with bound a+1+r. So (B) applies.
- n0 ≥ 3: these are exactly the configurations in (C). Since N ≥ 1, n0 ≤ m−1.
- Step 4 is correct. Part A of `check_gluing.py` checks these memberships.

**C9. Necessity remark.** Correct. If H(x) < 0 at an admissible non-integer x, then K < 0 at (a − hτ; x) for
small h.

**C10. L5 passage and closure (i).**
- Zero block: if s_l ≥ a+l, rows 0..l vanish on columns l..m−1, which forces det = 0. If s_0 ≤ 0, then
  M_{a+i}(s_0) = 0 since a ≥ 2.
- So K = 0 off Ω. On Ω∖Ω°, K ≥ 0 by density of Ω° and continuity of K (a ≥ 2).
- Closure (i): put s_{m−1} ∈ (max(s_{m−2}, a+m−2), a+m−1). Then K_m = M_{a+m−1}(s_{m−1}) · K_{m−1}. Otherwise
  s_{m−2} ≥ a+m−2 and K_{m−1} = 0. Correct.

**C11. Theorem 1 chain.** Every stage satisfies a ≥ m+1, and the (C) domains match the certificates exactly.

| stage | a ≥ m+1 | (A) | (B) | (C) instances needed |
|---|---|---|---|---|
| G\*(2,10) | 10 ≥ 3 | ECT(2,10) | G\*(1,11): M_11 > 0 on (0,11) | none |
| G\*(3,9) | 9 ≥ 4 | ECT(3,9) | G\*(2,10) | none (3 ≤ n0 ≤ 2 is empty) |
| G\*(4,8) | 8 ≥ 5 | ECT(4,8) | G\*(3,9) | n0=3, N=1: H_2^{(4,8)}(x), x ∈ (8,11)∖Z |
| G\*(5,7) | 7 ≥ 6 | ECT(5,7) | G\*(4,8) | n0=3, N=2: H_2^{(5,7)}(x1,x2), 7<x1<x2, x1<10, x2<11; n0=4, N=1: H_3^{(5,7)}(x), x ∈ (7,11)∖Z |

L5 then gives K_{5,7} ≥ 0 on all ordered s, and closure (i) gives m ≤ 4.

`hermite_cert.py` matches these instances:
- its pieces are j = a..a+n0−1;
- its 2-D cells are c1 ∈ {7,8,9} and c1 ≤ c2 ≤ 10 (9 cells);
- the Laplace sign (−1)^{p1+p2+2r+1} is correct;
- the 2×2 minor orientation is correct;
- the synthetic division by (v−u) is correct, with the remainder asserted to be zero;
- certifying the quotient on the whole square suffices for the triangle.

**C12. Certificates.**
- The author scripts were re-run and every output reproduced the logged result (see Independent checks).
- I re-certified every Theorem 1 input with separate code using different methods (see Independent checks).

## Defects

None blocking, none major.

- **D1 (minor; §5.3 Step 2, lines 355–358, and Step 3 item 3).** The admissible h and the order of pushes are
  left implicit.
  - Repair: add "Fix τ_1 > … > τ_{n0} > 0 and 0 < h < min{1, a − q_{n0−1}}/τ_1, then shrink h further for
    Step 3. Push c removes the current smallest below-point q_{c−1} and inserts j_c = a − hτ_c, which exceeds
    every current below-point."
- **D2 (minor; Step 3 item 3, lines 363–364).**
  - Problems:
    - The multilinear expansion is only asserted.
    - V is never defined.
    - The left one-sided Taylor expansion is not reconciled with the two-sided derivatives in H.
  - Repair: insert the argument of C7 above. That means defining V(z) = ∏_{c<c′}(z_{c′} − z_c) over columns
    ordered by increasing z, showing the minimal order C(n0−1,2) is attained only by {0..n0−2}, and noting that
    left derivatives of order ≥ a enter only at higher powers of h.
  - `leadterm_check.py` is only a float-ratio sanity check. The exact replacement is `checks/check_leadterm.py`.
- **D3 (minor; §1 lines 53–54).** ECT(m,a) assumes W_k is defined at the knots in (0,a), which needs a ≥ k+1.
  - Repair: state "for a ≥ m+1" in the definition, or define W piecewise and require continuity.
  - This does not affect Theorem G, which assumes a ≥ m+1.
- **D4 (minor; §1 line 50).** Ω° leaves the index l implicit ("for every l"). It also does not say that integer
  points below a, and a itself for the (m−1, a+1) system, are kept.
  - Step 2 with an integer q relies on this, and so does Step 4 with n0 = 2.
  - Repair: state it.
- **D5 (minor; Lemma E step 4, line 296).** "Disjoint ordered intervals" should be "non-overlapping (they share
  endpoints)".
  - Repair: note that the integrand is continuous and positive on the open box.
- **D6 (minor; §7 Theorem 1 proof, lines 418–424).**
  - Problems:
    - The proof does not list the exact (C) instances and their domains. They appear only in the §6 table.
    - There is no single entry point for the verifiers.
  - Repair: add the C11 table, or cite it, and add a runner.

## Independent checks

**Environment.** Python 3.13.18 and sympy 1.14.0. Heavy runs used `nice` and `ulimit -v 4000000`, with at most
two processes at once.

**Author scripts.** I ran these from `../../order5/order-kernel/theory/` with `python3 -B`. Logs are in
`rerun/`. Every output matches `CERT_LOG_K57.txt`:
- `ect_strict.py` for (5,7), (4,8), (3,9) and (2,10): CERTIFIED.
- `hermite_cert.py 5 7`: H_3 positive on all pieces, and the H_2 cells are 9 certified, 0 not.
- `hermite_cert.py 4 8`: H_2 positive on all pieces.
- `indep_verify.py`: 7 × VERIFIED.
- `indep_sturm.py`: 4 × VERIFIED.
- `plucker_check.py`: 0 failures.
- `leadterm_check.py`: ratios 1.0007–1.002 at h = 1e−4.
- `Scheck.py`: S > 0 in all cases.
- `omega_strict.py`: 15936 configurations, 0 with K ≤ 0.

**Referee checks.** All are in `checks/` and run with `python3 -I -B verify.py` from that directory. The runner
log is `checks/verify.log`.
1. `mybs.py`. These are my own B-spline pieces, built by repeated integration
   M_{q+1}(x) = ∫_{x−1}^{x} M_q, which is independent of the draft's truncated-power code.
   - They agree with truncated powers at 400 random rationals.
   - Symmetry holds.
   - C^{q−2} holds exactly at every knot, with a jump in order q−1, for q ≤ 13.
2. `check_leadterm.py`.
   - S = V(z)h_{a−n0}(τ) symbolically.
   - 50 exact h-polynomial expansions confirm the Step 3 leading term, including its sign and the vanishing of
     all lower coefficients.
3. `check_gluing.py`.
   - Part A: bookkeeping of 1920 chains, 2 ≤ m ≤ 9.
   - Part B: 600 exact chains for (3,9), (4,8) and (5,7). The Plücker identity holds exactly, every claimed
     sign holds, and K > 0 at the final cluster.
   - Part C: the Plücker identity on 300 random integer matrices.
4. `check_certs.py` re-certifies every Theorem 1 input with different methods.
   - ECT(2,10), ECT(3,9), ECT(4,8) and ECT(5,7):
     - per piece, I factor out endpoint roots and use VCA root isolation (`Poly.intervals`) to show there is no
       root in [j, j+1], then check the sign at the midpoint;
     - at each interior knot, W from the left and right pieces is equal and positive.
   - H_2^{(4,8)} and H_3^{(5,7)}: certified the same way.
   - H_2^{(5,7)}: certified on 9 cells with my own tensor-Bernstein subdivision code in Fractions. On the diagonal
     cells, keeping only the boxes that meet {u < v}, all 9 cells closed without subdivision.
   - Result: ALL OK.
5. `check_consistency.py`. Lemma E is consistent with the known exact negatives.
   - K_{6,7}(4/3, 3/2, 5/3, 11/6, 2, 13/6) ≈ −1.43e−31 < 0, and W_6 at a = 7 is negative at x = 13/8.
   - K_{5,6} at the 1.485 cluster ≈ −1.37e−34 < 0, and W_5 at a = 6 is negative at x = 59/40.
   - So ECT fails in both cases, as Lemma E requires.
6. `check_stress.py`. 7000 exact random configurations in Ω° for (5,7), (4,8) and (3,9), mixing:
   - tiny s_0;
   - integer below-points;
   - two-sided clusters at a;
   - x's near the Ω bounds and near integers.

   Result: K ≤ 0 in 0 cases.

**Hashes of the reviewed author scripts (sha256):**
- `bs.py`: ff13a5fc…
- `wronsk3.py`: 53b1f2f9…
- `ect_strict.py`: 288153d6…
- `hermite_cert.py`: 9a936874…
- `indep_verify.py`: 6f8fecc0…
- `indep_sturm.py`: 64bd7a11…

## Status boundary

- **Verdict scope.** The verdict covers only PROOF-DRAFT.md at sha256 `de768012…`, and within it only §1, L5,
  §5.1–5.3 and §7 Theorem 1.
  - Lemma E, (5.2) and Theorem G are correct as stated.
  - Theorem 1 (K_{5,7} ≥ 0, hence K_{m,7} ≥ 0 for m ≤ 5) is correct as a computer-assisted result. Its finite
    inputs are exact rational certificates, which I re-certified with independent code.
- **Not reviewed:**
  - L1–L4, R1, Proposition R1, the Schoenberg–Whitney citation, strictness, C3 and Mao's theorem;
  - Theorems 2 and 3, including the G\*(3,4) and G\*(4,5) chains;
  - `small_D.py`;
  - the §4 counterexample table, apart from the two consistency checks above;
  - the order-6 addendum and `../../order5/verify/verify.py`.
- **No formal proof.** There is no Lean formalisation. Acceptance on any shared ledger still needs review by a
  different GitHub owner.
- **What Theorem G does and does not give.** Theorem G is a valid conditional reduction. It does not prove
  anything for order ≥ 6 by itself.
  - For each new (m,a) with a ≥ m+1, it needs:
    - strict ECT certificates along the whole chain (m−k, a+k), k = 0..m−2;
    - Hermite certificates H_{n0−1} for every 3 ≤ n0 ≤ m−k−1 at every stage. These live in up to m−3 variables
      on unit cells; diagonal cells need division by Vandermonde factors in several variables.
  - These certificates may fail. By the necessity remark, a strictly negative H forces a negative K_{m,a}.
  - The claim that "orders 7 and up become cheap" is plausible but not established here. For m = 7, a ≥ 11, the
    hardest instances are 4-variable H certificates with per-variable degrees around a+m, and their feasibility
    was not assessed.

**Runner result.** `checks/verify.log` reports `VERIFY: ALL PASS`, with all 6 referee checks passing. The sha256
of each referee script is listed in `checks/SHA256SUMS`.
