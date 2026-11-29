# Binary products on ordered root tuples

Remark 2 under “Motivations and remarks” in Ribault’s question singles out $M=4,N=2$ as an obstruction to extending the map to non-antisymmetric functions. For the full algebra of complex polynomial functions on ordered root tuples, there is an explicit **unital algebra automorphism** in this example. It restricts to the canonical ternary map in the [factor classification](README.md). Additional conditions on an extension would require a separate statement. [Original remark](https://mathoverflow.net/questions/55007/antisymmetric-functions-of-the-roots-of-unity-an-elementary-conjecture)

## The 16-point witness

Write $ab$ for $(i^a,i^b)$. Define $H$ on increasing pairs by the table below. Reverse the output when the input is reversed, and fix all four diagonal pairs.

| $x$ | 01 | 02 | 03 | 12 | 13 | 23 |
|---|---|---|---|---|---|---|
| $H(x)$ | 12 | 31 | 23 | 10 | 02 | 30 |

The six unordered output pairs are distinct, so $H$ permutes all sixteen points. Pullback $P(f)(x)=f(H(x))$ is linear, sends 1 to 1 and preserves binary products on the full function algebra. All functions on this finite grid are polynomial functions modulo $z_j^4=1$ by interpolation. For an increasing pair $L$, the unordered output is $-L^c$. Its ordering supplies the sign in the canonical map. Thus $P(f_E)=i(-1)^{s(E)} f_{E^c}$ for all six $E$. This is an ambient binary extension even though a binary product of two alternating functions is symmetric. Run **python3 check_ordered_extension.py** to check the permutation, determinant phase and all $6\cdot16=96$ values exactly. [Gaussian-integer checker](check_ordered_extension.py)

## General criterion for a unital extension

Over $\mathbb C$, every classified map admits such an extension when $N\ge2$. The evaluation formula from the classification writes its value at a distinct ordered target tuple as a signed evaluation on one sorted source subset. The sign includes the target ordering. Choose an ordering of that source subset that realizes the sign, swapping the first two roots when necessary. For a repeated target tuple choose any repeated source tuple. This defines a map from the target grid to the source grid. Its pullback is a unital binary homomorphism and agrees with the given map on alternating functions, including at repeated tuples.

For $N=1$ there is no unital extension. The source contains the constant $1=f_{\{0\}}$. For $M>2$ its image is an alternating function of at least two variables and vanishes on repeated roots, whereas a unital homomorphism sends it to the constant 1. When $M=2$, its image is a nonzero multiple of $z$, which differs at the two roots. This leaves the ternary identity valid for all $1\le N<M$.
