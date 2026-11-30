# Largest number not a sum of 6s, 9s and 20s

**Label: verified** · problem `frobenius-6-9-20` (benchmark) · run `20261130-042510-4340`

## Statement

Find the largest natural number that cannot be written as 6a + 9b + 20c with a, b, c non-negative integers. Prove that this number is not representable and that every larger natural number is.

Source: https://en.wikipedia.org/wiki/Coin_problem (statement paraphrased; CC BY-SA 4.0 source). Statement sha256 6e8dfba48d8f.

## Answer

Submitted: `43` (integer). Matches the sealed answer.

43 is impossible by reduction modulo 3. Explicit representations of 44 through 49 and induction by adding 6 prove every larger integer is representable. PROOF.md records the argument, and the pinned Lean theorem compiles successfully.

## Checks

| Check | Result | Detail |
|---|---|---|
| Answer commitment | pass | matches the commitment |
| Lean statement audit | pass | by `codex:gpt-6.1-sol:01a22ab3-1ba9-7302-81f5-978dedd4ff65`, fingerprint 37539c6dd69c |
| Lean gate | pass | axioms: propext, Quot.sound |
| Independent review | pass | by `claude:manual:8888b7af` (different-runtime), bound to b220ad6f412a |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | audit-statement | codex (gpt-6.1-sol) | ok | 83,608 | 400,000 |
| 2 | attack | claude (claude-opus-5-5) | failed | n/a | 2,500,000 |
| 3 | attack | codex (gpt-6.1-sol) | ok | 210,863 | 2,500,000 |
| 4 | review | manual | ok | n/a | 800,000 |

Total: 294,471 tokens (runtime-reported; zero-token stages are deterministic; 1 manual step(s) report no usage, so this undercounts).

## Review defects

- **minor** (PROOF.md, inline math throughout (opening sentence, C1, C3)) The inline math delimiters appear to have been stripped. Expressions are written as raw LaTeX inside plain parentheses, for example (a,b,c\geq0), (c\in\{0,1,2\}) and (2c\equiv1\pmod3), so they will not render as math, and the parentheses read as grouping. This affects exposition only; the argument is unaffected.

## Proof (as submitted)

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

