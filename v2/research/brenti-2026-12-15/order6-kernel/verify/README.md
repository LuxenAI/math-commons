# Independent verification of `cert_m6_a8.json`

**Verdict: PASS (VERIFIED).** The certificate is valid. Together with the leaf identity and
coverage argument in `VERIFIER.md` (proved there, not computed), it establishes

```math
K_{6,8}(s)=\det\bigl[M_{8+i}(s_l)\bigr]_{0\le i,l<6}\ \ge 0\qquad\text{for all real } s_0<s_1<\dots<s_5 ,
```

where $M_q$ is the cardinal B-spline of order $q$ with knots $0,\dots,q$ and $M_1=\mathbf 1_{[0,1)}$.

- Certificate: `cert_m6_a8.json`, sha256 `8af0bc519faafbdd7e368386389293486bfd4c2bef7b05827c714607ed11748e` (checked; not modified).
- Evidence level: exact computation (all 29,615,323,530 leaf minors), plus a short pen-and-paper argument (leaf identity, coverage, zero region).
  This is a same-session verification. Acceptance on a shared ledger still needs independent review by a different owner.
- Reproduce (from the `order6-kernel` directory, about 5 minutes with 2 processes):
  `python3 -I -B verify/verify.py` → prints one line per check, then `VERIFIED`, exit 0.
  The recorded final run (`verify/logs/verify_run.txt`) printed `VERIFIED` with `exit=0` after 245 s.
  Each sweep part took about 225 s. Random seeds are fixed: C seed 1, Python seed 20261215.
- Hashes (sha256): `kcheck.c` 6fe0f08713a45458858ba346dedfc4ac0e1db528378254804f0b8436361cb38c,
  `verify.py` cdb4b1b3c11049b08b14394be9a11c8c04046d96ff76dae924b3443d1ac86bdc,
  `logs/verify_run.txt` 4760e3054118d2379300686401cc9c8d3fe505a3d735213adc64da9fa170d355.

## Evidence boundary

I read only `cert_m6_a8.json` and sections 2 (method / leaf identity) and 3 (certificate format)
of `../order5/order-kernel/certifier/README.md`. I wrote the checklist `VERIFIER.md` before any code.
I opened no generator or checker code in `order6-kernel/` or `order5/order-kernel/`, nor the
`order6-kernel/README.md`. Disclosure: one `ps` listing showed me the command line of a process
from the concurrent workflow (an `addendum/kcheck6` run). I did not open any of its files.

## What was checked (`verify/kcheck.c`, C + GMP; `verify/verify.py`, Python stdlib with `Fraction`)

The B-spline pieces are derived from the convolution definition
$M_{q+1}(x)=\int_{x-1}^{x}M_q$, i.e. $P_{q+1,c}(u)=A_{q,c-1}(1)-A_{q,c-1}(u)+A_{q,c}(u)$, in exact
rationals. The C checker writes them on each dyadic interval in the basis
$\varphi_j(t)=t^j(1-t)^{12-j}$ via a Taylor shift. The Python side gets them by exact interpolation of
Cox–de Boor values. These are two independent routes.

| check | result |
|---|---|
| P0/C0 sha256, JSON (duplicate keys rejected), `m=6, a=8, D=12=a+m-2` | pass |
| P2/C1 `tops` = all $\binom{18}{6}=18564$ nondecreasing tuples in $\{0..12\}^6$, exact order, no extras | pass (C and Python) |
| P3/C2 tree grammar: each code list consumed exactly; codes in $\{-1,0..5\}$; each split halves the whole equal-interval group, and children $k=r..0$ are all present (covers parent); equal intervals contiguous | pass; 18,734 leaves, 41 internal nodes (18,775 nodes), max split depth 4, max dyadic level 2 |
| C3a/P4 $E(N,k)=(N+1)!\,M_{N+2}(k+1)$ for $0\le N\le12$ ($E(N,k)$ = permutations of $N+1$ letters with $k$ descents; brute force for $N+1\le10$ in C and $\le8$ in Python, recurrence up to 13) | pass, both implementations |
| C3b pieces = truncated-power formula at 2,600 rational points; C3c $\int M_q=1$, partition of unity, no pieces outside $[0,q)$ | pass |
| C4 Bernstein-form integer columns ÷ scale = $M_{8+i}$ evaluated directly, 1,440 random (interval, point, row) triples including $t=0,1$ | pass |
| C5a/C5 zero region: every column vanishes for $s_l<0$ or $s_l\ge13$ (2,400 exact evaluations, two formulas), so $K=0$ off $[0,13)^6$. 3,060 leaves have all minors exactly 0 ($K\equiv0$ there, e.g. two points in cell 12) and pass. | pass |
| **C6 every leaf minor exactly ≥ 0** | **pass: 29,615,323,530 minors, 0 negative** |
| C7 counts: $\sum_{\text{leaves}}\prod_g\binom{13}{r_g}=29{,}615{,}323{,}530$, recomputed independently in C and Python; enumerated + pruned = expected at every leaf | pass |
| C8a fixed-width minors = GMP minors for all 16,752,125 minors (no pruning) of 12 random leaves; = Bareiss for 2,400 random minors | pass |
| C8b $K(s)$ by rational Gaussian elimination = leaf expansion $\sum_J \text{minor}_J\prod_g\det[\varphi_{J_g}(t)]/\gamma$ (built from the sweep's own pruned minors) at 89 random rational points of random leaves, including subdivided leaves | pass |
| P5/P6 Python route: all 30,888 minors of the 18 one-group leaves, and 2,000 random minors (500 from subdivided leaves), are ≥ 0 | pass |

C6 breakdown: 12,532,847,715 positive and 7,957,668,927 zero (evaluated), plus
9,124,806,888 zero (pruned). A prefix is pruned only when all of its $k$-column minors vanish. By the
generalized Laplace expansion every completion is then 0, and pruned minors are counted.
Arithmetic: the entries are primitive integer columns (positive per-column scaling, which preserves
every sign), of at most 45 bits. Minors are computed by column Laplace expansion in
$\mathbb Z/2^{64W}$ with $W$ chosen per leaf so that $\lceil\log_2 6!\rceil+6b\le 64W-1$. Since
$|k\text{-minor}|\le k!\,2^{bk}<2^{64W-1}$, every residue is the true value; $W\in\{1..5\}$ was
used, and the GMP fallback was never needed. These totals agree with the certificate's informational
`stats`: `leaf_npos_float+leaf_npos_mod` $=12{,}532{,}847{,}715$ and
`leaf_nzero_struct+leaf_nzero_mod` $=17{,}082{,}475{,}815$. The proof does not use them.

## Negative controls (all rejected, as required)

- **N1** An all-top-leaves certificate for $(m,a)=(6,7)$ (12,376 tops, every tree `[-1]`) parses
  (C0–C2 pass) but is rejected. Its first negative minor is at top 12, cells $(0,0,0,0,1,1)$,
  $J=(8,9,10,11,6,7)$, value $-24660$. The Python route independently confirms that this minor is negative.
- **N2** For **each** of the 41 split nodes, a copy with that node turned into a leaf (subtree
  removed, so it still parses) is rejected by an explicit negative minor. Each of these minors is also
  re-confirmed negative by the Python route (`logs/negctl_split_to_leaf.txt`).
- **N3** Malformed copies are rejected: a leaf code with the orphaned subtree left behind (both parsers),
  a missing top, a wrong `a`, and a duplicate `"tree"` key.
- **Mutation tests** (`logs/mutation.txt`): checkers compiled with a flipped cofactor sign, a
  perturbed spline coefficient, a dropped borrow in the fixed-width arithmetic, or an unsound pruning
  rule each fail the self-tests.

## Trusted base and limits

- The deduction "all leaf minors ≥ 0 ⇒ $K\ge0$" rests on the multilinear/antisymmetrisation identity
  and on positivity of the collocation minors $\det[t_v^{j_u}(1-t_v)^{12-j_u}]$ for increasing $j$ and
  $t$ (generalized Vandermonde). Both are proved in `VERIFIER.md`. Neither is formalized (no Lean).
- Software trusted: gcc 13.3.0, GMP 6.3.0, CPython 3.13. The fixed-width path relies on the stated
  bound, and C8a/C8b plus the mutation tests check it.
- Scope: exactly $(m,a)=(6,8)$. The result says nothing about other $(m,a)$, and the $(6,7)$ run is only a
  control. It shows that the coarse all-top-leaves certificate fails. It does **not** show that
  $K_{6,7}$ takes negative values.

## Files (all in `verify/`)

`VERIFIER.md` (checklist + proofs), `kcheck.c` (exact checker), `verify.py` (driver, Python checks,
negative controls), `manifest.json` (verifier path/command), `logs/` (`verify_run.txt` final run,
`sweep_part{0,1}.txt`, `selftest.txt`, `negctl_*.txt`, `mutation.txt`, `dev_sweep_p{0,1}.txt` = an
earlier identical sweep built with `-march=native`), `build/kcheck` (binary built by `verify.py`).
