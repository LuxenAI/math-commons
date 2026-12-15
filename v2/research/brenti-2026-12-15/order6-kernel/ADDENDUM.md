Status: unverified candidate, computer-assisted, no Lean formalisation, not reviewed by a different GitHub owner.

# Order-6 addendum to the order-5 kernel argument (Brenti's conjecture for the Eulerian triangle)

Directory: `order6-kernel/`. Every path below is relative to this directory. Date: 2026-12-15.

This addendum checks that the order-5 argument carries over to order 6 with kernel offset `a0 = 8`, and
it states what the order-6 conclusion depends on. It adds no new certificate. Its scripts and logs are in
`addendum/`, and the order-6 target is pinned in `STATEMENT.md`.

**This revision.** This revision replaces the addendum with sha256
`128a0022bd6aebd35a7e49a9bb356d7726c0b0211e154451031930162ff30156`. That version is in git at d1e110e
(`d1e110ee1736a3810ace320bf5bf8a3b965698f3`) and unchanged at 23387bc. Its review record is
`referee/REPORT.md`, written by a referee under the same operator. The verdict was pass with four minor
defects, D1–D4, and no blocking or major defect. This revision repairs all four (section 0.2):

* **D1.** The collocation factor and the strictness step now rest on self-contained proofs: those of the
  reviewed order-5 manuscript `../order5/order-kernel/MANUSCRIPT.md` and of its supplement. No step
  rests on a citation.
* **D2.** Positivity of the Bernstein collocation minors is cited to the manuscript's Lemma V.
* **D3.** The blind checker `verify/` is cited as a third exact check. The referee's re-runs are cited
  as well.
* **D4.** The target is pinned in the new file `STATEMENT.md`.

The certificate, the choice of the window, closure, C3 and the assembly are unchanged in substance. The
referee's verdict binds the old hash only (section 8). This revision adds three files: `STATEMENT.md`,
`addendum/lemmas_m6_check.py` and its log. Apart from those three, the only files changed are this
file and `addendum/SHA256SUMS`. Nothing outside this directory was edited.

## 0. Result

### 0.1 Statement and what it rests on

**Target** (`STATEMENT.md`). Brenti states it in arXiv:2410.09897v1, §2. The text below is verbatim from
`../order5/order-kernel/literature/primary-quotes.md`:

> "Conjecture 2.12. The matrix A := (A(n + 1, k))_{n,k∈N} is totally positive."

For Brenti, "totally positive" means that every minor is `>= 0`. Here `E(n,k) = A(n+1,k)` is the number
of permutations of `{1..n+1}` with exactly k descents. So Brenti's matrix is exactly E, with no index
shift.

* The **order-6 case** says that `det(E(a_i,b_j))_{0<=i,j<=5} >= 0` for all integers
  `0 <= a_0 < ... < a_5` and `0 <= b_0 < ... < b_5`.
* **TP_6** is the same statement for every order `r <= 6`.

**Theorem 6.** Let `r <= 6`, `0 <= a_1 < ... < a_r` and `0 <= b_1 < ... < b_r`. Then
`det(E(a_i, b_j))_{i,j<=r} >= 0`, and it is `> 0` if and only if `b_s <= a_s` for every s
("admissible").

How Theorem 6 matches the targets:

* At r = 6 it is the order-6 statement of `STATEMENT.md`.
* At r = 5 it is exactly the order-5 target, `../order5/order-kernel/literature/STATEMENT.md#exact-statement`
  (bank entry `../../../bank/open/brenti-order5.json`), with the same E.
* The cases r <= 6 together give TP_6 with the exact sign pattern.
* Orders r >= 7 are not claimed.

Theorem 6 rests on four inputs:

1. **The certificate (Theorem A6, section 6).** Theorem A6 follows from `cert_m6_a8.json` if a correct
   checker accepts it. Three exact checkers accept it, and their sign counts agree exactly in each part:
   * `check6`, by the generator's author;
   * `kcheck6`, the order-5 C/GMP checker `kcheck.c`, adapted to m = 6 by the author of this addendum;
   * `verify/`, a blind checker written from the certificate and §§2–3 (method and format) of the order-5
     `certifier/README.md` only.

   The referee re-ran `kcheck6` and `verify/`, and both printed `VERIFIED` again.
2. **Self-contained lemmas of the reviewed order-5 manuscript.** The manuscript is
   `../order5/order-kernel/MANUSCRIPT.md`, sha256
   `ad652fdc3ade1e36be56c47a6134b8ad6bd8ccdd2153585ae822634663cc711b`, in git at
   `50814a34e1814b63d3e4de263f01da334fdc30a5` (branch `ishaan/brenti-2026-12-15`). Its review record is
   `../order5/order-kernel/referee3/round2/REPORT.md`: pass, same operator. The addendum uses:
   * L0–L3 and R1 (manuscript §2);
   * L4-TN: the Theorem of `../order5/order-kernel/supplement/L4-PROOF.md` (sha256 `1b01e161…`), which
     holds for every `p >= 1` and every m;
   * Lemma 3.1, equation (3.1), Lemma 3.2 and Lemma T (manuscript §3);
   * the domain reduction, the cover lemma, Lemma V and the leaf lemma (manuscript §§4.2–4.4);
   * C1–C3 (manuscript §6).

   Section 2.1 checks that each of these is stated and proved for general m, and for general θ wherever
   θ occurs. None of them needs m = 6.
3. **This addendum's own arguments.** These are the window (section 3.1), closure (i) (section 3.3) and
   the general-r derivation of C3 (section 5). The referee re-derived all three.
4. **Exact finite computations, S1 and S2.** Each was done by at least two implementations (section 4).

No classical theorem is cited as a proof step. The classical sources are kept as attribution only
(section 2.2).

**The order-5 Theorem B is not needed.** Orders m <= 5 follow from the same (6,8) certificate by the
closure lemma (section 3.3). The order-5 Theorem B (manuscript §5) rests on the four order-5 certificates.
It gives a second, independent route for m <= 5.

### 0.2 Repair of the referee's defects (`referee/REPORT.md`, review of sha256 128a0022…)

| defect | what was wrong | repair in this revision |
|---|---|---|
| D1 | Two classical results carried the window step for every p >= 2: TN of the B-spline collocation matrix and Schoenberg–Whitney positivity. Both were cited by chapter or from memory. The exact checks reached only p <= 62 (the referee's, p <= 100) | **TN:** L4-TN is now the Theorem of `../order5/order-kernel/supplement/L4-PROOF.md`. It is proved for every p >= 1 and m >= 1 and applied to G through its Remark 6.4; Lemma 3.1 also covers p = 1. **Strictness:** at the staircase it uses equation (3.1), Lemma 3.2(i) for h = 0 and Lemma T for 1 <= h <= p-1 (section 3.1). The Schoenberg–Whitney criterion is no longer used. **Generality:** section 2.1 checks every lemma for general m; none needs m = 6. A new exact script checks their m = 6 instances on bounded ranges. The classical citations are attribution only (section 2.2). The referee suggested pinning Schoenberg–Whitney, Trans. AMS 74 (1953); section 2.2 explains why that paper is not cited as the source of the criterion |
| D2 | The addendum said Bernstein-minor positivity was "proved inline in `certifier/README.md`, section 2". That README only asserts the generalised Vandermonde inequality | The Bernstein minors are now cited to manuscript §4.4: Lemma V (the generalised Vandermonde, proved there by Rolle's theorem and a connectedness argument) and the factorisation that follows it (sections 2, 2.1 and 6). `verify/VERIFIER.md` item 3 uses the same fact with a one-line justification; Lemma V supplies the proof for that checker too |
| D3 | `verify/` was excluded, which understated the evidence | `verify/` is the third exact check in section 6, with its hashes and counts. The referee's re-runs are cited in sections 3–6: `verify/`, `kcheck6`, `strict_check6.py`, `window6.py`, `c3_check6.py` and `brute6.py`. So are the referee's own checks. `verify/` and `referee/` are now in the hash table (section 10) |
| D4 | No target was pinned, and `E(n,k) = A(n+1,k)` was only implicit | `STATEMENT.md` pins the order-6 statement, quotes Conjecture 2.12 verbatim and fixes `E(n,k) = A(n+1,k)`. Section 0.1 states how Theorem 6 matches it and the order-5 target |

## 1. Inputs read

| file | used for |
|---|---|
| `../order5/order-kernel/MANUSCRIPT.md` | L0–L3 and R1; Lemma 3.1, (3.1), Lemma 3.2 and Lemma T; §§4.2–4.4 (domain reduction, cover lemma, Lemma V, leaf lemma); C1–C3; Theorem B (second route for m <= 5) |
| `../order5/order-kernel/supplement/L4-PROOF.md` | L4-TN for every p >= 1 and m >= 1, and its Remark 6.4 for `G_{p,k}` |
| `../order5/order-kernel/referee3/round1/REPORT.md`, `round2/REPORT.md`, `referee3/CRITIC.md` | review status of the manuscript and the supplement |
| `../order5/order-kernel/literature/primary-quotes.md`, `primary-sources-urls.md` | verbatim Conjecture 2.12 (`STATEMENT.md`) and Mao's Theorem 2.5 (section 5) |
| `../order5/order-kernel/theory/PROOF-DRAFT.md` | closure lemma (i) (its L5); first source of L1–L4 and R1, now superseded by the manuscript |
| `../order5/order-kernel/certifier/README.md` | certificate format; the original strictness window |
| `../../../runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md` | first source of C1–C3 |
| `README.md`, `GENERATOR-RESULT.md`, `strict_check6.py`, `logs/strict_check6_out.txt`, `check6.py`, `logs/*` | Theorem A6, S1 and S2 for (6,8), and the generator author's checks |
| `../order5/order-kernel/checker-c/kcheck.c`, `../order5/order-kernel/checker-c/README.md` | source of the adapted checker `addendum/kcheck6/` (section 6) |
| `verify/RESULT.md`, `verify/README.md`, `verify/VERIFIER.md`, `verify/manifest.json`, `verify/logs/verify_run.txt` | the blind checker's result (section 6). Its code was not reviewed here; I only looked up where it writes its logs |
| `referee/REPORT.md`, `referee/SHA256SUMS` and the referee's logs | review record of sha256 128a0022…; the referee's re-runs and independent checks |

## 2. Which steps depend on m

Only three kinds of item depend on the order:

* the kernel certificate (Theorem A6, for (6,8));
* the value checks S1 at `(m, 8)`;
* the finite checks S2 of `D_m(n,k)` for `n <= 6`.

Every other step holds for every m. Below, "MS" means `../order5/order-kernel/MANUSCRIPT.md` and
"L4-PROOF" means `../order5/order-kernel/supplement/L4-PROOF.md`.

| step | statement | source | why it holds for every m |
|---|---|---|---|
| L0 | Eulerian recurrence; `E(n,k) > 0` iff `0 <= k <= n` | MS §2.1 | One-variable statement; m does not occur. |
| L1 | `E(N,k) = (N+1)! M_{N+2}(k+1)` for all `N >= 0` and all integers k | MS §2.2 | One-variable identity, from Cox–de Boor (F4) and L0. Re-checked exactly for `N <= 30` (`addendum/window6.py`, L1; `referee/ref_strict.py`, R-L1). |
| L2 | `M_a * M_b = M_{a+b}` for `a, b >= 1` | MS §2.3 | One-variable identity. Re-checked at entry level for `a0 = 8`, `i <= 5`, `p <= 12` (`window6.py`, L2). |
| L3 | `det[int f_i g_j] = int_{s_0<...<s_{m-1}} det[f_i(s_l)] det[g_j(s_l)] ds` | MS §2.4 | Stated for `0 <= i, j < m` with any m. The proof expands over S_m and splits R^m into the m! ordering chambers. No continuity is needed. |
| R1 | `D_m(n,k) = prod_{i<m} (n+i+1)! int_{s ordered} K_{m,a0}(s) G_{p,k}(s) ds`, with `p = n+2-a0` | MS §2.4 | Stated there for every `θ >= 1`, `m >= 1`, `n >= θ-1` and integer k. With θ = a0 = 8 it needs `n >= 7`. |
| L4-TN | `G_{p,k}(s) >= 0` for ordered s, every `p >= 1` and every integer k | L4-PROOF, Theorem and Remark 6.4; MS Lemma 3.1 for p = 1 | Stated for every `p >= 1` and `m >= 1` (section 2.1). |
| strictness of G | `G_{p,k}(s*) > 0` at the staircase of section 3.1 | MS (3.1), Lemma 3.2(i), Lemma T | Stated for every m. θ enters only through `Σ_θ` (section 2.1). |
| leaf lemma (Theorem A) | if every Bernstein minor `det[b_J]` at a leaf is `>= 0`, then `K >= 0` on the leaf region | MS §4.4, with Lemma V | Multilinearity, alternation inside groups, and Lemma V for groups of any size r and any degree D (section 2.1). |
| domain reduction, cover | `K = 0` if some `s_l < 0` or `s_l >= a0+m-1`; the leaves partition each top region | MS §§4.2–4.3 | Support of `M_q` (F2) and dyadic halving (section 2.1). |
| closure (i) | `K_{m,a} >= 0` implies `K_{m-1,a} >= 0` | section 3.3 (first stated as PROOF-DRAFT L5) | Last-column expansion. Valid for every m. |
| window | `σ = min(k+1,a0) - 1/2` gives `0 <= h <= p-1` for `n >= a0-1` and `0 <= k <= n` | section 3.1 | The inequality does not involve m. Only S1 does. |
| C1, C2 | an inadmissible minor is 0; the three-term identity | MS §§6.1–6.2; section 5 | Valid for every order m. |
| C3 | strict positivity of all `D_m(n,k)` with `m <= r` implies that every admissible minor of order `<= r` is positive | MS §6.3 (every `r >= 1`); section 5 | Induction on the order. No step uses a bound on r. |

Two order-5 ingredients are **not** used at order 6:

* **The gluing theorem G\*** (PROOF-DRAFT §5 and §7; MS §7.1 calls it Theorem G). It gave the theorist's
  separate proof of `K_{5,7} >= 0` from ECT and Hermite certificates. Order 6 uses only the
  Bernstein-subdivision certificate. PROOF-DRAFT §9.3 lists the G\* certificates for (6,8) as not done.
* **The strictness regions (i)/(ii) and the exceptional set of PROOF-DRAFT Theorem 2.** The window
  argument of section 3.1 covers all `n >= a0-1` at once and replaces them.

### 2.1 General-m check of the manuscript lemmas (D1, D2)

The manuscript proves its Theorem 1 for m <= 5, with θ(m) ∈ {1, 4, 5, 7}. The addendum uses the same
lemmas at m = 6, and at m <= 5 through closure, always with θ = a0 = 8. For each lemma I checked two
things: the quantifiers of the statement, and whether any step of the proof uses m <= 5 or a particular
θ.

* **L4-TN (L4-PROOF, Theorem).**
  * *Statement:* "Let p >= 1 and m >= 1 be integers", with real `y_0 < ... < y_{m-1}` and integers
    `j_0 < ... < j_{m-1}`. Then `det[M_p(y_l - j_r)] >= 0`.
  * *Proof:* Lemma 1 (P0)–(P3) is about `M_p` alone. Lemmas 2.1–2.3, 3.1 and 3.2 are about `Z x Z`
    matrices and their minors of every order. Lemma 4 takes any number of separated points. §5 applies
    Cauchy–Binet to an `m x N` matrix times an `N x m` matrix. m enters only as a size.
  * *Application:* Remark 6.4 reverses rows and columns, which gives `G_{p,k}(s) = det[M_p(y'_l - j'_r)]`
    with `y'_l = -s_{m-1-l}` and `j'_r = -(k+m-r)`. Both sequences are strictly increasing for every m.
    Hence `G_{p,k}(s) >= 0` for every ordered s, every `p >= 1` and every integer k. The old version
    needed a symmetry argument and a separate case for p = 1; this route needs neither.
  * *Review:* referee3 accepted the proof in round 1, at hash `ed188437…`. In round 2, at the current
    hash `1b01e161…`, referee3 re-derived the proof and accepted it again. The proof sections are
    byte-identical between the two hashes.
* **Lemma 3.1 (MS §3.2).**
  * *Statement:* `G_{1,k}(s) ∈ {0,1}` for ordered s. MS §1.4 defines `G_{p,k}` for every integer m >= 1.
  * *Proof:* row l has at most one 1, in column `j(l) = ceil(s_l) - k - 1`, and `j(l)` is nondecreasing
    in l. If the determinant is nonzero, `l -> j(l)` is a nondecreasing bijection of `{0..m-1}`, hence
    the identity. Nothing depends on m.
  * *Use:* it gives `G >= 0` at p = 1 (n = 7) independently of L4-PROOF.
* **Equation (3.1) (MS §3.3).** `G_{p,k}(s^σ) = det[μ_{h+j-l}]_{l,j<m}`, with `μ_i = M_p(i+1/2)` and
  `h = k + 1/2 - σ ∈ Z`. This is a substitution and holds for every m. By (F2) and (F3), `μ_i = 0`
  unless `0 <= i <= p-1`, and `μ_0 = μ_{p-1} = M_p(1/2) = 2^{1-p}/(p-1)! > 0` (`μ_0 = 1` for p = 1).
* **Lemma 3.2 (MS §3.3).**
  * *Statement (i):* if `k <= θ-1`, then `σ = k + 1/2 ∈ Σ_θ` and h = 0. The matrix is upper triangular,
    and `G = μ_0^m > 0`.
  * *Proof:* `h + j - l < 0` for `j < l`. Membership in `Σ_θ = {1/2, ..., θ-1/2}` follows from
    `0 <= k <= θ-1`. m enters only as the exponent. θ enters only through `Σ_θ`, so θ = 8 is allowed.
  * *Part (ii):* if `n-k <= θ-1`, then `σ = k-n+θ-1/2` and `h = p-1`, the matrix is lower triangular and
    `G = μ_{p-1}^m`. This part is equally general, but the addendum's choice of σ does not need it.
* **Lemma T (MS §3.4).**
  * *Statement:* "For every p >= 1, m >= 1 and integer 0 <= h <= p-1, `det[μ_{h+j-l}]_{l,j<m} > 0`."
    θ does not occur.
  * *Proof, parts (a)–(c):* these concern only the sequence μ and the polynomial `P_p`. They give the
    type-B Eulerian recurrence and the real-rootedness of `P_p`.
  * *Proof, part (d):*
    * It writes `T_μ = c' T_{β_1} ... T_{β_{p-1}}`, with each `T_{β_r}` upper bidiagonal.
    * It takes the submatrix with rows `R = {0..m-1}` and columns `C = {h..h+m-1}`, and applies
      Cauchy–Binet over finite windows.
    * Every minor of a nonnegative upper bidiagonal matrix is `>= 0`, in every order.
    * The positive term is `S_t = R + min(t,h)`. For the first h factors it uses `det T_β[S,S+1] = 1`, an
      `m x m` lower-triangular matrix with unit diagonal. For the remaining `p-1-h` factors it uses
      `det T_β[S,S] = ρ^m > 0`.
    * The proof needs `h <= p-1`. It needs no bound on m.
  * *Review:* referee2 re-derived Lemma T (MS §3.4), and referee3 re-derived it again in round 2.
* **Lemma V and the Bernstein minors (MS §4.4).**
  * *Statement:* for integers `0 <= j_1 < ... < j_r` and reals `0 <= x_1 < ... < x_r`,
    `det[x_l^{j_k}] >= 0`, and the determinant is `> 0` if `x_1 > 0`. This holds for every r.
  * *Proof:* a nonzero `sum_k c_k x^{j_k}` has at most r-1 positive zeros, by induction with Rolle's
    theorem. So the determinant does not vanish on a convex set of points and exponents. At
    `j = (0..r-1)` it equals the ordinary Vandermonde. The case `x_1 = 0` reduces to r-1.
  * *Bernstein minors:* with `x = t/(1-t)`,
    `det[B^D_{ι_k}(t_q)] = prod_k C(D,ι_k) prod_q (1-t_q)^D det[x_q^{ι_k}] >= 0`, for every D and r. At
    (6,8), D = 12 and the groups have size r <= 6.
* **Domain reduction, cover lemma and leaf lemma (MS §§4.2–4.4).** The text says "(m, θ) is one of the
  four pairs of Theorem A". That restricts the scope of the text, not of the proofs. The proofs use only:
  * `D = θ + m - 2`, so that every `M_{θ+i}` (i < m) vanishes outside `[0, D+1)` (F2);
  * zero blocks when `s_l >= θ + l` (Frobenius–König);
  * the partition by dyadic halving;
  * pieces of degree `<= θ+i-1 <= D` on each leaf interval;
  * multilinearity and alternation of the determinant;
  * Lemma V and positive column scaling;
  * continuity of every `M_{θ+i}` when θ >= 2, which makes the half-open convention immaterial.

  Each of these holds for (m, θ) = (6, 8). Then:
  * D = 12, and `K = 0` off `[0,13)^6`;
  * there are C(18,6) = 18,564 tops;
  * 3,060 tops have a zero block, which equals the 3,060 all-zero leaves that `kcheck6` and `verify/`
    report.

  The referee re-derived the leaf lemma at D = 12 and checked the leaf identity exactly at 12 leaves
  (`referee/ref_leaf_identity_out.txt`).
* **R1, L3 and C1–C3.** MS states R1 and L3 for every m and C3 for every r. Section 5 also re-derives
  C1–C3 independently.

**Which step needs m = 6?** None of the lemmas above. m = 6 and a0 = 8 enter only through Theorem A6 (the
certificate), through the values S1 and S2, and through the zero-block count, which is only a consistency
check.

**Bounded exact checks at m = 6.** These are sanity checks, not proof steps. They are new for order 6,
because the order-5 checks stop below m = 6:
* the manuscript's own checks of Lemma T stop at m <= 5 (MS §3.4: `aux_checks` T3,
  `critic/l4_check.py` part C and referee2's part T);
* the supplement's end-result check C10 stops at order <= 5.

The checks at m = 6 are:

* `addendum/lemmas_m6_check.py`, with log `addendum/logs/lemmas_m6_check_out.txt`. It is new in this
  revision, uses exact Fraction and integer arithmetic, and imports nothing from the other scripts. It
  ran in 5 s on one process, and every check passes:
  * **TN:** 3,000 determinants `det[M_p(y_l - j_r)]` at m = 6 and p = 1..12, at generic, integer,
    half-integer and clustered points, are all `>= 0`; 392 are positive.
  * **R64:** 1,187 values `G_{p,k}(s)` equal the reoriented determinant of Remark 6.4 and are `>= 0`.
  * **L31:** 2,000 values `G_{1,k}(s)` lie in `{0,1}`, and they equal 1 in exactly the 1,000 identity
    cases.
  * **E31:** (3.1) holds entrywise.
  * **L32:** for θ = 8 and `7 <= n <= 67`, Lemma 3.2 holds at 488 staircases in case (i) and 488 in case
    (ii).
  * **LTa:** the recurrence of Lemma T(a) holds for `q <= 40`.
  * **LT:** the 6,560 determinants of Lemma T for m = 1..8, `p <= 40` and every `0 <= h <= p-1` are
    all `> 0`.
  * **LV:** 4,000 Bernstein minors at D = 12 with r <= 6 equal the factorised generalised Vandermonde.
    All are `>= 0`, and those with `t_1 > 0` are `> 0`.
  * **Z:** 3,060 zero-block tops.
* `addendum/window6.py`, check W5: `G_{p,k}(s*) > 0` for m = 1..6 and p <= 62. That covers every pair
  (p, h) with `0 <= h <= p-1`, 1,953 pairs in all.
* `referee/ref_strict.py`, check R-W: the same up to p <= 100, 5,050 pairs.
* `../order5/order-kernel/referee2/round1/my_l4.py`: 20,000 random integer-knot collocation minors
  with p <= 9 and m <= 6, all `>= 0`.

### 2.2 Classical results (attribution only)

None of these is a proof step. The bibliographic data are those of MS §§2–6 and
`../order5/order-kernel/CITATIONS.md`. Theorem numbers are pinned through secondary sources only, and
none was checked against a primary text in this revision.

* **TN of B-spline collocation matrices (L4-TN).** Sources:
  * S. Karlin, *Total Positivity* I (1968), Ch. 10, Thm 4.1;
  * C. de Boor, Indiana Univ. Math. J. 25 (1976) 541–551 (theorem number unconfirmed);
  * C. de Boor and R. DeVore, Math. Comp. 45 (1985) 497–504, Thm 2;
  * M. S. Floater, lecture notes (Oslo, 2022), Thm 2.
* **Positivity of collocation minors with positive diagonal (the Schoenberg–Whitney condition).**
  Sources: de Boor 1976; de Boor–DeVore 1985, Thm 2; Floater 2022, Thm 2.
  * The referee's D1 repair proposed I. J. Schoenberg and A. Whitney, Trans. AMS 74 (1953) 246–259.
    Following MS §3.5, that paper is cited only as the historical origin of the condition. Its main
    theorem concerns translation determinants of Pólya frequency functions, and `M_p` is not one.
  * Lemma T replaces the criterion here.
* **Content of Lemma T.** Aissen–Schoenberg–Whitney (1952) and Edrei (1953) treat Toeplitz matrices of
  real-rooted sequences. Brenti (1994) proves the real-rootedness of the type-B Eulerian polynomials.
* **Lemma V (generalised Vandermonde).** This is classical. The referee suggested F. R. Gantmacher and
  M. G. Krein, *Oscillation Matrices and Kernels*, Ch. II, or Karlin 1968, Ch. 1–2. Neither was checked
  here.
* **Other attributions.**
  * L3: Andréief (1886); Karlin 1968, Ch. 1, Eq. (2.5).
  * L2: Curry and Schoenberg (1966).
  * C3: Mao, arXiv:2608.29224v1, Theorem 2.5 (quoted in section 5).

`GENERATOR-RESULT.md` lists composition, TN of collocation, Schoenberg–Whitney and TN of the Bernstein
basis as trusted classical results. In this revision each of them is replaced by a proof of the part that
is used: L3, L4-TN, Lemma T and Lemma V, respectively.

## 3. Strictness for m = 6 (and m <= 5) with a0 = 8

### 3.1 The window, for every n >= a0 - 1 and 0 <= k <= n

Put `p = n + 2 - a0 >= 1`, `σ = min(k+1, a0) - 1/2` and `s*_l = σ + l`. Put `h = k + 1/2 - σ`. Then
`c = k + 1 - σ = h + 1/2` is the argument of every diagonal entry.

* **Case `k <= a0 - 1`.** Here `σ = k + 1/2` and h = 0.
* **Case `k >= a0`.** Here `σ = a0 - 1/2` and `h = k - a0 + 1 >= 1`. Also `h <= n - a0 + 1 = p - 1`,
  because `k <= n`. In particular p >= 2.

So **`0 <= h <= p - 1`** in both cases, which is equivalent to `k + 1 - p < σ < k + 1`. Since `k >= 0`, σ
lies in `Σ_{a0} = {1/2, 3/2, ..., a0 - 1/2}`, the set checked by S1. The argument holds for every integer
`a0 >= 1` and never uses m.

**The collocation factor at s\*.** By MS (3.1), `G_{p,k}(s*) = det[μ_{h+j-l}]_{l,j<m}`, where
`μ_i = M_p(i + 1/2)`.

* If `k <= a0 - 1`, then h = 0 and MS Lemma 3.2(i) applies with θ = a0. The matrix is upper triangular,
  and `G = μ_0^m = (2^{1-p}/(p-1)!)^m > 0`. This includes p = 1 (n = a0 - 1), where the matrix is the
  identity.
* If `k >= a0`, then `1 <= h <= p-1` and MS Lemma T gives `G > 0`.

The Schoenberg–Whitney criterion is not used, and no other citation is either (section 2.1). For
`n - k <= a0 - 1`, the alternative σ of Lemma 3.2(ii) would also work, but it is not needed.

**The kernel at s\*.**
* If `k <= a0 - 1`, then `K_{m,a0}(s*) > 0` is S1 at `σ = k + 1/2`.
* If `k >= a0`, then `σ = a0 - 1/2`, and `K_{m,a0}(s*)` is the triangular product
  `prod_l M_{a0+l}(1/2) > 0` ("S1-tri" in section 4). S1 lists this value too.

**Continuity.** c is a half-integer, so every entry `M_p(c + j - l)` has a non-integer argument and is
locally polynomial near `s*`; for p = 1 it is locally constant. Every `M_{8+i}` is continuous. Hence
`K_{m,8}(s) G_{p,k}(s) > 0` on a neighbourhood of the strictly ordered point `s*`.

**Exact confirmation** (`addendum/window6.py`, log `addendum/logs/window6_out.txt`). The script covers
every m = 1..6, every `a0 - 1 = 7 <= n <= a0 + 60 = 68` and every `0 <= k <= n`: 14,322 cases and 1,953
distinct pairs (p, h). In each case it checks exactly:

* `p >= 1`;
* `σ ∈ {1/2, ..., 15/2}`;
* `k+1-p < σ < k+1`;
* every diagonal entry `M_p(k+1+l-s*_l)` is `> 0`;
* the full m x m collocation determinant is `> 0`. This is a sanity check of Lemma 3.2(i) and Lemma T
  at m <= 6, not a proof step.

Related checks:
* `referee/ref_strict.py` repeats these checks for p <= 100 (34,500 cases).
* `addendum/lemmas_m6_check.py` checks Lemma 3.2 and Lemma T at m = 6 directly (section 2.1).
* `M_q` is evaluated by the truncated-power formula in `window6.py` and `lemmas_m6_check.py`, and by the
  Cox–de Boor recursion in `strict_check6.py`, `kexact.py` and `check6.py`.

### 3.2 D_6(n,k) > 0 for every 0 <= k <= n

* **`n >= 7`.**
  * R1 with `a0 = 8` gives `D_6(n,k) = prod (n+i+1)! int K_{6,8} G_{p,k}`.
  * The integrand is `>= 0` on ordered s. `K_{6,8} >= 0` is Theorem A6. `G_{p,k} >= 0` is L4-TN
    (L4-PROOF, Remark 6.4); Lemma 3.1 also covers p = 1.
  * The integrand is `> 0` near `s*`, by section 3.1: S1 or S1-tri for K, and Lemma 3.2(i) or Lemma T
    for G.
  * So `D_6(n,k) > 0`.
  * **S1 for (6,8):** `K_{6,8}(σ + l, l <= 5) > 0` for the 8 values of σ. The values are in
    `logs/strict_check6_out.txt`. The smallest is
    `1/737359976432916945401117829876660625056202752000000000`, at σ = 15/2. Two further
    implementations recompute the 8 values: `window6.py` with truncated powers, and the referee's
    `referee/ref_strict.py` (R-S1) with convolution pieces. All three agree exactly.
* **`n <= a0 - 2 = 6`.** R1 does not apply (p <= 0). **S2** computes the 28 values `D_6(n,k)`,
  `0 <= k <= n <= 6`, exactly, and all are `> 0` (`logs/strict_check6_out.txt`, from
  `strict_check6.py`). Two further implementations agree: `window6.py` by integer Bareiss elimination,
  and `referee/ref_strict.py` (R-S2) by Laplace expansion. `window6.py` also finds `D_6(n,k) > 0` for
  `n <= 68` (2,415 values).

### 3.3 m <= 5 from the same certificate (closure)

**Closure (i)** (PROOF-DRAFT L5). Let `s_0 < ... < s_{m-2}`.

* If `s_{m-2} >= a + m - 2`, the last column of `[M_{a+i}(s_l)]_{i,l<m-1}` vanishes, so `K_{m-1,a} = 0`.
* Otherwise pick `s_{m-1} ∈ (a+m-2, a+m-1)`. In column m-1 of the m x m matrix, only
  `M_{a+m-1}(s_{m-1}) > 0` is nonzero. So `K_{m,a}(s) = M_{a+m-1}(s_{m-1}) K_{m-1,a}(s_0..s_{m-2})`, and
  `K_{m,a} >= 0` gives `K_{m-1,a} >= 0`.

The referee re-derived this and spot-checked `K_{6,8}(s) = M_13(s_5) K_{5,8}(s_0..s_4)` exactly for
`s_5 ∈ (12,13)` (`referee/ref_strict.py`, R-CL).

Applying closure five times to Theorem A6 gives `K_{m,8} >= 0` for every m <= 6. The argument of 3.1–3.2
then needs only S1 and S2 for each m <= 5. Two implementations, `window6.py` and `referee/ref_strict.py`
(R-S1, R-S2), compute both exactly:

* S1 for `(m, 8)`, m = 1..5. The minimum over σ is `2.66e-42` for m = 5, at σ = 15/2, in both.
* S2: `D_m(n,k) > 0` for `0 <= k <= n <= 6`, the needed range, in both. `window6.py` extends this to
  `n <= 68`.

For `k >= a0` the kernel value is again the triangular product of section 3.1.

Hence **`D_m(n,k) > 0` for every `m <= 6` and every `0 <= k <= n`, using only the (6,8) certificate.**

The order-5 Theorem B is a second route for m <= 5. It is MS §5, first stated in
`../order5/order-kernel/certifier/README.md`, section 4, and it uses the four order-5 certificates with
θ = 1, 4, 5, 7.

## 4. Independent implementations of the exact checks

| quantity | implementations | agreement |
|---|---|---|
| `M_q` | Cox–de Boor pieces (`strict_check6.py`); truncated powers (`addendum/window6.py`, `addendum/lemmas_m6_check.py`); convolution pieces checked against truncated powers (`referee/ref_strict.py`) | — |
| S1, (6,8) | `strict_check6.py`: 8 values > 0. `window6.py`: the same 8 values, exact string match with the log. `ref_strict.py`: all 8 equal the log | yes |
| S1, (m,8), m <= 5 | `window6.py`: 40 values > 0. `ref_strict.py`: 40 values > 0 | both positive, with the same printed minima |
| S2, m = 6, n <= 6 | `strict_check6.py`: 28 values > 0. `window6.py`: the same 28 values, exact match. `ref_strict.py`: the 28 values equal the log | yes |
| S2, m <= 5, n <= 6 | `window6.py`; `ref_strict.py` | both positive |
| S2, m <= 6, n <= 68 | `strict_check6.py`: m = 6, n <= 60 (positivity only printed). `window6.py`: 14,490 values > 0 | both positive on the overlap |
| window, `G(s*) > 0` | `strict_check6.py` T2: p <= 40, m = 6. `window6.py`: m <= 6, p <= 62. `ref_strict.py`: m <= 6, p <= 100. `lemmas_m6_check.py` LT: m <= 8, p <= 40, every h | all positive |

At `σ = a0 - 1/2`, S1 needs no computation, for any m. There `s*_l = a0 - 1/2 + l`, so
`M_{a0+i}(s*_l) = 0` for `l > i`. The matrix is triangular, with diagonal
`M_{a0+l}(a0+l-1/2) = 2^{-(a0+l-1)}/(a0+l-1)! > 0`. For (6,8) the product is the logged
`1/737359976432916945401117829876660625056202752000000000`. `addendum/logs/window6_out.txt` reports
the comparison as `S1-tri`.

## 5. C3 for general r, re-derived

**Status of C3.** MS §6.3 states and proves C3 for every `r >= 1`, and referee3 re-derived it in round 2.
It is the same statement as Mao's consecutive-minor criterion, arXiv:2608.29224v1, Theorem 2.5. Verbatim,
from `../order5/order-kernel/literature/primary-quotes.md`:

> "Let M = [M(n, k)]_{0≤k≤n≤N} be a finite lower triangular matrix, and let r ≥ 1 be fixed. Suppose that
> every admissible minor with consecutive s rows and consecutive s columns is strictly positive for
> 1 ≤ s ≤ r. Then every admissible minor of M of order at most r is strictly positive. In particular, M
> is TP_r."

MS §6.3 notes that this identification assumes Mao's "admissible" means `b_s <= a_s`. The derivation
below was written for the previous revision, independently of MS §6. The referee re-derived it at r = 6
(`referee/REPORT.md`, claim 12). Either proof suffices.

**Setting.** `L = (L(n,k))_{n,k>=0}` with `L(n,k) = 0` for `k > n` and `L(n,k) > 0` for `0 <= k <= n`;
E satisfies this (MS L0). `[α|β]` is the minor on sorted rows `α = (a_1<...<a_m)` and sorted columns
`β = (b_1<...<b_m)`. It is admissible iff `b_s <= a_s` for all s. The dispersion is
`d(x) = x_m - x_1 - (m-1)`.

The contiguous admissible minors are exactly the `D_m(n,k)` with `0 <= k <= n`: rows `n..n+m-1` and
columns `k..k+m-1` are admissible iff `k <= n`.

**C1 (any m).** Suppose `b_s > a_s`. Rows `a_1..a_s` vanish on columns `b_s..b_m`, giving an
`s x (m-s+1)` zero block with `s + (m-s+1) > m`, so the determinant is 0 (Frobenius–König).

**C2 (any m >= 2).**
`[ω i l|β][ω j|β'] = [ω i j|β][ω l|β'] + [ω j l|β][ω i|β']` for `i < j < l` outside ω, `|ω| = m-2`, and
β' = β minus one column. The transposed version deletes one row instead.

*Proof.* Put `F(u,v) = det(W; u; v)`, where W holds the ω rows restricted to β.

* All terms carry the same sorting sign `(-1)^{m+p} σ(i)σ(j)σ(l)`. A deleted column at position p is
  handled by Laplace expansion along the unit row `e_p`.
* After cancelling that sign, the identity is `F(u,w)F(v,z) = F(u,v)F(w,z) + F(v,w)F(u,z)`.
* If W is dependent, `F = 0`. Otherwise F is `c·det_2` on the 2-dimensional quotient `R^m/span W`, and
  the identity is the 2 x 2 Plücker relation.

m enters only as the length of the vectors.

**Monotone replacement.** If one element of a finite set of integers is replaced by a larger (smaller)
integer not in the set, the sorted sequence increases (decreases) elementwise. All admissibility claims
below follow from this.

**Lemma C3(r), for every r >= 1.** If `D_m(n,k) > 0` for all `m <= r` and `0 <= k <= n`, then every
admissible minor of order `<= r` is `> 0`.

*Proof.* Induction on the order m. For m = 1 the claim is `L(n,k) > 0`. Assume every admissible minor of
order m-1 is `> 0`; with C1, every minor of order m-1 is then `>= 0`.

**Step 1: consecutive β, induction on d(α).** The base case `d(α) = 0` is a `D_m(n,k)`. Now let
`d(α) > 0`. Take `j ∉ α` with `a_1 < j < a_m`, and set `i = a_1`, `l = a_m`, `ω = (a_2..a_{m-1})`,
`β' = (b_1..b_{m-1})`. The identity is

`[α|β]·[ω j|β'] = [ω i j|β]·[ω l|β'] + [ω j l|β]·[ω i|β']`.

| term | order | rows versus α | admissible? | sign used |
|---|---|---|---|---|
| **denominator** `[ω j|β']` | m-1 | `(a_1..a_{m-1})` with `a_1 → j > a_1`, so elementwise `>= (a_1..a_{m-1}) >= β'` | yes | `> 0` (outer hypothesis) |
| `[ω j l|β]` | m | α with `a_1 → j`, so `>= α >= β`; dispersion `< d(α)` | yes | `> 0` (inner hypothesis) |
| `[ω i|β']` | m-1 | `(a_1..a_{m-1}) >= β'` | yes | `> 0` (outer hypothesis) |
| `[ω i j|β]` | m | α with `a_m → j`; dispersion `< d(α)` | maybe | `>= 0` (C1 or inner hypothesis) |
| `[ω l|β']` | m-1 | `(a_2..a_m) >= β'` | yes | `>= 0` suffices |

**Step 2: arbitrary β, induction on d(β).** The base case `d(β) = 0` is Step 1. Now let `d(β) > 0`.
Take `j ∉ β` with `b_1 < j < b_m`, and set `i = b_1`, `l = b_m`, `ω = (b_2..b_{m-1})`,
`α' = (a_2..a_m)`. The transposed identity is

`[α|β]·[α'|ω j] = [α|ω i j]·[α'|ω l] + [α|ω j l]·[α'|ω i]`.

| term | order | columns | admissible? | sign used |
|---|---|---|---|---|
| **denominator** `[α'|ω j]` | m-1 | `(b_2..b_m)` with `b_m → j < b_m`, so elementwise `<= (b_2..b_m) <= α'` | yes | `> 0` (outer hypothesis) |
| `[α|ω i j]` | m | β with `b_m → j`, so `<= β <= α`; dispersion `< d(β)` | yes | `> 0` (inner hypothesis) |
| `[α'|ω l]` | m-1 | `(b_2..b_m) <= (a_2..a_m)` | yes | `> 0` (outer hypothesis) |
| `[α|ω j l]` | m | β with `b_1 → j`; dispersion `< d(β)` | maybe | `>= 0` (C1 or inner hypothesis) |
| `[α'|ω i]` | m-1 | `(b_1..b_{m-1}) <= (a_1..a_{m-1}) < α'` | yes | `>= 0` suffices |

In both steps the right-hand side is `(>= 0)(>= 0) + (> 0)(> 0) > 0`. **Every denominator is an
admissible minor of order m-1**, so it is `> 0` by the outer induction. Hence `[α|β] > 0`.

Dispersions are nonnegative integers, so both inner inductions terminate. Every auxiliary index lies
strictly between existing indices, so it is a valid index. No step uses a bound on m or r. ∎

With C1, Lemma C3(6) gives: every minor of order `<= 6` is `>= 0`, and it is `> 0` iff it is
admissible. I use only this direction. MS §6.3 and PROOF-DRAFT §3 note that the run's word "equivalent"
should read "sufficient".

**Mechanical checks** (`addendum/c3_check6.py`, log `addendum/logs/c3_check6_out.txt`).

* **(B) Bookkeeping, exhaustive.** For m = 2..6, every admissible pair of m-subsets of `{0..12}`
  (1,337,128 pairs), and *every* admissible choice of j (6,664,162 induction steps), the script checks:
  * the denominator is admissible of order m-1;
  * the two strictly-used factors are admissible;
  * both order-m factors have smaller dispersion;
  * the base cases are exactly the `D_m(n,k)`, `0 <= k <= n`.
* **(I) The identities, exactly.** For each m = 2..6, 1000 random Step-1 and 1000 random Step-2
  instances with indices `<= 40` are tested on E, with integer determinants:
  * the identity holds;
  * the sign pattern holds (denominator, strict factors and `[α|β]` are `> 0`; the rest are `>= 0`).

  The same identities are also checked on a random integer matrix, as a test of the general Plücker
  relation.
* **Brute force** (`addendum/brute6.py`, log `addendum/logs/brute6_out.txt`). This is a sanity check
  of the conclusion, the analogue of C10 of the order-5 run. Every minor of order 1..6 of
  `(E(a,b))_{0<=a,b<=13}` is computed. Each must be `> 0` if admissible and `= 0` otherwise.
  * All 14,168,987 minors pass (88 s).
  * At order 6, the 2,147,145 admissible minors are all `> 0`, and the 6,870,864 inadmissible minors
    are all `= 0`.
* **The referee's checks.** The referee re-ran `c3_check6.py 12` and `brute6.py 13`. The output was
  identical apart from wall times (`referee/rerun_c3_check6.txt`, `referee/rerun_brute6.txt`). The
  referee's own brute force, `referee/ref_brute.py`, builds minors by Laplace recursion. It passes for
  indices 0..12 (5,200,299 minors) and 0..14 (36,149,534 minors).

## 6. Theorem A6 (the certificate) and its checks

Theorem A6 states that `K_{6,8}(s) >= 0` for all real `s_0 < ... < s_5`. By MS §§4.2–4.4 (section 2.1),
it holds if every leaf minor of `cert_m6_a8.json` (sha256 `8af0bc51...748e`) is `>= 0`. The step from
leaf minors to K is the leaf lemma, in which the Bernstein collocation minors are `>= 0` by Lemma V (D2).

| check | written by | arithmetic | coverage | result |
|---|---|---|---|---|
| `check6.py` + `check6.c` (`logs/check6_m6_a8_part*.txt`) | the generator's author, in the same session as the generator | float filter with a proven error bound, then multimodular arithmetic (primes in `(2^61, 2^62)`) | all 18,734 leaves, all 29,615,323,530 minors | OK, 0 negative |
| the same, re-run by the addendum's author (`addendum/logs/recheck6_out.txt`) | — | — | all | identical OK lines |
| `kcheck6` (`addendum/kcheck6/`, logs `addendum/logs/kcheck6_m6_a8_part{0,1}.txt`) | order-5 `checker-c/kcheck.c` (C + GMP; its author states it was written from the definitions without reading any generator), adapted mechanically by the addendum's author | exact: 384-bit two's-complement ring with a run-time Hadamard bound (`<= 2^266`); every 997th minor recomputed by GMP Bareiss | all 18,734 leaves, all 29,615,323,530 minors; leaf identity at 2 points of 38 leaves | **VERIFIED**, 0 negative; 12,532,847,715 positive and 17,082,475,815 zero; 3,060 all-zero leaves; 29,704,438 minors cross-checked by GMP |
| `kcheck6`, re-run by the referee (`referee/logs/kcheck6_rerun_part{0,1}.txt`) | source regenerated by `make_kcheck6.py`, byte-identical (`referee/kcheck6_rebuild/kcheck6.c`, sha256 `f6fa2625…`) | same | all | **VERIFIED** in both parts; logs identical apart from dates, wall times and the certificate path |
| **`verify/`** (`verify/verify.py` sha256 `cdb4b1b3…`, `verify/kcheck.c` `6fe0f087…`, checklist `verify/VERIFIER.md` `316c14b0…`; log `verify/logs/verify_run.txt` `4760e305…`) | a blind checker agent. By its own statement (`verify/README.md`), it read only the certificate and §§2–3 of the order-5 `certifier/README.md`, wrote `VERIFIER.md` before any code, and opened no generator or checker code | exact: fixed-width ring `Z/2^{64W}`, with W chosen per leaf so that `k!·2^{bk} < 2^{64W-1}`. The GMP fallback was never needed; entries have at most 45 bits. Cross-checks: 16,752,125 minors against GMP, 2,400 against Bareiss. A prefix is pruned only when all its minors vanish (generalised Laplace) | all 18,734 leaves (41 internal nodes), all 29,615,323,530 minors; leaf identity (4.1) at 89 random rational points | **VERIFIED**, exit 0, 245 s; 0 negative; 12,532,847,715 positive; 17,082,475,815 zero (7,957,668,927 evaluated + 9,124,806,888 pruned); 3,060 all-zero leaves |
| `verify/`, re-run by the referee in a copy (`referee/verify_rerun/`, log `referee/logs/verify_rerun.txt`) | referee | same | all | **VERIFIED**, exit 0, 292 s; log identical to `verify/logs/verify_run.txt` apart from timing lines |
| the referee's own leaf checker (`referee/ref_leaf.py`, `referee/refspline.py`) | the referee: own Bernstein data, exact wedge-product enumeration | Python integers | 2,088,899,189 minors (7.05%): all 196 leaves of the 26 subdivided tops (35,173,502 minors) and 1,252 random tops (2,053,725,687 minors); also the 18 one-group leaves | all `>= 0`; the one-group counts (20,586 positive, 10,302 zero) equal `verify/` P5. Negative control: each of the 26 subdivided tops fails as a single leaf |
| `../order5/order-kernel/certifier/check.py` (`logs/order5_checkpy_*`) | order-5 certifier, pure Python | Python integers | 4 of 97 parts (826 leaves, 4.1% of the minors); not re-run here | OK, counts equal to `check6.py` |

**The kcheck6 adaptation** (`addendum/kcheck6/make_kcheck6.py`; full diff in `addendum/kcheck6/kcheck6.diff`):

* `MAXM` 5 → 6;
* `ENTRY_BITS` 48 → 62;
* the 256-bit ring becomes a `64·NW`-bit ring (NW = 6), written as limb loops. The run-time Hadamard
  test becomes `maxnorm^(2m) < 2^(2(64·NW-1))`. The original 256-bit ring would have been too small:
  the bound is `2^266`.
* a `--part P/NP` option that splits only the leaf sweep and the identity test. The global checks run
  in full in every part: header, tops, tree parse, children, grid count, Bernstein data, scaling and
  bound.

The checks C0–C4 of `../order5/order-kernel/checker-c/README.md` are otherwise unchanged.

**Comparison of the three checkers.** The three have separate code bases and different arithmetic. Their
sign counts agree exactly in each part. `kcheck6`, `verify/` and `check6` split the leaf sweep the same
way: 9,365 and 9,369 leaves.

| part | positive: kcheck6 | positive: verify/ | positive: check6, float>0 + mod>0 | zero: kcheck6 | zero: verify/, evaluated + pruned | zero: check6, struct0 + mod0 |
|---|---|---|---|---|---|---|
| 0/2 | 6,262,908,181 | 6,262,908,181 | 6,261,061,170 + 1,847,011 = 6,262,908,181 | 8,532,604,109 | 3,961,167,187 + 4,571,436,922 = 8,532,604,109 | 8,433,674,335 + 98,929,774 = 8,532,604,109 |
| 1/2 | 6,269,939,534 | 6,269,939,534 | 6,267,758,329 + 2,181,205 = 6,269,939,534 | 8,549,871,706 | 3,996,501,740 + 4,553,369,966 = 8,549,871,706 | 8,450,329,644 + 99,542,062 = 8,549,871,706 |

Run details for `kcheck6`:

* about 16.5 minutes wall per part, two parts in parallel, 12:07–12:23 UTC;
* largest primitive Bernstein entry 45 bits;
* 27 distinct leaf intervals, each checked against direct evaluation and de Casteljau halving;
* tops, tree and grid count all pass.

Before the (6,8) run, `kcheck6` reproduced the original counts on `cert_m4_a5.json` (686,610 minors,
387,642 zero, 55 all-zero leaves, every minor cross-checked by GMP) and on `cert_m5_a7.json`
(200,121,493 minors, 113,713,348 zero, 455 all-zero leaves).

Run details for `verify/` (`verify/README.md`, `verify/logs/`):

* 245 s in total; the two sweep parts took 227 s and 221 s, in 2 processes;
* it checks the pieces against truncated powers and the Bernstein columns against direct evaluation;
* Python route: all 30,888 minors of the 18 one-group leaves (P5) and 2,000 random minors (P6) are
  `>= 0`;
* negative controls, all rejected:
  * N1: the all-top-leaves (6,7) certificate. Its first negative minor is at top 12 = (0,0,0,0,1,1),
    with J = (8,9,10,11,6,7) and value -24660. This is the same witness as `kcheck6` control (a);
  * N2: each of the 41 copies with one split node turned into a leaf;
  * N3: malformed copies;
* mutation tests: four deliberately broken builds fail the self-tests.

**Validation and negative controls of `kcheck6`** (`addendum/kcheck6/controls_kcheck6.sh`, log
`addendum/logs/kcheck6_controls_out.txt`). All of them behave as expected; the whole script takes 35 s.

* **(v) Positive validation.** All four order-5 certificates are `VERIFIED`. The counts equal those in
  `../order5/order-kernel/checker-c/README.md`. For example, (5,7) has 200,121,493 minors, 113,713,348
  zero and 455 all-zero leaves.
* **(a) All-leaf (6,7) certificate.** The 12,376 top patterns as leaves are `REJECTED` by C4.minors.
  The first negative minor is at top (0,0,0,0,1,1), with J = (8,9,10,11,6,7) and det = -24660.
* **(b) Every split node of `cert_m6_a8.json` turned into a leaf**, one at a time. All 41 copies are
  `REJECTED` by C4.minors, so no split in the certificate is redundant. The 41 split nodes lie in the 26
  subdivided tops listed in `README.md` §5.
* **(c) Structural corruptions** of `cert_m6_a8.json`, each `REJECTED` by the intended check:
  * last top removed: C1.tops;
  * first two tops swapped: C1.tops;
  * extra code in `tree[0]`: C2.tree.

## 7. Proof of Theorem 6 (assembly)

1. **Theorem A6** (section 6; leaf lemma with Lemma V, MS §4.4): `K_{6,8} >= 0` on ordered points.
2. **Closure (i)** (section 3.3): `K_{m,8} >= 0` for m = 1..6.
3. **R1** (MS §2.4) **and L4-TN** (L4-PROOF, Remark 6.4; MS Lemma 3.1 for p = 1), valid for every m:
   `D_m(n,k) >= 0` for every `n >= 7`.
4. **Window, S1 or S1-tri, MS (3.1), MS Lemma 3.2(i) or Lemma T, and continuity** (sections 3.1–3.3):
   `D_m(n,k) > 0` for `n >= 7`, `0 <= k <= n` and m <= 6.
5. **S2** (sections 3.2–3.3): `D_m(n,k) > 0` for `0 <= k <= n <= 6` and m <= 6.
6. **C3 at r = 6, and C1** (MS §6; section 5). These are applied to E, which satisfies `E(n,k) > 0` for
   `0 <= k <= n` and `E(n,k) = 0` for `k > n` (MS L0). So every minor of order `<= 6` is `>= 0`, and
   it is `> 0` iff it is admissible. ∎

At r = 6 this is the statement pinned in `STATEMENT.md`.

## 8. Review status and limits

* **Review record of the previous revision.** `referee/REPORT.md` reviewed sha256 `128a0022…` (git
  d1e110e, unchanged at 23387bc). The verdict was pass, with defects D1–D4, all minor. Its referee ran
  under the same operator, in the same workflow as the generator, the blind checker and this addendum.
* **This revision has not been reviewed.**
  * It has a new hash, so the verdict does not carry over automatically.
  * A fresh check should cover `git diff d1e110e -- ADDENDUM.md` and the new files `STATEMENT.md`,
    `addendum/lemmas_m6_check.py` and its log.
  * The diff touches the opening paragraphs and sections 0–2: target, inputs, the L4-TN, strictness
    and leaf-lemma rows, and the new sections 2.1–2.2.
  * It also touches section 3, where G at the staircase now follows from Lemma 3.2(i) and Lemma T.
  * It also touches section 4, the opening of section 5, section 6 (`verify/`, the referee's re-runs,
    Lemma V) and sections 7–10.
  * The certificate, the choice of σ, closure, the C3 derivation and all earlier computations are
    unchanged.
* **No independent review.** Every piece of work cited here comes from agents run by the same
  operator:
  * the generator and `check6`, by one agent in one session;
  * `kcheck.c`, by another agent;
  * the order-5 manuscript, its supplement and their referees;
  * the blind checker `verify/`;
  * the referee of this addendum;
  * the adaptation, the scripts and the text of this addendum.

  Acceptance needs a reviewer with a different GitHub owner.
* **The order-5 lemmas** have been accepted only by referees under the same operator. referee3 round 2
  accepted MANUSCRIPT.md at `ad652fdc…`. referee3 rounds 1 and 2 accepted the supplement. The
  manuscript commit 50814a3 is on the feature branch `ishaan/brenti-2026-12-15`, not on `main`, so it is
  cited by its full SHA.
* **No Lean formalisation.**
* **Trusted components.** These are gcc 13.3, GMP 6.3, CPython 3.13, numpy 2.5 (used by `check6.py`
  only) and the hardware. The float error analysis of `check6.c` and `minors.c` is not needed for Theorem
  A6, because `kcheck6` and `verify/` decide every leaf minor in exact integer arithmetic under checked
  bounds.
* **No cited theorem is load-bearing.** The classical citations of section 2.2 are attribution only,
  pinned through secondary sources. The exact checks in section 2.1 are bounded (for example p <= 62 or
  p <= 100). The proofs they illustrate are not bounded.
* **Shared design.** All three checkers implement the same leaf test, so an error in the leaf lemma
  would affect all of them. The lemma is proved in MS §4.4 with Lemma V, and it holds for (6,8)
  (section 2.1). Three checks also test the leaf identity exactly at sample leaves: `kcheck6`
  (C3.identity), `verify/` (C8b) and the referee (`referee/ref_leaf_identity_out.txt`).
* **Not re-run:**
  * the generator (`gen6.py`);
  * the order-5 `check.py` on the other 93 parts of the (6,8) certificate;
  * the order-5 checkers on the order-5 certificates, which matter only for the alternative route for
    m <= 5. Here they were re-checked only by `kcheck6`, as validation. referee3 re-ran the order-5
    checkers on them in round 1 (MS §7.3, row 17) and again in round 2. In round 2,
    `certifier/check.py`, `checker/verify.py` and `checker-c/run_all.sh` passed on all four
    certificates (`../order5/order-kernel/referee3/round2/REPORT.md`, section RE-RUNS).

  In this revision I ran only `addendum/lemmas_m6_check.py` and `sha256sum`. The re-runs cited in
  sections 3–6 are the referee's.
* **Not committed.** This revision, `STATEMENT.md` and the new script and log are not committed. The
  previous revision is in d1e110e. `referee/`, `verify/` and `GENERATOR-RESULT.md` are in 23387bc.

## 9. Reproduction (from this directory)

    python3 addendum/window6.py   > addendum/logs/window6_out.txt     # ~30 s
    python3 addendum/c3_check6.py 12 > addendum/logs/c3_check6_out.txt # ~70 s
    python3 addendum/brute6.py 13 > addendum/logs/brute6_out.txt      # ~90 s
    python3 -I -B addendum/lemmas_m6_check.py                          # ~5 s; log in addendum/logs/lemmas_m6_check_out.txt
    addendum/kcheck6/run_kcheck6.sh BUILD_DIR                          # ~17 min (2 parts); needs gcc, libgmp-dev
    addendum/kcheck6/controls_kcheck6.sh BUILD_DIR                     # ~35 s

To re-run `check6.py`, copy `check6.py` and `check6.c` to a scratch directory. Build `libcheck6.so`
there with the command in `README.md` section 4, and run `python3 check6.py cert_m6_a8.json --part P/2`
for P = 0, 1.

To re-run the blind checker, copy `verify/` and `cert_m6_a8.json` to a scratch directory and run
`python3 -I -B verify/verify.py` there. It takes about 5 minutes with 2 processes. Use a copy because the
script rewrites `verify/logs/` and builds `verify/build/kcheck`; the referee did the same in
`referee/verify_rerun/`.

All runs used `nice`, `ulimit -v 4000000` and at most 2 processes.

Compute used for the previous revision:

* about 25 minutes of wall time, with at most 2 of my processes at once (about 40 CPU-minutes);
* the largest item was `kcheck6` on (6,8): 2 x 16.5 min, 12:07–12:23 UTC;
* `check6.py` re-run: 2 x 2 min;
* everything else: under 2 minutes each.

This revision ran `addendum/lemmas_m6_check.py` once (5 s, one process) and `sha256sum`. There were no
commits, no pushes and no network use.

## 10. SHA-256 of the files this addendum depends on

Every file in this directory is listed, with these exceptions:

* this file;
* `addendum/SHA256SUMS`, which holds the same table in `sha256sum` format (run
  `sha256sum -c addendum/SHA256SUMS` from this directory);
* the compiled binaries `verify/build/kcheck`, `referee/kcheck6_rebuild/kcheck6` and
  `referee/verify_rerun/verify/build/kcheck`. These are build products, and `.gitignore` excludes them.

The hashes were recomputed for this revision with `sha256sum`, and every row matched. The previous
revision had 59 rows, and all 59 are unchanged here. This revision adds 69 rows:

* 13 order-5 and target files (the first 13 rows);
* `STATEMENT.md`, `GENERATOR-RESULT.md` and `.gitignore`;
* `addendum/lemmas_m6_check.py` and its log;
* 15 files in `verify/`;
* 36 files in `referee/`.

`referee/SHA256SUMS` agrees with its 34 rows here (`sha256sum -c referee/SHA256SUMS`, run from this
directory: 34 OK).

| file (relative to `order6-kernel/`) | sha256 | role |
|---|---|---|
| `../order5/order-kernel/MANUSCRIPT.md` | `ad652fdc3ade1e36be56c47a6134b8ad6bd8ccdd2153585ae822634663cc711b` | **reviewed order-5 manuscript** (git 50814a34e1814b63d3e4de263f01da334fdc30a5): L0–L3, R1, Lemma 3.1, (3.1), Lemma 3.2, Lemma T, §§4.2–4.4 with Lemma V, C1–C3, Theorem B |
| `../order5/order-kernel/supplement/L4-PROOF.md` | `1b01e161d911935d7399b53fb4d211041190b7704dee9d144950fe62bc8f2b86` | **L4-TN** for every p >= 1 and m >= 1; Remark 6.4 for G (same commit) |
| `../order5/order-kernel/referee3/round1/REPORT.md` | `aa0beea692098e86ced680e96bb9e5626cbd31180bfdfb84379b938908256805` | review record: acceptance of the supplement at sha256 ed188437… |
| `../order5/order-kernel/referee3/round2/REPORT.md` | `092c794781b07c21de9cbd3339d85eda18c5e2915a314a3a4ff92e0e55b309ac` | review record of MANUSCRIPT.md ad652fdc… and supplement 1b01e161… (pass, same operator) |
| `../order5/order-kernel/referee3/CRITIC.md` | `66d1d7eb78acb6e84826125360ee37e564b3976e38aca427494a902d385ebd18` | completeness critic of MANUSCRIPT.md ad652fdc… |
| `../order5/order-kernel/referee2/round1/my_l4.py` | `1e93d1ea4189486d293f3ed701ffd73c5cdd06e0bab159f46a94011651740dae` | bounded exact L4 check, m <= 6, p <= 9 (section 2.1) |
| `../order5/order-kernel/referee2/round1/my_l4_out.txt` | `690f79e05c08806abfe07835af3140a196b9a37ce3805a4018349b191ab3931b` | its log |
| `../order5/order-kernel/literature/primary-quotes.md` | `f6969e72ca093d1f2431fb5ce3b5d742fa9e613e1a25e1ebe4cf10b115bd024b` | verbatim Conjecture 2.12 (STATEMENT.md) and Mao Theorem 2.5 (section 5) |
| `../order5/order-kernel/literature/primary-sources-urls.md` | `f901d0e7823dbcd08c1f6c81f4e7582da79ceb8fb424da56467a2dd1133a240a` | retrieval URLs of the two primary PDFs |
| `../order5/order-kernel/literature/STATEMENT.md` | `e89d65ef6c216fe750993387794595289fa6990540ff27be0634083063bba18f` | order-5 target statement |
| `../order5/order-kernel/CITATIONS.md` | `708992e6b2779a5cbee6e692b037e3acf0fa07dfa36bf8cfb44769bbe5fca8aa` | bibliographic data of the attributions (section 2.2) |
| `../../../bank/open/brenti-order5.json` | `dbfc9111d74d19ad025934602327d01e60ed3f699ae0335ad90330466110f9ae` | order-5 campaign target (STATEMENT.md) |
| `../../../lean/brenti-order5/Statement.lean` | `67c92363ccd1b180ba982bd046efec7e5b8403de3dc07f1391d5bea0e30b227a` | order-5 Lean statement (STATEMENT.md) |
| `../../../runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md` | `08398ca271663e4a5b487ffa9a2d1167efcacd60d74df8d5dd12e4e150066145` | first source of C1, C2, C3 (Fekete-type reduction), re-derived in section 5 |
| `../order5/order-kernel/theory/PROOF-DRAFT.md` | `de768012a54f6827887ed4c1d551a5cf02a6be65e950963bdbc58cd2aa93f85f` | closure lemma (i) (L5); first source of L1–L4 and R1, superseded by MANUSCRIPT.md |
| `../order5/order-kernel/certifier/README.md` | `9007d74c61691806ba8d47d5a511d9961ae8abdde56862523cf3f418dd07506a` | certificate format; original Theorem A method and strictness window (section 4) |
| `../order5/order-kernel/certifier/check.py` | `820cbf4362b0d0b19902b50bc56d83d77a7db6e368f43c1cdf134fe9d2dbddd1` | order-5 checker, run by the README author on 4/97 parts of the (6,8) certificate |
| `../order5/order-kernel/certifier/strict_check.py` | `4a6110819a49cea6b553f8fecab65ad1e89a4f0c8088904c6d58dfd385fde364` | order-5 S1/S2 (alternative route for m <= 5 only) |
| `../order5/order-kernel/certifier/strict_check_out.txt` | `9fed36928323cb1cd7cbbc4a759e8a3ed765829455c85aa714e40d378805a4c1` | its log |
| `../order5/order-kernel/certifier/cert_m2_a1.json` | `e39534b1e6c3ca302e214669451014b0fff5312ec14b63bcf7a56263998bcf0a` | order-5 certificate (alternative route; kcheck6 validation) |
| `../order5/order-kernel/certifier/cert_m3_a4.json` | `121cdf13ba50c884ff62f0fca7a1616643fb99383a0faf60b4c52b6ffdd8cbde` | order-5 certificate (alternative route; kcheck6 validation) |
| `../order5/order-kernel/certifier/cert_m4_a5.json` | `d013a5aff071fb8fc1700b5200fcbde583b7fcee8397bae09121e6b121add2cf` | order-5 certificate (alternative route; kcheck6 validation) |
| `../order5/order-kernel/certifier/cert_m5_a7.json` | `b884546eb8e1798c6376ba8236d8f1effef1c0746008fbba2991ac226b09e9ac` | order-5 certificate (alternative route; kcheck6 validation) |
| `../order5/order-kernel/checker-c/kcheck.c` | `a19d32a9fed3e3fce58d9c7e177aeca37c92e823745a249d5311bae88f155b7b` | source from which kcheck6.c is derived |
| `../order5/order-kernel/checker-c/README.md` | `d938e6f97e80a8a098e46c1aac25ecdc0803188d9ec31171f8124998295911a3` | checks C0-C6 of kcheck (unchanged in kcheck6) |
| `STATEMENT.md` | `e78b1898a5d96bd19c7889e9b8fec10996ca6c2c8ca3267618ec5909bf7f953c` | **order-6 target statement** (new; D4) |
| `cert_m6_a8.json` | `8af0bc519faafbdd7e368386389293486bfd4c2bef7b05827c714607ed11748e` | **the certificate** (Theorem A6) |
| `cert_m6_a8.json.sha256` | `e4db579a0fbf545845e418517f0132ea6909c236c594e1339019ebcb22807cbc` | its recorded hash |
| `README.md` | `d0d9a0077a07488ca07d9250b69e382576f31f17f14ebff42a7291f66b4f8c99` | Theorem A6/B6 report (generator author) |
| `GENERATOR-RESULT.md` | `9fc7aad55015444381b2486ddf4f2dac99b59526384e2929d62cd85ed203e3dd` | generator author's structured return |
| `SHA256SUMS` | `57b0d54aa14d6b412279d28d97830f3e6dbae84719741c7b20267454924dad59` | the generator author's checksums |
| `.gitignore` | `64588607a2a0f5cbc29d0d7d8c8bf39a9195ea17ff4fe17257c4f8fc9442ec70` | excludes the compiled binaries |
| `check6.py` | `939af9d3d02df5c437562157947ae6d8a10fa0d339b64d95299eb6bd9bc99fd2` | checker (generator author) |
| `check6.c` | `3a7254290cb1b5427655c0c8de033175acac59c1e58a959b0ae0b10ec197b177` | its C kernel |
| `strict_check6.py` | `f4ea90d0a5904f2c46b04faf3acb9c5d872d3f37526d1dc76fefca98face6940` | S1, S2, T1, T2 for (6,8) |
| `kexact.py` | `4956fc124f940660961749942d6774e324b53d780e13a186130fe5668a2f1a55` | exact K evaluation (controls) |
| `gen6.py` | `64cebca9ff1d69c7355a13dfd46318fc7a4806c019ac79111f0cb1080fbed8a9` | generator |
| `bern.py` | `71f80a85c1609a741a94b57ab82c72066fddebae1b7235737ab7cdaef0072075` | generator: Bernstein data |
| `minors.c` | `3e40b022c00a84bb813afc42744c0e34e9a0ddefc677039b74b7a6495aba4e2e` | generator kernel |
| `merge6.py` | `d743b25111907453d6fac288d29306fc12605a99035f6d82aa40c170dc8c9549` | merges generator parts |
| `controls6.py` | `312ccf26107781de6db83ecc202f2e9a6242b003736df7f2ec4fb6b02eeedd1d` | author's negative controls |
| `test_kernel.py` | `7f90e2fb6528541f336d860a1a8d2596f56ac9d2a896bcc51539b31e7a53e2dc` | author's kernel tests |
| `run_all6.sh` | `325e6c7cf8003cf1def7f3f4c3df946c1f8fef06bdb36e413b551b9b0b7b267f` | author's reproduction script |
| `parts/part_m6_a8_0of2.json` | `7d91e713ce080e74e27af5b4d20ec44692fb42352ee65d0ec2a5a97ad0e2a0eb` | generator output, part 0 |
| `parts/part_m6_a8_1of2.json` | `ca8231a2459ccf33b6da3b6478016ba1a2e7b4804fa866154ed79617e474c039` | generator output, part 1 |
| `logs/check6_m6_a8_part0.txt` | `0195f9f5dcdc2c06f0e38633cac6f5e3ab48b0a6ab9858b59faa64e52d69a6fe` | author's log |
| `logs/check6_m6_a8_part1.txt` | `9065c7b63b400455f95ee7cf529ebc94b00de2a84aae33d28c52e1e22561401e` | author's log |
| `logs/controls6_out.txt` | `013e4f643423ae7da94d6699093fc94e974a139b442ac5b7cfbda9270e05622f` | author's log |
| `logs/gen_m6_a8_part0.txt` | `c564ae24c05b1630dcad6b9ec91cac9158d5e1dd6d4b0c6e348c806720b28b30` | author's log |
| `logs/gen_m6_a8_part1.txt` | `e8a34ea4b35f3176475876ba596602e148189ae8071c5a5db7066b984b78c683` | author's log |
| `logs/merge_m6_a8.txt` | `66a48f1ccac359457a36bb67505a994b22d4ebfb4ee41287b902c024744ddbd7` | author's log |
| `logs/negctl_gen_m6_a7.txt` | `56f87a18f83bc8608ff1296215412cc61abbb0dcf19736baf6f52768ec5167fe` | author's log |
| `logs/order5_checkpy_m6_a8_part74of97.txt` | `7fec880698b57be28d299a7e8a168a454c7252716fad3cbf19a7e07e404664af` | author's log |
| `logs/order5_checkpy_m6_a8_part77of97.txt` | `255f16e68b94a3cf991b8032f35a9ba5bbb0d7044a690cf91412baa5b18b4654` | author's log |
| `logs/order5_checkpy_m6_a8_part78of97.txt` | `6035c69b2fe8ad846de92f89aecd50f408de971366a8ffec7a323c828844cf3c` | author's log |
| `logs/order5_checkpy_m6_a8_part84of97.txt` | `b049a6ee7d735b6d570e82ec17b3b1a9365bcb586de4b75e2d007a6e596543c6` | author's log |
| `logs/run_all6_out.txt` | `855f51cdcd8620935fc5d99424c1e2937fa9745f04e222910da096b43b0a4507` | author's log |
| `logs/strict_check6_out.txt` | `8b8c723cb6d98a7eb92f4a805114263840531d80dfba5e49dfc548b5468760cc` | author's log |
| `logs/test_kernel_out.txt` | `d253f9fb1ff4b5ea8ec99d56dfa9a0163684231c27d3beb02e1ced3cafae2f4b` | author's log |
| `addendum/window6.py` | `246da649ad356d6295b344c3427c343221fabc496fa8f0ac7c01f2e247ac9184` | L1, L2, window, S1 (m<=6), S1-tri, S2 (m<=6), second implementation |
| `addendum/logs/window6_out.txt` | `eefc5d876a275a74c7c74bd14cf4d6418a3dbbbe7239ffc03abb3ac444a1f3b4` | its log |
| `addendum/lemmas_m6_check.py` | `ebfc78bba876e57dc23ccf9048613c716901125e50da04a074c1d99013f0ab06` | exact m = 6 sanity checks of L4-TN, Remark 6.4, Lemmas 3.1, 3.2, T, V and the zero-block count (new) |
| `addendum/logs/lemmas_m6_check_out.txt` | `3fcded87cba1442c70cbcf5022f52af21c8e852e1bceca1d178ae8f52a6a1828` | its log (new) |
| `addendum/c3_check6.py` | `777e9e46e7304e7531a0f81f8381860e33bd1ca06c8bdaa8dc67e12c77628e7a` | C3 bookkeeping (exhaustive) and identities (random, exact) |
| `addendum/logs/c3_check6_out.txt` | `9a696342d6434d097714fbae3af77b835d44d09c522b0cfc5d66d41f5c264fd0` | its log |
| `addendum/brute6.py` | `58493ac2a22713ed96267be2da78acc2999106eb2a6cf8d10823bb7f8612de02` | brute force, all minors of order <= 6, indices 0..13 |
| `addendum/logs/brute6_out.txt` | `75712016dbd3b7697d56d0240e4d05837d97c67967009d82ebaaf40652ed65c1` | its log |
| `addendum/logs/recheck6_out.txt` | `caf50bfaec16ddcc8586f9222061ff5f69c3c8208f12a14dcf21e6e2e6c9f70d` | re-run of check6.py by the addendum author |
| `addendum/kcheck6/make_kcheck6.py` | `2f9492d8daa05f9ebff61c004e518306d29e6019c832b31442a3d9d0790a7dbc` | derives kcheck6.c from kcheck.c |
| `addendum/kcheck6/kcheck6.c` | `f6fa26255853ef85b251ea11fc7fcc6b638678a90069d1e101f4367058a194db` | adapted exact checker (C + GMP) |
| `addendum/kcheck6/kcheck6.diff` | `a3b48c7ba8d3f533a08dbf09734168abd94cc78b957f03789458fb125587eb53` | diff kcheck.c -> kcheck6.c |
| `addendum/kcheck6/run_kcheck6.sh` | `aafb7a18817a24d6261b8702fc99cb60b3d8e25bd6fb8fe2d1fdd2bfa1a30dd8` | build and run kcheck6 on (6,8) |
| `addendum/logs/run_kcheck6_out.txt` | `67a3bda3dd45da903474f0a8cfeccaeb870a843646be3fe4be4e2d6b140007ff` | its log |
| `addendum/logs/kcheck6_m6_a8_part0.txt` | `702675811d98e217fd06a68e14ce52dbd73a90a77e8504462aa93d6fe388240c` | kcheck6 on (6,8), part 0/2: VERIFIED |
| `addendum/logs/kcheck6_m6_a8_part1.txt` | `d43747640ce7e5be15fcea688180966be11ecaa5ef26dc43cf1771eba075b011` | kcheck6 on (6,8), part 1/2: VERIFIED |
| `addendum/kcheck6/controls_kcheck6.sh` | `ce82e71b056ee4ee5a4af8a1a0ab81918cc1dedc6d857b4f93f3b113277dfb25` | kcheck6 validation and negative controls |
| `addendum/logs/kcheck6_controls_out.txt` | `b24287af3e8fb7ac54664f9914a882365b0ff493a3caefc1b158e5da70b43d76` | its log |
| `verify/verify.py` | `cdb4b1b3c11049b08b14394be9a11c8c04046d96ff76dae924b3443d1ac86bdc` | **blind checker**, driver and Python checks (D3) |
| `verify/kcheck.c` | `6fe0f08713a45458858ba346dedfc4ac0e1db528378254804f0b8436361cb38c` | blind checker, exact C + GMP sweep |
| `verify/VERIFIER.md` | `316c14b0bebf5de81bf4bf71175da21269d67230912054224491448cd15bc5c9` | blind checker's checklist and leaf argument |
| `verify/README.md` | `0f4bf04224656d48cb8729f06bb92bc83efe6cf954a1c25391c5853bf6d2930b` | blind checker's report |
| `verify/RESULT.md` | `79228b2e2a044024b4f7f4624ed4d3481916c604ef253251c76fe6032753e0b0` | blind checker's structured return |
| `verify/manifest.json` | `c75f6ac9f66acb95c8d92368ca2087f791131ab79d8ec2a0b2ed11208cf2a62d` | verifier path and command |
| `verify/logs/verify_run.txt` | `4760e3054118d2379300686401cc9c8d3fe505a3d735213adc64da9fa170d355` | final run: VERIFIED, exit 0, 245 s |
| `verify/logs/sweep_part0.txt` | `78f7e801c12647c34fc47870a39a50253caf20424bcd583eb2ec689a79838572` | sweep, part 0 |
| `verify/logs/sweep_part1.txt` | `de5fcbe5fd50dc9cbdb43c8e30e87ae719e7fe7f2ae7eee51b3032d44ecdaf0f` | sweep, part 1 |
| `verify/logs/selftest.txt` | `e46b41744be363c817acdc8e54f5f1afb57cac13adfca80ff9c703ce33e06a3b` | self-tests C0–C5a, C4, C8a, C8b |
| `verify/logs/negctl_m6_a7.txt` | `354cb947a22df57ce5885624cc22e66f6f318a1b14cf56d48eea8c80741d220c` | negative control N1 |
| `verify/logs/negctl_split_to_leaf.txt` | `24496ab257ca6fe5a50a7aba4f282496d8573c015c8eae7301380a330780b74e` | negative control N2 |
| `verify/logs/mutation.txt` | `2973a5bd3c632f8b52b320966591cb3e88e64afc2c0bf35185f6dae466e0b348` | mutation tests |
| `verify/logs/dev_sweep_p0.txt` | `7abd6d88511ebfa81b14eea9168e906ea159376d0c52f2ab8b4f71b10460ed0c` | earlier identical sweep, part 0 |
| `verify/logs/dev_sweep_p1.txt` | `5594dfeb8bf76db56eee6615d354ce37fee64cff29dca26e07ed6335d0a80085` | earlier identical sweep, part 1 |
| `referee/REPORT.md` | `19a393c1b0e20c0e25391fb544e0d2b1b467e339ffd0dfc65a0b3b30c59067c5` | **review record of the previous revision** (sha256 128a0022…) |
| `referee/SHA256SUMS` | `e63ae2e274527f2213a21be1563c73ef702ce439db59dacf22633f5d04ff12da` | the referee's checksums (34 files below) |
| `referee/logs/verify_rerun.txt` | `e35157805b6c9999ed67bc59f8d7b2fa569fdc0a2d2902a50f76d44a38bc56cf` | referee re-run of verify/: VERIFIED, 292 s |
| `referee/verify_rerun/cert_m6_a8.json` | `8af0bc519faafbdd7e368386389293486bfd4c2bef7b05827c714607ed11748e` | copy of the certificate for that re-run (same hash) |
| `referee/verify_rerun/verify/verify.py` | `cdb4b1b3c11049b08b14394be9a11c8c04046d96ff76dae924b3443d1ac86bdc` | copy (same hash as verify/verify.py) |
| `referee/verify_rerun/verify/kcheck.c` | `6fe0f08713a45458858ba346dedfc4ac0e1db528378254804f0b8436361cb38c` | copy (same hash as verify/kcheck.c) |
| `referee/verify_rerun/verify/manifest.json` | `c75f6ac9f66acb95c8d92368ca2087f791131ab79d8ec2a0b2ed11208cf2a62d` | copy (same hash as verify/manifest.json) |
| `referee/verify_rerun/verify/logs/selftest.txt` | `9f1363c4860200331546f885b4d95f20be4f8110096ebd62cbaa6bac6724b851` | logs written by the re-run |
| `referee/verify_rerun/verify/logs/sweep_part0.txt` | `0d9af9fab3927e9c9274846c73f62b6be9adc72c24be7903dd6af031575877a8` | logs written by the re-run |
| `referee/verify_rerun/verify/logs/sweep_part1.txt` | `3d2304943129c89d6106029fc5c6f7b3138140b013ecfa1de645d5aeea66736f` | logs written by the re-run |
| `referee/verify_rerun/verify/logs/negctl_m6_a7.txt` | `354cb947a22df57ce5885624cc22e66f6f318a1b14cf56d48eea8c80741d220c` | logs written by the re-run |
| `referee/verify_rerun/verify/logs/negctl_split_to_leaf.txt` | `24496ab257ca6fe5a50a7aba4f282496d8573c015c8eae7301380a330780b74e` | logs written by the re-run |
| `referee/kcheck6_rebuild/kcheck6.c` | `f6fa26255853ef85b251ea11fc7fcc6b638678a90069d1e101f4367058a194db` | kcheck6.c regenerated by make_kcheck6.py (byte-identical) |
| `referee/logs/kcheck6_rerun_part0.txt` | `7c660b2909916add32df37bf2b600bd56aa9fffebd6281b4a04941cb353bd8fd` | referee re-run of kcheck6, part 0/2: VERIFIED |
| `referee/logs/kcheck6_rerun_part1.txt` | `3bce0f37865016c5447ef9d61a0fc3bf81dc34c60b41ad82b4d353f24c45adb9` | referee re-run of kcheck6, part 1/2: VERIFIED |
| `referee/rerun_strict_check6.txt` | `8bb596b3d6b3b11f0aafe968a2796037d30932fba31b9c34abb88c4d8d79f204` | referee re-run of strict_check6.py |
| `referee/rerun_window6.txt` | `db6cbf0bafd29ac545748e49841d87702d8dfd78f83c30371fda664f39f6a831` | referee re-run of window6.py |
| `referee/rerun_c3_check6.txt` | `69e8b8c7c09db0a1923e5bb374e7631fa7115864742f8a0f85c3dde759b59190` | referee re-run of c3_check6.py 12 |
| `referee/rerun_brute6.txt` | `e07b5c452cc4b9206235138d410add156599daaa1590c75a12fca6bce5e9c3b8` | referee re-run of brute6.py 13 |
| `referee/refspline.py` | `f4103f54e8793c5272c3c66a638edab4e9d56321d69bad8a901cc486f655e87a` | referee's B-spline and Bernstein module |
| `referee/ref_strict.py` | `b2e6f860fb612c4d069ea2023962b1a78669e1b8c5359bd45c1d86a0a160fd3f` | referee's strict checks (L1, S1, window p <= 100, S2, closure) |
| `referee/ref_strict_out.txt` | `997d16bf9977179ee9dfb330fe57790c71d35218a88063e315f8e49c68900c61` | its log |
| `referee/ref_brute.py` | `e401a8c309fcb483eacf0dfb2dafe317cb3a4d22852fcc995609d48dc19d5500` | referee's brute force (Laplace recursion) |
| `referee/ref_brute12_out.txt` | `73fd6d347939fd3ba542a278d768e223091a78c77df694d112e2ce7d477683fe` | indices 0..12: 5,200,299 minors |
| `referee/ref_brute14_out.txt` | `8e39088588c284383baa3df3c5a183a3668718f4c5c8c2ab68765d511c83fab4` | indices 0..14: 36,149,534 minors |
| `referee/ref_leaf.py` | `b3fb0e995371fab40eee42b67857a92a1286b6f70af621e8b1164ec500eff315` | referee's leaf checker (own Bernstein data, wedge enumeration) |
| `referee/ref_leaf_tree_out.txt` | `578389594cfa4173da94a75d244e8f285b7d62544a1174953e08747a916216b4` | tree parse and cover |
| `referee/ref_leaf_subdivided_out.txt` | `b49ba00f8cb96f4a2f78f98e89dc42d72ad0245575b514cc1ef9b73d6d6f4930` | all 196 leaves of the 26 subdivided tops |
| `referee/ref_leaf_onegroup_out.txt` | `ba380603d678ec3fbb2e2920060279241bc0aca5e4cc9f19edc8ef4dbddc1106` | the 18 one-group leaves |
| `referee/ref_leaf_random_s1_out.txt` | `78c48645c0b38771b9e47e535457a5daea422e1577b06b4dd47bf6c8e01f53db` | random tops, seed 1 |
| `referee/ref_leaf_random_s2_out.txt` | `a2aa2eac3a7cb59ea4eb53f540e3525d396513b3e64b1d7dc847a69681d2024a` | random tops, seed 2 |
| `referee/ref_leaf_random_s3_out.txt` | `c1b8a501e7ba96636c77211a2a6f9f836f2c35dde6fcdcc579e0ea0761f7be40` | random tops, seed 3 |
| `referee/ref_leaf_identity_out.txt` | `9d41a08a238dd29de0c185b13703fa4e596f76288c113a94e7d8fd7a6942b15c` | leaf identity at 12 leaves |
| `referee/ref_leaf_negctl_out.txt` | `5e0f35f38405b89c550d224c406c1cdab593c3c911f7b7e921bb870187fea797` | negative control: subdivided tops as single leaves |
| `referee/ref_ksample.py` | `e5d03a52f55cf8dad6f1f80008f691e7f2b6d9e3eb3a438e3afef1b4d4b674c4` | referee's sample evaluations of K |
| `referee/ref_ksample_out.txt` | `2f282d8213193d34dc34c448f2c804ac9e0acdf4412a63bf8041ece7799dcdc7` | its log |
