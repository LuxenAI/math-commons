# A lower bound on color runs in any ternary Legendre pair

Pick any one color in each word of a cyclic ternary Legendre pair of length \(n=3h-1\). Read both words with the same stride \(t\), where \(t\) and \(2t\) are nonzero modulo \(n\). Let \(a\) be the total number of sites of the two chosen colors. Let \(R(t)\) count all exits from those colors in the two words, including wraparound. When the stride generates the cycle this is exactly the combined number of runs. Then
\[
 R(t)\ \ge\ \left\lceil\frac{a+2}{3}\right\rceil
 \ \ge\ \left\lceil\frac{2(n+1)}9\right\rceil .
\]

| Length | Both chosen colors deficient | Exactly one deficient | Neither deficient |
|---:|---:|---:|---:|
| 53 | 12 | 13 | 13 |
| 59 | 14 | 14 | 14 |

The [equality calculation](run-equality.md) excludes the entry 12 at 53, raising the bound to **13 for all color choices** there. At 59 the [completed zero-slack search](run-equality59.md) raises the last column to **15 for two size-20 colors**. The signed window count also gives a winding-dependent refinement at both periods.

For example, a four-run color in a period-59 word forces **each** color in its mate to have at least ten runs in that same stride. At 53 the mate now needs at least nine runs for every choice of colors. Every individual color also has at least four runs at both primes by a [separate exact enumeration](winding-construction.md#complete-single-color-check-up-to-four-runs).

## Counting triples

Identify the letters with \(1,\omega,\omega^2\), where \(\omega^2+\omega+1=0\). The defining nonzero-shift correlation is \(-2\). Summing shifts gives squared absolute row sums adding to \(2\). Each is a positive integer because a zero row sum requires three equal color counts and \(3\nmid n\). They therefore both equal one. The six Eisenstein units and \(n=3h-1\) give the counts \(h-1,h,h\) in each row. Equivalently, write the row sum as \((s_0-s_2)+(s_1-s_2)\omega\) and solve the norm-one equation. At any nonzero shift the total number of matches is \(2h-2\), as the two other cyclic differences have equal counts and exceed the match count by two. These are the defining correlation conditions of [Kotsireas, Liu and Winterhof](https://arxiv.org/pdf/2611.31067v1#page=13).

For a single row and chosen color \(c\), write \(s\) for its size, \(r\) for its exits, \(e_1,e_2\) for the row's matches at \(t,2t\), and \(m\) for its adjacent matches in either of the other colors. Then \(e_1=s-r+m\). Let \(b(u,v)\) be one when exactly one of \(u,v\) is \(c\). Assign each triple \(u,v,w\) at spacing \(t\) the integer
\[
 L=b(u,v)+b(v,w)+[u=w]+[u=v\ne c]+[v=w\ne c]-1 .
\]
This is nonnegative. A triple crossing a boundary supplies at least one through its first two terms. A triple entirely in \(c\) has equal endpoints. A triple entirely outside \(c\) uses only two letters, so at least two of its positions agree.

Summing \(L\) over all \(n\) windows counts each boundary edge twice. There are \(r\) entries and \(r\) exits, even when the stride has several cycles. Each adjacent match outside \(c\) is counted twice and each endpoint match once. Thus the sum is
\[
 4r+e_2+2m-n=6r+2e_1+e_2-n-2s.
\]
For the two rows together write \(E_t=e_1(X)+e_1(Y)\) and similarly for \(2t\). The total slack is \(6R(t)+2E_t+E_{2t}-2n-2a\), an identity for arbitrary ternary rows. In a Legendre pair \(E_t=E_{2t}=2h-2\), so the exact slack is **\(6R(t)-2a-4\)**. This proves the bound using \(a\ge2(h-1)\).

## Consequences at and near equality

A window has positive slack exactly when at least one of the following occurs.

* Both adjacent edges cross a chosen-color boundary.
* All three positions have the same unchosen color.
* Exactly one endpoint is chosen and the other two positions have the same unchosen color.

For the first item, \(2r(t)-r(2t)\) counts the windows crossing twice. Indeed the two adjacent boundary indicators add to the boundary indicator for the two-step edge plus twice the indicator of two crossings. Each such window contributes at least one to \(L\). Consequently every pair also satisfies
\[
 0\le 2R(t)-R(2t)\le6R(t)-2a-4 .
\]
In particular, \(4R(t)+R(2t)\ge2a+4\).

At 53 two deficient colors attaining 12 runs have zero slack. At 59 two size-20 colors attaining 14 runs also have zero slack. In both situations each chosen-color block and each intervening gap has length at least two on a nonconstant cycle. Every gap starts and ends with two different letters and has no monochromatic triple. The number of exits in **each** row doubles when the stride doubles. For parameter choices where rounding leaves slack two or four, those values bound the number of exceptional windows in the two words combined. These conclusions hold for every alignment and require no symmetry.

## Checks and scope

The period-5 pair whose two words are \(00121\) attains the unrounded bound. Choosing color 0 in both words at stride one gives \(a=4\) and \(R=2\). The [standard-library check](run-bound.py) tests the local characterization on every ternary triple, the row identity on every word of lengths one through five at every stride, the original shift equations and the bounds on positive pairs at 5, 8, 11, 119 and 275. The optional census check covered all 155 deposited representative pairs and 43,596 combinations of eligible stride and colors, including 18 examples with zero slack. No sharpness at 53 or 59 follows from the small examples. For the census file see the [deposit audit](../census/README.md).

~~~sh
python3 -IB run-bound.py
python3 -IB run-bound.py --census /path/to/cyclic-ternary-census-orbits.tsv
~~~
