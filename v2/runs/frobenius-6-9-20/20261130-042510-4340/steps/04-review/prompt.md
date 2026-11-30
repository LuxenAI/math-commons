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

- id: `frobenius-6-9-20` (benchmark track)
- title: Largest number not a sum of 6s, 9s and 20s
- source: https://en.wikipedia.org/wiki/Coin_problem
- statement sha256: 6e8dfba48d8f

```
Find the largest natural number that cannot be written as 6a + 9b + 20c with a, b, c non-negative integers. Prove that this number is not representable and that every larger natural number is.
```

## Notes from the harness

- Answer check: matches the sealed answer.
- Lean gate: pass (all checks passed).
- You are the independent reviewer. The author will not see your reasoning before your verdict is recorded.

## Inputs

### ANSWER.json (`ANSWER.json`, sha256 621211e804d4, ~281 tokens)

```
{
  "answer": "43",
  "kind": "integer",
  "summary": "43 is impossible by reduction modulo 3. Explicit representations of 44 through 49 and induction by adding 6 prove every larger integer is representable. PROOF.md records the argument, and the pinned Lean theorem compiles successfully.",
  "confidence": 1,
  "claims": [
    {
      "id": "C1",
      "statement": "43 is not representable.",
      "status": "proved",
      "evidence": "PROOF.md, C1; first conjunct of MCProof.main."
    },
    {
      "id": "C2",
      "statement": "Each integer from 44 through 49 is representable.",
      "status": "proved",
      "evidence": "PROOF.md, C2 gives six explicit identities, checked in lean/Proof.lean."
    },
    {
      "id": "C3",
      "statement": "Every natural number greater than 43 is representable, so 43 is the largest nonrepresentable natural number.",
      "status": "proved",
      "evidence": "Strong induction in PROOF.md and lean/Proof.lean; lake build succeeded for MCProof.main : MC.Claim 43."
    }
  ],
  "author": "codex:gpt-6.1-sol:01a22abc-4624-7983-a99e-ae4ff847f725",
  "canonical": "43"
}
```

### PROOF.md (`PROOF.md`, sha256 5e40eb91b507, ~614 tokens)

```
The largest natural number not expressible as (6a+9b+20c), with (a,b,c) nonnegative integers, is **43**.

## Claims

| id | statement | status | evidence |
| --- | --- | --- | --- |
| C1 | 43 is not representable. | proved | The modular argument below; the first conjunct of `MCProof.main` in `lean/Proof.lean`. |
| C2 | Each integer from 44 through 49 is representable. | proved | Six explicit identities below, also checked in `lean/Proof.lean`. |
| C3 | Every natural number greater than 43 is representable, so 43 is the largest nonrepresentable natural number. | proved | Strong induction using C2 and addition of 6; `MCProof.main : MC.Claim (43 : Nat)`. |

## C1: Nonrepresentability of 43

Suppose (6a+9b+20c=43), where (a,b,c\geq0) are integers. Nonnegativity gives (20c\leq43), hence (c\in\{0,1,2\}). Reduction modulo 3 gives (2c\equiv1\pmod3), so among these three possibilities only (c=2) can occur. Then (6a+9b=3). If (a\geq1), the left side is at least 6; if (b\geq1), it is at least 9. Thus both must be zero, which would give (0=3), a contradiction.

## C2: Six consecutive representable integers

The following exact identities give nonnegative integer witnesses:

| n | a | b | c | identity |
| --- | --- | --- | --- | --- |
| 44 | 4 | 0 | 1 | (44=6\cdot4+9\cdot0+20\cdot1) |
| 45 | 0 | 5 | 0 | (45=6\cdot0+9\cdot5+20\cdot0) |
| 46 | 1 | 0 | 2 | (46=6\cdot1+9\cdot0+20\cdot2) |
| 47 | 0 | 3 | 1 | (47=6\cdot0+9\cdot3+20\cdot1) |
| 48 | 8 | 0 | 0 | (48=6\cdot8+9\cdot0+20\cdot0) |
| 49 | 0 | 1 | 2 | (49=6\cdot0+9\cdot1+20\cdot2) |

These identities are explicit arithmetic proofs; no exhaustive-search result or external computational certificate is needed.

## C3: All larger integers and formal verification

Use strong induction on (n>43). If (44\leq n\leq49), C2 applies. If (n\geq50), then (44\leq n-6<n), so the induction hypothesis supplies nonnegative integers (a,b,c) with (n-6=6a+9b+20c). Consequently

\[
n=6(a+1)+9b+20c,
\]

which is a representation with nonnegative coefficients. Together with C1, this proves the result.

`lean/Proof.lean` imports the unchanged pinned `Statement` and proves exactly `theorem MCProof.main : MC.Claim (43 : Nat)`. To check it, run `cd lean && lake build`. The build succeeded under the pinned Lean 4.24.0 toolchain. `lean/Check.lean` checks the theorem's type and prints its dependencies: only the standard Lean axioms `propext` and `Quot.sound`; no additional assumptions are introduced.
```

### Pinned Lean statement (`Statement.lean`, sha256 b19c4a48be3e, ~87 tokens)

```
namespace MC

/-- `n` is a sum of non-negative multiples of 6, 9 and 20. -/
def Rep (n : Nat) : Prop := ∃ a b c : Nat, 6 * a + 9 * b + 20 * c = n

/-- `ans` is the largest natural number that is not of the form 6a + 9b + 20c
with a, b, c non-negative integers. -/
def Claim (ans : Nat) : Prop := ¬ Rep ans ∧ ∀ m, ans < m → Rep m

end MC
```

### Lean proof (`Proof.lean`, sha256 4600f1ef38b3, ~203 tokens)

```
import Statement
import Std.Tactic

namespace MCProof

theorem main : MC.Claim (43 : Nat) := by
  unfold MC.Claim
  constructor
  · rintro ⟨a, b, c, h⟩
    omega
  · intro m
    induction m using Nat.strongRecOn with
    | ind m ih =>
      intro hm
      by_cases hsmall : m < 50
      · have cases : m = 44 ∨ m = 45 ∨ m = 46 ∨ m = 47 ∨ m = 48 ∨ m = 49 := by
          omega
        rcases cases with h | h | h | h | h | h
        · exact ⟨4, 0, 1, by omega⟩
        · exact ⟨0, 5, 0, by omega⟩
        · exact ⟨1, 0, 2, by omega⟩
        · exact ⟨0, 3, 1, by omega⟩
        · exact ⟨8, 0, 0, by omega⟩
        · exact ⟨0, 1, 2, by omega⟩
      · obtain ⟨a, b, c, h⟩ := ih (m - 6) (by omega) (by omega)
        exact ⟨a + 1, b, c, by omega⟩

end MCProof
```

## Run limits

- Working directory: `runs/frobenius-6-9-20/20261130-042510-4340/review` (your current directory). Write only inside it.
- Token budget for this step: 800,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
