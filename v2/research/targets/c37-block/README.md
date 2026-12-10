# Can one NAE block lift eleven ordinary bits to fourteen?

This is the degree-five exception in the [weighted search](../c37-weighted/README.md).
Consider a Boolean outer gate with weights $(2,1^{11})$, weighted degree at most
five, zero at the origin and one on every unit vector. Replace its heavy bit by
the three-bit not-all-equal function $H$. This preserves all fourteen sensitive
directions and has degree at most five since $H$ is the sum of the inputs minus
the sum of their pairwise products. The following reductions use no assumption
of symmetry among the eleven ordinary bits.

## A short filter for arbitrary normalized fourteen-bit functions

Let $h=1-2f$ and write $16h=\sum_S k_S\chi_S$ with
$\chi_S(x)=(-1)^{\sum_{i\in S}x_i}$. The $k_S$ are integers by substituting
$x_i=(1-\chi_i)/2$ into the integral multilinear polynomial for $32f$.
Parseval gives $\sum k_S^2=256$. Put $A_j=\sum_{|S|=j} k_S$ and let $B_t$
count accepted inputs of weight $t$. Then

$$\sum A_j=16,\quad \sum jA_j=224,\quad
\sum \binom j2 A_j=8(182-B_2),\quad \sum (-1)^j A_j=16(1-2B_{14}).$$

The first and last evaluate at opposite corners. Flipping one bit gives
incident sum 16, and flipping a pair gives joint incident sum 8 if accepted
and 16 otherwise. For $m$ integers of sum $mq+r$ with $0\le r<m$, the least
square sum is $mq^2+(2q+1)r$ by balancing. For the first three levels,
enumerate $|A_j|\le\lfloor\sqrt{256\binom{14}j}\rfloor$ and both top values.
The first, second and last equations determine the three remaining levels.
Charge the exact minimum for levels zero and one and $|A_j|$ elsewhere.
Recover every $B_t$ by extracting coefficients in

$$\sum_t (16\binom{14}t-32 B_t)u^t
=\sum_{j=0}^5 A_j(1-u)^j(1+u)^{14-j}.$$

[Exact enumeration](aggregate.py) leaves 29 aggregate profiles, all with
$B_{14}=1$, $B_{13}\le2$ and $B_2\ge89$. These are necessary conditions.
[Earlier layer analysis](https://github.com/umaia1234/agentic-conjectures/tree/96ea0039d9dc3a1940b9d5ec1cbe616ed58d1da2/problems/degree-vs-sensitivity)
counts 247 before the Fourier energy test. [Towell's work](https://github.com/queelius/boolean-degree-sensitivity/tree/d700f49545d2aa93b1de54047b0e27d43b1dc251)
already uses signed Fourier geometry and self-dual normalization. No priority
is claimed for these techniques.

## Preserve the block during normalization

Write $h=O+E$ for its odd and even Walsh parts. Pointwise exactly one of
$O,E$ is nonzero, equal to a sign, by comparing complementary inputs.
Choose an ordinary coordinate $i$ whose complementary singleton has $f=0$,
possible since $B_{13}\le2$. Replace $h$ by $O+\chi_i E$. It is still a sign,
has only odd frequencies, and has degree at most five since $\deg E\le4$.
At the origin and the unit inputs this changes nothing, including at $e_i$
where $E=0$. Complementing all three block bits leaves $H$ invariant.
Thus the new sign still depends on them only through $H$. The filter applies
again. Write $z=91-B_2\in\{0,1,2\}$ for the **new** function. No zero pair
is internal to the block, and a mixed zero pair would give three such pairs.
All zero pairs are therefore ordinary. Solving the moment equations now gives
$(A_1,A_3,A_5)=(16+2z,-104-4z,104+2z)$.

Write $g_0,g_1$ for the new signs at block values zero and one, respectively.
The odd ternary function $T=(g_0-g_1)/2$ takes value one at zero and zero on
all ordinary singletons. At ordinary pairs it is nonpositive except possibly on
the $z$ zero pairs. Since $1-2H=(-1+\sum_{i<j}\chi_{ij})/2$ on the block,

$$ h=(g_0+g_1)/2+T(1-2H). $$

Each frequency of $T$ reappears with half its coefficient on each of the
three block pairs. Consequently $8T=\sum a_i\chi_i+\sum b_{ijk}\chi_{ijk}$
with integral coefficients. Evaluating at zero and the eleven singletons gives
$\sum a+\sum b=8$ and $\sum a+3\sum b=44$, hence sums $-10,18$.

In $16h$ the three copies cost $3(\sum a^2+\sum b^2)$. The remaining eleven
singleton coefficients sum to $16+2z$, so cost at least $26+6z$ for these
three possible values of $z$. The remaining cubic and quintic sums are
$-74-4z$ and $50+2z$. The resulting budgets for $\sum a^2+\sum b^2$ are
35, 31 and 27 respectively. The last is impossible since the absolute sums
already require 28. Run `python3 -IB aggregate.py` to reproduce the filter.

## Conclusion

[The pair graph argument](local.md) rules out both remaining budgets. Run
`python3 -IB check.py` for the eleven-vertex enumeration. Thus **no normalized
Boolean outer gate on weights $(2,1^{11})$ has weighted degree at most five**.
Fixing an extra ordinary input to zero excludes $(2,1^{12})$ as well.
This is a local proof candidate for a block restriction, with no independent
GitHub-owner acceptance or priority claim. A general 14-variable witness
need not contain such a block.
