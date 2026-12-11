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

## Orders modulo monomials

Let $M=\{\lambda Z^k:\lambda\in\mathbb F_4^\times,\ k\in\mathbb Z/53\}$.
The order of $U$ modulo $M$ is the least $d>0$ with $U^d\in M$. Among the
50,244 weight-13 units, **636 have order 5, 16,536 have order 253,241, and
33,072 have order 1,266,205 modulo $M$**. Multiplication by a monomial
leaves this order unchanged. Dilation $Z\mapsto Z^s$ is a ring automorphism
preserving $M$, so each row of the census contributes its full labeled count.

For a binary representative the principal value is 1. At a primitive root,
the binary cyclic ring has field $\mathbb F_{2^{52}}$ because 2 has order
52 modulo 53. Reversal raises the primitive component to $2^{26}$,
since $2^{26}\equiv-1\pmod{53}$. The binary unitary group is therefore
the cyclic norm-one group of size $2^{26}+1=5\cdot53\cdot157\cdot1613$.
Its intersection with $M$ is the subgroup of 53 shifts. The largest possible
order of a binary Hermitian unit modulo $M$ is consequently $5\cdot157\cdot1613=1{,}266{,}205$.

| Centered mask $U$ | Order of $U$ | Order $d$ modulo $M$ | $k$ in $U^d=Z^k$ |
|---:|---:|---:|---:|
| 81536280954894 | 67,108,865 | 1,266,205 | 6 |
| 796115423306754 | 5 | 5 | 0 |
| 97001837431075 | 13,421,773 | 253,241 | 7 |
| 8976818252114 | 67,108,865 | 1,266,205 | 1 |
| 175925667430658 | 13,421,773 | 253,241 | 3 |
| 738835574146 | 67,108,865 | 1,266,205 | 8 |
| 140808433329410 | 67,108,865 | 1,266,205 | 14 |

The [order checker](binary-unitary-53-orders.py) forms every displayed power
by cyclic convolution. For each prime $q\mid d$ it also checks that
$U^{d/q}$ has weight greater than one, which proves minimality. The order
of $U$ itself is $d$ times the order of $Z^k$. A separate primitive-field
discrete logarithm reproduces each of these seven orders.

~~~sh
python3 -IB binary-unitary-53-orders.py
~~~
