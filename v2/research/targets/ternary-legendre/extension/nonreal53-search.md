# Constructive length-53 search with nonreal rows

<!-- digest -->
Independent balanced swaps give a length-53 pair of full squared Eisenstein error **324**, down from the 360 reference. Its two rows have nonreal autocorrelation at 44 and 46 shifts, and their minimum affine and color-permutation distance is 14. A more constrained pair reaches **216** with an exactly real combined autocorrelation. A third pair satisfies the exact modular norm condition for the sharp 13-term multiplier and has error 1,404. These are attained errors from bounded searches. The exact results below exclude a single transposition from a reversed copy and one explicitly described family of 71,890 geometries. Unrestricted existence at 53 remains open.
<!-- /digest -->

## Words and error certificates

The strings run from position 0 through 52. Each row contains 17 zeros, 18 ones and 18 twos. Write $N_d(s)$ for the count of digit differences $w_{j+s}-w_j=d\bmod3$ across both rows. The target is $(34,36,36)$ at every nonzero shift. Let $C_w(s)=\sum_j\omega^{w_{j+s}-w_j}$, with $\omega$ a primitive cube root. All error figures use
$$ E=\sum_{s=1}^{52}|C_X(s)+C_Y(s)+2|^2. $$
The distance column minimizes Hamming distance between the two rows over all 2,756 affine maps of their positions and all six symbol permutations.

| Search | $E$ | Nonreal lags in $X,Y$ | Nonreal lags in the sum | Affine distance | Nonzero lags failing the modular digit norm |
|---|---:|---:|---:|---:|---:|
| Independent random starts | 360 | 40, 38 | 26 | 20 | 34 |
| Independent swaps after a structured start | 324 | 44, 46 | 20 | 14 | 30 |
| Structured start | 216 | 36, 36 | 0 | 8 | 24 |
| Fixed 13-term multiplier | 1,404 | 36, 40 | 38 | 20 | 0 |

```text
Independent random starts
X  21112100220021100012022220121110220010022021121020111
Y  11022210001201010200101210010211212122022122001220121

Independent swaps after a structured start
X  01221002112111221000201220010121020001212112112002022
Y  02112001121212122000201210000221020002221121211001211

Structured start
X  00121110211122102200101020220201010021022221120121120
Y  00212220122211201200101010220101010022011112210212210

Fixed 13-term multiplier
X  22101220000122010101220221102122121221002101111002001
Y  02201111120120022022210200012210020120022101112111102
```

| Directed count triple | Independent | Independent swaps after start | Structured | Multiplier |
|---|---:|---:|---:|---:|
| (28,36,42), (28,42,36) | 0 | 0 | 0 | 1 each |
| (31,33,42), (31,42,33) | 0 | 0 | 0 | 2 each |
| (31,36,39), (31,39,36) | 0 | 0 | 0 | 4 each |
| (32,37,37) | 4 | 4 | 12 | 0 |
| (33,35,38), (33,38,35) | 7 each | 8 each | 0 | 0 |
| (34,33,39), (34,39,33) | 1 each | 0 | 0 | 4 each |
| (34,36,36) | 16 | 20 | 28 | 14 |
| (35,34,37), (35,37,34) | 5 each | 1 each | 0 | 0 |
| (36,35,35) | 6 | 8 | 12 | 0 |
| (37,33,36), (37,36,33) | 0 | 1 each | 0 | 8 each |

Thus the 324 witness has 20 zero residuals, 30 squared residuals of 9 and two of 27. The 216 witness has 28 zero residuals and 24 squared residuals of 9. At length 17 the same scorer gives error zero on the known pair with directed counts $(10,12,12)$ at all 16 nonzero shifts. Swapping positions 0 and 1 in its first row and 0 and 2 in the second raises the error to 450. The routine that allows one independent swap in each row recovers the original exact pair. [Length-17 control](unrestricted53.py)

## Search spaces

The unrestricted annealer independently initializes two shuffled balanced words and proposes a transposition of two unlike digits in one row. These moves connect the entire space of balanced pairs. The other row's autocorrelation stays cached. At each of the first 26 shifts let $g=N_0-34$ and $k=(N_1-N_2)/3$. The integer objective is $E/18=\sum (g^2+3k^2)/4$. The identity follows by writing the complex residual in real and imaginary parts and pairing opposite shifts. The recorded 128 independent restarts proposed 32,000,000 swaps and accepted 2,200,651. An additional 288,000,000 proposals from independent starts tied 360. The [earlier 360 witness](real53-distance.md) has individually real rows.

To generate starts having exactly cancelling imaginary parts, construct words $X,Z$ and put $Y_j=Z_{-j}$. Their common zero set is $C$, consisting of zero and eight pairs $\{j,-j\}$. On $k$ other such pairs set $(X,Z)=(1,2)$, and on another $k$ set $(X,Z)=(2,1)$. On the remaining positions give both rows identical digits, using the counts required for balance. The annealer moves complete pairs of positions or exchanges two free digits. It tried $k=1,\ldots,7$ over 1,000 starts with 170,000 proposal draws each. The structured part reached 216. For each of the 139 starts reaching $E\le432$, the search also tried every independent choice of at most one swap in each row. There are $937^2$ choices per start. The best resulting pair whose combined autocorrelation has a nonzero imaginary part attained 324.

The exact limitation of these starts can be seen in characteristic two. Reduce the physical cube roots to $\mathbb F_4$ and let $\dagger$ denote conjugate reversal. Put $D=Y+X^\dagger$. It is the binary indicator of the reflected positions at which $X,Z$ agree on a nonzero digit. This set is symmetric and is a proper nonempty subset in the searched range. The order of 2 modulo 53 is 52, so such a binary polynomial is nonzero at every primitive 53rd root. A true pair would satisfy $YY^\dagger=XX^\dagger$ in characteristic two. Substitution gives $D(Y+X)=0$, hence $Y=X+cJ$ for some field constant $c$, where $J$ is the all-ones polynomial. If $c\ne0$, one of the three colors of $X$ would give a zero coordinate in $Y$. Thus $Y=X$, incompatible with any nonreal row in a true pair. The independent swaps after a start can change this algebraic relation.

The multiplier search instead enforces $Y=\pm hX$ in the **digit** ring over $\mathbb F_3$, using the [sharp weight-13 multiplier](short-filters53.md#sharp-single-filter-minimum). Every proposal swaps two digits in $X$ and updates $Y$ by the corresponding signed difference of translates of $h$. A composition penalty guides the search back to balanced $Y$, and every retained word pair has the prescribed composition. The two signs alternate over 180 starts and 36,000,000 proposals. The displayed witness uses the negative sign. Its modular digit norm $xx^*+yy^*$ vanishes at every coefficient, while the exact target triple occurs at 14 of the 52 nonzero shifts. The observed error 1,404 is an upper bound on the minimum within this multiplier orbit.

## A reversed copy with one transposition

Let $X$ use all three colors at an odd prime period $p$. Obtain $Z$ by transposing two unlike digits of $X$, and let $Y_j=Z_{-j}$. Then some shift of $(X,Y)$ has nonzero combined imaginary autocorrelation. In particular the pair cannot be a ternary Legendre pair.

Translate positions and relabel both words so the transposed digits are 0 at position 0 and 1 at $d\ne0$. Any common relabeling of three symbols preserves or negates the imaginary part. Let $C$ be the position indicator of digit 2 and $K_w(s)=(N_{1,w}(s)-N_{2,w}(s))/3$. The change is
$$
 K_Z(s)-K_X(s)=C(s)-C(-s)-C(d+s)+C(d-s).
$$
Indeed changing a 0 to a 1 contributes $C(j+s)-C(j-s)$ at position $j$ after combining its two incident edges. A 1-to-0 change contributes the opposite expression. The common edge between the two changed positions gives the same net contribution under the two individual updates, since the oriented difference on digits 0 and 1 is their ordinary integer difference. Put $F(s)=C(s)+C(d-s)$. The right-hand side is $F(s)-F(d+s)$. If it vanishes for all shifts then $F$ is constant, since $d$ generates the cyclic group. Summing gives $p\mid 2|C|$, impossible for a nonempty proper color class. Reversing $Z$ negates its imaginary correlation. This proves the assertion. The Python control checks the identity for 380 labeled period-five transpositions.

## Finite exclusion for eight asymmetric triples

There is a second way to cancel the imaginary parts that allows an asymmetric common color. It also gives a small exhaustive test. Take $H=\{0,1,t\}$ for $t\in\{3,4,5,6,7,8,11,12\}$, the eight non-arithmetic-progression affine classes of triples modulo 53. For any $i\in\{1,\ldots,26\}$ form the block $(H+i)\cup(H-i)$ when it has size six. Choose five pairwise disjoint blocks. Give three blocks the common digit 2, one block the ordered digits $(1,0)$ in $(X,Z)$ and the last block $(0,1)$. On the remaining 23 positions give $X,Z$ identical digits 0 or 1, and put $Y_j=Z_{-j}$. Interchanging the two unequal blocks exchanges $X,Z$, which preserves the target after common reversal and row exchange.

For arbitrary shared digit-2 indicator $C$ and signed difference $D=1_{Z=1}-1_{X=1}$, the edge calculation above gives $K_X=K_Z$ whenever $CD^*=DC^*$ in the integer cyclic ring. Here $C=HC_0$ and $D=HD_0$ with $C_0,D_0$ symmetric, interpreting the indicators as polynomials. This proves real combined autocorrelation for every free filling. At shifts $1,\ldots,26$ put
$$ q_s=\frac{M_X(s)+M_Z(s)-34}{2}, $$
where $M$ counts matching digits. These are integers since real combined autocorrelation gives $N_1=N_2$. An exact solution requires every $q_s$ even. Each parity $q_s\bmod2$ is an affine linear function of the 23 free binary digits. A comparison between two free positions occurs once per row. After division by two its contribution is $1-a-b+2ab$ for binary digits $a,b$, which is linear modulo two. Comparisons with at most one free endpoint contribute no mixed term. Equivalently, every mixed finite difference of the integer $q_s$ is even.

The checker evaluates the all-zero filling and each of the 23 one-bit changes, then solves the 26 parity equations by binary elimination. In every geometry it also plants a filled word and recovers a preimage of its parity vector as a positive control. There were **no consistent geometries**, even before requiring 12 free ones for the composition.

| $t$ | 3 | 4 | 5 | 6 | 7 | 8 | 11 | 12 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Geometries | 4,620 | 9,880 | 9,840 | 9,480 | 9,410 | 9,310 | 9,860 | 9,490 | 71,890 |

## Replay

The [C++ search](nonreal53-search.cpp) uses one thread. The [independent Python checker](nonreal53-search.py) recomputes the directed differences at each shift, the minimum distance over all affine and symbol maps, and the modular test using ordinary digit arithmetic. The optional `--lags` argument prints each shift separately. Search probabilities use floating-point exponentials. The witness checks, parity equations and bounds use integer arithmetic.

```sh
D=$(mktemp -d)
c++ -O3 -std=c++17 nonreal53-search.cpp -o "$D/search"
"$D/search" control
"$D/search" free
"$D/search" structured
"$D/search" modular
"$D/search" triple
python3 -IB nonreal53-search.py
```
