# How large must the character weights be?

For 52 fixed QR inputs, the [character-count lower bound](PARALLEL_COUNTS.md)
can certify all 52 optimal wide prices with a single weight vector
whose largest absolute entry is **9**. No smaller maximum works, even
with arbitrary real weights. The least possible sum of absolute weights
at this maximum is **250**. Allowing entries as large as 17 lowers
the minimum sum to 191. Larger entries give no further improvement.

These bounds concern certificates for a particular relaxation of QR
pricing. They quantify what that method can prove. They are separate
from lower bounds on the bits of a QR code. Each successful certificate
also proves the actual bit price by matching a verified encoding.

## The exact tradeoff

Let M be a real upper limit on the absolute value of each character
weight. Let S be their total absolute value. A vector succeeds if
the relaxed shortest path, including the weights, matches the optimum
on **every** one of the 52 inputs. The exact minimum S is

| Limit M | Minimum S | Left endpoint |
|---|---:|---:|
| Below 9 | Impossible | |
| 9–10 | 349 − 11M | 250 |
| 10–11 | 329 − 9M | 239 |
| 11–14 | 318 − 8M | 230 |
| 14–17 | 276 − 5M | 206 |
| 17 and above | 191 | 191 |

The five corner vectors in the [certificate](parallel_weights.json)
have integer entries. The statement between corners allows real weights.
The inputs comprise the [first 25](PARALLEL_COUNTS.md), the
[eleven-version examples](PARALLEL_ELEVEN.md), the
[boundary cases](PARALLEL_LIMIT.md), [eight more](PARALLEL_SEED.md)
and [two new pairs](PARALLEL_SEAM.md). A vector of minimum total
weight on the earlier 50 missed one new cost by a single bit.
A different vector of the same total works for all 52.

## Proof by paths

As in the [count method](parallel_counts.py), match each complete C++
declaration output at the correct position. Allow its JS output to
appear anywhere in the prescribed text. This forgets the running JS
position. For any path let b be its unadjusted bit cost and d its
vector of JS character counts minus C++ counts. Add w·d to the cost.
True encodings have d = 0, so the relaxed minimum is a lower bound for
any weights w. An implicit stream and initial undeclared bytes are
excluded separately. Only the wide price uses this relaxation. The
checker excludes smaller widths even by the C++ price alone after
the implicit-stream test.

For an input with exact price P, success forces w·d ≥ P − b on
every relaxed path. Multiply selected inequalities by nonnegative
integers and add to obtain p·w ≥ g. The first four selected paths
give g = 54 and ∑|pᵢ| = 6. Therefore 6M ≥ 54.

For any positive divisor t, split each |pᵢ| into the part up to t
and the excess above t. This gives

**g ≤ tS + M ∑ max(0, |pᵢ| − t).**

| Paths | t | g | Sum of excesses | Consequence |
|---:|---:|---:|---:|---|
| 33 | 72 | 25,128 | 792 | S ≥ 349 − 11M |
| 34 | 117 | 38,493 | 1,053 | S ≥ 329 − 9M |
| 14 | 3 | 954 | 24 | S ≥ 318 − 8M |
| 29 | 24 | 6,624 | 120 | S ≥ 276 − 5M |
| 21 | 3 | 573 | 0 | S ≥ 191 |

The [checker](parallel_weights.py) reconstructs 87 distinct paths
shared by the six arguments and checks each edge and integer factor.
It verifies all five vectors with 260 shortest-path calculations.
For intermediate M, interpolate the neighboring vectors linearly.
Every path inequality is preserved by convex combinations. Both
absolute-value norms are convex. The corresponding lower line
therefore holds with equality. The last vector works for all M ≥ 17.

I used linear programming to discover the weights and path combinations.
The [replay](out/replay-parallel-weights.txt) uses only integer arithmetic
for the certificate and requires no optimization solver. This derivation
applies to the stated inputs and graph. Historical priority is unverified.

```sh
PYTHONPATH=.deps:. python3 -B parallel_weights.py
```
