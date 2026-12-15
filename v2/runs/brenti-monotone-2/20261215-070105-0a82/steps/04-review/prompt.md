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

- id: `brenti-monotone-2` (open track)
- title: Brenti's monotonicity conjecture for Eulerian minors of size one and two
- source: https://www.samuelfhopkins.com/OPAC/files/proceedings/brenti.pdf#page=10
- statement sha256: 24193b7a701b

```
Let $E(n,k)$ be the Eulerian number counting permutations of $n+1$ letters with exactly $k$ descents, so the Eulerian triangle has rows $(1)$, $(1,1)$, $(1,4,1)$, $(1,11,11,1)$, … and $E(n,k)=0$ for $k>n$. It satisfies $E(0,0)=1$ and $E(n,k)=(k+1)E(n-1,k)+(n-k+1)E(n-1,k-1)$ for $n\ge1$.

Brenti's Conjecture 2.13 says that sliding a solid (consecutive rows and consecutive columns) block of the triangle down by one row never decreases its determinant. Prove this for blocks of size one and two, for every starting row $n\ge0$ and column $c\ge0$:

1. $E(n,c)\le E(n+1,c)$;
2. $E(n,c)E(n+1,c+1)-E(n,c+1)E(n+1,c);\le;E(n+1,c)E(n+2,c+1)-E(n+1,c+1)E(n+2,c)$.

The Lean statement defines $E$ by the descent recurrence above.
```

## Notes from the harness

- Lean gate: pass (all checks passed).
- You are the independent reviewer. The author will not see your reasoning before your verdict is recorded.

## Inputs

### ANSWER.json (`ANSWER.json`, sha256 c8416706bb7e, ~660 tokens)

```
{
  "answer": null,
  "kind": null,
  "summary": "I proved both parts for every n, c ≥ 0, by hand and in Lean (`lean/Proof.lean` builds with `lake build Statement Proof` and depends only on the standard axioms propext, Classical.choice and Quot.sound). Part 1 follows directly from the recurrence. Part 2 rests on an exact identity: 2(D(n+1,c) − D(n,c)) = 2(n−c+2)²F(n,c−1) + 2(c²+3c+1)F(n,c) + 2(c+1)G(n,c) + (c+2)(2n−2c+5)H(n,c) + (n−c+3)H′(n,c), where F, G, H and H′ are 2×2 minors of rows n and n+1 and every coefficient is ≥ 0. Those minors are shown to be ≥ 0 by induction on n, using a second identity of the same kind for G and two chain identities for H and H′.",
  "confidence": 0.97,
  "claims": [
    {
      "id": "C0",
      "statement": "E(n,k)=0 for k>n (and zero for negative k); E(n,k)>0 for 0≤k≤n; the recurrence E(n+1,k)=(k+1)E(n,k)+(n+2-k)E(n,k-1) holds with integer coefficients for every integer k",
      "status": "proved",
      "evidence": "Induction on n; Lean lemmas E_zero, E_pos, e_rec"
    },
    {
      "id": "C1",
      "statement": "E(n,c) ≤ E(n+1,c) for all n,c ≥ 0",
      "status": "proved",
      "evidence": "E(n+1,c) = (c+1)E(n,c) + (nonnegative term); Lean lemma part1"
    },
    {
      "id": "C2",
      "statement": "For every n and integer k, the 2×2 minors of rows n,n+1 are ≥ 0: F(n,k)=a_k b_{k+1}-a_{k+1}b_k, G(n,k)=a_k b_k-a_{k-1}b_{k+1}, H(n,k)=a_{k-1}b_{k+1}-a_{k+1}b_{k-1}, H'(n,k)=a_k b_{k-1}-a_{k-2}b_{k+1}",
      "status": "proved",
      "evidence": "Induction on n using the identities (★) and (★★) and the chain identities a_k H = a_{k-1}F(n,k)+a_{k+1}F(n,k-1) and a_{k-1}H' = a_k G(n,k-1)+a_{k-2}G(n,k), plus positivity of the entries; Lean lemmas FG_all, H_nonneg, H'_nonneg"
    },
    {
      "id": "C3",
      "statement": "(★) 2F(n+1,c) = 2F(n,c)+2(n-c+2)^2F(n,c-1)+2(c^2+3c+1)F(n,c)+2(c+1)G(n,c)+(c+2)(2(n-c)+5)H(n,c)+(n-c+3)H'(n,c), and (★★) 2G(n+1,c) = 2(j^2+3j+2)G(n,c-1)+2(c+1)^2G(n,c)+2(j+1)F(n,c-1)+(j+2)(2c+3)H'(n,c)+(c+2)H(n,c) with j=n+1-c",
      "status": "proved",
      "evidence": "Polynomial identities in n, c and a_{c-2..c+1}; full sympy expansion gives difference 0, and Lean's grind proves them (algF, algG)"
    },
    {
      "id": "C4",
      "statement": "D(n,c) ≤ D(n+1,c) for all n,c ≥ 0, where D(n,c)=E(n,c)E(n+1,c+1)-E(n,c+1)E(n+1,c)",
      "status": "proved",
      "evidence": "D=F; (★) with C2 gives the inequality for 0≤c≤n+1, and both sides are 0 for c≥n+2; Lean lemmas F_step, part2, main"
    }
  ],
  "author": "claude:claude-opus-5-5:39a0bc31-0c20-42a3-845f-6fa985def1b9"
}
```

### PROOF.md (`PROOF.md`, sha256 38ad2b16c904, ~1195 tokens)

```
# Brenti's monotonicity for Eulerian minors of size 1 and 2

**Result.** For all $n,c\ge 0$: $E(n,c)\le E(n+1,c)$, and
$D(n,c)\le D(n+1,c)$, where $D(n,c)=E(n,c)E(n+1,c+1)-E(n,c+1)E(n+1,c)$. Both are proved
below by hand, and the pinned Lean statement is proved in `lean/Proof.lean`
(`theorem MCProof.main : MC.Claim`). It uses only core Lean, no `sorry`, `native_decide` or extra
axioms; `#print axioms` lists only `propext, Classical.choice, Quot.sound`. It builds with
`cd lean && lake build Statement Proof`.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C0 | $E(n,k)=0$ for $k>n$ (and $e(n,k)=0$ for $k<0$); $E(n,k)>0$ for $0\le k\le n$; the recurrence $E(n+1,k)=(k+1)E(n,k)+(n+2-k)E(n,k-1)$ holds for **all** $k\in\mathbb Z$ | proved | §C0; Lean `E_zero`, `E_pos`, `e_rec` |
| C1 | $E(n,c)\le E(n+1,c)$ | proved | §C1; Lean `part1` |
| C2 | the 2×2 minors $F,G,H,H'$ of rows $n,n+1$ (defined below) are $\ge 0$ for all $n\ge0$, $k\in\mathbb Z$ | proved | §C2; Lean `FG_all`, `H_nonneg`, `H'_nonneg` |
| C3 | the polynomial identities (★), (★★) and the chain identities | proved | symbolic expansion; Lean `algF`, `algG`, `H_chain`, `H'_chain` (by `grind`) |
| C4 | $D(n,c)\le D(n+1,c)$ | proved | §C4; Lean `F_step`, `part2` |

## Notation

Write $e(n,k)=E(n,k)$ for $k\in\mathbb Z$, with $e(n,k)=0$ for $k<0$. For a fixed row $n$, put
$a_k=e(n,k)$ and $b_k=e(n+1,k)$, and define the four minors of rows $n,n+1$:

* $F(n,k)=a_kb_{k+1}-a_{k+1}b_k$ (columns $k,k+1$; this is $D(n,k)$),
* $G(n,k)=a_kb_k-a_{k-1}b_{k+1}$,
* $H(n,k)=a_{k-1}b_{k+1}-a_{k+1}b_{k-1}$,
* $H'(n,k)=a_kb_{k-1}-a_{k-2}b_{k+1}$.

## C0. Basic facts

These follow by induction on $n$ from the defining recurrence. If $k>n+1$ then
$E(n+1,k)=(k+1)E(n,k)+(\cdot)E(n,k-1)=0$, because both terms vanish by induction. Positivity holds
because $E(n+1,k)\ge(k+1)E(n,k)>0$ for $k\le n$ and $E(n+1,n+1)=1\cdot E(n,n)$. The Lean
definition uses natural subtraction $n+1-k$, but that factor multiplies $E(n,k)=0$ whenever
$k>n+1$, so the recurrence holds with integer coefficients for every $k\in\mathbb Z$.
Lean: `e_rec`.

## C1. Size one

$E(n+1,0)=E(n,0)$, and for $c\ge1$ we have
$E(n+1,c)=(c+1)E(n,c)+(n+2-c)E(n,c-1)\ge E(n,c)$, since all terms are $\ge0$.

## C2. All minors $F,G,H,H'$ are nonnegative

We prove $P(n)$: $F(n,k)\ge0$ and $G(n,k)\ge0$ for all $k\in\mathbb Z$, by induction on $n$.

*Chain identities.* These are pure algebra:
$$a_k\,H(n,k)=a_{k-1}F(n,k)+a_{k+1}F(n,k-1),\qquad a_{k-1}\,H'(n,k)=a_kG(n,k-1)+a_{k-2}G(n,k).$$
Assume $P(n)$. If $0\le k\le n$ then $a_k>0$, so $H(n,k)\ge0$. Otherwise $H(n,k)=0$ directly:
for $k<0$, $a_{k-1}=b_{k-1}=0$; for $k=n+1$, $a_{k+1}=b_{k+2}=0$; for $k>n+1$,
$a_{k-1}=a_{k+1}=0$. Similarly, $H'(n,k)\ge0$ when $1\le k\le n+1$ (there $a_{k-1}>0$). Otherwise
$H'(n,k)=0$: for $k\le0$, $b_{k-1}=a_{k-2}=0$; for $k=n+2$, $a_k=b_{k+1}=0$; for $k>n+2$,
$a_k=a_{k-2}=0$.

*Base case.* Rows $0,1$ are $(1)$ and $(1,1)$, so every $F(0,k)$ and $G(0,k)$ is $0$ or $1$.

*Step.* Write $p,q,r,s=a_{c-2},a_{c-1},a_c,a_{c+1}$ and $m=n-c$. By C0,
$b_{c-1}=cq+(m+3)p$, $b_c=(c+1)r+(m+2)q$, $b_{c+1}=(c+2)s+(m+1)r$. The row-$(n+2)$ entries are
$e(n+2,c)=(c+1)b_c+(m+3)b_{c-1}$ and $e(n+2,c+1)=(c+2)b_{c+1}+(m+2)b_c$. Substituting these gives
two polynomial identities in $n,c,p,q,r,s$:

$$(\star)\quad 2F(n+1,c)=2F(n,c)+2(m+2)^2F(n,c-1)+2(c^2+3c+1)F(n,c)+2(c+1)G(n,c)+(c+2)(2m+5)H(n,c)+(m+3)H'(n,c),$$

$$(\star\star)\quad 2G(n+1,c)=2(j^2+3j+2)G(n,c-1)+2(c+1)^2G(n,c)+2(j+1)F(n,c-1)+(j+2)(2c+3)H'(n,c)+(c+2)H(n,c),\quad j=n+1-c.$$

Both identities were checked by full symbolic expansion (sympy gives difference $0$) and again in
Lean by `grind` (`algF`, `algG`).

For $0\le c\le n+1$ we have $m\ge-1$ and $j\ge0$, so every coefficient is $\ge0$. With $P(n)$ and the
nonnegativity of $H,H'$, this gives $F(n+1,c)\ge F(n,c)\ge0$ and $G(n+1,c)\ge0$. For $c<0$ or
$c>n+1$, $F(n+1,c)$, $F(n,c)$ and $G(n+1,c)$ are $0$ because the entries involved vanish (C0).
This proves $P(n+1)$. Lean: `F_step`, `G_step`, `FG_all`.

## C4. Size two

$D(n,c)=F(n,c)$, so (★) together with C2 gives $2(D(n+1,c)-D(n,c))\ge0$ for $0\le c\le n+1$. For
$c\ge n+2$ both sides are $0$. Lean: `part2` identifies `MC.solid2 n c` with `F n c` and applies
`F_step`.

## Remarks

* This proof uses no outside results. It re-derives 2×2 total positivity of the Eulerian
  triangle (rows $n,n+1$) as C2, because that is the input the monotonicity identity (★) needs.
* No computation-based certificate is needed: everything rests on the polynomial identities
  above, which are checked symbolically and in Lean.
* Numerically, $D(n+1,c)/D(n,c)\ge2$ for $n\le 8$, so the inequality has a lot of slack. This was
  only observed, not proved or used.
```

### Pinned Lean statement (`Statement.lean`, sha256 7f173991e6ec, ~350 tokens)

```
namespace MC

/-- `E n k` is the Eulerian number: the number of permutations of `n + 1` letters with
exactly `k` descents (the entry in row `n`, column `k` of the Eulerian triangle, whose first
rows are `(1)`, `(1, 1)`, `(1, 4, 1)`). It is defined by the descent recurrence
`E(0,0) = 1`, `E(0,k) = 0` for `k > 0`, and, for `n ≥ 1`,
`E(n,k) = (k + 1) E(n-1,k) + (n - k + 1) E(n-1,k-1)`, with `E(n-1,-1) = 0`.
In the last clause below `n + 1` and `k + 1` play the roles of `n` and `k`, so the
coefficient `(n + 1) - (k + 1) + 1` is written `n + 1 - k`. This natural-number subtraction
is exact whenever `k ≤ n + 1`, and when `k > n + 1` it multiplies `E n k = 0`. -/
def E : Nat → Nat → Nat
  | 0, 0 => 1
  | 0, _ + 1 => 0
  | n + 1, 0 => E n 0
  | n + 1, k + 1 => (k + 2) * E n (k + 1) + (n + 1 - k) * E n k

/-- The solid 2 × 2 minor of the Eulerian triangle on rows `n, n + 1` and columns
`c, c + 1`: `E(n,c) E(n+1,c+1) - E(n,c+1) E(n+1,c)`, as an integer. -/
def solid2 (n c : Nat) : Int :=
  (E n c : Int) * (E (n + 1) (c + 1) : Int) - (E n (c + 1) : Int) * (E (n + 1) c : Int)

/-- Brenti's monotonicity conjecture at sizes one and two, for every starting row and
column: sliding a solid block of size one or two down by one row never decreases its
determinant. -/
def Claim : Prop :=
  (∀ n c : Nat, E n c ≤ E (n + 1) c) ∧ (∀ n c : Nat, solid2 n c ≤ solid2 (n + 1) c)

end MC
```

### Lean proof (`Proof.lean`, sha256 26ee4c0d5449, ~3719 tokens)

```
import Statement

/-!
Proof of `MC.Claim` (Brenti's monotonicity conjecture for solid blocks of size 1 and 2).

Strategy (see PROOF.md):
* extend `E` to integer column indices (`e`), so the recurrence holds exactly for all `k : Int`;
* the 2×2 minors `F, G, H, H'` of rows `n, n+1` are nonnegative (induction on `n`, using two
  polynomial identities and the "chain" identities `e·H = e·F + e·F`, `e·H' = e·G + e·G`);
* the key identity
  `2 F(n+1,c) = 2 F(n,c) + 2(n-c+2)^2 F(n,c-1) + 2(c^2+3c+1) F(n,c) + 2(c+1) G(n,c)
      + (c+2)(2(n-c)+5) H(n,c) + (n-c+3) H'(n,c)`
  then gives `F(n,c) ≤ F(n+1,c)`, which is part 2 since `solid2 n c = F n c`.
-/

namespace MCProof
open MC

theorem E_zero : ∀ n k : Nat, n < k → E n k = 0
  | 0, 0, h => absurd h (by omega)
  | 0, _ + 1, _ => rfl
  | _ + 1, 0, h => absurd h (by omega)
  | n + 1, k + 1, h => by
      simp only [E]
      rw [E_zero n (k + 1) (by omega), E_zero n k (by omega)]
      simp

theorem E_pos : ∀ n k : Nat, k ≤ n → 0 < E n k
  | 0, 0, _ => by decide
  | 0, _ + 1, h => absurd h (by omega)
  | n + 1, 0, _ => by
      simp only [E]
      exact E_pos n 0 (by omega)
  | n + 1, k + 1, h => by
      simp only [E]
      by_cases hk : k + 1 ≤ n
      · have := E_pos n (k + 1) hk
        have : 0 < (k + 2) * E n (k + 1) := Nat.mul_pos (by omega) this
        omega
      · have hkn : k = n := by omega
        subst hkn
        have := E_pos k k (Nat.le_refl _)
        have : 0 < (k + 1 - k) * E k k := Nat.mul_pos (by omega) this
        omega

/-- Part 1 of the claim. -/
theorem part1 (n c : Nat) : E n c ≤ E (n + 1) c := by
  cases c with
  | zero => simp [E]
  | succ k =>
      simp only [E]
      have : E n (k + 1) ≤ (k + 2) * E n (k + 1) := Nat.le_mul_of_pos_left _ (by omega)
      omega

/-- Eulerian numbers with integer column index (zero for negative columns). -/
def e (n : Nat) (k : Int) : Int := if k < 0 then 0 else (E n k.toNat : Int)

theorem e_nat (n k : Nat) : e n (k : Int) = (E n k : Int) := by
  have h : ¬ (k : Int) < 0 := by omega
  simp only [e, h, if_false, Int.toNat_natCast]

theorem e_neg (n : Nat) (k : Int) (h : k < 0) : e n k = 0 := by
  simp [e, h]

theorem e_big (n : Nat) (k : Int) (h : (n : Int) < k) : e n k = 0 := by
  have hk : ¬ k < 0 := by omega
  simp only [e, hk, if_false]
  have : n < k.toNat := by omega
  simp [E_zero n k.toNat this]

theorem e_nonneg (n : Nat) (k : Int) : 0 ≤ e n k := by
  unfold e
  split
  · exact Int.le_refl 0
  · exact Int.natCast_nonneg _

theorem e_pos (n : Nat) (k : Int) (h0 : 0 ≤ k) (h1 : k ≤ (n : Int)) : 0 < e n k := by
  have hk : ¬ k < 0 := by omega
  simp only [e, hk, if_false]
  have := E_pos n k.toNat (by omega)
  omega

/-- The descent recurrence, valid for every integer column index. -/
theorem e_rec (n : Nat) (k j : Int) (hj : j = k - 1) :
    e (n + 1) k = (k + 1) * e n k + ((n : Int) + 2 - k) * e n j := by
  subst hj
  by_cases hk : k < 0
  · rw [e_neg _ _ hk, e_neg _ _ hk, e_neg _ (k - 1) (by omega)]
    simp
  · obtain ⟨i, rfl⟩ := Int.eq_ofNat_of_zero_le (by omega : 0 ≤ k)
    cases i with
    | zero =>
        rw [e_neg n ((((0 : Nat) : Int)) - 1) (by omega)]
        simp [e, E]
    | succ i =>
        have h1 : ((i + 1 : Nat) : Int) - 1 = (i : Int) := by omega
        rw [h1, e_nat, e_nat, e_nat]
        simp only [E]
        by_cases hi : i ≤ n + 1
        · have : ((n + 1 - i : Nat) : Int) = (n : Int) + 1 - i := by omega
          push_cast [this]
          grind
        · rw [E_zero n i (by omega), E_zero n (i + 1) (by omega)]
          simp

/-- consecutive-column minor of rows `n, n+1` -/
def F (n : Nat) (k : Int) : Int := e n k * e (n + 1) (k + 1) - e n (k + 1) * e (n + 1) k
/-- mirrored consecutive minor -/
def G (n : Nat) (k : Int) : Int := e n k * e (n + 1) k - e n (k - 1) * e (n + 1) (k + 1)
/-- gap-two minor -/
def H (n : Nat) (k : Int) : Int := e n (k - 1) * e (n + 1) (k + 1) - e n (k + 1) * e (n + 1) (k - 1)
/-- mirrored gap-two minor -/
def H' (n : Nat) (k : Int) : Int := e n k * e (n + 1) (k - 1) - e n (k - 2) * e (n + 1) (k + 1)

theorem H_chain (n : Nat) (k : Int) :
    e n k * H n k = e n (k - 1) * F n k + e n (k + 1) * F n (k - 1) := by
  simp only [H, F, Int.sub_add_cancel]
  grind

theorem H'_chain (n : Nat) (k : Int) :
    e n (k - 1) * H' n k = e n k * G n (k - 1) + e n (k - 2) * G n k := by
  have h : k - 1 - 1 = k - 2 := by omega
  simp only [H', G, Int.sub_add_cancel, h]
  grind

theorem H_nonneg (n : Nat) (hF : ∀ k, 0 ≤ F n k) (k : Int) : 0 ≤ H n k := by
  by_cases h0 : k < 0
  · simp only [H]
    rw [e_neg n (k - 1) (by omega), e_neg (n + 1) (k - 1) (by omega)]
    simp
  by_cases h1 : (n : Int) < k
  · simp only [H]
    by_cases h2 : k = (n : Int) + 1
    · rw [e_big n (k + 1) (by omega), e_big (n + 1) (k + 1) (by omega)]
      simp
    · rw [e_big n (k + 1) (by omega), e_big n (k - 1) (by omega)]
      simp
  have hp := e_pos n k (by omega) (by omega)
  have hc := H_chain n k
  have : 0 ≤ e n k * H n k := by
    rw [hc]
    exact Int.add_nonneg (Int.mul_nonneg (e_nonneg _ _) (hF _))
      (Int.mul_nonneg (e_nonneg _ _) (hF _))
  exact Int.le_of_mul_le_mul_left (by simpa using this) hp

theorem H'_nonneg (n : Nat) (hG : ∀ k, 0 ≤ G n k) (k : Int) : 0 ≤ H' n k := by
  by_cases h0 : k ≤ 0
  · simp only [H']
    rw [e_neg n (k - 2) (by omega), e_neg (n + 1) (k - 1) (by omega)]
    simp
  by_cases h1 : (n : Int) + 1 < k
  · simp only [H']
    by_cases h2 : k = (n : Int) + 2
    · rw [e_big n k (by omega), e_big (n + 1) (k + 1) (by omega)]
      simp
    · rw [e_big n k (by omega), e_big n (k - 2) (by omega)]
      simp
  have hp := e_pos n (k - 1) (by omega) (by omega)
  have hc := H'_chain n k
  have : 0 ≤ e n (k - 1) * H' n k := by
    rw [hc]
    exact Int.add_nonneg (Int.mul_nonneg (e_nonneg _ _) (hG _))
      (Int.mul_nonneg (e_nonneg _ _) (hG _))
  exact Int.le_of_mul_le_mul_left (by simpa using this) hp

/-- The key identity for `F`, as a polynomial identity in four consecutive entries of row `n`. -/
theorem algF (n c p q r s bm1 b0 b1 : Int)
    (hbm1 : bm1 = c * q + (n + 3 - c) * p)
    (hb0 : b0 = (c + 1) * r + (n + 2 - c) * q)
    (hb1 : b1 = (c + 2) * s + (n + 1 - c) * r) :
    2 * (b0 * ((c + 2) * b1 + (n + 2 - c) * b0) - b1 * ((c + 1) * b0 + (n + 3 - c) * bm1))
      = 2 * (r * b1 - s * b0)
        + 2 * ((n - c + 2) * (n - c + 2)) * (q * b0 - r * bm1)
        + 2 * (c * c + 3 * c + 1) * (r * b1 - s * b0)
        + 2 * (c + 1) * (r * b0 - q * b1)
        + ((c + 2) * (2 * (n - c) + 5)) * (q * b1 - s * bm1)
        + (n - c + 3) * (r * bm1 - p * b1) := by
  subst hbm1 hb0 hb1
  grind

/-- The identity for `G` at row `n+1`. -/
theorem algG (n c p q r s bm1 b0 b1 : Int)
    (hbm1 : bm1 = c * q + (n + 3 - c) * p)
    (hb0 : b0 = (c + 1) * r + (n + 2 - c) * q)
    (hb1 : b1 = (c + 2) * s + (n + 1 - c) * r) :
    2 * (b0 * ((c + 1) * b0 + (n + 3 - c) * bm1) - bm1 * ((c + 2) * b1 + (n + 2 - c) * b0))
      = 2 * ((n + 1 - c) * (n + 1 - c) + 3 * (n + 1 - c) + 2) * (q * bm1 - p * b0)
        + 2 * ((c + 1) * (c + 1)) * (r * b0 - q * b1)
        + 2 * (n + 2 - c) * (q * b0 - r * bm1)
        + ((n + 3 - c) * (2 * c + 3)) * (r * bm1 - p * b1)
        + (c + 2) * (q * b1 - s * bm1) := by
  subst hbm1 hb0 hb1
  grind

/-- Expressing everything through the entries of row `n` at columns `c-2, …, c+1`. -/
theorem rows (n : Nat) (c : Int) :
    e (n + 1) (c - 1) = c * e n (c - 1) + ((n : Int) + 3 - c) * e n (c - 2) ∧
    e (n + 1) c = (c + 1) * e n c + ((n : Int) + 2 - c) * e n (c - 1) ∧
    e (n + 1) (c + 1) = (c + 2) * e n (c + 1) + ((n : Int) + 1 - c) * e n c ∧
    e (n + 2) c = (c + 1) * e (n + 1) c + ((n : Int) + 3 - c) * e (n + 1) (c - 1) ∧
    e (n + 2) (c + 1) = (c + 2) * e (n + 1) (c + 1) + ((n : Int) + 2 - c) * e (n + 1) c := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · rw [e_rec n (c - 1) (c - 2) (by omega)]
    have h1 : c - 1 + 1 = c := by omega
    have h2 : (n : Int) + 2 - (c - 1) = (n : Int) + 3 - c := by omega
    rw [h1, h2]
  · rw [e_rec n c (c - 1) rfl]
  · rw [e_rec n (c + 1) c (by omega)]
    have h1 : c + 1 + 1 = c + 2 := by omega
    have h2 : (n : Int) + 2 - (c + 1) = (n : Int) + 1 - c := by omega
    rw [h1, h2]
  · rw [e_rec (n + 1) c (c - 1) rfl]
    have h2 : ((n + 1 : Nat) : Int) + 2 - c = (n : Int) + 3 - c := by omega
    rw [h2]
  · rw [e_rec (n + 1) (c + 1) c (by omega)]
    have h1 : c + 1 + 1 = c + 2 := by omega
    have h2 : ((n + 1 : Nat) : Int) + 2 - (c + 1) = (n : Int) + 2 - c := by omega
    rw [h1, h2]

theorem F_step (n : Nat) (hF : ∀ k, 0 ≤ F n k) (hG : ∀ k, 0 ≤ G n k) (c : Int) :
    F n c ≤ F (n + 1) c := by
  by_cases h0 : c < 0
  · simp only [F]
    rw [e_neg n c h0, e_neg (n + 1) c h0, e_neg (n + 1 + 1) c h0]
    simp
  by_cases h1 : (n : Int) + 1 < c
  · simp only [F]
    rw [e_big n c (by omega), e_big n (c + 1) (by omega), e_big (n + 1) c (by omega),
      e_big (n + 1) (c + 1) (by omega)]
    simp
  have hH := H_nonneg n hF c
  have hH' := H'_nonneg n hG c
  have hF0 := hF c
  have hFm := hF (c - 1)
  have hG0 := hG c
  obtain ⟨hbm1, hb0, hb1, hc0, hc1⟩ := rows n c
  have hid := algF n c (e n (c - 2)) (e n (c - 1)) (e n c) (e n (c + 1))
    (e (n + 1) (c - 1)) (e (n + 1) c) (e (n + 1) (c + 1)) hbm1 hb0 hb1
  have eF1 : F (n + 1) c = e (n + 1) c * ((c + 2) * e (n + 1) (c + 1) + ((n : Int) + 2 - c) * e (n + 1) c)
      - e (n + 1) (c + 1) * ((c + 1) * e (n + 1) c + ((n : Int) + 3 - c) * e (n + 1) (c - 1)) := by
    simp only [F]; rw [hc0, hc1]
  have eF0 : F n c = e n c * e (n + 1) (c + 1) - e n (c + 1) * e (n + 1) c := rfl
  have eFm : F n (c - 1) = e n (c - 1) * e (n + 1) c - e n c * e (n + 1) (c - 1) := by
    simp only [F, Int.sub_add_cancel]
  have eG0 : G n c = e n c * e (n + 1) c - e n (c - 1) * e (n + 1) (c + 1) := rfl
  have eH : H n c = e n (c - 1) * e (n + 1) (c + 1) - e n (c + 1) * e (n + 1) (c - 1) := rfl
  have eH' : H' n c = e n c * e (n + 1) (c - 1) - e n (c - 2) * e (n + 1) (c + 1) := rfl
  rw [← eF1, ← eF0, ← eFm, ← eG0, ← eH, ← eH'] at hid
  have m1 : 0 ≤ 2 * (((n : Int) - c + 2) * ((n : Int) - c + 2)) * F n (c - 1) :=
    Int.mul_nonneg (Int.mul_nonneg (by omega) (Int.mul_nonneg (by omega) (by omega))) hFm
  have m2 : 0 ≤ 2 * (c * c + 3 * c + 1) * F n c :=
    Int.mul_nonneg (Int.mul_nonneg (by omega)
      (by have := Int.mul_nonneg (by omega : (0:Int) ≤ c) (by omega : (0:Int) ≤ c); omega)) hF0
  have m3 : 0 ≤ 2 * (c + 1) * G n c := Int.mul_nonneg (by omega) hG0
  have m4 : 0 ≤ ((c + 2) * (2 * ((n : Int) - c) + 5)) * H n c :=
    Int.mul_nonneg (Int.mul_nonneg (by omega) (by omega)) hH
  have m5 : 0 ≤ ((n : Int) - c + 3) * H' n c := Int.mul_nonneg (by omega) hH'
  omega

theorem G_step (n : Nat) (hF : ∀ k, 0 ≤ F n k) (hG : ∀ k, 0 ≤ G n k) (c : Int) :
    0 ≤ G (n + 1) c := by
  by_cases h0 : c < 0
  · simp only [G]
    rw [e_neg (n + 1) c h0, e_neg (n + 1) (c - 1) (by omega)]
    simp
  by_cases h1 : (n : Int) + 1 < c
  · simp only [G]
    rw [e_big (n + 1) c (by omega), e_big (n + 1 + 1) (c + 1) (by omega)]
    simp
  have hH := H_nonneg n hF c
  have hH' := H'_nonneg n hG c
  have hFm := hF (c - 1)
  have hG0 := hG c
  have hGm := hG (c - 1)
  obtain ⟨hbm1, hb0, hb1, hc0, hc1⟩ := rows n c
  have hid := algG n c (e n (c - 2)) (e n (c - 1)) (e n c) (e n (c + 1))
    (e (n + 1) (c - 1)) (e (n + 1) c) (e (n + 1) (c + 1)) hbm1 hb0 hb1
  have eG1 : G (n + 1) c = e (n + 1) c * ((c + 1) * e (n + 1) c + ((n : Int) + 3 - c) * e (n + 1) (c - 1))
      - e (n + 1) (c - 1) * ((c + 2) * e (n + 1) (c + 1) + ((n : Int) + 2 - c) * e (n + 1) c) := by
    simp only [G]; rw [hc0, hc1]
  have eGm : G n (c - 1) = e n (c - 1) * e (n + 1) (c - 1) - e n (c - 2) * e (n + 1) c := by
    have h : c - 1 - 1 = c - 2 := by omega
    simp only [G, Int.sub_add_cancel, h]
  have eG0 : G n c = e n c * e (n + 1) c - e n (c - 1) * e (n + 1) (c + 1) := rfl
  have eFm : F n (c - 1) = e n (c - 1) * e (n + 1) c - e n c * e (n + 1) (c - 1) := by
    simp only [F, Int.sub_add_cancel]
  have eH : H n c = e n (c - 1) * e (n + 1) (c + 1) - e n (c + 1) * e (n + 1) (c - 1) := rfl
  have eH' : H' n c = e n c * e (n + 1)
```

[truncated at ~3000 tokens; open `Proof.lean` for the rest]

## Run limits

- Working directory: `runs/brenti-monotone-2/20261215-070105-0a82/review` (your current directory). Write only inside it.
- Token budget for this step: 800,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
