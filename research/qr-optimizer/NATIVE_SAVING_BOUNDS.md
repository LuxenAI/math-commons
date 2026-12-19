# Arithmetic bounds on the largest QR savings

Use P, M for aligned and competing middle prices, X, W for their
wide counterparts. Formal repricing gives X = P + 2r and W = M + 2s
for r aligned and s competing segments. With k aligned Kanji runs,
a extra competing Kanji segments and h boundaries retaining the same
competing assignment,

    P = 13n + 30r − 4k
    X = 13n + 32r − 4k
    W = 13n + 32s − 4k − 4a − 12h.

A shift forces k ≥ 1 and h ≥ 1 by the [last two cells](NATIVE_RUN_FLOOR.md).
A strict improvement over the [715-residual calculation](NATIVE_MAX_SAVING.md) requires
A = 43M − 18P ≥ 63,663 by the [coverage proof](NATIVE_FLAG.md).

The [discounted replay](out/replay-native-tie-discount.txt) yields

    T = 840M − 278P − 3,158n ≥ 1,106,280.

This holds for **every** shift. At the 537/780 split the only short
comparison had cost 1,140,844, with no cheaper joins even among paths
staying within lead three. The long fingerprints are disjoint. The
bound passes to the whole plan. Competing declarations cannot merge
at shift endpoints, and aligned prices are subadditive there. On an
aligned piece M ≥ P ≥ 13n, so T ≥ 4,148n. The same reasoning gives
superadditivity of D = 5M − 2X. Each shifted or aligned part has
nonnegative D.

## Middle widths at both ends

Let U be the capacity of the aligned version. The gain g = P − M is
even. Put G two bits above the exhibited gain. An improvement needs

    P ≥ P₀ = ⌈(63,663 + 43G)/25⌉
    n ≤ N = ⌊(562U − 840G − 1,106,280)/3,158⌋
    r ≥ R = ⌈(P₀ − 13N + 4)/30⌉.

These follow from A, T and the aligned price, respectively.
Then D = 3P − 5g − 4r ≤ 3U − 5G − 4R.

| Start | U | G | P₀ | N | R | D ceiling |
|---|---:|---:|---:|---:|---:|---:|
| 25-L | 10,208 | 4,448 | 10,198 | 283 | 218 | 7,512 |
| 21-Q | 4,096 | 900 | 4,095 | 139 | 77 | 7,480 |

The 21-Q ceiling is below the already verified cutoff of 7,482,
so its 898-bit record is exact. At 25-L testing G = 4,454 gives
P₀ = 10,208, N = 281 and R = 219. Thus D ≤ 7,478, excluding this
gain. That left 4,452 as the upper endpoint before the 7,533 run.

## Wide widths at both ends

Now g = X − W is a multiple of four, so let G be the exhibited gain
plus four. Suppose an improvement has D ≥ 7,533. Define

    J = ⌊(G − 12)/32⌋                 S = ⌊(3U − 5G − 7,533)/10⌋
    Z = ⌈(7,533 + 5G + 10S)/3⌉       N = ⌈(Z − 32(S + J) + 4)/13⌉.

Write g = G + 4q and s = S − 2q − p. Both q and p are nonnegative
integers by D = 3X − 5g − 10s and X ≤ U. Rearranging the D test
gives X ≥ Z − 4p. Also g = 32(r − s) + 4a + 12h gives
r − s ≤ J + q, hence r ≤ S + J − q − p. Since k ≥ 1,

    13n ≥ X − 32r + 4 ≥ Z − 32(S + J) + 4 + 28p + 32q,

so n ≥ N + 2p + 2q. Substitute in T to get

    T = 562X − 840g − 1,680s + 556r − 3,158n
      ≤ 562U − 840G − 1,124S + 556J − 3,158N − 5,192p − 6,872q.

| Start | U | G | J | S | Z | N | T ceiling before p and q |
|---|---:|---:|---:|---:|---:|---:|---:|
| 38-H | 9,136 | 3,844 | 119 | 65 | 9,135 | 251 | 1,105,918 |
| 40-H | 10,208 | 4,480 | 139 | 69 | 10,208 | 274 | 1,108,132 |

The first row contradicts the T floor directly. The second requires
p = q = 0, forcing X = 10,208. As X is congruent to n modulo four,
n ≥ 276, lowering the T ceiling to 1,101,816. Thus an improvement
requires D below 7,533 in each case.

The [arithmetic verifier](native_saving_bounds.py) checks the four
rows directly. The [unrestricted coverage run](NATIVE_SAVING_COVER.md)
puts every shift with D below 7,533 inside the 715 residuals, so any
such improvement is already represented in that graph. The graph
maxima are therefore exact at 25-L, 38-H and 40-H.
