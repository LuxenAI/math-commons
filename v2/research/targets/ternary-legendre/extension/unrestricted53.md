# Linear independence of paired windows at length 53

<!-- digest -->
For any ternary Legendre pair of length 53, take **26 consecutive cyclic shifts of each normalized digit vector**. The resulting 52 vectors form a basis of the zero-sum space over the field of three elements. The two windows may start independently and use any common nonzero step. The [complete short-support census](short-filters53.md) shows that **any eleven shifts chosen from both words are linearly independent**, with no restriction on how the eleven split between words. With six on each side only two signed filter patterns meet the modular condition. These restrictions apply to unrestricted pairs. Existence at length 53 remains open.
<!-- /digest -->

## Two windows give a basis

Let $x,y$ be the two digit vectors in $\mathbb F_3^{53}$, normalized so digit zero occurs 17 times and digits $1,-1$ occur 18 times each. View a vector as a polynomial with its position as exponent, and write $x^*(Z)=x(Z^{-1})$. The coefficient sum of each vector vanishes. The pair condition gives a total of 34 agreements at every nonzero shift. For each word, squaring a digit difference tests inequality modulo three. Expanding those squares gives
$$
 xx^*+yy^*=0 \quad\text{in }\mathbb F_3[Z]/(Z^{53}-1).
$$
At zero shift the sum of the two square weights is $36+36=0$ in the field. This derivation uses the match counts alone. [Normalized compositions](README.md#why-reflections-suffice) · [Modular correlation identity](../length38/README.md#the-modular-constraint)

The order of 3 modulo 53 is 52. Therefore $\Phi_{53}$ is irreducible over $\mathbb F_3$. At a primitive root $z$, $x(z)$ and $y(z)$ are both nonzero since neither coefficient list is constant. The involution $z\mapsto z^{-1}$ acts on $K=\mathbb F_{3^{52}}$ by the $3^{26}$ power. With this involution denoted by a bar, the ratio $r=y(z)/x(z)$ satisfies $r\bar r=-1$.

Suppose a combination of the two windows were zero. Removing their independent starting shifts from the two coefficient lists gives polynomials $A,B$ of degree at most 25 with
$$
 z^a A(z)x(z)=z^b B(z)y(z).
$$
First take window step one. Squaring by the involution cancels both monomials and gives $A(z)A(z^{-1})+B(z)B(z^{-1})=0$. Multiplying by $Z^{25}$ gives a polynomial of degree at most 50 divisible by the degree-52 polynomial $\Phi_{53}$. Consequently $AA^*+BB^*=0$ as a Laurent polynomial.

For a nonzero polynomial $A=(Z-1)^m a$ with $a(1)\ne0$, the first nonzero coefficient of $AA^*$ in its expansion at 1 occurs at order $2m$ and equals $(-1)^m a(1)^2$. Among nonzero $A,B$, choose the smaller order of vanishing. At the corresponding first term, either one nonzero square or two nonzero squares occur, with the same sign. Neither sum vanishes in $\mathbb F_3$. Thus $A=B=0$. Changing the common window step takes $z$ to another primitive root and gives the same proof. The 52 independent shifts belong to the 52-dimensional zero-sum space, so they span it.

The proof applies at any prime $p\equiv8\pmod9$ for which 3 has order $p-1$, with $(p-1)/2$ shifts from each word. Here the repeated digit count $(p+1)/3$ vanishes modulo three. The replay checks the basis on an actual length-17 pair and on three synthetic choices of windows for the length-53 modular identity.

## What happens when one window is extended

At length 53, choose windows of 27 and 26 shifts. Their unique linear relation up to a common nonzero scalar involves **both endpoints of the longer window**, since dropping either endpoint leaves a basis. For windows starting at zero with step one, write this relation $Ax=By$ with $\deg A=26$ and $\deg B\le25$. Then
$$
 Z^{26}(AA^*+BB^*)=c\Phi_{53}(Z),\qquad c=A_0A_{26}\in\{1,-1\}.
$$
Indeed divisibility by $\Phi_{53}$ is as above, and the extreme coefficient is the nonzero product of the endpoints. This identity is exact over the polynomial ring in characteristic three.

There are exactly $3^{26}+1$ such projective filter pairs. Each gives a ratio $r=A(z)/B(z)$ of norm $-1$. Conversely, for every such $r$, take the augmentation-zero cyclic lists with values $1,r$ at $z$. These lists exist uniquely by the Chinese remainder theorem and satisfy the modular norm equation. The basis proof supplies a unique relation for the extended windows. The count now follows since the norm map from $K^\times$ to $\mathbb F_{3^{26}}^\times$ is surjective with kernel of order $3^{26}+1$. Only the modular condition enters this count.

## Signed relations with arbitrary shift positions

Suppose $Ax=By$ for nonzero ternary coefficient lists supported on at most six positions each. At a primitive root this requires $AA^*+BB^*=0$. Hence in the full cyclic group ring
$$
 AA^*+BB^*=cJ,\qquad c=|\operatorname{supp}A|+|\operatorname{supp}B|\pmod3,
 \qquad J=1+Z+\cdots+Z^{52}.
$$
The constant follows by examining the coefficient at the origin. The following two filters, in increasing order of positions, give all the boundary cases.

| Shift positions of $A$ | Coefficients on those positions | Allowed second filter |
|---|---|---|
| $0,1,2,3,19,20$ | $+,-,+,+,-,-$ | The same filter decimated by $23$ or $-23$ |
| $0,1,2,7,16,39$ | $+,-,+,-,-,+$ | The same filter decimated by $23$ or $-23$ |

The table allows a common dilation of both filters and separate translations and overall signs on the two filters. These operations describe the modular filter patterns. They do not impose an affine relation between the two full words. Both displayed rows attain the modular condition. Every combination of support sizes from one through six, other than $(6,6)$, fails it.

The finite check anchors two distinct members of a support at 0 and 1. It traverses every remaining subset and marks all equivalent choices of ordered anchors. For each representative it fixes the coefficient of the first position to $+1$ and enumerates all remaining signs. Every unordered pair of positions contributes its sign product to the lag class of its difference modulo sign. The 26 entries modulo three encode a profile $C$. A common dilation rotates the lag coordinates indexed by the successive powers of two modulo sign. A join with the other weight therefore requires its profile to be a rotation of $c-C$. Enumerating the signed supports realizing the two surviving profile keys, then trying all 52 relative dilations by literal cyclic multiplication, gives the displayed table.

| Support size | Affine support orbits | Distinct signed autocorrelation profiles up to dilation |
|---:|---:|---:|
| 1 | 1 | 1 |
| 2 | 1 | 2 |
| 3 | 9 | 35 |
| 4 | 113 | 872 |
| 5 | 1,048 | 16,587 |
| 6 | 8,380 | 265,726 |

There is also a single-filter consequence that needs no search. If $y=hx$ in the cyclic ternary ring, then at $z$ the multiplier $h$ has norm $-1$. Thus $hh^*=cJ-1$ with $c=1+|\operatorname{supp} h|\pmod3$. Evaluation at 1 excludes $c=0$ since $-1$ is a nonsquare. Every nonzero lag is therefore a difference of two support positions, so $w(w-1)\ge52$ for $w=|\operatorname{supp}h|$. The first possible weight, 8, would give $c=0$. This elementary argument gives at least nine terms. The [exact minimum in the modular equation is 13](short-filters53.md). A weight congruent to two modulo three is impossible at any size.

## Replay and scope

Run `python3 -IB unrestricted53.py` for the modular controls or `python3 -IB unrestricted53.py --sparse` for the full finite classification. The latter examines 285,871 signed support representatives including the possible sign duplicates from support stabilizers. It checks all 21 unordered weight pairs, then rechecks the surviving placements with direct 53-entry products. Its inputs are the prime and explicit length-17 control words. [Replay code](unrestricted53.py)

These are restrictions on the digits of a single unknown pair. The earlier [reflection test](conjugate.md) and [affine-copy argument](real-pair.md#decimations) impose additional hypotheses on the words. For each six-term case an [exact seed search](sparse53-search.md) excludes every lift of weight at most nine and every seed within two digit changes of an order-four eigenvector. The two six-term cases here and the 27-by-26 relations are possibilities for the modular equation. They do not supply a length-53 Legendre pair.
