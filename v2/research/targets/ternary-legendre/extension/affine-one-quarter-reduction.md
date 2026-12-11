# One edit with a quarter-turn multiplier

At period 53, the archived calculation and the zero-split argument below exclude
a pair in which an affine copy of the first word changes at exactly one site
and the relative multiplier $s$ satisfies $s^2=-1\pmod {53}$. The two
multipliers are 23 and 30. This assertion concerns exactly one edit.
The direct control at 17 tests the same definition from the original lag counts.

## Putting the edit at the origin

Summing the target cyclic correlations over all lags gives
$|\sum X|^2+|\sum Y|^2=2$. Each term is an integer Eisenstein norm.
Neither can vanish since equal counts of all three colors would require
$3\mid p$. Both norms are therefore one. For color counts $n_0,n_1,n_2$,
twice this norm is $\sum_{d=0}^2(n_d-n_{d+1})^2$ with indices modulo
three. Thus two counts differ from the third by one. For $p=3h-1$ the
three counts are $h,h,h-1$. A single edit preserving this profile moves
one site from an $h$ class to the $h-1$ class.

Undo the affine translation and translate the edit to zero. Call the
losing, gaining and untouched colors $Z,B,C$ in this order. Their
indicator sizes in the first word are $h,h-1,h$, with $Z(0)=1$.
Recolor zero to get a word $P$. A common renaming of colors permutes the
two equally required nonzero differences or leaves them fixed.
A color permutation applied only to the affine copy multiplies every
symbol by a constant root, possibly after conjugation. Conjugation
reverses the lag of that word's correlation, replacing $s$ by $-s$.
Both signs, and hence also $s^{-1}=-s$, occur in the calculation.

Compare the first word at lag $j$ with $P$ at lag $sj$. The target
combined counts of directed differences $0,1,2$ are $(2h-2,2h,2h)$
at every nonzero lag.

## Two equations on each quartet

Write $W(j)=\sum_i[Z(i+j)C(i)-C(i+j)Z(i)]$ and
$H(j)=C(j)-C(-j)$. The three skew transition counts between successive
colors at any lag are equal, since each color has as many incoming as
outgoing edges. Their sum, up to the common choice of sign, is $3W(j)$.
Changing the origin from $Z$ to $B$ changes $W(j)$ by $H(j)$.
A pair thus satisfies $W(j)+W(sj)=-H(sj)$. Apply the equation at $sj$
and use the oddness of both functions to obtain

$$
2W(j)=-H(j)-H(sj).
$$

Each $H$ is zero or $\pm1$, so opposite-site differences of the
$C$ indicators have the same parity on both axes of the quartet
$(j,sj,-j,-sj)$. If they are even, $C$ occupies neither axis, one
full axis, or both. If they are odd, one point on each axis lies in $C$,
forming an adjacent pair. In this last case $W(j)$ is odd exactly when
the two $H$ values are equal. Replacing $s$ by $-s$ negates the
second $H$ and interchanges these parity targets on adjacent splits.

Write $M(j)$ for agreement in the first word and $D=B-Z$. At nonzero
lag the edit changes agreement by $D(j)+D(-j)$, from the two incident
edges. Subtract the combined-agreement equations at $j$ and $sj$.
Since $M(-j)=M(j)$ and $s^2=-1$, this gives

$$
D(j)+D(-j)=D(sj)+D(-sj).
$$

On an empty $C$ quartet the two axes must have equal numbers of $Z$
sites. This implies even parity for its total $Z$ occupancy. On an
opposite $C$ quartet exactly one of the other two sites is $Z$. On
an adjacent $C$ split the other two sites have the same color. A full
$C$ quartet leaves no choice. These necessary parities are the initial
mask space in [the enumerator](affine-one-quarter.cpp). For fixed $C$,
$W\bmod2$ is linear in the indicators of $Z$. The enumerator solves
the parity equations on that space, then checks size and the full integer
$D$ equation.

For the moment test, let $m_U=\sum_i iU(i)\pmod p$.
Summing $jW(j)$ gives $2h(m_Z-m_C)$. Summing $jH(j)$ gives $2m_C$.
The winding equation yields $2m_Z+(1-3s)m_C=0$, using $3h=1\pmod p$
and $s^{-1}=-s$. Multiplication by $-(s+1)/2$ gives the implementation's
$(s-2)m_C-(s+1)m_Z=0$. Its last two stages check the integer winding
and the original agreement and directed counts.

## Counting the search classes

Let $o,r,f$ count opposite, adjacent and full $C$ quartets. Then
$o+r+2f=h/2$. The odd number $h-1$ of $Z$ sites away from zero has
parity $o\bmod 2$. Thus $r$ is even for $(p,h)=(17,6)$ and
$(53,18)$. At 53 the positive possibilities are $2,4,6,8$.
Common nonzero site dilations preserve both directional checks.
In primitive-root order they rotate the quartet type sequence. At 53
its length is the prime 13, and a positive split count below 13 excludes
a constant sequence. At 17 with two splits there is exactly one opposite
quartet and one empty quartet, so again all rotations are distinct.
After choosing the least type rotation, the remaining quarter-turn
rotations act freely on the orientation of the first adjacent split.
Fixing that orientation picks one representative per dilation orbit.

The zero-split case admits a shorter proof. Here $C(j)=C(-j)$ on every
axis, so $H=0$ and $2W=0$ over the integers. Write $U^-(j)=U(-j)$.
In the cyclic convolution ring this means $C*(Z-Z^-)=0$.
At a primitive $p$-th root the polynomial of the indicator $C$ cannot
vanish. It has degree at most $p-1$ and its coefficients are nonconstant,
whereas the cyclotomic polynomial is $1+x+\cdots+x^{p-1}$. Consequently
$Z-Z^-$ vanishes at that root. Its coefficient sum is zero, so it
vanishes at $1$ as well. Its degree is below $p$, hence $Z=Z^-$.
With $0\in Z$ every other site of $Z$ is paired with its negative,
contradicting the even size $h$ at 17 and 53.

## Direct period-17 check

Run from the extension directory.

```sh
bin=$(mktemp -d)
c++ -std=c++17 -O3 affine-one-quarter.cpp -o "$bin/quarter"
python3 -IB affine-one-quarter-control.py "$bin/quarter"
```

The [control](affine-one-quarter-control.py) tries all 8,008 six-site $C$
sets off the origin, all 252 balanced placements of the remaining five
$Z$ sites per set, and both slopes. It checks the original directed
differences without a quartet filter. Neither slope yields a pair.
Of the 1,920 masks with two adjacent splits, 384 pass the $C$ quartet
occupancy condition.

A second count enumerates every physical $Z$ mask on the 384 admitted
$C$ sets and applies the defining equations directly. Each slope gives
224 solutions of the initial parity system, 112 balanced solutions,
96 satisfying the local agreement equation, 16 satisfying the moment
equation, and zero satisfying the integer winding. Each counter is exactly
16 times the corresponding production counter on its 24 dilation classes.

## Period-53 cut totals

The same command verifies the digest of the [archive](search-checkpoint.md),
the source hash, the indices of its 128 cuts and the following totals.
For $e,o,r,f$ quartet counts the expected number of normalized $C$ masks
is $13!/(13\,e!\,o!\,r!\,f!)$ times $2^o4^{r-1}$, summed over the
admissible $f$. The C++ parity solver enumerates the affine solution
space by a particular solution plus all combinations of a kernel basis.

| Adjacent splits | Normalized $C$ masks | Moment passes at each slope | Integer winding passes at either slope |
|---:|---:|---:|---:|
| 2 | 4,093,056 | 672 | 0 |
| 4 | 30,159,360 | 3,583 | 0 |
| 6 | 49,201,152 | 4,687 | 0 |
| 8 | 16,220,160 | 1,274 | 0 |

The period-53 totals use the archived computations. The period-17 direct
count provides a separate small-period check of the reduction.
Other relative multipliers remain outside this calculation.
