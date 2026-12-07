# Beat the Kushilevitz exponent log_3 6 for sensitivity versus degree

**Label: unverified** · problem `degree-sensitivity-c37` (open) · run `20261207-055536-c98f`

Why not verified:
- parked at attack: attack did not finish (timeout: claude timed out after 1500000 ms)
- review missing

## Statement

For a Boolean function $f:\{0,1\}^n\to\{0,1\}$ let $s(f)$ be its (maximum) sensitivity and $\deg(f)$ the degree of its unique multilinear real polynomial. The degree-sensitivity exponent is $C_{37}=\sup \log s(f)/\log \deg(f)$ over all $n\ge 2$ and all $f$ with $\deg(f)>1$. The Kushilevitz function on 6 bits ($s=6$, $\deg=3$) gives $C_{37}\ge\log_3 6\approx 1.63093$, and $C_{37}\le 2$. Question: is $C_{37}>\log_3 6$? Equivalently (by translating a sensitive input to 0, complementing, fixing insensitive coordinates, and composing), find an integer $d\ge 2$ and a multilinear polynomial $P$ on $n$ variables with $\deg P\le d$, $P(\{0,1\}^n)\subseteq\{0,1\}$, $P(0)=0$ and $P(e_i)=1$ for every $i\le n$, where $n>d^{\log_3 6}$ (for example $n\ge 24$ at $d=7$, $n\ge 30$ at $d=8$, $n\ge 37$ at $d=9$). A partial result is an exhaustively checked non-existence statement for a named symmetric family (for example all $M_{24}$-, $PSL(2,23)$- or $PGL(2,23)$-invariant functions on 24 points at $d=7$), with its exact search space stated.

Source: https://github.com/teorth/optimizationproblems/blob/main/constants/37a.md (statement paraphrased; teorth/optimizationproblems is Apache-2.0). Statement sha256 e482d610f052.

## Checks

| Check | Result | Detail |
|---|---|---|

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | attack | claude (claude-opus-5-5) | timeout | 1,247,428 | 2,500,000 |

Total: 1,247,428 tokens (runtime-reported; zero-token stages are deterministic).

