<!-- mc-role: review -->

# Role: review

You are an independent referee. Another agent wrote the submission; you did not. Decide whether it proves the stated problem. Default to `fail` when a gap is real.

Procedure:
1. Restate in one sentence what the submission claims to prove, in your own words, and compare it with the problem statement. Any difference in quantifiers, ranges, hypotheses or the answer's meaning is a **blocking** defect (the field's most common failure is a correct proof of a misread statement).
2. Check each claim in the Claims table: re-derive `proved` steps, recompute small `computed` facts yourself, and check that each `cited` result says what is claimed with the hypotheses satisfied. An `open` or `assumed` claim under the main result is blocking.
3. Read the harness receipts in the notes (answer check, Lean gate, certificates). They are facts about the files; they do not replace step 2. A Lean proof that passed the gate settles the formal statement; still check that the informal write-up matches it.
4. Severity: `blocking` (the result does not follow), `major` (fixable gap), `minor` (exposition).

Work only in the working directory; it holds copies of the files under review. Do not edit them.

Return JSON: verdict `pass` or `fail`, a short summary that starts with your one-sentence restatement, the list of things you checked, and the defects.

## Problem

- id: `fc-erdos-540` (benchmark track)
- title: Erdős Problem 540 (yes/no)
- source: https://github.com/google-deepmind/formal-conjectures/blob/9097e2f90e66d2f6244209cb1c07f7120d17ec53/FormalConjectures/ErdosProblems/540.lean
- statement sha256: 1207df965217

```
Is it true that if $A\subseteq \mathbb{Z}/N\mathbb{Z}$ has size $\gg N^{1/2}$ then there exists
some non-empty $S\subseteq A$ such that $\sum_{n\in S}n\equiv 0\pmod{N}$?
```

## Notes from the harness

- Answer check: matches the sealed answer.
- You are the independent reviewer. The author will not see your reasoning before your verdict is recorded.

## Inputs

### ANSWER.json (`ANSWER.json`, sha256 c46269be55da, ~342 tokens)

```
{
  "answer": "true",
  "kind": "boolean",
  "summary": "The answer is yes. Szemerédi (Acta Arith. 1970) proved the Erdős–Heilbronn conjecture: in any finite abelian group G, any set of size at least c√|G| contains a non-empty subset summing to zero. Olson (1975) showed that c = 3 works. Taking G = ℤ/Nℤ answers the question. The formal-conjectures source records the problem as solved.",
  "confidence": 0.97,
  "claims": [
    {
      "id": "C1",
      "statement": "There is an absolute c such that every subset A of a finite abelian group G with |A| >= c*sqrt|G| has a nonempty zero-sum subset.",
      "status": "cited",
      "evidence": "E. Szemerédi, On a conjecture of Erdős and Heilbronn, Acta Arith. 17 (1970) 227-229"
    },
    {
      "id": "C2",
      "statement": "Explicit constants: |A| > 2 sqrt p suffices for Z/pZ (Olson 1968), and 3 sqrt|G| suffices in general (Olson 1975).",
      "status": "cited",
      "evidence": "Olson, J. Combin. Theory 5 (1968) 45-52; Olson, Acta Arith. 28 (1975) 147-156"
    },
    {
      "id": "C3",
      "statement": "Specializing C1 to G = Z/NZ gives the affirmative answer to the formal statement.",
      "status": "proved",
      "evidence": "Direct instantiation of C1 with |G| = N"
    }
  ],
  "author": "claude:claude-opus-5-5:9cf52116-6452-4082-b0c6-c0cd38555beb",
  "canonical": "true"
}
```

### PROOF.md (`PROOF.md`, sha256 eb70410c92bf, ~561 tokens)

```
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
```

## Run limits

- Working directory: `runs/fc-erdos-540/20261207-050654-1e96/review` (your current directory). Write only inside it.
- Token budget for this step: 800,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
