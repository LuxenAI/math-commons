pass

# Referee report (referee2, round 1) on ADDENDUM.md sha256 9bf4add451af5cf996de45e2aa7b59db09ffea06d1166a155c0f24a1a62b8e21

Paths are relative to `order6-kernel/`. I hashed `ADDENDUM.md` before and after the review, and it was
unchanged. The verdict applies to that text only. I wrote none of the reviewed material.

**Evidence boundary.** I did not open attempts, ledgers, chats or the author's working notes.

- **Read in full:** `ADDENDUM.md`, `STATEMENT.md`, and MANUSCRIPT.md §§1–6 (ad652fdc). I read §§4.2–4.4
  and §6 line by line. I also read `supplement/L4-PROOF.md` (1b01e161), `verify/VERIFIER.md`, the
  previous `referee/REPORT.md` and `git diff 50814a3 -- ADDENDUM.md`.
- **Opened only for status checks:** the header and verdict lines of `referee3/round2/REPORT.md`.
- **Not read:** the generator code, `check6` internals, `kcheck6.c` and the bodies of `verify/verify.py`
  and `verify/kcheck.c`. For `verify.py` I read only the header and the part runner, to confirm that it
  uses 2 processes and writes into its own directory.

## Target match

- **The target.** `STATEMENT.md#exact-statement`: for all integers `0 <= a_0 < ... < a_5` and
  `0 <= b_0 < ... < b_5`, `det(E(a_i,b_j))_{i,j<=5} >= 0`. Here `E(n,k) = A(n+1,k)` is the number of
  permutations of `{1..n+1}` with k descents. TP_6 is the same statement for every order `r <= 6`.
- **The quotations.** The verbatim quotes of Brenti's Definition and Conjecture 2.12 in `STATEMENT.md`
  match `../order5/order-kernel/literature/primary-quotes.md` (sha256 f6969e72…) character for
  character. Brenti's matrix `(A(n+1,k))_{n,k∈N}` with `N = {0,1,...}` is exactly E, zero entries for
  `k > n` included.
- **Theorem 6.** For `r <= 6` and strictly increasing nonnegative indices, `det >= 0`, and `> 0` iff
  `b_s <= a_s` for all s.
  - The quantifiers, the domain (nonnegative, strictly increasing integer indices) and the matrix are the
    same as in the target.
  - At r = 6 it gives the order-6 statement. For r <= 6 together it gives TP_6, which is the order-≤6
    case of Conjecture 2.12. At r = 5 it implies the `brenti-order5` target.
  - Orders >= 7 are explicitly not claimed.
- **Result kind.** A computer-assisted proof, which the addendum states correctly.
- **Wording.** See D2 (the "exactly" at r = 5, and the missing `r >= 1`).

## Claims checked (dependency order, all re-derived for m = 6, θ = a0 = 8)

1. **L0 and L1** (MS §§2.1–2.2). I re-derived both. The insertion argument gives the recurrence. (F4) at
   `x = k+1`, multiplied by N!, gives the same recurrence for `(N+1)! M_{N+2}(k+1)`. m does not occur.
2. **L2 and L3** (MS §§2.3–2.4). Fubini applies because the functions are bounded and compactly
   supported. Splitting into the m! chambers gives L3 for any m, with no continuity needed.
3. **R1.** `(8+i)+p = n+2+i` with `p = n-6 >= 1` iff `n >= 7`. With `f_i = M_{8+i}` and
   `g_j = M_p(k+1+j-·)`, L3 applies for m = 6.
4. **L4-TN** (supplement Theorem, every `p >= 1` and every m). I re-derived each step:
   - (P3), including the base case `1_[0,1)(x) = 1_[0,1)(2x) + 1_[0,1)(2x-1)`;
   - Lemma 2.1 (ordered supports, so only the identity term survives);
   - Lemma 2.2(b) (Cauchy–Binet on the finite window W);
   - `T^(q) = U^q`;
   - `A[R,C] = 2^{1-p} T^(p)[2R,C]`;
   - the refinement identity of Lemma 3.2;
   - Lemma 4 (`i <= 2^r y_l <= 2^r y_l' - p < i'`);
   - §5, where `Q[S,·] = A^(r)[J,S]^T`.

   m enters only as a size.

   **Remark 6.4.** Reversing rows and columns leaves the determinant unchanged. The entry becomes
   `M_p(k+m-r - s_{m-1-l}) = M_p(y'_l - j'_r)`, with `y'_l = -s_{m-1-l}` and `j'_r = r-k-m`, both
   strictly increasing.

   So `G_{p,k}(s) >= 0` for all ordered s, all `p >= 1` and all integer k. Lemma 3.1 (p = 1) is also
   correct as stated.

   **Review status.** The proof sections of 1b01e161 are byte-identical to the accepted ed188437
   (git 23387bc). The diff touches only the header, Remark 6.3 and Remark 6.5(iii).
5. **(3.1), Lemma 3.2(i) and Lemma T for m = 6** (MS §§3.3–3.4).
   - **(3.1).** `k+1+j-σ-l = h+j-l+1/2` with `h = k+1/2-σ`. `μ_i = 0` off `0..p-1`, and `μ_0 > 0`.
   - **Lemma 3.2(i).** If `h = 0` then `h+j-l < 0` for `j < l`, so the matrix is upper triangular and
     `G = μ_0^m`.
   - **Lemma T(a).** I re-derived the recurrence of `V_q(h) = 2^{q-1}(q-1)! M_q(h+1/2)`.
   - **Lemma T(b)–(c).** The leading coefficient of g is `(2q-3-2d)c = c`. At each root,
     `g(r_i) = 2 r_i(1-r_i) f'(r_i)` has sign `(-1)^i`. With `g(0) > 0` and the sign at `-∞`, this gives
     `d+1` negative roots.
   - **Lemma T(d).** `T_u T_w = T_{u*w}`. The minors of a nonnegative upper bidiagonal matrix are `>= 0`
     (four-case induction). The Cauchy–Binet term with `S_t = R + min(t,h)` is `1^h · ρ^{m(p-1-h)} > 0`,
     because `S_{p-1} = R+h = C` needs only `h <= p-1`.

   None of these uses `m <= 5` or a particular θ.
6. **Window** (§3.1).
   - For `k <= 7`: `σ = k+1/2` and `h = 0`.
   - For `k >= 8`: `σ = 15/2` and `h = k-7`. Then `1 <= h <= n-7 = p-1` because `k <= n`.
   - In both cases `σ ∈ Σ_8`.
   - At `s*` every argument is a half-integer, so G is locally polynomial (locally constant if p = 1).
     K is continuous because every `M_{8+i}` has order `>= 2`.
   - The product is `> 0` at the strictly ordered `s*`, hence on an open set. The integrand is `>= 0`
     everywhere on ordered s, so the R1 integral is `> 0`.
7. **S1 and S1-tri.** At `σ = 15/2`: `M_{8+i}(15/2+l) = 0` iff `l > i`. The diagonal is
   `M_{8+l}(1/2) = 2^{-(7+l)}/(7+l)!`.
8. **Finite range `n <= 6`** (S2). R1 needs `n >= 7`. The 28 values `D_6(n,k)` and the 140 values for
   `m <= 5` are exact positive integers (my own check, below).
9. **Leaf lemma, domain reduction and cover for (6,8)** (MS §§4.2–4.4).
   - `D = 12`, and every `M_{8+i}` (i <= 5) vanishes off `[0,13)`. There are `C(18,6) = 18,564` tops.
   - Zero block: `s_l >= 8+l` gives an `(l+1) x (6-l)` zero block.
   - The children `k = r..0` partition the parent region.
   - On a dyadic sub-interval of a unit cell each piece has degree `<= 12`.
   - Multilinearity and alternation inside groups give (4.1). The group factor is
     `Σ_π sgn π Π_q B_{ι_π(q)}(t_{l_q}) = det[B_{ι_k}(t_{l_q})]`.
   - Lemma V: Rolle bounds the positive zeros by `r-1`. The determinant is then sign-constant on a convex
     set, and equals the Vandermonde at `j = 0..r-1`. The case `x_1 = 0` is a reduction.
   - The Bernstein factorisation uses `x = t/(1-t)`.

   No step needs one of the four order-5 pairs. The "(m, θ) is one of the four pairs" restriction in the
   MS text is scope only, as the addendum says.
10. **Theorem A6.** Exact checks confirm it: three checkers, one of which I re-ran in full (below).
11. **Closure (i).** For `s_{m-1} ∈ (a+m-2, a+m-1)` only row `m-1` of the last column is nonzero.
    `M_{a+m-1} > 0` there by (F2)+(F3). The other case gives a zero last column. Applying it five times
    gives `K_{m,8} >= 0` for `m <= 6`.
12. **C1–C3 at r = 6** (§5; MS §6).
    - C1 is a Frobenius–König zero block.
    - C2: I re-derived the common sign `(-1)^{m+p} σ(i)σ(j)σ(l)`, with `σ(x) = (-1)^{#{ω > x}}` and the
      Laplace expansion along `e_p`. This reduces C2 to the 2x2 Plücker relation on `R^m/span W`.
    - C3: I re-checked every row of both tables by monotone replacement. Each denominator is an admissible
      minor of order m-1. The right-hand side is `(>=0)(>=0) + (>0)(>0)`. The dispersions strictly
      decrease. No step uses a bound on r.
13. **Assembly** (§7). This is correct: E satisfies the hypotheses on L by L0.

## Defects

There are no blocking or major defects.

- **D1 (minor). Section 2.1 (L4-TN, "Review") and section 8.**
  - *Problem.* The addendum says referee3 accepted the supplement at 1b01e161 in round 2. That is
    correct: `referee3/round2/REPORT.md` line 3 says "Appendix L4 (supplement/L4-PROOF.md sha256
    1b01e161...) accepted". But the header of the cited file `../order5/order-kernel/supplement/L4-PROOF.md`
    (1b01e161) still says "The revision has not been reviewed". A reader who checks the dependency finds
    a contradiction that the addendum does not mention.
  - *Repair.* Add one sentence: the supplement's header predates referee3 round 2 and is stale. Or have
    the owner of the order-5 tree update that header.
- **D2 (minor). Section 0.1 (Theorem 6 and "How Theorem 6 matches the targets"); also `STATEMENT.md`,
  "What ADDENDUM.md claims".**
  - *Problem.* "Let r <= 6" omits `r >= 1`. "At r = 5 it is exactly the order-5 target" overstates the
    match: Theorem 6 at r = 5 adds the strictness clause, so it implies the target and is stronger than
    it.
  - *Repair.* Write `1 <= r <= 6`, and "at r = 5 it implies (contains) the order-5 target".
- **D3 (minor). Section 9 (Reproduction).**
  - *Problem.* The commands write over the hashed logs in place, for example
    `python3 addendum/window6.py > addendum/logs/window6_out.txt`. The logs contain wall-time lines.
    Anyone who follows the instructions as written changes hashed artifacts, and
    `sha256sum -c addendum/SHA256SUMS` then fails.
  - *Repair.* Redirect to a scratch path, and diff against the logged file ignoring timing lines, as the
    referees did.

## Independent checks

Every run used `nice`, `ulimit -v 4000000`, and at most 2 processes at once.

- **Blind checker, full re-run** (`referee2/round1/verify_rerun/`, a copy holding the same
  `cert_m6_a8.json`, `verify.py` cdb4b1b3… and `kcheck.c` 6fe0f087…). The command was
  `python3 -I -B verify/verify.py`. Log: `referee2/round1/verify_rerun_out.txt`.
  - **VERIFIED**, exit 0, 320 s.
  - All 29,615,323,530 leaf minors are `>= 0`: 12,532,847,715 positive, 17,082,475,815 zero
    (7,957,668,927 evaluated and 9,124,806,888 pruned), 0 negative.
  - There are 3,060 all-zero leaves. The parts split 9,365 / 9,369 leaves.
  - N1 (-24660), N2 (41 of 41) and N3 are rejected as expected.
  - The output is identical to `verify/logs/verify_run.txt` apart from timing lines. The per-part counts
    equal the table in section 6.
- **`addendum/lemmas_m6_check.py` re-run** (`referee2/round1/rerun_lemmas_m6_check.txt`). Its output is
  identical to the log apart from the hand-added header lines and the wall time.
- **My own exact checks**, written from the definitions only: `referee2/round1/ref2_check.py`, log
  `ref2_check_out.txt`, ALL PASS, 24 s.
  - E by recurrence equals a brute-force descent count for up to 8 letters.
  - Truncated powers equal Cox–de Boor for `q <= 14`.
  - L1 holds for `N <= 30`.
  - S1: 48 values `K_{m,8}(σ+l) > 0`. The 8 values for m = 6 equal `logs/strict_check6_out.txt`
    exactly. At `σ = 15/2` the value equals `Π 2^{-(7+l)}/(7+l)!`, which for m = 6 is
    `1/737359976432916945401117829876660625056202752000000000`.
  - S2: 168 values `D_m(n,k) > 0` (m <= 6, n <= 6). Two eliminations agree, and the 28 values for m = 6
    equal the log.
  - Window bookkeeping holds for `7 <= n <= 400`.
  - Lemma T: 50,820 determinants are `> 0` (m = 1..7, `p <= 120`, every h).
  - The literal G matrix at `s*` equals `[μ_{h+j-l}]`, and is upper triangular when h = 0 (1,863 cases,
    m = 6).
  - There are 18,564 tops, 3,060 of them with a zero block.
- **My own partial leaf checker** (`referee2/round1/ref2_leaf.py`, log `ref2_leaf_out.txt`, ALL PASS,
  56 s). It uses its own tree parser, Bernstein data (truncated-power pieces converted to the Bernstein
  basis) and Bareiss minors.
  - The tops are exactly all 18,564 tuples. The parser finds 18,734 leaves, 41 internal nodes, 26
    subdivided tops and `Σ Π C(13,r_g) = 29,615,323,530` minors.
  - The Bernstein form equals direct evaluation.
  - The leaf identity (4.1) holds exactly at 4 random points.
  - The 18 one-group leaves give 20,586 positive and 10,302 zero minors, equal to verify/ P5.
  - 12 random leaves were checked exhaustively: 1,410,981 minors, none negative.
  - 156,800 random minors on all 196 leaves of the subdivided tops: none negative.
  - 300,000 random minors on 1,200 random leaves: none negative.
  - Negative control: the (6,7) top (0,0,0,0,1,1) as a leaf gives J=(8,9,10,11,6,7) and -24660, which
    reproduces the checkers' witness.
- **Extras** (`referee2/round1/ref2_extra.py`, log `ref2_extra_out.txt`).
  - There are 1,337,128 admissible pairs, as in section 5.
  - Negative control for my checker on (6,8): the subdivided top (1,1,1,1,1,1) taken as a single leaf has
    a negative minor (-188325), so its split is needed.
- **Hashes.**
  - All 128 rows of the section 10 table match the files on disk, and the table equals
    `addendum/SHA256SUMS`.
  - The 59 rows of the previous version (git 50814a3) are present and unchanged. The 69 added rows split
    as stated: 13 order-5/target files, 3 top-level files, 2 lemma files, 15 verify/ files and 36
    referee/ files.
  - Every file in the directory is listed except the stated exceptions and my own `referee2/`.
  - `referee/SHA256SUMS`: 34 OK. Top-level `SHA256SUMS`: 30 OK.
  - The inline short hashes (128a0022, 1b01e161, ed188437, ad652fdc, cdb4b1b3, 6fe0f087, 316c14b0,
    4760e305, f6fa2625, 8af0bc51…748e) are consistent with the files and with git.
  - git confirms MANUSCRIPT ad652fdc and L4-PROOF 1b01e161 at 50814a3 (also at 5c28629 and HEAD), and the
    old addendum 128a0022 at d1e110e, 23387bc and 50814a3.
  - Commit 50814a3 is on `ishaan/brenti-2026-12-15` and not on `main`.
- **Cited counts I re-added.** The table in section 6 is consistent (for example
  6,261,061,170 + 1,847,011 = 6,262,908,181), and so are the certificate `stats`. The other cited
  counts also check out: 14,322; 34,500; 1,953; 5,050; 6,560; 488; 14,490; 14,168,987 = Σ C(14,r)^2;
  2,088,899,189 = 7.05%.

`referee2/round1/SHA256SUMS` lists my files.

## Status boundary

Theorem 6 is TP_6 of the Eulerian triangle `E(n,k) = A(n+1,k)`. Every minor of order `<= 6` is `>= 0`,
and it is `> 0` iff it is admissible. This includes the order-6 statement of `STATEMENT.md` and the
`brenti-order5` target. It is established as a computer-assisted proof, with no blocking or major
defect, and three minor defects (D1–D3).

It rests on:

- the certificate `cert_m6_a8.json` (8af0bc51…748e). I re-ran the blind checker `verify/` in full
  (VERIFIED). `kcheck6` and `check6` I did not re-run; their logs and the previous referee's re-runs
  agree count for count. My own exact partial leaf check covered 1,898,669 exhaustive and random leaf
  minors, all `>= 0`;
- the self-contained lemmas of MANUSCRIPT.md ad652fdc and supplement/L4-PROOF.md 1b01e161, all of which
  I re-derived for m = 6 and θ = 8;
- exact finite computations S1 and S2, which I recomputed;
- the toolchain: gcc 13.3, GMP, CPython 3.13 and the hardware.

It does not cover:

- orders `r >= 7`, Brenti's full conjecture, or Conjecture 2.13;
- a Lean formalisation (none exists);
- the reviewed revision, `STATEMENT.md` and `addendum/lemmas_m6_check.py` with its log, which are not
  committed (git status: modified/untracked). This verdict binds sha256 9bf4add4… only;
- acceptance on the shared ledger. This review ran under the same operator as the author, the generator,
  the blind checker and the earlier referees, so it is not the review by a different GitHub owner that
  the project requires.
