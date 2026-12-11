# Ternary frequency hopping at period 125

<!-- digest -->
The least peak Hamming autocorrelation of a cyclic ternary word of length 125 is **42 or 43**. The word below attains 43. A word attaining 42 would differ in at least 36 positions from any word fixed by an affine map of order five. The proof also excludes order-five symmetry for a single color class, even if each class chooses its own center.
<!-- /digest -->

## The one-agreement gap

Write $M(s)=\#\{x:w_x=w_{x+s}\}$ for indices in $\mathbb Z/125$. The peak is the maximum over the 124 nonzero shifts. Here $125=3\cdot42-1$, $3\mid42$ and $3^{50}\equiv-1\pmod{125}$. The [characteristic-three lower bound](hopping.md#why-the-averaging-bound-can-be-too-small) proves that the peak is at least 42 for every ternary word, with arbitrary color counts.

This word, in order from position 0 through 124, has counts $(42,41,42)$ and peak 43.

```text
22000212012010111202012102220002120220020120201211111112100101121100100211122222000101220120210021021220122002011210011220102
```

| Agreements | 34 | 37 | 38 | 39 | 40 | 41 | 42 | 43 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Number of nonzero shifts | 4 | 4 | 2 | 10 | 18 | 30 | 24 | 32 |

The 124 direct comparisons give the upper bound. Existence at 42 remains open here. Run `python3 -IB hopping125.py` for the [exact replay](hopping125.py).

## What an affine map of order five fixes

Let $T(x)=ux+b$ have exact order five as a permutation of $\mathbb Z/125$. Its slope satisfies $u^5=1$. Reduction modulo 5 gives $u=1\bmod5$. Expanding $(1+5c)^5$ modulo 125 then gives $25c=0\bmod125$, hence $u=1+25v$. Since $1+u+\cdots+u^4=5\bmod125$, one has $5b=0\bmod125$. Write $b=25t$. On the five-element fiber $F_y=y+25\mathbb Z/125$ the map adds $25(vy+t)$. If $v\ne0\bmod5$, exactly five of the 25 fibers are fixed pointwise and $T$ cycles the other twenty. If $v=0\bmod5$, exact order implies $t\ne0\bmod5$ and $T$ cycles all 25 fibers. In both cases designate twenty cycled fibers as regular and the other five as exceptional.

For a word $w$, let $E_y=\sum_i k_i(k_i-1)$, where $k_i$ counts color $i$ in $F_y$. The four nonzero shifts in $25\mathbb Z/125$ compare every ordered pair of distinct sites in its fiber exactly once. Consequently
$$
\sum_{j=1}^4 M(25j)=\sum_y E_y\le168
\quad\text{if the peak is at most 42.}
$$

## Distance from an order-five symmetry

If $d_y=5-\max_i k_i$, then the minimum possible $E_y$ for $d_y=0,1,2,3$ is $20,12,6,4$, respectively. In particular $E_y\ge18-6d_y$, and every fiber gives $E_y\ge4$. A word fixed by $T$ is monochromatic on each regular fiber, so its Hamming distance from $w$ is at least $D=\sum_{y\text{ regular}}d_y$. In the peak-42 case,
$$
168\ge 20\cdot18-6D+5\cdot4=380-6D.
$$
Thus at least **36 sites** must change to reach any such word. Allowing a global relabeling under $T$ gives the same conclusion for words using all three colors, since a permutation of three colors whose fifth power is the identity is itself the identity. The same holds on the used colors of a word with fewer colors.

A weaker symmetry assumption concerns a single color $A$. If $A$ is $T$-invariant, each regular fiber is monochromatic or uses only the other two colors. Either situation gives $E_y\ge8$, so the peak is at least $(20\cdot8+5\cdot4)/4=45$. For a nonidentity translation of order five every fiber is regular and the same bound is 50.

There is also an explicit distance bound when each color chooses its own symmetry. Put $a=|A|$. On a fiber with $k$ elements of $A$, balancing the other two colors minimizes $E_y$. The six minima $f(k)$ are $8,4,4,6,12,20$ for $k=0,\ldots,5$. They satisfy the two inequalities
$$
32\min(k,5-k)\ge12k-5f(k)+40,
\qquad 0\ge12k-5f(k)-6.
$$
Let $B$ be any $T$-invariant set. On a regular fiber $B$ is full or empty, so $|A\triangle B|$ receives at least $\min(k,5-k)$ there. Sum the first inequality on the twenty regular fibers and the second on the others. Since $\sum_y f(k_y)\le\sum_y E_y\le168$, this gives
$$
32|A\triangle B|\ge12a-70.
$$
Every color in a peak-42 word has $33\le a\le50$. Indeed, balancing the other two counts and using the total-agreement bound yields
$$
a(a-1)+b(b-1)+c(c-1)\le42\cdot124,\quad
b=\lfloor(125-a)/2\rfloor,\quad c=125-a-b.
$$
Checking this quadratic on $0\le a\le125$ gives the stated interval. Each class therefore differs in **at least 11 memberships** from every affine order-five invariant set, and at least 14 for $a=41,42$. If an entire comparison word has three classes individually invariant under possibly different order-five maps, sum $12a-70$ over its three corresponding classes of $w$. One changed site contributes two symmetric-difference memberships. Its distance from $w$ is at least $\lceil(12\cdot125-3\cdot70)/64\rceil=21$. These are necessary restrictions on a word of peak 42.

## Remaining global affine symmetries

Suppose $w$ has peak 42. Consider affine maps $T$ satisfying $w_{T(x)}=\pi(w_x)$ for some permutation $\pi$ of the three colors. All three colors occur, so the permutation is unique. A nonidentity translation has order a power of five and must fix the colors, which would give a shift of 125 agreements. The slope map on the group of these symmetries is consequently injective. The group embeds in the cyclic group of units modulo 125 of order 100.

The order-five obstruction above excludes a subgroup of order five. An element of order four would have a square with slope $-1$, the unique unit of order two, and the square of its color permutation would be the identity. This yields an ordinary reflection $w_x=w_{b-x}$. For each nonzero shift $s$, the involution $x\mapsto b-s-x$ pairs its matching positions. Its unique fixed position always matches, so every $M(s)$ would be odd. A peak at most 42 would then be at most 41, contrary to the lower bound. Thus the only possible nontrivial global affine symmetry group has order two and its reflection exchanges two colors. The argument leaves words with that symmetry and words with trivial affine symmetry as candidates.
