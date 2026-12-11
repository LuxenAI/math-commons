# Short signed filter relations at length 53

<!-- digest -->
Every nonzero linear dependence among shifts of the two normalized words of a length-53 ternary Legendre pair uses at least **12 terms in total**. The modular condition attains 12 in exactly **17 filter classes** up to exchanging the two filters. A relation with a single term on one side needs at least **13 terms on the other**. The 5,512 signed multipliers attaining 13 form one affine class. The census below also gives every modular filter class with up to seven terms on each side or with up to six against eight. These are finite results over the field of three elements. Existence of an unrestricted length-53 ternary Legendre pair remains open.
<!-- /digest -->

## The exact boundary

Let $x,y$ be the normalized digit polynomials, $J=1+Z+\cdots+Z^{52}$, and $z$ a primitive 53rd root over $\mathbb F_3$. A star sends $Z$ to $Z^{-1}$. The primitive values of $x,y$ are nonzero, and $y(z)/x(z)$ has norm $-1$. For a relation $Ax=By$ with nonzero filters of weights $s,t<53$, this gives
$$
 AA^*+BB^*=(s+t)J
 \qquad\text{in }\mathbb F_3[Z]/(Z^{53}-1).
$$
The diagonal coefficient is $s+t$. The primitive component vanishes, so the full polynomial must be a scalar multiple of $J$. Conversely, this identity is sufficient for the **modular** problem. Set $x=(1-Z)B$ and $y=(1-Z)A$. Both are nonzero, have augmentation zero, satisfy $Ax=By$ and have $xx^*+yy^*=0$. The [unrestricted modular reduction](unrestricted53.md#two-windows-give-a-basis) derives the necessary identity from ternary Legendre pairs.

Two ordered filter pairs are equivalent when the same nonzero dilation acts on both position sets, and each filter undergoes an independent translation and an independent overall sign. The unordered count also allows exchange. For different sizes the table places the smaller filter first. A profile key refers to all 26 off-diagonal autocorrelations modulo three, up to dilation. The first numeric column counts left-side keys with a matching right-side key.

| $s$ | $t$ | Matching profile keys | Ordered filter classes | Unordered filter classes |
|---:|---:|---:|---:|---:|
| 3 | 9 | 1 | 1 | 1 |
| 4 | 8 | 2 | 4 | 4 |
| 5 | 7 | 5 | 10 | 10 |
| 6 | 6 | 2 | 4 | 2 |
| 5 | 8 | 4 | 8 | 8 |
| 6 | 7 | 4 | 8 | 8 |
| 6 | 8 | 68 | 138 | 138 |
| 7 | 7 | 54 | 108 | 54 |

All omitted rows vanish in each of the ranges $1\le s\le t\le7$, $1\le s\le6$ against $t=8$, and $s+t\le12$. The first four rows are precisely the total-weight-12 boundary. A representative of the $(3,9)$ class has $A$ equal to $+1$ at $0,1,2$, and $B$ equal to $+1$ at $0,6,24$ and $-1$ at $12,18,22,23,48,49$. Unlisted coefficients are zero. The four ordered $(6,6)$ classes reproduce the [two earlier patterns](unrestricted53.md#signed-relations-with-arbitrary-shift-positions), each with two relative dilations.

In particular **any 11 among the 106 cyclic shifts of $x$ and $y$ are linearly independent over $\mathbb F_3$**. A one-sided relation would have a filter divisible by $\Phi_{53}=J$, requiring all 53 terms. A two-sided relation is covered by the finite table and the single-filter minimum below.

## Sharp single-filter minimum

With $y=hx$, the coefficient at the origin of $hh^*$ is the weight $w$ modulo 3, and
$$hh^*=(w+1)J-1.$$
In particular $w\equiv2\pmod3$ is impossible, since evaluating at 1 would give $h(1)^2=-1$. A minimizer has the following coefficients.

| Sign | Positions |
|---|---|
| $+1$ | $0,2,6,12,15$ |
| $-1$ | $5,13,17,24,25,40,45,50$ |

Literal cyclic multiplication gives coefficient 1 at zero and 2 at each of the 52 nonzero shifts. There are exactly 5,512 labeled filters of weight 13 and they constitute its full orbit under the 53 translations, 52 dilations and two signs. The next nonzero count is 159,848 at weight 15.

For the lower bound, $3$ has order 52 modulo 53. At $z$ the field is $K=\mathbb F_{3^{52}}$ and the star is the $3^{26}$ power. The norm-one group is cyclic of order
$$g=3^{26}+1=106\cdot5\cdot4{,}795{,}973{,}261.$$
Write $B=4{,}795{,}973{,}261$. The order of 3 modulo $B$ is 52. The quadratic character $\chi$ with zero at 0 has primitive norm $-1$, so its translates by the full norm-one group give every primitive ratio. In the cyclic ring each ratio has three lifts, obtained by adding the constants $0,J,-J$. Their weights are $53$ minus each of the three digit populations of any one lift. Thus all three are checked by two population counts. The [norm-coset census](hopping-constant.md#one-primitive-field-at-17-29-and-53) supplies the underlying cyclic-ring arithmetic.

Signs and shifts account for the cyclic subgroup of order 106. The remaining coprime factors have prime orders $5,B$. The program constructs elements $a,b$ of these exact orders and takes $\chi a^i b^j$ for $0\le i<5$. Decimation by 3 takes $(i,j)$ to $(3i,3j)$ and changes $\chi$ by an allowable sign. For $j\ne0$ the Frobenius orbit on that coordinate has order 52 and includes negation. Keep its least nonnegative exponent, with every $i$ retained there. An exponent folded into $(B/4,B/2)$ has smaller folded triple $|3j-B|$, so the search through $\lfloor B/4\rfloor$ contains every minimum. Each retained $(i,j)$ with $j\ne0$ represents $52\cdot106$ primitive ratios. At $j=0$ the program retains all five $i$, counting 106 primitive ratios at each. The distribution of the three lift weights is invariant under signs, shifts and decimation.

This enumerates $5(1+(B-1)/52)=461{,}151{,}280$ representatives and all $3g=7{,}625{,}597{,}484{,}990$ labeled signed filters with primitive norm $-1$. The sum of their weights is $106g$, since each position is nonzero in exactly two of the three lifts of a given ratio. The packaged checker also expands the entire orbit of the displayed minimizer and checks the norm by its definition.

## Support enumeration and independent checks

An ordered pair of different support points can be sent to 0 and 1 by an invertible affine map. Enumerate supports containing these anchors. For each new support, mark all its anchored images in a bitset indexed by the combinatorial rank of the remaining coordinates. Fixing the sign at the first point to $+1$ leaves $2^{t-1}$ sign patterns. Support stabilizers can duplicate signed affine classes at this intermediate step. The Python checker independently recovers the number of affine support orbits through weight 8 by Burnside’s lemma. A nonidentity translation fixes no proper nonempty subset. An affine map with dilation of order $d>1$ has one fixed point and $52/d$ cycles of length $d$, so its fixed subsets are counted by the coefficients of $(1+X)(1+X^d)^{52/d}$.

Each unordered pair of support points contributes its sign product to one lag class modulo sign. The 26 powers of two index all lag classes and a dilation rotates these indices. Record the least cyclic rotation of the two masks of coefficients 1 and 2. If the left key represents $C$, the right key must represent $(s+t)-C$. Every sign realization of every joined key is recovered. For each pair of realizations the code tries all 52 relative dilations by literal cyclic multiplication. It takes the minimum of the two translation-and-sign-normalized filters over all common dilations. This test also distinguishes relative dilations that have the same correlation profile.

| Weight | Affine support shapes examined | Sign patterns tested | Profile keys |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 |
| 2 | 1 | 2 | 2 |
| 3 | 9 | 36 | 35 |
| 4 | 113 | 904 | 872 |
| 5 | 1,048 | 16,768 | 16,587 |
| 6 | 8,380 | 268,160 | 265,726 |
| 7 | 55,980 | 3,582,720 | 3,564,508 |
| 8 | 321,888 | 41,201,664 | 74 matching |
| 9 | 26,079 | 6,676,224 | 1 matching |
| 10 | 172,537 | 88,338,944 | 0 matching |

At weight 8 every support is examined and only keys compatible with weights one through six are stored. At weights 9 and 10 the support test below screens the shapes before visiting the signs. The final column at those weights counts only keys that join a requested smaller support.

* If $s+t<12$ and $t\ge9$, the required off-diagonal coefficient is nonzero in each of the cases $(1,9),(2,9),(1,10)$. The large support alone must cover all 26 unoriented difference classes apart from the at most one contributed by the smaller support. For the weight-10 search every lag is required. At weight 9 allowing one missing lag also retains all candidates for the single-term mate.
* If $s+t=12$, the required coefficient is zero. Every lag that occurs exactly once among differences of the larger support must also occur in the smaller support. Hence at most three such lags are possible in $(3,9)$ and one in $(2,10)$. A support is tested whenever it passes either applicable filter. Adding a new position detects one new pair at a given lag if exactly one of its two neighbors occurs and two if both neighbors occur.
* The remaining $(1,11)$ case fails the evaluation-at-1 test for single multipliers. This completes the total-weight-12 range.

A separate direct difference-cover calculation also excluded weights 9 and 10 for a single multiplier. With the large support anchored at 0 and 1 there were 85,104 and 15,303,240 full covers, respectively. In a class of multiplicity one its sign product is prescribed. In a class of multiplicity two, both sign products must be the opposite of the prescribed nonzero residue. At weight 9 these sign equations were inconsistent in every case. At weight 10 they left 360 assignments up to overall sign, all eliminated by the remaining lags. The packaged profile join reproduces the same exclusions by enumerating signs.

These filter patterns also [determine the 17 distance-12 ternary self-dual codes with an order-53 automorphism](codes108.md).

## Replay

The [C++ enumerator](short-filters53.cpp) runs one thread. Its shared [ring kernel](hopping_constant.cpp) at this replay had SHA-256 `81822780a11b12b23722ab5bbc7963c35012faca01bba6080062c7f8f350dcdd`. Run from this directory.

```sh
D=$(mktemp -d)
c++ -O3 -std=c++17 short-filters53.cpp -o "$D/filters"
"$D/filters" pairs --list > "$D/pairs"
"$D/filters" norm > "$D/norm"
python3 -IB short-filters53.py --pairs "$D/pairs" --norm "$D/norm" --boundary "$D/total12.json"
```

There are 281 ordered `filter` records. Each gives the two weights, then four decimal position masks for the positive and negative coefficients of $A$, followed by those of $B$. Position $j$ is bit $j$. In row order, the ASCII records including their newlines have SHA-256 `59b67bc2cfa3587fbd38e2f60c0bc13c45f90416d42eee1a4e7abf593c5fb491`. The [Python checker](short-filters53.py) reconstructs the signed coefficients, checks all 53 cyclic correlations, independently canonicalizes each pair, verifies the exchange counts, and can export the 17 boundary representatives as signed arrays. The [deposited outputs](short-filters53-data) allow direct verification with `python3 -IB short-filters53.py --pairs short-filters53-data/pairs.txt --norm short-filters53-data/norm.txt`. The complete norm receipt has SHA-256 `2f0bc2ea98e414038243053294849ccea5b50a301eea54e8f41f4d1f6b6c9652`.
