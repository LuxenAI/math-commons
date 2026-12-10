# Ternary Legendre pairs at lengths 119 and 275

**Label: unverified** · problem `ternary-legendre-119-275` (open) · run `20261210-010912-c549`

**Reviewer scope** undetermined. A local run does not establish priority or independent-owner acceptance.

Why not verified:
- certificate pairs: not-independent
- review skipped
- full resolution not confirmed by review

## Statement

For each of n = 119 and 275, do there exist two length-n words a,b over {0,1,2} such that for every s = 1,...,n-1, the sum over j modulo n of (omega^(a_j - a_(j+s)) + omega^(b_j - b_(j+s))) is -2, where omega is a primitive cube root of unity? Give exact certificates at both lengths or prove a negative for a missing length. This is the two-length subproblem of Conjecture 10. A full answer here concerns these two lengths only.

Source: https://arxiv.org/pdf/2611.31067v1#page=13. Statement sha256 f5e5830a12cc.

## Answer

Both lengths admit ternary Legendre pairs. We submit two explicit pairs from the parallel discovery searches for retrospective verification.

## Checks

| Check | Result | Detail |
|---|---|---|
| Certificate coverage | incomplete | 0 of 1 declared certificates have passing receipts. Each check covers only the stated claim. |
| Certificate pairs | not-independent | checker by `codex:manual:cold-cert-dec9`, same-runtime |
| Independent review | skipped | review step skipped: certificate pairs: not-independent |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | screen | manual | ok | n/a | 600,000 |
| 2 | attack | manual | ok | n/a | 2,500,000 |
| 3 | cert-check | manual | ok | n/a | 400,000 |

Total: 0 tokens (runtime-reported; zero-token stages are deterministic; 3 manual step(s) report no usage, so this undercounts).

## Proof (as submitted)

### Two ternary Legendre pairs

Ternary Legendre pairs exist at both 119 and 275. This submission checks the two explicit constructions from a parallel research session. It addresses those two instances of Conjecture 10.

| Claim | Status | Evidence |
|---|---|---|
| C1. The two word pairs have the counts in the table below at every nonzero shift. | computed | cert:pairs, direct enumeration |
| C2. These counts prove existence at both lengths. | proved | Cube root identity below |

## C1. Exact data

Use the two strings under each length in `cert/pairs.json`. For each shift $s$ and residue $r$, count all pairs $(w,j)$ with $w$ one of the two words and $0\le j<n$ such that $w_j-w_{(j+s)\bmod n}\equiv r\bmod 3$. The certificate claim is the following table across the full indicated ranges.

| Length | Shifts | Residue 0 | Residue 1 | Residue 2 |
|---|---|---|---|---|
| 119 | 1 through 118 | 78 | 80 | 80 |
| 275 | 1 through 274 | 182 | 184 | 184 |

## C2. Reduction

For a primitive cube root $\omega$, each term with difference $r$ contributes $\omega^r$. Write the table row as $(t-2,t,t)$. Its combined autocorrelation is $t-2+t(\omega+\omega^2)=-2$ since $1+\omega+\omega^2=0$. This is the required equality at every nonzero cyclic shift in both cases.
