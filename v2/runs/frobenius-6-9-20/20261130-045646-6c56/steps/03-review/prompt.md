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

### ANSWER.json (`ANSWER.json`, sha256 fa2468bbcce3, ~330 tokens)

```
{
  "answer": "43",
  "kind": "integer",
  "summary": "The answer is 43. It cannot be written as 6a+9b+20c: split on c in {0,1,2}, and in each case either divisibility by 3 rules it out or 6a+9b=3 has no solution. Every m > 43 can be written that way, because 44 through 49 have explicit representations and adding 6 covers everything above them. Lean proves MCProof.main : MC.Claim 43, and `lake build Statement Proof` builds it successfully.",
  "confidence": 0.99,
  "claims": [
    {
      "id": "C1",
      "statement": "43 is not of the form 6a+9b+20c with a,b,c >= 0",
      "status": "proved",
      "evidence": "c<=2; c=0,1 give 3 | 43 or 3 | 23, false; c=2 gives 6a+9b=3, impossible. Lean MCProof.not_rep_43"
    },
    {
      "id": "C2",
      "statement": "Every m > 43 is of the form 6a+9b+20c",
      "status": "proved",
      "evidence": "44=6*4+20, 45=9*5, 46=6+40, 47=27+20, 48=6*8, 49=9+40; m>=50 follows from m-6 by strong induction. Lean MCProof.rep_of_gt"
    },
    {
      "id": "C3",
      "statement": "MC.Claim 43",
      "status": "proved",
      "evidence": "lean/Proof.lean theorem MCProof.main, builds with lake build Statement Proof on Lean 4.24.0, no sorry/axioms/native_decide"
    }
  ],
  "author": "claude:claude-opus-5-5:10b57d30-944b-481f-b81c-93a01f7219a9",
  "canonical": "43"
}
```

### PROOF.md (`PROOF.md`, sha256 1fe8a222779c, ~311 tokens)

```
# Frobenius number of {6, 9, 20}

**Result.** The largest natural number not of the form 6a + 9b + 20c (a, b, c ≥ 0) is **43**.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | 43 is not of the form 6a + 9b + 20c | proved | case split on c below; Lean `MCProof.not_rep_43` |
| C2 | every m > 43 is of the form 6a + 9b + 20c | proved | six base cases 44..49 plus adding 6; Lean `MCProof.rep_of_gt` |
| C3 | `MC.Claim 43` (pinned statement) | proved | `lean/Proof.lean`, `theorem MCProof.main`, builds with `lake build Statement Proof` (Lean 4.24.0, no sorry/axioms/native_decide) |

## C1

Suppose 6a + 9b + 20c = 43. Since 20c ≤ 43, c ∈ {0, 1, 2}.
- c = 0: 6a + 9b = 43, but the left side is divisible by 3 and 43 is not.
- c = 1: 6a + 9b = 23, again 3 ∤ 23.
- c = 2: 6a + 9b = 3, impossible since any nonzero value of 6a + 9b is at least 6.

## C2

Base cases: 44 = 6·4 + 20, 45 = 9·5, 46 = 6 + 20·2, 47 = 9·3 + 20, 48 = 6·8, 49 = 9 + 20·2.
For m ≥ 50, m − 6 ≥ 44 is representable by strong induction, say m − 6 = 6a + 9b + 20c; then m = 6(a+1) + 9b + 20c.

## C3

C1 and C2 together are exactly `MC.Claim 43`; the Lean file proves both pieces as above and combines them.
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

### Lean proof (`Proof.lean`, sha256 a560593aeedb, ~242 tokens)

```
import Statement

namespace MCProof

theorem rep_of_gt (m : Nat) (hm : 43 < m) : MC.Rep m := by
  induction m using Nat.strongRecOn with
  | _ m ih =>
    by_cases h : m < 50
    · have : m = 44 ∨ m = 45 ∨ m = 46 ∨ m = 47 ∨ m = 48 ∨ m = 49 := by omega
      rcases this with rfl | rfl | rfl | rfl | rfl | rfl
      · exact ⟨4, 0, 1, rfl⟩
      · exact ⟨0, 5, 0, rfl⟩
      · exact ⟨1, 0, 2, rfl⟩
      · exact ⟨0, 3, 1, rfl⟩
      · exact ⟨8, 0, 0, rfl⟩
      · exact ⟨0, 1, 2, rfl⟩
    · obtain ⟨a, b, c, hr⟩ := ih (m - 6) (by omega) (by omega)
      exact ⟨a + 1, b, c, by omega⟩

theorem not_rep_43 : ¬ MC.Rep 43 := by
  rintro ⟨a, b, c, h⟩
  have hc : c = 0 ∨ c = 1 ∨ c = 2 := by omega
  rcases hc with rfl | rfl | rfl
  · omega
  · omega
  · have : a = 0 := by omega
    subst this
    omega

theorem main : MC.Claim (43 : Nat) := by
  unfold MC.Claim
  exact ⟨not_rep_43, rep_of_gt⟩

end MCProof
```

## Run limits

- Working directory: `runs/frobenius-6-9-20/20261130-045646-6c56/review` (your current directory). Write only inside it.
- Token budget for this step: 800,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
