# How close can a length-50 pair come?

<!-- digest -->
**At length 50 the smallest positive peak error is 3. With just the midpoint correct, the smallest positive total squared error is 36.** Four shifts miss by magnitude three, and all other shifts are exact. Any one of the 12 antipodal lag classes can contain all four errors. This conclusion needs only a short proof and [four directly testable witnesses](check.py). A separate [lift calculation](lift50.cpp) excludes zero error above every parent in Blackthorn's published stream. Extending that exclusion to *all* length-50 pairs relies on coverage of the stream.
<!-- /digest -->

The [symmetry obstruction](symmetry27.md) further restricts the only smaller possible positive energy, 27. After folding each word in half, at least one folded row must have trivial affine symmetry.

## A gap for every admissible length

Let $n=3h-1$, $\omega^2+\omega+1=0$ and $E=\mathbb Z[\omega]$.
Both rows $A,B$ have entries $1,\omega,\omega^2$ with counts $(h-1,h,h)$, so each sums to $-1$. This normalization loses no exact pair. Summing the desired correlations gives $|\sum A|^2+|\sum B|^2=2$. Neither sum can vanish since $3\nmid n$. Thus each is a unit in $E$, necessarily a negative cube root by the length modulo three. Multiplying rows separately by cube roots gives the stated counts.

Write $P_A(t)=\sum_j A_j\overline{A_{j+t}}$ with cyclic subscripts. Set $R_0=0$ and, for $t\ne0$, set

$$
R_t=P_A(t)+P_B(t)+2,\qquad D=\sum_{t\ne0}|R_t|^2.
$$

**Claim.** Every positive $D$ is at least 27. If the midpoint is exact, or if $n$ is odd, every positive $D$ is at least 36. Equality at 36 requires exactly four nonzero discrepancies, each three times a unit of $E$.

* Every $R_t$ belongs to $3E$. This is the permutation congruence in [Blackthorn's census](https://doi.org/10.5281/zenodo.24992746), in the length-50 proof. Indeed $\epsilon=\omega-1$ satisfies $\epsilon^2=-3\omega$, so modulo $3E$ each term $\omega^{a_j-a_{j+t}}$ is $1+(a_j-a_{j+t})\epsilon$. The linear terms cancel and $2n+2$ is divisible by three.
* We have $R_{-t}=\overline{R_t}$ and $\sum_t R_t=0$ by the two row sums.
* Each nonzero term costs at least 9. A single nonzero discrepancy cannot sum to zero. If there are two, they must be a conjugate pair since there is at most one nonzero self-inverse index. Their real parts vanish, so each belongs to $3(1+2\omega)\mathbb Z$ and costs at least 27.
* Three nonzero terms require a midpoint and an opposite pair of indices. The only possible total below 36 is then 27. At 27 the only shape is
  $R_{n/2}=3\sigma$, $R_t=3\sigma\omega$, $R_{-t}=3\sigma\omega^2$ up to interchanging $t,-t$, with $\sigma=\pm1$. This follows by listing the six units of $E$. Three nonzero terms cannot give 36 since the norm $x^2-xy+y^2$ never takes the value 2 modulo 3.
* Four or more terms cost at least 36. At equality there are four terms of norm 9.

The midpoint condition matters. At length eight the words `20221011` and `01221210` give $D=27$. Each *unordered* unequal antipodal pair contributes $-1$ to the midpoint correlation, so an even number of directed comparisons does not imply even error.

## Attainment at length 50

Here the target difference histogram is $(32,34,34)$. Write
$L_s=\{s,25-s,25+s,50-s\}$ for $1\le s\le12$. An exact width-25 fold means $R_{t+25}=-R_t$ for all $t$, including $t=0$.

The first two pairs in [check.py](check.py) give $D=36$ and have an exact width-25 fold. All errors lie in $L_3$ or $L_5$ respectively. Multiplication of indices by a common unit modulo 50 permutes lags. The units act transitively on the classes with $5\nmid s$ and on those with $5\mid s$, since they project onto all units modulo 25. Thus **any one of the twelve classes can be the sole failure**, even at the smallest positive error compatible with the correct midpoint. This also proves that the smallest positive value of $\max_t |R_t|$ is three, even without requiring that midpoint.

The third and fourth pairs have an exact fold and $R_t\in2E$ at every lag. Under these conditions each nonzero error belongs to $6E$ and comes in a full class of four, so $D\ge144$ when positive. They attain 144 on the two orbits. These are exact equalities at every other class, stronger than the congruences used below.

**Remaining boundary.** With normalized contents but no midpoint condition, the least positive total squared error at length 50 is either 27 or 36. The 27 case falls outside the exact width-25 stream. Excluding zero error for unrestricted pairs is a separate census question.

## An alternative arithmetic obstruction on the published parents

[Blackthorn, *A census of cyclic ternary Legendre pairs through length 50 and at length 56*](https://doi.org/10.5281/zenodo.24992746) supplies the width-25 parents and the parity reduction. His length-50 proof tests native moduli two, four and eight. Here we use parity followed by **modulo nine**, asking which individual lag classes are necessary. In both tests a congruence applies to both integer coordinates in the basis $1,\omega$.

For each row arrange the clock by $j\bmod25$ and parity. Let $S_j$ be the sum of the even and odd letters above $j$, and let $H_j$ be their difference (even minus odd) divided by $\omega-\omega^2$. Equal letters give $(S,H)=(2c,0)$. Unequal letters with missing cube root $c$ give $(-c,\pm c)$. The sign is free. For the pair, the peak of the exact $S$ fold is $100-2=98$, forcing 34 unlike columns among the 50. Each row has unlike columns because it has odd letter counts. Shift each row independently by 25 to anchor one sign, leaving 32 signs.

For $1\le s\le12$, let $e$ be the even lift of $s$ and $o$ the odd lift modulo 50. Expanding the correlation of the two $H$ rows gives

$$
3(P_{H_A}(s)+P_{H_B}(s)) = R_e-R_o = 2R_e.
$$

For each row, only edges from $j$ to $j+s$ with both columns unlike contribute. Bin them by the difference of the missing exponents modulo three. Write $b_c$ for the number of edges in bin $c$ across both rows, and $z_c$ for the number in that bin with opposite endpoint signs. The two coefficients of the pooled $H$ correlation are

$$
U_c=b_c-b_2-2(z_c-z_2),\qquad c=0,1.
$$

Hence $R_e\in2E$ exactly when both $U_c$ vanish modulo four. Equivalently, $z_c+z_2\equiv(b_c-b_2)/2\pmod2$. Each crossing is an XOR of two sign bits, so these are 24 linear equations over the binary field. On their solution space, $R_e\in9E$ exactly when both $U_c$ vanish modulo three. Negation and conjugation cover all four lags in $L_s$.

[The replay](lift50.cpp) checks each row inventory and the folded equations, performs binary elimination, then traverses the affine solutions by Gray code. If two different classes fail modulo nine, no one-class omission can help and this orientation can be discarded.

| Check on the supplied aligned records | Count |
|---|---:|
| Width-25 parents | 1,641,451 |
| Inconsistent parity systems | 3,970 |
| Affine dimensions 8, 9 and 10 | 1,633,200 / 4,273 / 8 |
| Anchored orientations passing parity | 420,295,168 |
| Also passing modulo nine in all 12 classes | 0 |
| Passing when omitting class $s$, in order from 1 to 12 | 3, 5, 5, 2, 1, 4, 6, 5, 2, 4, 3, 6 |

These last counts refer to the supplied anchor conventions. They need not be invariant under decimation. The four witnesses above establish sharpness without trusting any file in the census. This replay checks all supplied parents and **does not regenerate them**. Using the zero count to prove unrestricted nonexistence requires Blackthorn's coverage argument and computation. No priority claim is made.

## Replay

From this directory, the first command needs only Python 3.8 or newer. For the second, download `cyclic-ternary-census-supplement.zip` from [Zenodo](https://doi.org/10.5281/zenodo.24992746) and supply its local path. The driver checks the SHA-256 of the 17-byte record stream before building the local C++17 checker with Clang or GCC. It runs no code from the ZIP.

```sh
python3 -IB check.py
python3 -IB check.py --supplement /path/to/cyclic-ternary-census-supplement.zip
```
