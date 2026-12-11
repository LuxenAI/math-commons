# Sparse seed obstruction in the two length-53 filter families

A ternary Legendre pair arising from either [six-term filter pattern](unrestricted53.md#signed-relations-with-arbitrary-shift-positions) requires **at least ten nonzero seed coefficients in every lift**. For balanced outputs from a seed with at most nine nonzero coefficients, the minimum full-lag squared Eisenstein error is 1,512 for the first pattern and 1,404 for the second. A separate enumeration excludes seeds of arbitrary weight within two digit changes of an [order-four eigenvector](#two-changes-to-an-order-four-eigenvector). All minima below refer to the indicated finite family. Existence of an unrestricted length-53 pair remains open.

## Attaining words

The strings give positions 0 through 52 from left to right. All four output words have multiplicities $(17,18,18)$ in digit order. For the first filter the seed and outputs are

```text
w  00100010000010000000000000100000000200000200200001100
X  01100212012121120022201011110200222102220211200010121
Y  22112220122221202100011001012201100121100121202102001
```

For the second filter they are

```text
w  00001000000010200000000000000200002001000020002100000
X  12002121122120102200002002110202011112221012002112101
Y  22001010012212002002110100001222212101210122112212110
```

For $d=0,1,2$, write $N_d(s)$ for the number of ordered differences $d$ at shift $s$ in the two words combined, using $X_{i+s}-X_i$ and $Y_{i+s}-Y_i$ modulo three. Here are all 52 nonzero shifts, grouped by their count triples.

| $(N_0,N_1,N_2)$ | First filter | Second filter |
|---|---:|---:|
| (31,33,42) | 1 | 0 |
| (31,36,39) | 7 | 8 |
| (31,39,36) | 7 | 8 |
| (31,42,33) | 1 | 0 |
| (34,33,39) | 6 | 4 |
| (34,36,36) | 12 | 12 |
| (34,39,33) | 6 | 4 |
| (37,30,39) | 0 | 3 |
| (37,33,36) | 5 | 5 |
| (37,36,33) | 5 | 5 |
| (37,39,30) | 0 | 3 |
| (43,30,33) | 1 | 0 |
| (43,33,30) | 1 | 0 |

Take $\omega=e^{2\pi i/3}$ and $C_X(s)=\sum_i\omega^{X_{i+s}-X_i}$. The target counts are $(34,36,36)$, so the conventional squared error is $\sum_{s=1}^{52}|C_X(s)+C_Y(s)+2|^2$. For the first witness the squared residuals $0,27,81,189$ occur $12,36,2,2$ times, summing to 1,512. For the second, $0,27,81$ occur $12,34,6$ times, summing to 1,404.

## Exact search space

Work in $\mathbb F_3[Z]/(Z^{53}-1)$ and let $\sigma_u(Z)=Z^u$. Write $A$ for either signed six-term filter and $B=\sigma_{23}A$. The table of positions and signs, in order, is

| Filter | Positions | Signs |
|---|---|---|
| First | 0, 1, 2, 3, 19, 20 | $+,-,+,+,-,-$ |
| Second | 0, 1, 2, 7, 16, 39 | $+,-,+,-,-,+$ |

The search represents $(X,Y)=(Bw,\pm Aw)$ in the digit field. On the primitive factor both filters are nonzero, so $AX=BY$ gives this parametrization for the plus orientation. Both sign orientations must be tried because negating just one row may change directed differences. Multiplying either filter by a monomial corresponds to translating a row. A common dilation permutes the tested shifts. The second allowed dilation $-23$ gives the same extremum and counts as $23$. Indeed applying $\sigma_{-23}$ to both outputs and swapping them interchanges the roles, because $23(-23)=1\bmod53$. The resulting seed is a dilation of $w$, with the same weight.

Both filters annihilate $J=1+Z+\cdots+Z^{52}$. All lifts of a primitive seed differ by a constant digit, and there is exactly one augmentation-zero lift. The search allows a sparse lift of *any* augmentation, so the bound applies whenever one of the three lifts is sparse. Equivalently, an admissible seed can have at most 43 occurrences of any one digit. Independent row color translations first normalize the deficient color to zero without affecting ordered differences.

If $w$ has weight $k\le5$, each output has at most $6k<36$ nonzero positions. For $6\le k\le9$, exactly one translate of its support has sum of positions zero modulo 53, since translation changes that sum by $kt$. The program enumerates the first $k-1$ support positions in ascending order and fills the unique last residue making the sum zero. It keeps it only when it is larger than all earlier positions. The count is $\binom{53}{k}/53$. At each support the union of the shifted support of $A$ must cover at least 36 positions, and the same must hold for $B$. Simultaneous negation lets the first seed coefficient be positive; the remaining $2^{k-1}$ sign patterns are traversed in Gray order. The two outputs must each have exactly 18 ones and 18 twos.

| Filter | $k$ | Centered supports | Both unions reach 36 | Balanced signed seeds | Minimum full squared error |
|---|---:|---:|---:|---:|---:|
| First | 6 | 433,160 | 0 | 0 | — |
| First | 7 | 2,908,360 | 9,005 | 1,352 | 2,916 |
| First | 8 | 16,723,070 | 1,892,330 | 317,443 | 1,944 |
| First | 9 | 83,615,350 | 37,493,943 | 13,533,794 | 1,512 |
| Second | 6 | 433,160 | 0 | 0 | — |
| Second | 7 | 2,908,360 | 5,238 | 1,278 | 3,078 |
| Second | 8 | 16,723,070 | 1,581,187 | 266,472 | 1,944 |
| Second | 9 | 83,615,350 | 42,479,009 | 11,618,157 | 1,404 |

For deviations $u=N_0-34$, $v=N_1-36$, the third deviation is $-u-v$. The squared residual at this shift is $3(u^2+uv+v^2)$. Opposite shifts have equal squared residual, so the bit-mask enumeration computes the full sum from 26 indices with factor six, using one global sign choice for $Y$ across all lags. Separate literal integer convolution and directed differences at all 52 shifts verify every reported minimum witness. A bounded heuristic search on denser seeds also found no exact pair.

## Two changes to an order-four eigenvector

For the first pattern, the following dense seed with two changes gives balanced words of full squared error 1,350. They are inequivalent under all 2,756 affine position maps and all six color permutations.

```text
w  00110001020221021001000000220010001001201220201020110
X  00021102122111212221201120000212100120202101012011202
Y  20210002220120201111101100212122201101022022021102110
```

Across the 52 nonzero shifts the triples (31,33,42) and (31,42,33) occur three times each, (31,36,39) and (31,39,36) five times each, (34,33,39) and (34,39,33) three times each, and (37,33,36) and (37,36,33) eight times each. The target (34,36,36) occurs 14 times. The squared residuals $0,27,81$ occur $14,32,6$ times.

To specify the family, write a seed up to a constant digit and a translation as $z+v$ with $z_{23j}=\epsilon z_j$, $\epsilon=1$ or $-1$, and $v$ of weight at most two. We may set $z_0=0$: this is forced for the negative eigenvalue, and for the positive eigenvalue a constant digit can be subtracted. The 52 nonzero positions split into thirteen orbits of length four, with representatives $2^i$ for $0\le i<13$. One ternary digit determines each orbit. For each of the $3^{13}$ choices the checker tries no change, all 53 one-position changes and $2\binom{53}{2}$ two-position changes. Global negation of $z+v$ permits the sign of the first changed digit to be positive. Every flip refers to adding a nonzero field element at that position.

Each row and eigenvalue therefore has 4,480,047,630 descriptions. Different descriptions can give the same seed. Among the descriptions with exactly two changes, the balanced counts and sharp minima over **at most** two changes were

| Filter | $\epsilon$ | Balanced descriptions with exactly two changes | Minimum full squared error |
|---|---:|---:|---:|
| First | $+1$ | 37,499,614 | 1,350 |
| First | $-1$ | 37,276,250 | 1,350 |
| Second | $+1$ | 36,665,741 | 1,404 |
| Second | $-1$ | 36,392,654 | 1,404 |

The enumeration covers every translation of the order-four action. In particular any true pair from these filters requires at least three changes to such an eigenvector, even when the seed itself is dense.

## An integral correlation identity for both filters

Choose the overall sign of $B$ to write the digit relation as $Ax=By$ modulo three. Use lower-case $x,y$ for digits and upper-case $X=\omega^x,Y=\omega^y$ coefficientwise for complex letters. In the cyclic integer group ring direct convolution gives
$$
 H=AA^*+BB^*=3(4-Z^a-Z^{-a}-Z^b-Z^{-b})
$$
with $(a,b)=(17,20)$ for the first filter and $(1,23)$ for the second. Write $*$ for reversal and coefficient conjugation. The following coefficient lists lie in $\mathbb Z[\omega]$:
$$
 U=(AX-BY)/3,\qquad V=(B^*X+A^*Y)/3.
$$
Indeed $\omega^d\equiv1-d(1-\omega)\pmod{(1-\omega)^2}$ and $((1-\omega)^2)=(3)$. Both filters have zero coefficient sum. The first digit combination vanishes by hypothesis and the second does too because $(x,y)$ is a signed instance of $(Bw,Aw)$ and $H=0\bmod3$.

Multiplying out gives $9(UU^*+VV^*)=H(XX^*+YY^*)$. The Legendre condition is $XX^*+YY^*=108-2J$, and $HJ=0$. Thus a true pair would satisfy $UU^*+VV^*=12H$. Its two integral lists have total squared length 144, combined correlation $-36$ at exactly the four lags $\pm a,\pm b$, and combined correlation zero at the other nonzero lags. Conversely $H$ is positive at every nonprincipal root because it is three times $|1-Z^a|^2+|1-Z^b|^2$ there. Hence this correlation identity determines the required nonprincipal spectrum, and the normalized compositions give the required principal value 2.

Build [the checker](sparse53-search.cpp) with `c++ -O3 -std=c++17 sparse53-search.cpp -o /tmp/sparse53`. Running `/tmp/sparse53` prints the three displayed pairs and their full histograms. Run `/tmp/sparse53 exact 1 6 9` and `/tmp/sparse53 exact 2 6 9` to reproduce the small-support table. For the order-four table run `/tmp/sparse53 eigen ROW SIGN` with rows 1 and 2 and signs `plus` and `minus`.
