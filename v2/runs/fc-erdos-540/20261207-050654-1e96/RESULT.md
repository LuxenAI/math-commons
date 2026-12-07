# Erdős Problem 540 (yes/no)

**Label: verified** · problem `fc-erdos-540` (benchmark) · run `20261207-050654-1e96`

Label notes:
- review came from the same runtime (allowed by policy for this label)
- boolean answer: the commitment check alone has a 50% guess rate

Policy: a review from the same runtime was allowed for this label (`--allow-same-runtime`).

## Statement

Is it true that if $A\subseteq \mathbb{Z}/N\mathbb{Z}$ has size $\gg N^{1/2}$ then there exists
some non-empty $S\subseteq A$ such that $\sum_{n\in S}n\equiv 0\pmod{N}$?

Source: https://github.com/google-deepmind/formal-conjectures/blob/9097e2f90e66d2f6244209cb1c07f7120d17ec53/FormalConjectures/ErdosProblems/540.lean (Apache-2.0 (formal-conjectures)). Statement sha256 1207df965217.

## Answer

Submitted: `true` (boolean). Matches the sealed answer.

The answer is yes. Szemerédi (Acta Arith. 1970) proved the Erdős–Heilbronn conjecture: in any finite abelian group G, any set of size at least c√|G| contains a non-empty subset summing to zero. Olson (1975) showed that c = 3 works. Taking G = ℤ/Nℤ answers the question. The formal-conjectures source records the problem as solved.

## Checks

| Check | Result | Detail |
|---|---|---|
| Answer commitment | pass | matches the commitment |
| Independent review | pass | by `claude:manual:wf-review-1` (same-runtime), bound to cca996de7ba7 |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | attack | claude (claude-opus-5-5) | ok | 65,337 | 2,500,000 |
| 2 | review | manual | ok | n/a | 800,000 |

Total: 65,337 tokens (runtime-reported; zero-token stages are deterministic; 1 manual step(s) report no usage, so this undercounts).

## Review defects

- **minor** (ANSWER.json claim C1; PROOF.md table row C1 and section C1) D1: C1 states Szemerédi's theorem for every finite abelian group with no restriction on |G|. The printed THEOREM (Acta Arith. 17, p. 227) says 'There exist c>0 and an integer n_0 such that for every n>n_0 ...', so the cited hypothesis does not cover all N and C3's 'take C = c' leaves N ≤ n_0 unhandled. The result still follows, because C3 also offers C = 3 from Olson 1975, which has no n_0. Repair: quote the n_0 condition and either use C = 3, or use C = max(c, √n_0). In the second case, for N ≤ n_0 the hypothesis C√N ≤ |A| forces |A| ≥ N, so A = Z/NZ contains 0.
- **minor** (PROOF.md table row C2) D2: 'Sharp prime constant √(2p) asymptotically' mixes up the threshold and the constant: the threshold is √(2p) and the constant is √2. Balandraud's result is also exact, not only asymptotic: the largest zero-sum-free subset of Z/pZ has the largest k with k(k+1)/2 < p. In addition, Olson 1968's actual statement is s > (4p−3)^{1/2} for distinct non-zero residues, which implies the |A| > 2√p quoted. Repair: reword the claim. This does not affect the result.
- **minor** (PROOF.md section C1 and ANSWER.json evidence fields) D3: The citations give no DOIs and no exact theorem locations, such as Szemerédi p. 227 THEOREM or Olson 1975's main theorem. Without them a reader cannot check the claims directly. This review could only confirm them through GitHub-hosted transcriptions and secondary quotations, because the publisher sites were not reachable. Repair: add DOIs (for example 10.4064/aa-17-3-227-229 and 10.1016/S0021-9800(68)80027-4) and quote each cited statement with its hypotheses.

## Proof (as submitted)

### Erdős Problem 540 — answer: **true**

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

