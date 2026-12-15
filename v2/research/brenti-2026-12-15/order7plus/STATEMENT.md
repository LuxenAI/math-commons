# Exact statement: orders 7, 8 and 9 of Brenti's Conjecture 2.12

Written after review, to repair referee defect D1 (`referee/REPORT.md`). ADDENDUM.md was not edited, so
its reviewed sha256 `5276a8cb83244f4e772a5365ea1f3422898aaf9e62cf92fd55dfe5244d02128b` stays valid.

Source: F. Brenti, *Some open problems on Coxeter groups and unimodality*, arXiv:2410.09897v1, §2. Verbatim
quotations are pinned in `../order5/order-kernel/literature/primary-quotes.md` (sha256 `f6969e72ca093d1f2431fb5ce3b5d742fa9e613e1a25e1ebe4cf10b115bd024b`):

> "A real (finite or infinite) matrix A := (A_{i,j})_{i,j∈N} is said to be totally positive (or, TP, for
> short, sometimes more appropriately called totally nonnegative, [62]) if all the minors of A have
> nonnegative determinant."

> "Conjecture 2.12. The matrix A := (A(n + 1, k))_{n,k∈N} is totally positive."

## Exact statement

`E(n,k) := A(n+1,k)` is the number of permutations of {1, …, n+1} with exactly k descents (n, k ≥ 0). This is
Brenti's matrix with no index shift.

**Order r (r = 7, 8, 9).** For all integers `0 <= a_1 < ... < a_r` and `0 <= b_1 < ... < b_r`,
det(E(a_i, b_j))_{1 ≤ i,j ≤ r} ≥ 0.

This is `../order6-kernel/STATEMENT.md#exact-statement` with 5 replaced by r − 1 in the index ranges.

**TP_r.** Every minor of E of order ρ ≤ r is ≥ 0. "Brenti's Conjecture 2.12 at r" means TP_r here.

**Sign pattern (proved alongside, not part of the conjecture).** A minor with sorted rows (a_s) and columns (b_s)
is > 0 if and only if b_s ≤ a_s for every s, and is 0 otherwise.

## Scope

- Partial result: orders ≤ 9 only. TP_r for r ≥ 10, and the full conjecture, are not claimed.
- Claimed in ADDENDUM.md (sha256 `5276a8cb83244f4e772a5365ea1f3422898aaf9e62cf92fd55dfe5244d02128b`) as Theorems T_7, T_8 and T_9.
- Status: unverified candidate, computer-assisted, no Lean formalisation, reviewed only under the same
  operator. It has not been submitted through the v2 queue.
