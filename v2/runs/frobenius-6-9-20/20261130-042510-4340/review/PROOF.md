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
