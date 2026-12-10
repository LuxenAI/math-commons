# Screening weighted block compositions for C37

<!-- digest -->
Local exclusion with an integer replay. For budgets 5 through 10, no fully
sensitive outer gate on at most **thirteen** inputs using the score table below
beats $D^{\log_3 6}$. The [degree-five reduction](../c37-block/README.md) and
[degree-six energy bound](../c37-block/degree6.md) finish the three lists that
survive the [integer cuts](check.py). [Details](#what-survives).
This does not resolve the [unrestricted problem](../../../bank/open/degree-sensitivity-c37.json).
<!-- /digest -->

The [December 7 screen](../degree-sensitivity-kushilevitz.md) proposed trying
ten inputs at budgets six through nine. The [degree-seven, sensitivity-22
example](https://github.com/rexmhall09/c37-degree7-sensitivity22/tree/6070897d9b8739a89e46ca8afd0918341d279a6d)
uses precisely this kind of construction. We test the whole class below,
without requiring symmetry of the outer gate.

| Block degree $w$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Allowed sensitivity credit $s_w$ | 1 | 3 | 6 | 9 | 13 | 18 | 22 |

The credits specify the **library**, not upper bounds on all Boolean functions.
For a multiset of weights require $g(0)=0$, $g(e_i)=1$ and Boolean output.
Each monomial of $g$ must have total weight at most $D$. The score is the sum
of the credits. For disjoint normalized blocks with these degrees and
sensitivities at zero, the score is the sensitivity there. Weighted degree
equals the actual composite degree when weights are exact. A monomial with
maximal weight contributes a product of top terms on exactly its active blocks.
No distinct outer monomial can cancel it because blocks are disjoint, nonconstant
and have zero constant term. Apply the test at the actual degree. The theorem
does not cover overlapping blocks, larger credits or arbitrary functions.

## How a cut works

Group inputs of equal weight in descending weight order. Let $t_i$ be the
number of active inputs in class $i$. Average the value of $g$ over all inputs
with those counts. The result lies in $[0,1]$ and is

$$p(t)=\sum_i t_i+\sum_{a} c_a \prod_i \binom{t_i}{a_i},$$

where $|a|\ge2$ and $w\cdot a\le D$ using the distinct class weights.
Each $c_a$ is the mean coefficient of monomials of type $a$, hence
$|c_a|\le2^{|a|-1}$ by the alternating Boolean Möbius sum.
For signed integers $v_t$, form $M_a=\sum_t v_t\prod_i\binom{t_i}{a_i}$.
Every feasible table therefore satisfies

$$ \sum_t (v_t |t|-\max(v_t,0))\le \sum_a 2^{|a|-1}|M_a|.$$

Each of the 344 rows of [cuts.json](cuts.json) violates this inequality strictly.
The keys give the degree budget and the descending weight string. Inner keys
encode $t$ in single hexadecimal digits per class. For discovery we minimized
the worst violation of $0\le p\le1$ by linear programming and cleared or
rounded the signed dual multipliers. The replay checks the integer inequality
directly, including any rounding residual. No solver status is trusted.

## Exhausting the multisets

* A pair with weights summing above $D$ is impossible. Its coefficient
  $g(e_i+e_j)-2$ cannot vanish.
* An excluded weight list excludes any longer list dominating it coordinatewise
  after descending sort. Fix extra inputs to zero and lower retained weights.
  Both operations preserve feasibility.
* If the five lightest among the ten heaviest weigh more than $D$ together,
  restricting to these ten gives an ordinary degree-four gate on ten bits.
  The following argument recalls the known obstruction, credited on the
  [C37 page](https://teorth.github.io/optimizationproblems/constants/37a.html)
  to Koshta. We follow the [difference approach](https://github.com/exusiaiwei/degree-sensitivity-lean/blob/f7a8c3809d42ae46e320923751cfc1deb499f9f9/DegreeSensitivity/Deg4Sharp.lean).

For the last point, interpolate the layer mean at 1 from nodes $0,2,5,8,10$.
The coefficients are $(63,175,-56,25,-7)/200$. Equality to one forces layers
2 and 8 identically one, 5 and 10 zero. Interpolation gives mean $7/12$ at
3, hence 70 accepted triples. Swap two coordinates by subtracting restrictions
10 and 01, then average on the eight other bits. This polynomial of degree
at most three vanishes at 0, 1, 4 and 7, hence at 2. All points thus belong
to the same number of accepted triples. Apply two disjoint swaps successively.
The mean on the six other bits has degree at most two and vanishes at 0, 3
and 6, hence at 1. Thus for pair codegrees $d_{ij}$,
$d_{ik}-d_{jk}=d_{il}-d_{jl}$ for distinct $i,j,k,l$. Contributions of
triples meeting three of these four indices cancel. Sum over $k\ne i,j$.
Equal point degrees force this common difference to vanish. All codegrees
would be $210/45$, impossible.

## What survives

Run `python3 -I -B check.py` in this directory. It visits **every** multiset
of 2 to 13 inputs with sufficient credit before applying any exclusions.
One input is insufficient at its actual weight. For the thresholds the replay
uses $3^{163}<6^{100}$ and integer powers, with $9^{\log_3 6}=36$ exactly.

| $D$ | Score tested from | Multisets | Cuts | Left by this check |
|---|---:|---:|---:|---|
| 5 | 14 | 77,453 | 9 | $(2,1^{11}),(2,1^{12})$ |
| 6 | 19 | 77,372 | 16 | $(2^3,1^{10})$ |
| 7 | 24 | 77,230 | 31 | none |
| 8 | 30 | 76,933 | 56 | none |
| 9 | 37 | 76,344 | 87 | none |
| 10 | 43 | 75,573 | 145 | none |

Superscripts denote multiplicities. Surviving a relaxation does not imply
existence. The [NAE reduction](../c37-block/README.md) excludes both lists in the first
row. It also excludes every longer list at degree five containing any weight
of at least two, by restriction and domination of $(2,1^{11})$. The all-unit
list on fourteen inputs remains open. The [energy certificate](../c37-block/degree6.md)
excludes the sole degree-six survivor by forcing energy at least 1102 where
only 1024 is available. A next test at fourteen inputs is $(3,1^{13})$ at
degree six. Its score is 19, so the new [twenty-bit obstruction](../c37-block/n20/README.md)
does not decide it.

Recheck prior work before claiming novelty. The
December 9 search covered the C37 register, public degree–sensitivity
repositories and web queries for weighted degree, composition and Kushilevitz.
It did not establish priority.
