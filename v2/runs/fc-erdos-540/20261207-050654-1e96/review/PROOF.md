# Erdős Problem 540 — answer: **true**

**Result.** Yes: there is an absolute constant C > 0 such that for every N ≥ 1, every
A ⊆ ℤ/Nℤ with |A| ≥ C·√N has a non-empty subset S with Σ_{n∈S} n ≡ 0 (mod N)
(Szemerédi 1970, proving a conjecture of Erdős–Heilbronn; valid in every finite abelian group).

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | ∃ absolute c such that every subset A of a finite abelian group G with |A| ≥ c√|G| contains a non-empty zero-sum subset. | cited | E. Szemerédi, *On a conjecture of Erdős and Heilbronn*, Acta Arith. 17 (1970), 227–229 |
| C2 | Explicit constants: for G = ℤ/pℤ, p prime, |A| > 2√p suffices (Olson 1968); for any finite abelian G, |A| ≥ 3√|G| suffices (Olson 1975). Sharp prime constant √(2p) asymptotically: Balandraud 2012. | cited | J. E. Olson, *An addition theorem modulo p*, J. Combin. Theory 5 (1968) 45–52; J. E. Olson, *Sums of sets of group elements*, Acta Arith. 28 (1975) 147–156; É. Balandraud, Israel J. Math. 188 (2012) 405–429 |
| C3 | Specialising C1 to G = ℤ/Nℤ (|G| = N) answers the question affirmatively, matching the formal statement `∃ C > 0, ∀ N > 0, ∀ A, C√N ≤ |A| → HasZeroSubsetSum A`. | proved | immediate from C1 (below) |

## C1
Szemerédi (1970) proved the Erdős–Heilbronn conjecture: there is an absolute constant c with
the stated property for every finite abelian group. The formal-conjectures file
(FormalConjectures/ErdosProblems/540.lean, commit 9097e2f) records the problem as
`research solved` with docstring "Szemerédi proved the answer is yes, in fact for arbitrary
finite abelian groups", and links a Lean formal proof
(https://github.com/plby/lean-proofs/blob/main/src/v4.29.1/ErdosProblems/Erdos540.lean).

## C2
Olson's results give explicit constants (C = 3 works for all N). Not needed for the yes/no answer.

## C3
Take C = c from C1 (or C = 3 from C2). For N > 0 and A ⊆ ℤ/Nℤ with C√N ≤ |A|, C1 applied to
G = ℤ/Nℤ yields a non-empty S ⊆ A with Σ S = 0 in ℤ/Nℤ, i.e. Σ_{n∈S} n ≡ 0 (mod N).
Hence the answer is **true**.

The result rests only on cited published theorems (no open or assumed claims).
