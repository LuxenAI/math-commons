# Reading every third symbol at lengths 41 and 119

<!-- digest -->
Two explicit ternary Legendre pairs use the rule $B_j=A_{3j}$.
The length-119 pair arises from two short factors of lengths 7 and 17.
[Product rigidity](rigidity.md) singles out these dimensions in a class of rectangular constructions.
[Replay](check.py) checks every shift and all identities on the short factors.
<!-- /digest -->

Let $\omega$ be a primitive cube root of unity and let a digit $r$ denote $\omega^r$. Write $C_X(s)=\sum_j X_j\overline{X_{j+s}}$ with cyclic indices. We use [Kotsireas, Liu and Winterhof, equation (1) and Conjecture 10](https://arxiv.org/pdf/2611.31067v1#page=13). The length-41 case is covered by [Moreno-Mejía and Jiménez-Hernández](https://zenodo.org/records/24526883) and [Cannon](https://github.com/Mike-Cannon/ternary-legendre-pairs/blob/main/README.md). These are local constructions with priority unassessed.

## Two certificates

Take $B_j=A_{3j}$ in both cases. Multiplication by 3 permutes the indices, so $C_B(s)=C_A(3s)$.

At length 41 use the exponent word

```text
00101202201210022121111212200121022021010
```

The first word satisfies $A_{9j}=\overline{A_j}$ and $A_{-j}=A_j$. The counts of exponent differences $0,1,2$ across the two words are $(26,28,28)$ at every nonzero shift.

At length 119 label index $j$ by $(x,y)=(j\bmod7,j\bmod17)$. Set $A(x,0)=1$ and $A(x,y)=\alpha(x)\beta(y)$ for $y\ne0$. Here are the two factors, with a star denoting the complex number zero.

```text
alpha = 0112122
beta  = *0010122002210100
```

Run `python3 -IB check.py` here to generate the words and check all 40 and 118 nonzero shifts by integer counts. The counts at length 119 are $(78,80,80)$. In both cases the resulting correlation sum is $-2$ by $1+\omega+\omega^2=0$.

## A short proof at length 119

The punctured factor belongs to the classical trace construction of almost perfect sequences. See [Example 1](https://citeseerx.ist.psu.edu/document?doi=4a03c778318f2c72e6a93ce1fbdc6e5360ba5b5c&repid=rep1&type=pdf#page=6). The following counts involve only the factors.

* The sum of $\alpha$ is $-2$. For $s\ne0$ the difference counts at $s$ and $3s$ in $\alpha$ are $(2,1,4)$ and $(2,4,1)$ in some order. Thus $C_\alpha(s)+C_\alpha(3s)=-1$.
* For $t\ne0$, the nonzero products in $C_\beta(t)$ have counts $(5,5,5)$. Thus $C_\beta(t)=0$. Also $\beta(-t)=\beta(t)$ and exactly one of $\beta(t),\beta(3t)$ equals 1. Hence $\operatorname{Re}(\beta(t)+\beta(3t))=1/2$.

At shift $(s,0)$ with $s\ne0$, the two distinguished columns contribute 14, and the ordinary columns contribute $16(-1)$. At $(s,t)$ with $t\ne0$, the terms of $C_A(s,t)$ with neither endpoint in the distinguished column sum to $C_\alpha(s)C_\beta(t)=0$. The other terms contribute $-2(\beta(-t)+\overline{\beta(t)})$. Adding the same expression at $3t$ gives $-2$. This exhausts all nonzero shifts.

## Discovery and scope

The search assigned symbols to unit-group orbits, with some group elements acting by conjugation. At 41 the action above has ten four-point orbits away from zero. At 119 the successful group acts independently by squares modulo 7 and fourth powers modulo 17. Its orbit partition has three classes on the first factor and five on the second, including each zero. Matching complementary correlation profiles produced two words in each case. Direct comparison then revealed the common decimation by 3. The certificates and the factor proof can be checked independently of the search.

The [rigidity theorem](rigidity.md) forces the dimensions 7 and 17 in this product model. The [finite classification](rigidity.md#4-the-surviving-products-form-one-orbit) gives exactly one orbit of 784 ordered pairs after fixing the distinguished columns. The [analytical proof](../family/product119.md) also counts the orbit without enumeration. Allowing the distinguished columns to vary still forces these dimensions whenever $q>p+2$ and $q\ge2p-14$, by the [extended classification](../family/sieve.md).
