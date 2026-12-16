# Order-6 target statement (Brenti's Conjecture 2.12, r = 6)

Directory: `order6-kernel/`. Every path below is relative to this directory. Date: 2026-12-15.

This file pins the order-6 statement that `ADDENDUM.md` proves (its Theorem 6). It was written for
defect D4 of `referee/REPORT.md`. No campaign bank entry or Lean `Claim` exists for order 6. The
order-5 analogues are `../../../bank/open/brenti-order5.json`, `../../../lean/brenti-order5/Statement.lean`
and `../order5/order-kernel/literature/STATEMENT.md`. Nothing outside this directory was edited.

## Source (verbatim)

The quotations are copied from `../order5/order-kernel/literature/primary-quotes.md` (sha256
`f6969e72ca093d1f2431fb5ce3b5d742fa9e613e1a25e1ebe4cf10b115bd024b`). That file extracted them with
`pdftotext` from F. Brenti, *Some open problems on Coxeter groups and unimodality*, arXiv:2410.09897v1,
§2, printed page 10. The PDF has sha256 `b2057e1d98f5d0c0c89816bf9d63276e23f99c05fabb21f069f77583861db10b`.
Its retrieval URL is
`https://storage.googleapis.com/arxiv-dataset/arxiv/arxiv/pdf/2410/2410.09897v1.pdf`
(`../order5/order-kernel/literature/primary-sources-urls.md`). The PDF is not committed, and I did not
re-open it for this file.

Brenti's definition (p. 9 of the PDF text):

> "A real (finite or infinite) matrix A := (A_{i,j})_{i,j∈N} is said to be totally positive (or, TP, for
> short, sometimes more appropriately called totally nonnegative, [62]) if all the minors of A have
> nonnegative determinant."

The setup and the conjecture:

> "For n ∈ P and k ∈ N let A(n, k) be the corresponding Eulerian number (so, A(n, k) is the number of
> permutations in S_n that have k descents). The following conjecture was first put forward in [25, Conj.
> 6.10].
>
> Conjecture 2.12. The matrix A := (A(n + 1, k))_{n,k∈N} is totally positive.
>
> It has been checked that (A(n + 1, k))_{0≤n,k≤44} is TP."

Brenti's reference [25] is "F. Brenti, Combinatorics and total positivity, J. Combin. Theory Ser. A,
71 (1995), 175–218."

## The matrix

For integers `n, k >= 0` let `E(n,k) = A(n+1,k)`, the number of permutations of `{1, ..., n+1}` with
exactly `k` descents. Descents are counted from 0 and `N = {0, 1, 2, ...}`, so Brenti's matrix
`(A(n+1,k))_{n,k∈N}` is exactly `E = (E(n,k))_{n,k>=0}`, with no index shift
(`../order5/order-kernel/MANUSCRIPT.md` §1.2). Equivalently, `E(0,0) = 1`, `E(n,k) = 0` for `k < 0` or
`k > n`, and `E(n,k) = (k+1) E(n-1,k) + (n-k+1) E(n-1,k-1)` for `n >= 1` (MANUSCRIPT §2.1, L0). The first
rows are `(1)`, `(1,1)`, `(1,4,1)`, `(1,11,11,1)`.

## Exact statement

**Order 6 (the order-6 case of Conjecture 2.12).** For all integers `0 <= a_0 < a_1 < ... < a_5` and
`0 <= b_0 < b_1 < ... < b_5`,

```math
\det\big(E(a_i,b_j)\big)_{0\le i,j\le 5}\ \ge\ 0 .
```

This is the order-5 bank statement with 4 replaced by 5 in the index ranges.

**TP_6.** Every minor of `E` of order `r <= 6` is `>= 0`, that is, the statement above holds for every
`r x r` minor with `1 <= r <= 6`. "Brenti's Conjecture 2.12 at r = 6" means TP_6 in this file. It
contains the order-6 statement and the order-r statements for r <= 5. The order-5 statement is the
campaign target `brenti-order5`.

## What ADDENDUM.md claims

`ADDENDUM.md` Theorem 6 claims TP_6 together with the exact sign pattern. For `r <= 6` and indices as
above, `det(E(a_i,b_j))_{i,j<r} >= 0`, and it is `> 0` if and only if `b_s <= a_s` for every `s`. So
Theorem 6 at `r = 6` is the order-6 statement above, and at `r = 5` it is the `brenti-order5` target.

The claim is a computer-assisted proof, and its status is the one on the first line of `ADDENDUM.md`.
It has no Lean formalisation and no review by a different GitHub owner.

## Not claimed

- Orders `r >= 7`, and Brenti's full conjecture (TP of every order).
- Conjecture 2.13 of the same paper (monotone total positivity). It is a different statement and is
  not addressed here.
