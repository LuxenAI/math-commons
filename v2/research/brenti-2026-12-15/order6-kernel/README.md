# Order-kernel certificate for m = 6: K_{6,8} >= 0

Directory: `order6-kernel/`. All paths below are relative to this directory. `../order5/...`
refers to the order-5 work this extends.

Status: computer-assisted and exact. It has not been reviewed independently and has no Lean
formalisation. Section 8 lists the limits.

## 1. What is certified

Notation as in `../order5/order-kernel/certifier/README.md`. `M_q` is the cardinal B-spline of
order q with knots 0..q, and `M_1 = 1_[0,1)`. Define
`K_{m,a}(s) = det[M_{a+i}(s_l)]_{0<=i,l<m}`.

**Theorem A6 (computer-assisted, exact).** `K_{6,8}(s) >= 0` for every real
`s_0 < s_1 < ... < s_5`.

**Theorem B6 (Theorem A6 plus the exact checks S1 and S2 and classical results).** For all
`0 <= k <= n`, `D_6(n,k) = det(E(n+i, k+j))_{0<=i,j<6} > 0`.

Consequence, conditional on unreviewed inputs. Combine Theorem B6 with Theorem B of
`../order5/order-kernel/certifier/README.md` (`D_m(n,k) > 0` for m <= 5) and with claim C3 of
`../../../runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md` (the Fekete-type reduction,
stated there for any r) at r = 6. The result is that every minor of order <= 6 of the Eulerian triangle
is >= 0. **I did not re-verify C3**, and neither C3 nor the order-5 Theorem B has had an
independent review.

The choice a0 = 8 is the smallest that can work. Exact negative values of `K_{6,a}` exist for
a <= 7. Control N1 below re-checks the (6,7) witness exactly:
`K_{6,7}(4/3, 3/2, 5/3, 11/6, 2, 13/6) = -263466591261208422452131/1844425453172130743527810942933614915832145510400000000`,
about -1.43e-31. The fallback a0 = 9 was not needed and was not attempted.

## 2. Method

The method is the scheme of `../order5/order-kernel/certifier/README.md`, section 2, unchanged:

* **Domain reduction.** If `s_l < 0` or `s_l >= 13 = a+m-1`, then column l is zero and K = 0.
  Otherwise the cells `c_l = floor(s_l)` form a nondecreasing tuple in `{0..D}^6`, with
  `D = a+m-2 = 12`. These tuples are the C(18,6) = 18564 top patterns, in
  `combinations_with_replacement` order.
* **Subdivision.** Each pattern is a tuple of half-open dyadic intervals
  `(c,num,L) = [c+num/2^L, c+(num+1)/2^L)`. Equal intervals form a group. Splitting a group of
  size r gives r+1 children: k points in the left half, for k = r..0.
* **Leaf test.** On each interval write `f = (M_8, ..., M_13)^T = sum_j b_j B^12_j(t)`, with
  Bernstein coefficient vectors `b_j`. Then `K(s) = sum_J det[b_J] * prod_groups det[B_{j_k}(t_l)]`,
  where J runs over index tuples that are strictly increasing inside each group. The Bernstein
  collocation minors at ordered points are >= 0, so if every admissible `det[b_J]` is >= 0,
  then K >= 0 on the whole pattern region. Each `b_j` may be replaced by a positive integer
  multiple. For a = 8 every `M_q` is continuous, so the half-open convention does not matter.
* **Certificate.** For each top pattern, a subdivision tree all of whose leaves pass the leaf
  test.

The certificate format is unchanged (`m`, `a`, `D`, `tops`, `tree` in preorder; -1 is a leaf and
l >= 0 means "split the group containing position l"). So
`../order5/order-kernel/certifier/check.py` reads `cert_m6_a8.json` directly. The `stats`
field holds generator statistics only and has no wall-time entry, so the file is deterministic.
The generator uses the splitting rule of `gen.py` ("widest": split the group with the coarsest
interval, leftmost on ties).

## 3. Exact sign of a minor (C kernels)

At a leaf the minors are 6x6 integer determinants. The integer entries have about 27 bits at
level 0 and about 12 more bits per dyadic level, so `__int128` is not enough. Both kernels
(`minors.c` for the generator, `check6.c` for the checker) decide every sign exactly in three
stages.

1. **Float filter with a proven bound.** Each column `w` (integers) becomes `x = w 2^-e (1+delta)`
   with `e = max bitlength`, `|delta| <= u = 2^-53` and `|x| <= 1`. CPython's int-to-float
   conversion is correctly rounded, and ldexp by a power of two is exact. The determinant is
   computed by an exterior-power recursion: prefix and last-column Laplace in `minors.c`, suffix
   and first-column Laplace in `check6.c`. Level k is a sum of k+1 products. The same recursion
   on `|x|` with all signs + gives `P^`, the computed permanent of `|X|`.
   * The standard inner-product bound (`gamma_n = nu/(1-nu)`, valid with or without fma)
     gives `|d^ - det X| <= ((1+gamma_2)...(1+gamma_6) - 1) per|X|`, which is about `20u per|X|`.
   * Input rounding adds `((1+u)^6 - 1) per|X*|`, where `X* = w 2^-e` exactly.
   * The positive sum satisfies `P^ >= (1-u)^20 per|X|`.
   * Together: `|d^ - det X*| <= 27u P^`. The kernels use `thr = 2^-47 P^ + 2^-1000`
     (`2^-47 = 64u`; the absolute term covers any underflow).
   If `d^ > thr` the minor is positive. If `d^ < -thr` it is negative.
2. **Structural zeros.** If `P^ == 0`, then every Leibniz term contains an exact zero entry, so
   d = 0. Underflow cannot occur because nonzero `|x| >= 2^-160` is asserted. Subtrees whose
   prefix or suffix states have all-zero permanents are counted in bulk.
3. **Multimodular exact fallback** when `|d^| <= thr` and `P^ > 0`.
   * Compute residues of d modulo R primes in (2^61, 2^62). The two kernels use different
     primes.
   * Take `R = ceil((HB+1)/61)` with `HB = sum_l ceil(log2 ||w_l||_2)`. By the Hadamard bound,
     `Q = prod p_i > 2|d|`.
   * Garner's algorithm with symmetric digits `|v_i| <= (p_i-1)/2` gives the symmetric residue
     of d mod Q, which is d itself.
   * `sign(d)` is the sign of the last nonzero digit, and d = 0 iff every digit is 0.

Exact zeros that are not structural are frequent. They come from smoothness across interval
endpoints: for r <= 6, `span{b'_0..b'_r} = span{b_{D-r}..b_D}` for adjacent intervals. All of
them go through stage 3.

## 4. Files

| file | role |
|---|---|
| `bern.py` | Exact Bernstein vectors: truncated-power pieces, affine substitution, power-to-Bernstein conversion, primitive integer scaling. Packs the data for `minors.c`. |
| `minors.c` -> `libminors.so` | Generator kernel (section 3): prefix recursion vectorised over j, with early exit at the first negative minor. |
| `gen6.py` | Generator driver. Usage: `python3 gen6.py m a [--part P/NP] [--out F] [--maxdepth L] [--only cells]`. Same tree semantics as `gen.py`. |
| `merge6.py` | Joins the parts into the certificate. |
| `cert_m6_a8.json`, `cert_m6_a8.json.sha256` | **The certificate** and its sha256. |
| `check6.py`, `check6.c` -> `libcheck6.so` | **Checker.** It imports nothing from the generator. It builds Bernstein vectors by Cox-de Boor pieces and de Casteljau halving with lcm scaling (no gcd reduction), enumerates minors by suffix recursion (first-column Laplace), and uses different primes. It asserts that the minor count at each leaf is `prod C(D+1, r_g)` and that the tree is consumed exactly. It recomputes 1 random minor per leaf in Fractions. Self-tests: Eulerian numbers for N <= 12, and Bernstein forms agree with power forms. `python3 check6.py cert.json [--part P/NP]`. |
| `strict_check6.py` | Exact checks S1 and S2 for (m,a0) = (6,8), plus sanity checks T1 and T2. |
| `kexact.py` | Exact `M_q` and `K_{m,a}` via Cox-de Boor (Fractions). |
| `test_kernel.py` | Compares the kernel's sign classification with exact Python integer determinants on real patterns and on synthetic near-singular matrices. |
| `controls6.py` | Negative controls and tamper tests. |
| `run_all6.sh` | Full reproduction: build, tests, order-5 regeneration, generation, merge, sha256, check, strictness, controls. |
| `parts/part_m6_a8_{0,1}of2.json` | Generator outputs before merging. |
| `SHA256SUMS` | sha256 of every file in this directory (`sha256sum -c SHA256SUMS`). The compiled `.so` files are not kept; `run_all6.sh` builds them. |
| `logs/` | All logs: `gen_m6_a8_part*.txt`, `merge_m6_a8.txt`, `check6_m6_a8_part*.txt`, `order5_checkpy_m6_a8_part*of97.txt`, `strict_check6_out.txt`, `test_kernel_out.txt`, `negctl_gen_m6_a7.txt`, `controls6_out.txt`, `run_all6_out.txt`. |

Build: `gcc -O3 -march=native -fno-fast-math -Wall -shared -fPIC -o libminors.so minors.c`, and
the same for `check6.c`. Compiler: gcc 13.3.0 (Ubuntu 24.04), x86-64, IEEE binary64, SSE/AVX
arithmetic (no x87). `-ffast-math` is not used, so the compiler does not reassociate. FMA
contraction is allowed and is covered by the error bound.

## 5. Results for (m, a0) = (6, 8)

Machine: shared 4-CPU box (Xeon @ 2.30GHz), `nice`, `ulimit -v 4000000`, at most 2 of my
processes at once.

| quantity | value |
|---|---|
| D | 12 |
| top patterns | 18564 = C(18,6) |
| nodes / internal nodes / leaves | 18775 / 41 / 18734 |
| top patterns that needed subdivision | 26, all with cells in 0..3 (list in `logs/gen_m6_a8_part*.txt`) |
| max dyadic level | 2 |
| minors at leaves | **29,615,323,530** |
| of which > 0 by the float filter | 12,528,819,499 |
| of which = 0 structurally (P^ = 0) | 16,884,003,979 |
| of which = 0 by multimodular evaluation | 198,471,836 |
| of which > 0 by multimodular evaluation | 4,028,216 |
| negative | 0 |
| max primes needed (Hadamard) | 5 |
| leaves with all minors zero | 3060 (= number of cell tuples with some c_l >= a+l, where the support forces K = 0) |
| generator wall time | about 2.5 min with 2 parts in parallel (144.5 s / 147.3 s in the first run; 150.2 s / 157.4 s in the reproduction run of `logs/run_all6_out.txt`) |
| checker wall time (`check6.py`) | about 2 min with 2 parts in parallel (119 s / 122 s in the first run; 134.6 s in the reproduction run) |
| sha256 of `cert_m6_a8.json` | `8af0bc519faafbdd7e368386389293486bfd4c2bef7b05827c714607ed11748e` |

Checker output (`logs/check6_m6_a8_part*.txt`):

    OK m=6 a=8 part 0/2: leaves=9365 minors=14795512290 max_level=2  [float>0 6261061170, struct0 8433674335, mod0 98929774, mod>0 1847011, max primes 5]
    OK m=6 a=8 part 1/2: leaves=9369 minors=14819811240 max_level=2  [float>0 6267758329, struct0 8450329644, mod0 99542062, mod>0 2181205, max primes 5]

The top-level leaf test fails, and subdivision is needed, only for 26 top patterns. All of
them have their cells in 0..3, for example `[1,1,1,1,1,1]`, `[0,1,1,1,1,1]`, `[1,1,1,1,1,c]`
for every c >= 2, `[1,2,2,2,2,2]` and `[3,3,3,3,3,3]`. One or two halvings close every one of
them. The regenerated certificate is byte-identical (same sha256). The hunter's tiny normalised margins near s = 1 (about
7e-22) did not force deep subdivision.

## 6. Validation and controls

* **Kernel versus exact Python** (`test_kernel.py`, `logs/test_kernel_out.txt`):
  * 3000 synthetic 6x6 integer matrices with entries up to 2^140, including exact dependences
    and dependences perturbed by ±1 (746 zero, 1127 positive and 1127 negative; 1161 decided
    by the modular path; up to 14 primes). All signs agree.
  * 14 interval tuples for (4,5), (5,7), (6,7) and (6,8) at levels 0..4. Some are not valid
    ordered patterns; they are used only to exercise the kernel. They include tuples with
    negative minors and tuples where every minor goes through the modular path. The counts of
    positive, zero and negative minors agree exactly.
* **Order-5 regeneration with the C generator.** The trees for (2,1), (3,4), (4,5) and (5,7)
  are identical to the trees in `../order5/order-kernel/certifier/cert_m*_a*.json`, and so are
  the leaf counts and leaf-minor counts: 3/6, 65/7,936, 375/686,610 and 3068/200,121,493.
  (5,7) takes 1.7 s instead of 94 s.
* **`check6.py` on the order-5 certificates** reproduces the leaf and minor counts of the
  order-5 `check.py` for all four.
* **Original order-5 checker on a sample of the (6,8) certificate.**
  `../order5/order-kernel/certifier/check.py` (pure Python; written separately) was run on
  `cert_m6_a8.json` with `--part P/97` for P = 74, 77, 78, 84. These parts contain the
  subdivided tops `[0,1,1,1,1,1]`, `[1,1,1,1,1,1]`, `[1,1,1,1,1,2]` and `[1,2,2,2,2,2]`. All
  four pass, with the same counts as `check6.py` (section 9). A full run of `check.py` would take an estimated 20 CPU-hours
  (about 0.42e6 minors/s), and was not done.
* **Negative controls** (`controls6.py`, `logs/controls6_out.txt`, `logs/negctl_gen_m6_a7.txt`):
  * N1: `K_{6,7}` at the hunter witness is exactly negative (value in section 1).
    `K_{6,8}` at the same point is +5.51e-35.
  * N2: the generator does not close for (6,7). With depth limit 10 the full run stops in top
    `[1,1,1,1,1,1]`. The run restricted to the witness's top `(1,1,1,1,2,2)` also hits depth 10.
    In both runs the stopping pattern has 3 or 4 points in `[1+511/1024, 3/2)`, just below
    3/2. The runs do not show that K_{6,7} is negative in that region. In fact `K_{6,7}` is
    positive at a sample point of each stopping region (about 1.6e-44 and 9.5e-53, exact
    evaluation with `kexact.py`). Their only purpose is to show that the generator does not
    close for (6,7). The exact negative value is N1.
  * N3: `check6.py` rejects an all-leaf (6,7) certificate and reports a negative minor.
* **Tampering** (`controls6.py`). `check6.py` rejects four modified copies of the certificate:
  * the split of `[1,1,1,1,1,1]` replaced by a single leaf (a negative minor is found);
  * a top pattern dropped;
  * `a` changed to 7;
  * the first split code of `[0,1,1,1,1,1]` changed from 0 to 1 ("tree codes exhausted").

  An earlier tamper case, changing the split code of `[1]^6` from 0 to 1, was *not* a real
  tampering: all six positions there form one group, so codes 0..5 denote the same split.

## 7. Strictness (Theorem B6)

This follows section 4 of the order-5 README with m = 6 and a0 = 8.

*Range n >= a0-1 = 7.* Put p = n-6 >= 1. Then
`D_6(n,k) = prod_i (n+i+1)! int_{s_0<...<s_5} K_{6,8}(s) Coll(s) ds`, where
`Coll(s) = det[M_p(k+1+j-s_l)] >= 0`. The integrand is >= 0 by Theorem A6 and the total
positivity of B-spline collocation matrices. Take `sigma = min(k+1, 8) - 1/2` and
`s*_l = sigma + l`. Then:

* `K_{6,8}(s*) > 0` by check **S1**.
* `Coll(s*) > 0` by Schoenberg-Whitney. Here `k+1-p < sigma < k+1`: if `sigma = k+1/2` this
  uses p >= 1, and if `sigma = 15/2` then `k+1-p = k+7-n <= 7`.
* Both factors are continuous near the half-integer point `s*`.

So `D_6(n,k) > 0`.

**S1** (`logs/strict_check6_out.txt`), exact values of `K_{6,8}(sigma, ..., sigma+5)`:

| sigma | K_{6,8}(sigma + l) | approx |
|---|---|---|
| 1/2 | 6051762385133417281704356956299479197/737359976432916945401117829876660625056202752000000000 | 8.21e-18 |
| 3/2 | 20952075299006035456209379919858747609294671/184339994108229236350279457469165156264050688000000000 | 1.14e-10 |
| 5/2 | 501222513101921383106995145227227274365418483/2793030213761049035610294810138866004000768000000000 | 1.79e-7 |
| 7/2 | 9505661394475762590008957560517286593859583/24182079772822935373249305715488017350656000000000 | 3.93e-7 |
| 9/2 | 202299250282130175838401941518291405738069/169274558409760547612745140008416121454592000000000 | 1.20e-9 |
| 11/2 | 3098800711179112273539444389834190559/2793030213761049035610294810138866004000768000000000 | 1.11e-15 |
| 13/2 | 33662052390706329351922409/16758181282566294213661768860833196024004608000000000 | 2.01e-27 |
| 15/2 | 1/737359976432916945401117829876660625056202752000000000 | 1.36e-54 |

All are > 0. For sigma = -1/2 and 17/2 the kernel is 0, because a column vanishes.

*Range n <= 6.* **S2** checks `D_6(n,k) > 0` exactly for all 0 <= k <= n <= 60 (1891 values).
The 28 needed values (n <= 6) are listed in `logs/strict_check6_out.txt`. For example
`D_6(6,0) = 786718176802191500263111` and `D_6(6,3) = 265218874970996887126790935716`. In
addition `D_6(n,n) = 1`, since the matrix is triangular with unit diagonal.

Sanity checks:
* T1: `E(N,k) = (N+1)! M_{N+2}(k+1)` holds for N <= 25.
* T2: `Coll(s*) > 0` holds exactly for p <= 40 (1100 cases).

`strict_check6.py` takes 4 s.

## 8. What is not covered

* **No independent review.** The generator and the checker `check6.py` were written by the
  same agent in the same session. They differ in code paths (Bernstein construction, scaling,
  enumeration direction, primes), but they share the arithmetic design of section 3. The
  original `check.py` was run only on 4 of 97 parts, about 4.1% of the minors. Acceptance
  needs a reviewer with a different GitHub owner.
* **No Lean formalisation.**
* **Trusted components:** gcc and the IEEE-754 double arithmetic of the machine, CPython
  integer and Fraction arithmetic, numpy array packing, the float error analysis in section 3,
  and the classical results: the basic composition formula, total positivity of B-spline
  collocation matrices, Schoenberg-Whitney, and total positivity of the Bernstein basis.
* **Not re-verified here:** claim C3 (the Fekete-type reduction), which is needed for the
  conclusion about minors of order <= 6, and the order-5 Theorem B (m <= 5).
* (6,9) was not attempted; it was not needed.

## 9. Original `check.py` on sample parts of the (6,8) certificate

`../order5/order-kernel/certifier/check.py` was run unchanged on `cert_m6_a8.json` (same sha256
as above), one process per part, while the machine was shared. It is pure Python with Fractions
and ints, Laplace along the first column, and spot checks of 3 minors per leaf.

    OK m=6 a=8 part 74/97: leaves=208 minors=308235044 max_level=2      (741 s)
    OK m=6 a=8 part 77/97: leaves=209 minors=296607779 max_level=2      (703 s)
    OK m=6 a=8 part 78/97: leaves=202 minors=300779947 max_level=2      (751 s)
    OK m=6 a=8 part 84/97: leaves=207 minors=300133691 max_level=1      (745 s)

`check6.py` gives identical leaf and minor counts on each of these parts. Together they cover
826 of the 18734 leaves and 1,205,756,461 of the 29,615,323,530 minors (4.1%). They include
all leaves of these subdivided tops:

| top | leaves |
|---|---|
| `[1,1,1,1,1,1]` | 19 |
| `[0,1,1,1,1,1]` | 18 |
| `[1,1,1,1,1,2]` | 12 |
| `[1,2,2,2,2,2]` | 12 |
