# A meet-in-the-middle proof for three changes

<!-- digest -->
**At lengths 53 and 59, the two words of a ternary Legendre pair must differ in at least four positions.** The earlier obstructions left 33 possible templates for exactly three changes. The meet-in-the-middle calculation here completed all 33 and rejected every full candidate. The [subsequent four-change calculation](four-frontier-coverage.md) raises this bound to five at 53. Existence at both periods remains open.
<!-- /digest -->

The [first three-change calculation](three-changes53.md) accounts for all but the templates in this table. The present search uses the finite-field parity equations, the digit counts and two exact lags to form complete candidates, then verifies each at every nonzero ordered lag.

| Length | Residual templates | First-arc assignments | Second-arc assignments | Joined full words | Exact pairs |
|---:|---:|---:|---:|---:|---:|
| 53 | 11 | 5,532,536 | 26,068,830 | 190,245 | 0 |
| 59 | 22 | 35,895,820 | 1,070,815,148 | 2,746,614 | 0 |

The [result for zero through two changes](two-changes.md) supplies the other distances in the lower bound. Independent translations and phase rotations, conjugating and reversing either word together, and common positional dilations all preserve the pair equations. The bound applies after each such alignment.

## What a partial assignment must satisfy

Let $X,Y$ be the two digit words, interpreted as cyclic polynomials over $\mathbb F_4$ by replacing digit $i$ with $\omega^i$, where $1+\omega+\omega^2=0$. Let $D=X+Y$ and $T^\dagger(Z)=\overline T(Z^{-1})$, with coefficient conjugation $x\mapsto x^2$. For each nonzero lag, the desired digit-difference counts across both words are $(2h-2,2h,2h)$ for $h=(p+1)/3$. Their combined autocorrelation is zero in characteristic two. Therefore the following equations are necessary:
$$
 XD^\dagger+DX^\dagger=DD^\dagger.
$$
The zero lag also vanishes because both words have length $p$. Conjugation relates the equations at $j$ and $-j$. For each $1\le j\le(p-1)/2$, one equation reads
$$
 \sum_{s\in S} \big(X_{s+j}\bar D_s+D_s\bar X_{s-j}\big)
   =\sum_{s-r=j} D_s\bar D_r,
$$
where $S$ consists of the three change positions. Each summand depends on one unknown digit. Equivalently, at each lag the three difference counts across the two words must all be even. Indeed vanishing in $\mathbb F_4$ requires equal parities, and their total $2p$ is even.

The change template $(t,a,b)$ prescribes the positions $0,1,t$ and the **ordered** pairs of different digits at those positions. As in the [template definition](three-changes53.md), an exponent $e$ gives the two digits $(e,e+1)\bmod3$ for even $e$ and the reverse for odd $e$. Their four-element-field sum is $D_s=\omega^{e+2}$. Everywhere else $Y=X$. Thus a candidate is determined by the unassigned digits of $X$ alone. Each balanced word has digit counts $(h-1,h,h)$ in some order, including cases where the two words have different deficient digits.

## Joining two partial words

Simultaneously relabel indices by $i\mapsto d(i-j_0)$ with $d\ne0$. The solver tries these maps, choosing the one that places the three change sites in the shortest interval $[0,w]$. This permutes the original autocorrelation equations and preserves the prescribed digit changes. Group the positions into layers $\{c+k,c-k\}$, where $2c=w\pmod p$ and $0\le k\le(p-1)/2$. The layer at $k=0$ has one site. Two arcs grow in opposite directions through this list. Their union is the whole cyclic group and they share two adjacent layers. The program checks coverage of all lag-one and lag-two edges at the chosen cut.

For either arc, enumerate its digits one layer at a time. At any changed position only its prescribed digit is permitted. Each finite-field equation supported entirely in the arc is checked as soon as all its variables are assigned. For an equation meeting both exclusive interiors, split its summands between the arcs, assigning each overlap coordinate to the first. Store the vector of first-arc partial sums and compare it with the vector of second-arc partial sums plus the right-hand sides. Equality is exactly the original crossing equations in characteristic two. This separation keeps the overlap at two layers even when the outer changes are farther apart.

The exact matching key records:

* the assigned digits on every shared position;
* the partial-sum vector for all crossing parity equations;
* counts of digits 0 and 1 in $X$, using every position once;
* counts of differences 0 and 1 across $X,Y$ at transformed lags 1 and 2.

For the last item, assign all edges lying entirely in the first arc to it and the remaining edges to the second. Their contributions therefore add to the true counts. Each possible deficient digit determines the first-arc counts required by the second. Once the first two difference counts match, the third is forced by the sum $2p$. The default index sorts complete first-arc keys and searches for each exact complementary key. An optional second index hashes each full key into a bucket and checks every field of every member of that bucket. Both indexes retain multiplicities and produce identical counts and final pairs. Its optional bit-table lookups only discard a query when its bit was never set by any stored key. Table collisions increase the work without affecting coverage. A join gives one completely assigned pair meeting the finite-field, composition and first-two-lag conditions. The code checks every joined word against the prescribed integer counts at all $p-1$ ordered lags. A word has a unique deficient digit, so distinct choices of the deficient digit cannot count it twice.

## Controls and replay

The [receipt table](three-mixed.json) gives the normalized template, cut, exact-index mode and counts for each completed case. It preserves the SHA-256 of the sorted-only predecessor and the release supporting both indexes. The driver checks the release digest and reproduces the predecessor digest by selecting the default branches of the three conditional blocks. The columns in each counts array are first-arc assignments, second-arc assignments, integer-key queries, joined full words and exact pairs, in that order. The executable reports an error on a memory bound or incomplete run. The [replay driver](three-mixed.py) checks that the table covers the difference between the full balanced template list and all exclusions in the preceding proof. Its small controls independently fill the unaltered sites in base three, count ordinary digit differences, and compare both the joined count and every returned exact pair. In particular a zero-hit search can be checked against known surviving joins. The direct controls include every phase and position choice at length 5 with genuine pairs, and balanced and unbalanced mixed cases at length 11. Both index implementations reproduced all 25 joined words and their 21 exact pairs across the small inputs. At length 53 an additional replay with the bucket index reproduced every numerical receipt originally collected with the sorted index.

Run from this directory with a C++17 compiler and standard Python 3.

~~~sh
c++ -O3 -std=c++17 -Wall -Wextra -pedantic three-mixed.cpp -o /tmp/three-mixed
python3 -IB three-mixed.py /tmp/three-mixed --controls
python3 -IB three-mixed.py /tmp/three-mixed --replay
# Alternate exact index for the same receipt.
c++ -O3 -std=c++17 -DTHREE_MIXED_HASH three-mixed.cpp -o /tmp/three-mixed-hash
python3 -IB three-mixed.py /tmp/three-mixed-hash --replay
~~~

A single case can be replayed as `/tmp/three-mixed P T A B SEAM`. The cut changes the partial counts. The number of joined words and the final set of pairs are independent of the cut for a fixed template and affine normalization.
