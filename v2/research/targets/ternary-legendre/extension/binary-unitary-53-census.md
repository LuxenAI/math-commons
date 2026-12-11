# The weight-13 Hermitian units at period 53

The complete search in \(\mathbb F_4[Z]/(Z^{53}-1)\) gives **50,244 Hermitian units of weight 13**. Up to translation, dilation, and a nonzero global scalar they form **seven classes**. Every representative has all nonzero coefficients equal to 1. Combined with the [lower-weight exclusion](binary-unitary-audit.md) and [explicit quartic construction](binary-unitary-53-quartic.md), this classifies the first nonmonomial weight. Any period-53 ternary Legendre pair whose quotient attains this weight would have to realize one of these classes; realization by an actual pair is open. Since each class has a binary representative, [corresponding reflected color masks](binary-unitary-reflection.md) are impossible in both rows of such a pair after phase normalization.

The enumeration fixes the centroid of each support and anchors the site 1. All 13 cuts are complete, and independent subset-sum counts verify the total **3,893,951,073** centered anchored supports. Five cuts came from the [migration checkpoint](search-checkpoint.md), and the remaining eight raw outputs are in the [continuation receipt](binary-unitary-53-13.json). The producer eliminated all other supports. The following table classifies the successful supports. A mask represents sites via \(M=\sum_{s\in S}2^s\). Rank and candidate counts refer to the separate labeling check below.

| Cut | Centered support mask | Dilation stabilizer | Rank | Normalized candidates | Labeled units in orbit |
|---:|---:|---:|---:|---:|---:|
| 5 | 81536280954894 | 1 | 9 | 27 | 8,268 |
| 5 | 796115423306754 | 13 | 12 | 1 | 636 |
| 5 | 97001837431075 | 1 | 10 | 9 | 8,268 |
| 6 | 8976818252114 | 1 | 12 | 1 | 8,268 |
| 7 | 175925667430658 | 1 | 11 | 3 | 8,268 |
| 7 | 738835574146 | 1 | 12 | 1 | 8,268 |
| 8 | 140808433329410 | 1 | 12 | 1 | 8,268 |

For stabilizer order \(d\), the orbit has \(53\cdot 52/d\) supports. Each has three constant nonzero labelings, so the total is \(6\cdot 8{,}268+636=50{,}244\).

## Checking the labelings on the successful supports

For a support \(S\), write the coefficient at \(i\in S\) as \(\omega^{f_i}\), with \(f_i\in\mathbb F_3\). If exactly two ordered edges \((i,j),(a,b)\) have a given nonzero lag, their two nonzero terms must cancel in characteristic two. This is equivalent to \(f_i-f_j-f_a+f_b=0\). Row reduction of all such equations, followed by the normalization \(f_{\min S}=0\), leaves \(3^{12-r}\) assignments when the lag-equation rank is \(r\). The [label checker](binary-unitary-labels.py) multiplies each remaining word by its conjugate reversal at all 53 lags. It also enumerates all dilates of each centered support and checks that their orbits are disjoint. This small calculation verifies all labelings of the emitted supports. The search over all other supports is supplied by the [original enumerator](binary-unitary-filter.cpp).

For the [quartic-residue support](binary-unitary-53-quartic.md), label the element \(10^j\) by \(f_j\). The two ordered edges of lag one give \(16-15=47-46=1\pmod {53}\). Multiplying each edge by \(10^j\) forces
\[
 f_{j+12}-f_{j+10}-f_{j+2}+f_{j+3}=0
 \qquad(j\bmod 13).
\]
With \(T\) the cyclic forward shift, Euclidean division over \(\mathbb F_3\) gives
\[
 \gcd(T^{12}-T^{10}-T^2+T^3,T^{13}-1)=T-1
\]
up to a nonzero scalar. The successive nonzero remainder degrees are 11, 10, 6, 5, 3, 2, 1. Bézout's identity now gives \((T-1)f=0\), so every allowed labeling on this support is constant.

## Replay

From this directory, verify the continuation against the authenticated migration archive, then check all 43 normalized label candidates across the seven distinct support orbits.

~~~sh
python3 -IB binary-unitary-receipt.py verify binary-unitary-53-13.json
python3 -IB binary-unitary-labels.py binary-unitary-53-13.json --require-complete
~~~
