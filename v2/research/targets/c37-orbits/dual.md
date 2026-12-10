# A second replay using the weight enumerator

Run `python3 -I -B dual.py` with Python 3.9 or later. [This checker](dual.py)
uses the same normalized hypotheses and tail nodes as the [main proof](README.md).
It independently enumerates layer counts without the modular obstruction,
Lagrange search or any saved profiles. It also sharpens the point-transitive
test at $(24,7)$ from **160 to 132** possible profiles. Surviving profiles
need not be realizable by Boolean functions.

## Recover the quotient from both ends

Let $h_k$ count accepted inputs of weight $k$. A monomial with support of
size $j$ contributes $z^j(1+z)^{n-j}$ to the weight enumerator. By linearity
and integer Möbius coefficients,

$$ \sum_k h_k z^k=(1+z)^{n-d}Q(z),\qquad Q(z)=\sum_{k=0}^d q_k z^k\in\mathbb Z[z]. $$

Point transitivity makes $kh_k/n$ integral. Pair transitivity also makes
$k(k-1)h_k/[n(n-1)]$ integral. Enumerate counts between zero and $\binom nk$
in steps given by the least common multiple of the reduced denominators of
the applicable factors. Fix $h_0=0$ and $h_1=n$. A prefix determines the
corresponding $q_k$ one at a time by subtracting the contributions of earlier
coefficients. The same procedure on the reversed counts recovers the suffix,
since the binomial factor is reciprocal and complementation preserves the
incidence conditions. Split the $d+1$ coefficients into disjoint halves and
join only pairs with $0\le Q(1)\le 2^d$, a consequence of $0\le\sum h_k\le2^n$.
Re-expand each match and check every count.

## Invert the sign transform

Let $W_j$ be the sum of the integer coefficients at level $j$ of the scaled
sign function $2^{d-1}(1-2f)$ in the [Fourier argument](README.md#integral-fourier-energy).
Summing a sign monomial over inputs weighted by $z^{|x|}$ gives
$(1-z)^j(1+z)^{n-j}$. Cancel the binomial factor to obtain

$$2^{d-1}((1+z)^d-2Q(z))=\sum_j W_j(1-z)^j(1+z)^{d-j}.$$

Every coefficient of degree $k$ in a basis polynomial on the right has
magnitude at most $\binom dk$. Thus $\sum_j |W_j|\le4^{d-1}$ implies
$|\binom dk-2q_k|\le2^{d-1}\binom dk$. This bounds each half before joining.
Substitute $z=(1-t)/(1+t)$ and clear denominators to recover

$$2\sum_j W_jt^j=\sum_k\left(\binom dk-2q_k\right)(1-t)^k(1+t)^{d-k}.$$

For the infinite tails the checker constructs integer weights on the stated
nodes plus layer one. It verifies zero moments through degree $d$ and a
strictly positive lower bound for the weighted sum of any admissible layer
means. The two conditions contradict each other. The finite search includes
the six-bit positive control. Among the dimensions threatening the bound,
pair symmetry leaves only $(31,8)$, with 2,945 accepted triples and all
31 inputs of weight 30 accepted. The [group argument](README.md#why-the-last-profile-cannot-occur)
is still needed.

## Additional pruning under point symmetry

At level $j$ there are $m=\binom nj$ integer coefficients. Write
$|W_j|=mq+r$ with $0\le r<m$. If two entries differ by at least two,
moving a unit from the larger to the smaller reduces the sum of squares
at fixed sum. After a possible global sign change the minimum is therefore
$mq^2+(2q+1)r$. Sum these minima over levels and reject totals above
$4^{d-1}$. This also charges the constant level its exact square.

With point incidences alone, this leaves two profiles at $(19,6)$, 132 at
$(24,7)$ and four at $(25,7)$. The remaining tested dimensions through
degree seven give zero. These are local arithmetic checks, with no claim
of priority or independent-owner acceptance.
