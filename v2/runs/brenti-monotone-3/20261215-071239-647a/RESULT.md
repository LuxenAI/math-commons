# Brenti's monotonicity conjecture for solid Eulerian minors of size three

**Label: unverified** · problem `brenti-monotone-3` (open) · run `20261215-071239-647a`

Why not verified:
- parked at attack: attack did not finish (over-budget: claude stopped at 2632695 tokens, over the 2500000-token budget)
- no Lean gate receipt
- review missing
- a step ran over budget

## Statement

Let $E(n,k)$ be the Eulerian number counting permutations of $n+1$ letters with exactly $k$ descents, so the Eulerian triangle has rows $(1)$, $(1,1)$, $(1,4,1)$, $(1,11,11,1)$, … and $E(n,k)=0$ for $k>n$. It satisfies $E(0,0)=1$ and $E(n,k)=(k+1)E(n-1,k)+(n-k+1)E(n-1,k-1)$ for $n\ge1$.

For $n,c\ge0$ let $S(n,c)=\det\big(E(n+i,c+j)\big)_{0\le i,j\le 2}$, the solid $3\times3$ minor on rows $n,n+1,n+2$ and columns $c,c+1,c+2$. Brenti's Conjecture 2.13 at size three asserts $S(n,c)\le S(n+1,c)$ for every $n,c\ge0$. Prove it.

The Lean statement defines $E$ by the descent recurrence above and $S$ by cofactor expansion.

Source: https://www.samuelfhopkins.com/OPAC/files/proceedings/brenti.pdf#page=10 (statement paraphrased). Statement sha256 69d4ac9c32fe.

## Checks

| Check | Result | Detail |
|---|---|---|
| Lean statement audit | pass | by `claude:claude-opus-5-5:e28fad2e-4931-46c8-80ca-286efec4497c`, fingerprint c75d5ad92508 |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | screen | claude (claude-sonnet-5-5) | ok | 197,552 | 600,000 |
| 2 | audit-statement | claude (claude-opus-5-5) | ok | 37,952 | 400,000 |
| 3 | attack | claude (claude-opus-5-5) | over-budget | 2,632,695 | 2,500,000 |

Total: 2,868,199 tokens (runtime-reported; zero-token stages are deterministic).

