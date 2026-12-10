# A pair-symmetry obstruction for the degree–sensitivity problem

<!-- digest -->
**Local proof candidate, 9 December 2026.** For every degree bound from 2 through 9,
a fully sensitive normalized witness beating the Kushilevitz exponent cannot have
a group transitive on unordered pairs of coordinates. A congruence already settles
the entire 24-variable, degree-seven family under this symmetry. [Replay](check.py)
leaves one layer profile, excluded below using a classification theorem.
Point transitivity alone already excludes degrees through five.
The unrestricted [C37 problem](../../../bank/open/degree-sensitivity-c37.json)
remains open in this work. No priority claim or independent acceptance.
<!-- /digest -->

## The statement

Let $f$ take Boolean values on subsets of $[n]$, with $f(\varnothing)=0$
and $f(\{i\})=1$ for all $i$. Suppose its multilinear real degree is at most
$d$, where $2\le d\le9$, and a coordinate permutation group preserving $f$
is transitive on unordered pairs. Then

$$ n\le d^{\log_3 6}. $$

Here symmetry is imposed **after** normalization, at the fully sensitive
vertex. Translating a maximally sensitive input and restricting coordinates
need not preserve an original symmetry. The statement thus excludes a search
strategy, without bounding the unrestricted exponent. It covers the proposed
$M_{24}$, $\mathrm{PSL}_2(23)$ and $\mathrm{PGL}_2(23)$ actions on 24 points
in the [earlier screen](../degree-sensitivity-kushilevitz.md). The arithmetic
uses no orbit files from the [timed-out attack](../../../runs/degree-sensitivity-c37/20261207-055536-c98f/RESULT.md).

## A short obstruction in any degree

Write $f(x)=\sum_S a_S\prod_{i\in S}x_i$. Möbius inversion gives integer
coefficients. Uniqueness makes them invariant under the same group. We only
need $n\ge 3$, where pair transitivity implies point transitivity. Indeed,
a nontrivial point orbit would give pairs with different intersection sizes
with that orbit.

For each size $k$ write $A_k$ for the coefficient sum and $B_k,C_k$ for the
sums over sets containing a specified point or pair, respectively. These
integers are independent of the chosen point or pair. Double counting gives

$$ k A_k=n B_k,\qquad (k-1)B_k=(n-1)C_k. $$

With $L_j=\mathrm{lcm}(1,\ldots,j)$, set
$R=n/\gcd(n,L_d)$ and $S=(n-1)/\gcd(n-1,L_{d-1})$.
Thus $R\mid A_k$ for $1\le k\le d$ and $S\mid B_k$ for $2\le k\le d$.
Write $u=f([n])$ and $v=f([n]\setminus\{i\})$. Since $A_0=0$ and $B_1=1$,

$$ u\equiv0\pmod R,\qquad u-v\equiv1\pmod S. $$

If $R>1$ and $S>2$, the first forces $u=0$ and the second forces $u=1$.
For example $(n,d)=(24,7)$ gives $(R,S)=(2,23)$, so no orbit enumeration
is needed for that target. The same contradiction applies to $(14,5)$,
$(19,6)$ and $(37,9)$.

**Extension to several pair orbits.** For just this obstruction, suppose
the group is transitive on points. For each unordered pair orbit $h$, let
$r_h$ be the number of its pairs incident to a given point and $C_{k,h}$
the coefficient sum for a fixed pair in that orbit. Counting from one point
gives $(k-1)B_k=\sum_h r_h C_{k,h}$. Thus the same contradiction holds with
$S=g/\gcd(g,L_{d-1})$, where $g=\gcd_h r_h$. For example on the field of
37 elements, translations and multiplication by nonzero squares give two
pair orbits of valency 18 each, distinguished by whether the difference is
a square (since $6^2=-1$ in this field). At $d=9$ this gives $R=37,S=3$.
Even this smaller group is excluded. The full layer enumeration below
uses pair transitivity.

## Finite reduction by interpolation

Let $p(k)$ be the mean of $f$ on $k$-sets. Each size-$j$ monomial averages
to $\binom{k}{j}/\binom{n}{j}$, so $p$ is a polynomial of degree at most $d$.
It has $p(0)=0$, $p(1)=1$, and values in $[0,1]$ on integer layers.
For any $d+1$ distinct integer nodes including zero in this interval of layers,
let $\ell_j$ be the Lagrange basis at node $j$. Then

$$ 1=p(1)\le\sum_{j\ne0}\max(0,\ell_j(1)). $$

For each row below, the nodes in the replay give a right-hand side strictly
below one as soon as $n$ reaches the cutoff, ruling out the whole infinite tail.
The first column of dimensions suffices because $3^{163}<6^{100}$ and
$(n_{\rm first}-1)^{100}\le d^{163}$ except at $d=3,9$, where the exact
thresholds are $6,36$.

| $d$ | First $n$ to test | Excluded from | Below cutoff after congruences |
|---|---:|---:|---|
| 2 | 4 | 4 | none |
| 3 | 7 | 7 | none |
| 4 | 10 | 11 | none |
| 5 | 14 | 16 | 15 |
| 6 | 19 | 22 | 20, 21 |
| 7 | 24 | 30 | 25, 28 |
| 8 | 30 | 39 | 30, 31, 35, 36 |
| 9 | 37 | 48 | 40, 41, 42, 43, 45 |

The accepted $k$-sets contain each fixed $i$-set equally often for
$i=0,1,2$ with $i\le k$. By counting incidences this number is
$p(k)\binom{n-i}{k-i}$. Hence $D_k p(k)$ is integral for

$$ D_k=\gcd_{0\le i\le\min(k,2)}\binom{n-i}{k-i}. $$

The replay chooses the $d+1$ smallest denominators with deterministic tie
breaking, including layers zero and one. At each remaining node it enumerates
the integer $D_k p(k)$ from zero to $D_k$. For each off-node layer $x$,
interpolation expresses $D_xp(x)$ as a rational linear form. Clearing its
denominator $m$ gives an integer form that must lie in $[0,mD_x]$ and be
divisible by $m$. The recursion bounds the contribution of each unassigned
variable by its two endpoints. It also discards any partial sum not divisible
by the gcd of $m$ and the remaining coefficients. Both tests are necessary,
so neither loses a feasible profile. The complete profiles are checked again
directly. Only the six rows below survive.

## Integral Fourier energy

For $g=1-2f$, substitute $x_i=(1-y_i)/2$ with $y_i\in\{-1,1\}$.
The coefficients $b_T$ of $2^{d-1}g$ in the resulting square-free $y$
monomials are integers since the $a_S$ are integers and $|S|\le d$.
Orthogonality under uniform signs and $g^2=1$ give

$$ \sum_{j=0}^d\left|\sum_{|T|=j}b_T\right|
\le\sum_T|b_T|\le\sum_T b_T^2=4^{d-1}. $$

These level sums need no individual coefficients. Put all $y_i=z$ in the
polynomial, giving $2^{d-1}-2^d\sum_k A_k((1-z)/2)^k$.
From the layer formula, $A_k=\binom nk\Delta^k p(0)$ by binomial inversion.

| $(n,d)$ | Sum of absolute level sums | Maximum |
|---|---:|---:|
| (15,5) | 296 | 256 |
| (21,6) | 1,312 | 1,024 |
| (31,8) | 9,552 | 16,384 |
| (36,8) | 26,672 | 16,384 |
| (42,9) | 76,352 | 65,536 |
| (45,9) | 121,696 | 65,536 |

## Why the last profile cannot occur

For $(31,8)$ the only remaining profile has **2,945 accepted triples**
and **every 30-set accepted**. A transitive group on 31 points is primitive
since 31 is prime. Its order is divisible by 31, so by Cauchy's theorem it
contains a 31-cycle. If it contains the alternating group it is transitive on
triples, impossible. Otherwise use [Gareth Jones, *Primitive permutation groups
containing a cycle*, Theorem 1.2(1), pp. 1–2](https://arxiv.org/pdf/1209.5169).
The exceptional degrees 11 and 23 do not apply.

* **Projective case.** The equation $1+q+\cdots+q^{r-1}=31$ for prime powers
  $q$ gives only $(r,q)=(3,5),(5,2)$ by checking $2\le r\le5$.
  The group contains the projective general linear group, transitive on
  collinear triples and separately on noncollinear triples by change of basis
  (on a line the projective linear group acts transitively on ordered
  triples of distinct points). The number of collinear triples is
  $\binom{31}{2}(q-1)/3$ by counting pairs on their unique lines.
  The two orbit sizes are therefore 620 and 3,875, or 155 and 4,340.
  No union has size 2,945.
* **Affine case.** The group contains the translations inside
  $\mathrm{AGL}_1(31)$. Its order is a multiple of $\binom{31}2=465$
  by pair transitivity. The stabilizer of the field origin is thus a scalar
  subgroup of order divisible by 15. Its order-five subgroup partitions the
  30 nonzero points into six cycles. Set the input at the origin to zero
  and identify the five input bits in each cycle. Modulo five, nonfixed
  monomials cancel in orbits of length five. Every surviving support is a
  union of cycles, and degree at most eight permits only one cycle per
  nonconstant monomial. On Boolean inputs the restriction is therefore
  linear modulo five with zero constant. A single active cycle shows that
  every coefficient is zero or one modulo five. Two coefficients equal to
  one would give the forbidden value two. All six cycles active give one
  by the 30-set condition, so exactly one coefficient is one. But a scalar
  of order three permutes those six cycles without a fixed cycle, since it
  does not belong to the order-five subgroup. Invariance forbids a unique
  selected cycle.

This exhausts the cases. The classification theorem is an external input to
the last step. The modular obstruction and all other degrees are independent
of it.

## How much symmetry is actually necessary?

For normalized witnesses **transitive on individual coordinates**, the same
bound holds through degree five. At degree six only $n=19$ remains above
the threshold. At degree seven only $n=24,25$ remain. These are necessary
conditions, with no assertion of realizability.

Keep the tail interpolation, discard the modular obstruction, and in the
definition of $D_k$ use only $i=0,1$ when available. Writing
$F_j=\sum_{|T|=j}b_T$, charge the unique constant coefficient its exact
energy to strengthen the filter to

$$ F_0^2+\sum_{j=1}^d |F_j|\le 4^{d-1}. $$

Each entry below counts possible layer profiles before and after this
energy test, in increasing order of $n$.

| $d$ | Range of $n$ | Before | After |
|---|---|---|---|
| 4 | 10 | 1 | 0 |
| 5 | 14–15 | 1, 1 | 0, 0 |
| 6 | 19–21 | 3, 4, 2 | 2, 0, 0 |
| 7 | 24–29 | 397, 21, 23, 6, 1, 0 | 160, 4, 0, 0, 0, 0 |

For example the only profile at $(14,5)$ has level sums
$(2,28,-28,-112,42,84)$, giving $298>256$. At $(20,6)$ the four
lower bounds are $1304,1084,1144,1402$, all above $1024$.

At $(19,6)$ both surviving profiles [force complement symmetry](n19/README.md)
on the full truth table. This leaves an even-frequency search.

## Replay and next test

Run `python3 -I -B check.py` here with Python 3.9 or newer. It checks a six-bit
degree-three positive control directly on all inputs, each tail bound, the
finite layer counts, Fourier sums, and the two data used at 31 points. It
does not mechanize Jones's theorem or the argument following it. No model
output or solver verdict is an input.

A second [weight-enumerator replay](dual.md) uses a different parameterization
and Fourier calculation. Run [its checker](dual.py) with `python3 -I -B dual.py`.
These are local cross-checks under the same GitHub owner.

The next search should break pair transitivity. For a transitive group with
two pair orbits, first apply the valency test above. Where it passes, replace
the uniform pair count by two separate incidence variables and test their
joint feasibility. The exclusions give no obstruction to an asymmetric witness.
