# Erdős Problem 307

**Label: unverified** · problem `fc-erdos-307` (open) · run `20261207-050656-4b5e`

Why not verified:
- parked at attack: attack did not finish (timeout: claude timed out after 1680000 ms)
- review missing

## Statement

Are there two finite set of primes $P$ and $Q$ such that

$$
1 = \left( \sum_{p \in P} \frac{1}{p} \right) \left( \sum_{q \in Q} \frac{1}{q} \right)
$$
?

Asked by Barbeau [Ba76].

[Ba76] Barbeau, E. J., _Computer challenge corner: Problem 477: A brute force program._

Source: https://github.com/google-deepmind/formal-conjectures/blob/9097e2f90e66d2f6244209cb1c07f7120d17ec53/FormalConjectures/ErdosProblems/307.lean (Apache-2.0 (formal-conjectures)). Statement sha256 43f016f3cf77.

## Checks

| Check | Result | Detail |
|---|---|---|

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | screen | claude (claude-sonnet-5-5) | ok | 284,381 | 600,000 |
| 2 | attack | claude (claude-opus-5-5) | timeout | 730,124 | 2,500,000 |

Total: 1,014,505 tokens (runtime-reported; zero-token stages are deterministic).

## Proof (as submitted)

### Erdős Problem 307: partial results (the question remains open)

**Result.** I do not settle the question. I prove that any solution has disjoint P and Q with
Σ_P 1/p = ∏Q/∏P. With U = P ∪ Q, T = ∏U and σ = Σ_{r∈U} T/r, both σ + 2T and σ − 2T must be
perfect squares. For every odd r ∈ U, T/r must be a quadratic residue mod r. Exhaustive
computations based on these facts show that every solution has |P ∪ Q| ≥ 60 and contains a
prime > 401.

The literature (erdosproblems.com #307, mirrored at https://primereboot.pages.dev/erdos/problem/307,
and the formal-conjectures file cited in PROBLEM.md) lists the problem as **open**. Nothing here
changes that. The final answer is `null` (open track).

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| L1 | If (Σ_P 1/p)(Σ_Q 1/q) = 1, then P, Q are nonempty and disjoint. With N = ∏P and M = ∏Q, Σ_{p∈P} N/p = M and Σ_{q∈Q} M/q = N; that is, Σ_P 1/p = M/N and Σ_Q 1/q = N/M. The converse also holds. | proved | §L1 |
| L2 | In any solution, with U = P ⊔ Q, T = ∏U = NM and σ = Σ_{r∈U} T/r, we have σ = M² + N², σ + 2T = (M+N)² and σ − 2T = (M−N)². | proved | §L2 |
| L3 | In any solution, for every odd prime r ∈ U, T/r is a nonzero quadratic residue mod r. | proved | §L3 |
| L4 | In any solution, Σ_{r∈U} 1/r = A + 1/A > 2 with A = M/N ≠ 1. Hence |U| ≥ 59. | proved | §L4 (exact rational check of the sum of the first 58 primes' reciprocals) |
| C1 | No 59-element set U of primes with Σ_U 1/r > 2 satisfies L3. There are exactly 49961 such sets, and each has an explicit witness. Hence every solution has \|P ∪ Q\| ≥ 60. | computed | `cert/size59_witnesses.txt`, `search/size59.py` |
| C2 | No set U of primes ≤ 401 with Σ_U 1/r > 2 satisfies L3. Hence every solution contains a prime ≥ 409. | computed | `cert/bounded_search.json`, `search/gen.py`, `search/search.c` |
| Q | Do P and Q exist? | open | Not resolved. |

## L1

Both P and Q must be nonempty, because otherwise the product is 0.

Put a = Σ_{p∈P} N/p and b = Σ_{q∈Q} M/q, so that Σ_P 1/p = a/N and Σ_Q 1/q = b/M. The
equation becomes ab = NM.

For p ∈ P, every term of a except N/p is divisible by p. So a ≡ N/p ≢ 0 (mod p), and
likewise b ≢ 0 (mod q) for q ∈ Q.

Suppose a prime r lies in P ∩ Q. Then r² | NM = ab, but r ∤ a and r ∤ b. This is a
contradiction, so P ∩ Q = ∅.

Now gcd(a, N) = 1 and a | NM, so a | M. Likewise b | N. Then ab = NM forces a = M and b = N.
The converse is immediate: (M/N)(N/M) = 1. ∎

## L2

T/r equals M·(N/r) for r ∈ P and N·(M/r) for r ∈ Q. So σ = M·a + N·b = M² + N² by L1. Then
σ ± 2T = M² + N² ± 2MN = (M ± N)². ∎

## L3

Let r ∈ U be odd. Every term of σ except T/r is divisible by r, and r | T. So
(M+N)² = σ + 2T ≡ T/r (mod r). Also T/r ≢ 0 (mod r) because U is a set of distinct primes.
So T/r is a nonzero square mod r. (Directly: if r ∈ P, then M ≡ N/r (mod r) by L1, so
T/r = (N/r)·M ≡ (N/r)² (mod r).) ∎

## L4

Write A = M/N. By L1, Σ_U 1/r = A + 1/A ≥ 2, with equality iff M = N. But M and N are
products of nonempty disjoint sets of primes, so M ≠ N by unique factorisation. Hence
Σ_U 1/r > 2.

The sum Σ 1/p over the first 58 primes (up to 271) equals 1.99874… < 2 (exact rational
computation). Any set of k ≤ 58 primes has a reciprocal sum no larger than the first k primes,
so |U| ≥ 59. ∎

## C1 (computed): |P ∪ Q| ≥ 60

Let U have 59 elements and Σ_U 1/r > 2. Then U minus its largest element is a 58-element set
with sum ≤ 1.99874. So the largest element r satisfies 1/r > 0.00126, which gives r < 794. The
family of such sets is therefore finite.

`search/size59.py` enumerates it exactly with `fractions.Fraction`, by depth-first search over
primes in increasing order. It prunes with the bound "the k largest remaining reciprocals". It
finds exactly 49961 sets, with largest prime 787. An independent float-based C counter
(`search/count_size.c`) gives the same count.

For each set it finds an odd r ∈ U with (T/r)^((r−1)/2) ≢ 1 (mod r), i.e. T/r is a
non-residue mod r. By L3 none of these sets is P ∪ Q for a solution. With L4, this gives
|U| ≥ 60.

**Certificate `cert/size59_witnesses.txt`.** It has one line per set, 49961 lines, in the form

    missing a1,a2,... ; extra b1,b2,... ; witness w

U is {the first 60 primes 2,3,…,281} minus {a_i}, together with {b_j}. The b_j are the
elements of U greater than 281, and `-` means none. w is an odd prime in U such that
∏_{r∈U, r≠w} r is a quadratic non-residue mod w (Euler's criterion gives −1).

A checker should:
1. Check that each line describes a 59-element set of primes with Σ 1/r > 2.
2. Check the witness.
3. Independently enumerate all 59-element prime sets with reciprocal sum > 2, and confirm the
   list is exactly that family. All their elements are < 794.

## C2 (computed): every solution contains a prime ≥ 409

Fix Y = 401, and let S_Y = Σ_{p≤Y} 1/p ≈ 2.0613. If U ⊆ {primes ≤ Y} satisfies Σ_U 1/r > 2, its
complement E = {primes ≤ Y} \ U has Σ_E 1/p < S_Y − 2.

`search/search.c` enumerates every such E by depth-first search over increasing prime indices.
A branch adds index j only if 1/p_j is less than the remaining budget, starting from a budget of
S_Y − 2 + 10⁻⁹. The 10⁻⁹ slack exceeds any double-precision rounding error, so the enumerated
family is a superset of the exact one, which is safe.

L3 is tested with bit-parallel Legendre parities. `search/gen.py` precomputes
L[p][r] ∈ {0,1}, which is 1 iff r is a non-residue mod p, using Euler's criterion. For odd
p ∈ U, the condition of L3 says that Σ_{r∈U, r≠p} L[p][r] ≡ 0 (mod 2). This equals
R[p] ⊕ ⊕_{r∈E} L[p][r], where R[p] is the parity over all primes ≤ Y other than p. The program
maintains this vector incrementally and reports E whenever the vector vanishes on all odd
p ∉ E.

**Results.** No set survived for any Y:

| Y | #primes ≤ Y | sets U enumerated | survivors |
|---|---|---|---|
| 307 | 63 | 6427 | 0 |
| 331 | 67 | 2618186 | 0 |
| 353 | 71 | 427016513 | 0 |
| 379 | 75 | 42808754177 | 0 |
| 401 | 79 | see `cert/bounded_search.json` | 0 |

**Validation.** For Y = 307 I dumped the per-set failure vector from C (`search/dump.c`). It
agreed with a direct Python computation of Euler's criterion on all 6427 sets, with 0
mismatches. An exact `Fraction` enumeration of all U ⊆ {primes ≤ 307} with Σ_U 1/r > 2 gives
the same 6427 sets (`search/check_dump.py`). The set counts for larger Y agree with an
independent knapsack count estimate.

Since primes ≤ 401 contain no solution (by L3), every solution contains a prime ≥ 409.

## Remarks (not claims)

* A rough heuristic suggests solutions exist. For random disjoint (P, Q), the L1 conditions
  hold with "probability" about 1/(NM). Summed over pairs whose ratio M/N is compatible, this
  gives a divergent but extremely slowly growing expected count. Every pair already has
  NM ≥ 2·3·…·281 ≈ 10^117. So the first solution, if any, would be far beyond exhaustive search.
  This is only heuristic and is not evidence for either answer.
* For |U| = 60 the family is infinite: the first 59 primes already have reciprocal sum
  2.00235 > 2, so any 60th prime can be added. Ruling out |U| = 60 would need an argument, for
  example about the Pell-type pair p(σ(V) ± 2T(V)) + T(V) = square. I have not done this.

