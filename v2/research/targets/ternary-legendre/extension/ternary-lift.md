# Reconstructing a possible ternary mate from its deficient color

For a ternary Legendre pair at either 53 or 59, fixing one complete row and only the positions of the deficient digit of its mate leaves **at most two** signed digit words after one calculation in characteristic three. Both candidates can be recovered without enumerating sign assignments. Independently, centering the deficient classes gives a quadratic-residue obstruction on the two sets alone. It discards about 49% of all ordered centered set pairs at both lengths. At 59 the ternary norm equation also excludes all two-term signed multipliers and all but nine of the 39 three-term multiplier classes. Unrestricted existence at both periods remains open. [Exact replay](ternary-lift.py)

## The two equations on signed digits

Let $p=3h-1$ be one of the primes, and independently rotate the alphabets so that digit zero is deficient in each row. Write $x,y$ for the signed digits $0,1,-1$, and $D,E$ for their coefficientwise squares. Thus $D,E$ are the indicators of the **nonzero** digits, each of size $w=2h$. Both signed rows have sum zero. A star reverses positions. In a primitive cyclotomic component let $s=\omega-\omega^2$, so $s^2=-3$. The physical row $X$ of cube roots satisfies $2X=-3D+s x$ because $J=\sum_jZ^j$ vanishes there. The same holds for $Y$. The nonprincipal pair target is $XX^\dagger+YY^\dagger=2(p+1)$. Equating its real and imaginary parts gives
$$
 xx^*+yy^*+3(DD^*+EE^*)=8h,\qquad
 xD^*-Dx^*+yE^*-Ey^*=0.                          \tag{1}
$$
These are identities in the integer cyclotomic ring. The second equation uses the direction of the digit differences. Over the full cyclic ring the two sides of the first equation differ by a multiple of $J$. The second equation holds there unchanged since its augmentation is zero. [Normalized rows and modular norm](unrestricted53.md#two-windows-give-a-basis)

## Two modular orientations

Let $R=\mathbb F_3[Z]/(\Phi_p)$ and $L=\{a\in R:a^*=a\}$ denote its subalgebra fixed by reversal, using $N(a)=aa^*$ for the norm. For $p=53$, the order of 3 modulo $p$ is 52, so $R$ is the field $\mathbb F_{3^{52}}$ and $L=\mathbb F_{3^{26}}$. At 59 the order is 29 and $-1\notin\langle3\rangle$. Here $R$ is a product of two copies of $\mathbb F_{3^{29}}$, which may be indexed by reciprocal primitive roots so that reversal swaps the coordinates. Its fixed subalgebra is the diagonal field $L=\mathbb F_{3^{29}}$.

For any prescribed deficient set the associated $E$ is a unit of $R$. At 53 this follows from irreducibility since the coefficients are nonconstant. At 59 a zero on either primitive factor would force $EE^*$ to vanish on both, hence $EE^*=cJ$ in the full cyclic ring. Comparing the diagonal and augmentation gives $w^2=pw\bmod3$, impossible since $w(p-w)=40\cdot19\not\equiv0\bmod3$. The same unit conclusion holds for any normalized signed word $x$ at 59. Otherwise $xx^*=cJ$ with $c=40\bmod3$ and zero augmentation, a contradiction.

Fix $x$ and $E$. In $R$ compute
$$
 t=8h-N(x),\quad k=Dx^*-xD^*,\quad
 \Delta=k^2+4tN(E)\in L .
$$
For any possible mate put $u=yE^*$. By (1), $u-u^*=k$ and $N(u)=tN(E)$. Thus $(u+u^*)^2=\Delta$. Conversely, for **each** $b\in L$ with $b^2=\Delta$, the value
$$
 y=\frac{b+k}{2E^*}                                           \tag{2}
$$
has the prescribed norm and skew. Indeed $k^*=-k$, and $u=(b+k)/2$ gives $u-u^*=k$ and $uu^*=(b^2-k^2)/4=tN(E)$. This includes $\Delta=0$. Each primitive value determines exactly one cyclic digit word of augmentation zero by the Chinese remainder theorem. Reject any word with the wrong support or composition. The remaining zero, one or two words solve precisely the two equations in (1) reduced modulo three. Checking the integer directed differences of each candidate decides whether it is a mate. The square-root step occurs in a field even at 59, so two local signs cannot be chosen independently on the two primitive components.

The skew congruence is one ternary digit stronger than the elementary fact that the difference of the two oriented counts is divisible by three in any cyclic word. In fact the combined difference $N_1(s)-N_2(s)$ is $\pm3/2$ times the combined integral skew in (1), according to the lag convention. Thus the skew equation modulo three is equivalently $N_1(s)-N_2(s)=0\bmod9$ at every lag. The norm is equivalently the total agreement count modulo three at the prescribed composition.

The bound of two can occur for a genuine pair. For the length-11 word `00202111221` and the centered deficient set $\{0,3,8\}$ the two mates `02201121012` and `01202122011` each pass the exact integer equations. The replay checks every one of the 1,050 sign assignments across all 15 centered deficient sets for this first row. Exactly two survive the modular test and both are exact. This smaller example concerns the bound over periods generally. The program also recovers genuine pairs at 5 and 17 and tests arithmetic in both target fields. [Length-11 positive control](odd-two53.md) · [Length-17 control](unrestricted53.py)

At 53 the same skew equation furnishes a row invariant. With $D=x^{\circ2}$ define
$$
 \Gamma(x)=D/x-(D/x)^*.
$$
For a pair $N(y)=-N(x)\ne0$. Equation (1) gives $\Gamma(x)=\Gamma(y)$ in the anti-invariant 26-dimensional space. Cyclic translation leaves this invariant unchanged. Alphabet shifts add a scalar from $\mathbb F_3$ to $D/x$ in the primitive algebra, so also preserve it. Negating every digit negates the invariant. The norm and the new invariant together recover both ternary tests used in (2).

The bound of two also holds over the rationals for any prime period $p>3$ of this form. In $\mathbb Q(\zeta_p)$ replace $t$ by $8h-3N(D)-3N(E)-N(x)$ and leave $k$ unchanged. A nonconstant binary $E$ is nonzero at $\zeta_p$. The same calculation makes the exact discriminant a square in $\mathbb Q(\zeta_p+\zeta_p^{-1})$, and each root specifies one primitive candidate. Augmentation zero gives a unique rational cyclic coefficient list. The characteristic-three version at 53 and 59 recovers signed digits immediately, since $0,1,-1$ have distinct residues.

## The second real ternary digit

For a single row set $B_x=N(x)+3N(D)-4h$ in the primitive algebra modulo nine. It is fixed by reversal, and (1) gives $B_x+B_y=0$. Write $q=3^{(p-1)/2}$. If $B_x\bmod3$ is nonzero, define
$$
 F_x=\frac{B_x^{q-1}-1}{3}\pmod3 .
$$
The numerator reduces to zero, because its base is a unit of the real primitive field. Division means taking the next ternary digit in the free cyclotomic algebra modulo nine. Then $F_x=F_y$ for a pair since $q-1$ is even. Conversely, if the first residues are opposite and $F_x=F_y$, write $B_y/(-B_x)=1+3v\bmod9$. Raising this ratio to $q-1$ gives $1+3(q-1)v$ modulo nine. Since $q-1$ is a unit modulo three, it follows that $v=0$. These criteria are **equivalent to the norm equation through modulus nine**. This index can be computed once per row when testing many candidate partners.

At 53 all normalized rows are units in this computation, since $4h=72=0\bmod3$ and $x$ is nonzero on the primitive field. At 59 the exceptional case is $N(x)=2\bmod3$ at the primitive factors. Both first residues then vanish and the second-digit test is $(B_x/3)+(B_y/3)=0\bmod3$. The replay exercises this branch with a normalized length-59 row whose second digit has 24 coefficients equal to 1 and 18 equal to 2 in the augmentation-zero representation. For a normalized word with $M_x(s)$ agreements at lag $s$, the full cyclic coefficient of $N(x)+3N(D)$ is $2M_x(s)-2p+4w$. Consequently the real next-digit test is equivalent to requiring $M_x(s)+M_y(s)=2(h-1)\bmod9$ at all nonzero shifts. The coefficient of the full error at lag zero is fixed and recovers the multiple of $J$ lost on passing to the primitive component.

A complete small control shows the skew and real tests can fail independently. At length 17 take the fixed digit slope `02212111221112122` (positive digits 1, negative digits 2). It takes the known first row `01012212002122101` to its genuine partner `00210221111220120` and has primitive norm $-1$. Exhaust all normalized first rows with centered deficient set and multiply by this slope. Among 336,336 such first rows, 134,368 give normalized second rows and satisfy the primary norm. Of these, 128 pass the skew digit, 784 pass the real next digit, and 16 pass both. All 16 pass the integer target. These counts are for this single slope. At the target periods the Python control also plants arbitrary spectra and recovers their signed words, including the repeated-root case $\Delta=0$. [Directed-count census](ternary-lift-control.cpp) · [Separate field and ramified-moment checks](ternary-lift.py)

## Centered moments of the deficient masks

Independently translate the two rows so that their deficient sets $A,B$ have centroid zero in $\mathbb F_p$. Each set size $h-1$ is invertible, so the translation is unique. For a list $f$ write $f_i=\sum_j j^i f(j)\bmod p$ in this section. In particular $x_0=y_0=0$, $D_0=E_0=w$ and $D_1=E_1=0$. With $u=x_1$, equations (1) imply
$$
 y_1=-u,\qquad
 u^2=D_2+E_2=-\sum_{j\in A}j^2-\sum_{j\in B}j^2.             \tag{3}
$$
Hence the negative sum of the two centered position-square sums must be zero or a quadratic residue, even before either nonzero color is assigned. For a *fixed row* the value of the mate's centered second moment $E_2=u^2-D_2$ is fully prescribed.

To verify (3) and the next two tests, map $Z$ to the truncated exponential $\exp(t)$ over $\mathbb F_p[t]/(t^5)$. In both target periods $p-1>4$, so $\Phi_p(Z)=(Z-1)^{p-1}$ vanishes under this map, and reversal acts by $t\mapsto-t$. The coefficient of $t^i$ in $f(\exp t)$ is $f_i/i!$. The linear term of the skew equation gives $2w(x_1+y_1)=0$. The quadratic term of the real equation gives $x_1^2+y_1^2=3w(D_2+E_2)$. Since $3w/2=3h=1\bmod p$, these yield (3).

The next odd term and next even term give
$$
 y_3=-x_3-\frac{3u}{w}(D_2-E_2),                              \tag{4}
$$
$$
 y_2^2=-x_2^2+\frac{4u}{3}(x_3-y_3)
         -w(D_4+E_4)-3(D_2^2+E_2^2).                         \tag{5}
$$
Indeed the cubic skew coefficient for $x,D$ is $w x_3/3+x_1D_2$. The quartic norm coefficient for the signed word is $x_2^2/4-x_1x_3/3$, and for its support indicator is $wD_4/12+D_2^2/4$. Consequently the first row alone fixes the mate’s first and third signed moments. Specifying also its fourth mask moment fixes the square of its second signed moment. Equations (3)–(5) use no assumptions on real autocorrelation, a positional multiplier, or reflection symmetry.

The exact table counts ordered deficient masks after their unique independent translations. To obtain its first three columns build a table by subset size, position sum and square sum in $\mathbb F_p$, visiting each position once. Keep the position-sum-zero slice. Dilation by $a$ multiplies the square sum by $a^2$, so each individual square or nonsquare takes the indicated multiplicity. The last column sums multiplicities of mask pairs failing (3).

| $p$ | Centered masks of square sum 0 | Masks per nonzero square | Masks per nonsquare | Ordered centered mask pairs | Excluded by (3) |
|---:|---:|---:|---:|---:|---:|
| 53 | 11,501,881,027 | 11,501,880,735 | 11,501,880,633 | 371,611,765,704,728,590,794,025 | 182,300,111,477,791,383,128,130 |
| 59 | 401,402,328,023 | 401,402,327,534 | 401,402,327,394 | 560,872,047,012,407,501,189,274,225 | 275,682,870,565,420,636,180,036,904 |

For a fixed complete row the remaining mask restriction in (5) has the form $c+w b$ square or zero, where $b$ is the fourth-position-power sum of the deficient mask. The second-position-power sum $a$ and the constant $c$ depend only on the first row because (3) fixes $E_2$ and (4) then fixes $y_3$. A second subset-size dynamic program tracks centroid, $a$, and $b$, returning a histogram $H(a,b)$ for centered masks. Summing $H(a,b)$ over the permitted $b$ and maximizing over all field parameters $(a,c)$ gives a uniform bound for any first row. The maximization even includes parameters which may not arise from a row. The largest intermediate population is bounded by $\binom{59}{19}<2^{51}$. The length-11 control checks every histogram entry against literal triples. [Fourth-moment census](ternary-lift-moments.cpp)

| $p$ | All centered deficient masks | Maximum for fixed $a$ | Minimum over $(a,c)$ | Maximum over $(a,c)$ |
|---:|---:|---:|---:|---:|
| 53 | 609,599,676,595 | 11,501,881,027 | 5,859,357,712 | 5,859,470,565 |
| 59 | 23,682,737,320,935 | 401,402,328,023 | 204,102,531,454 | 204,102,992,950 |

These maxima bound the number of centered supports on which the at-most-two-candidate calculation (2) could be necessary for one given row. Their full orientation searches remain open. [Quadratic-moment counts and controls](ternary-lift.py)

## The split norm and short slopes at 59

Write $K=\mathbb F_{3^{29}}$. The ratio $r=y/x$ is a unit on both primitive factors. Reducing the norm part of (1) gives $N(x)+N(y)=1$ at these factors. Therefore
$$
 N(x)=t=\frac{1}{1+N(r)},\qquad N(y)=1-t.
$$
The coefficient at lag zero of the augmentation-zero word with primitive coordinates $(t,t)$ equals $(2/59)\operatorname{Tr}_{K/\mathbb F_3}(t)=\operatorname{Tr}(t)$ by Fourier inversion. The nonzero-digit count gives exactly $\operatorname{Tr}(t)=1$. Both $0$ and $1$ are excluded automatically since $\operatorname{Tr}(1)=29=2\bmod3$. Conversely every such $t$ and every $r=(r_+,r_-)$ with $r_+r_-=t^{-1}-1$ are allowed by this first test. For example take $x$ with primitive coordinates $(1,t)$ and augmentation zero, and $y=rx$. The two diagonal coefficients are then 1 and the two augmentations vanish, enforcing the required digit counts modulo three. This gives exactly $3^{28}(3^{29}-1)$ primitive paired slopes for this test alone. The digit counts as integers and all higher tests remain additional requirements.

More generally a relation $A x=B y$ with units $A,B$ at the primitive factors prescribes $N(x)=N(B)/(N(A)+N(B))$. In particular take $y=H x$ with a signed cyclic filter $H$. Up to cyclic shift of the filter, overall sign and dilation, there is one one-term class, two two-term classes and 39 three-term classes. A class with a one-term slope would make the rows affine copies, already excluded for actual pairs. Neither two-term class has the required diagonal. Consequently **any three distinct shifts chosen from the two normalized rows are linearly independent**. A one-sided dependence needs 59 terms, since a row is a unit on both factors and its only cyclic annihilators are multiples of $J$. [Affine-copy exclusion at 59](affine59-search.md)

| Terms in $H$ | Diagonal 0 | Required diagonal 1 | Diagonal 2 | Singular denominator |
|---:|---:|---:|---:|---:|
| 1 | 0 | 1 | 0 | 0 |
| 2 | 2 | 0 | 0 | 0 |
| 3 | 25 | 9 | 5 | 0 |

For the nine triples, representatives have $H=1+Z+\epsilon Z^j$. For $\epsilon=+1$, the possible $j$ are 6 and 7. For $\epsilon=-1$, they are 5, 10, 11, 15, 19, 25 and 29. To reproduce the census, put two support positions at 0 and 1 in both orders, normalize the first sign and range over the remaining signed position. Among all ordered anchors of a support retain the lexicographically least signed representative. Invert $1+HH^*$ on the augmentation-zero ring and inspect its coefficient at the origin. None of the nine classes has been shown to occur for a true pair. At 53 the primary modular norm instead vanishes and gives the different eleven-shift result. [Length-53 norm and short dependences](short-filters53.md)

## Replay

From this directory run the following standard-library Python commands. The mate command reports the ramified moment requirement and the physical orientations passing (2), with a separate full directed-difference test.

```sh
python3 -IB ternary-lift.py
python3 -IB ternary-lift.py --slopes59
python3 -IB ternary-lift.py --mate 00202111221 0,3,8
c++ -O3 -std=c++17 ternary-lift-control.cpp -o /tmp/ternary-lift-control
/tmp/ternary-lift-control
c++ -O3 -std=c++17 ternary-lift-moments.cpp -o /tmp/ternary-lift-moments
/tmp/ternary-lift-moments
```
