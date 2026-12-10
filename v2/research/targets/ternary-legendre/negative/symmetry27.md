# A symmetry obstruction at squared error 27

<!-- digest -->
For a normalized length-50 pair at total squared error 27, **at least one row must have trivial affine symmetry even after forgetting the order of every antipodal pair of letters**. The two rows may use different multipliers, centers and color permutations. The proof uses cyclotomic norms, descent and [two small exact enumerations](symmetry27.py). It leaves the case with an asymmetric folded row open. It uses no census data.
<!-- /digest -->

## What the defect fixes

Use [the discrepancy convention](README.md). At error 27 the only nonzero discrepancies are $3\sigma$ at 25 and $3\sigma\omega,3\sigma\omega^2$ at a pair of opposite lags, with $\sigma=\pm1$. Fold each word to $C_{25}$ by summing its antipodal letters. The resulting rows $A,B$ take values in $\{2c,-c:c^3=1\}$. These distinguish the six unordered columns. Each row sums to $-1$.

Identify a row with its polynomial in $X$ modulo $X^{25}-1$ and let $A^*(X)=\overline A(X^{-1})$, where the bar conjugates coefficients. Write $J=\sum_{j=0}^{24} X^j$. Grouping original correlation terms by index difference modulo 25 gives, for some nonzero $t\bmod25$,

$$
 AA^*+BB^*=102-4J+3\sigma(1+\omega X^t+\omega^2 X^{-t}). \tag{1}
$$

The product at exponent $s$ uses the original lag $-s$. We choose $t$ to put $\omega$ at the displayed exponent. The pooled energy at zero is $98+3\sigma$, so exactly $16+\sigma$ of the 50 columns are equal-letter columns. The pooled energy after further folding to width five is 82 if $5\mid t$, and $82+3\sigma$ otherwise. In particular it is at most 85.

## Reduction to real correlations and conjugate reversals

An affine symmetry of a folded row has the form $A_{uj+b}=A_j$ or $A_{uj+b}=\overline{A_j}$, where $u$ is a unit modulo 25. This covers all permutations of the three letters, since a permutation must fix the letter with count 16 and can only interchange the two letters with count 17. A nonzero pure translation is impossible. Its orbits have length divisible by five, contradicting the row sum $-1$ in $\mathbb Z[\omega]$. A conjugating translation squares to a pure translation, so its shift must also be zero. Conjugation alone makes the entire row real, so its autocorrelation is real.

If the order of $u$ is divisible by five, a power gives a pure symmetry with multiplier $v$ of order five. Indeed take the exponent $2\,\mathrm{ord}(u)/5$. Then $v=1+5a$ with $5\nmid a$. The fifth iterate of $j\mapsto vj+b'$ translates by $5b'\bmod25$, so $5\mid b'$. A shift of origin therefore removes $b'$. Each of the four nonzero residues modulo five gives a constant five-site orbit. Their width-five squared norms total at least $4\cdot25=100$, contradicting the pooled bound of 85.

The remaining nonidentity multipliers have order two or four. The unique involution is $-1$, so taking a square in the order-four case gives an ordinary reversal. Center every reversal separately by translation, possible since 25 is odd. An ordinary reversal $A_{-j}=A_j$ makes $AA^*$ real coefficientwise. A conjugate reversal $A_{-j}=\overline{A_j}$ makes $A^*=A$.

Consequently each row with a nontrivial symmetry has real autocorrelation or admits a centered conjugate reversal, possibly both. Two real autocorrelations contradict (1). We exclude the other two combinations next. In addition, **no symmetry can exchange the rows**, since their squared norms are integers whose sum $98+3\sigma$ is odd.

## One real autocorrelation and one conjugate reversal

Suppose $AA^*$ is real coefficientwise and $B^*=B$. Put

$$
 T=B+\overline B=J+3W,\quad V=(B-\overline B)/(\omega-\omega^2).
$$

Here $W$ is symmetric, $V$ antisymmetric, $\sum W_j=-9$ and $\sum V_j=0$. Listing the six columns gives

| Column | $W_j$ | $V_j$ |
|---|---:|---:|
| $2$ | 1 | 0 |
| $-1$ | $-1$ | 0 |
| $2\omega,2\omega^2$ | $-1$ | $2,-2$ |
| $-\omega,-\omega^2$ | 0 | $-1,1$ |

Subtract the coefficientwise conjugate of (1). The difference $B^2-\overline B^2$ equals $(\omega-\omega^2)TV$. Since $JV=0$ this gives

$$
 WV=\sigma(X^t-X^{-t}). \tag{2}
$$

Modulo two, $V=J+W$ and $WJ=J$, hence $W(X^2)=J+X^t+X^{-t}$. Doubling permutes the indices. Thus $W$ vanishes precisely at $\pm t/2$ and has seven positive and sixteen negative entries. By a unit decimation put $t/2=r$ with $r=1$ or $5$. We may take $V_r=1$ by allowing either sign on the right in (2).

Symmetry forces $W_0=1$. Choose three further positive pairs from the eleven remaining positions, giving $\binom{11}3=165$ choices. The eight pairs with $W=-1$ each allow $V_j\in\{-2,0,2\}$. [The checker](symmetry27.py) splits these into two sets of four, then matches the 81 possible contributions on each side at indices 1 through 12. These determine the entire antisymmetric product. It retains multiplicities.

For $r=5$ there are no matches. For $r=1$ the only match has positive pairs at $6,7,12$, sign $-1$ in (2) after normalization, and all eight free pairs nonzero. Thus 23 columns are equal-letter columns. Even both rows combined allow at most 17.

## Two conjugate reversals

Let $z$ be a primitive 25th root and set $a=A(z)$, $b=B(z)$. They are real algebraic integers. Write $y=\omega z^t$, $x=y+y^{-1}$. Evaluating (1) gives

$$
 a^2+b^2=3T,\qquad T=34+\sigma(1+x). \tag{3}
$$

For $y$ of order $d=15$ or $75$ the minimal polynomial of $x$ is respectively

$$
 F_{15}(X)=X^4-X^3-4X^2+4X+1,\qquad F_{75}(X)=F_{15}(C_5(X)),
 \qquad C_5(X)=X^5-5X^3+5X.
$$

Indeed $C_5(x)=y^5+y^{-5}$. At order 15 it equals $-1$, and $C_5(X)+1=(X+1)F_{15}(X)$. At order 75 the fifth power has order 15. The degrees equal $\varphi(d)/2$ in both cases.

### A lag prime to five

Here $d=75$ and $K=\mathbb Q(x)$ is the full real subfield of $\mathbb Q(\omega,z)$. For $a,b\in K$ integral, $N_{K/\mathbb Q}(a^2+b^2)$ is a sum of two rational integer squares. Indeed multiply $a+ib$ over the embeddings of $K$ with $i$ fixed. This is a Gaussian integer, the relative norm to $\mathbb Q(i)$, and its squared absolute value is the required norm.

By (3) the same norm is $3^{20}F_{75}(33)$ for $\sigma=-1$, or $3^{20}F_{75}(-35)$ for $\sigma=1$. The first has prime 136351 to exponent one and the second has prime 66264599 to exponent one. Both primes are 3 modulo 4. For such a prime, $p\mid m^2+n^2$ implies $p\mid m$ and $p\mid n$, contradicting exponent one.

### A lag divisible by five

Here $d=15$. Work in $L=\mathbb Q(z,\omega,i)=\mathbb Q(\zeta_{300})$. Let $\tau$ fix $\omega,i$ and send $z\mapsto z^6$. It has order five and fixes $T$. Define

$$
 f=(a+ib)/(1-\omega).
$$

This belongs to $\mathbb Z[z,\omega,i]$ since every column is congruent to 2 modulo $1-\omega$, and $\sum_{j=0}^{24}z^j=0$. Also $f\bar f=T$ with the bar now denoting complex conjugation.

Let $P=|N_{\mathbb Q(x)/\mathbb Q}(T)|$. The following square-free factorizations use the same minimal polynomial as above. Each exponent $k$ gives $p^k\equiv6\pmod{25}$ and $p^k\equiv1\pmod{12}$.

| $\sigma$ | $P$ | $(p,k)$ |
|---|---:|---|
| $-1$ | $F_{15}(33)=29\cdot39509$ | $(29,4),(39509,2)$ |
| $1$ | $F_{15}(-35)=1538461$ | $(1538461,3)$ |

Thus $\tau(f)\equiv f^{p^k}\pmod p$ by the Frobenius map on the generators. Multiplying by $\bar f$ gives $\tau(f)\bar f\equiv f^{p^k-1}T\pmod p$. By the Chinese remainder theorem, $\tau(f)\bar f$ belongs to the ideal $(T,P)$. Since $P$ is the product of the conjugates of $T$ up to sign, $T$ divides $P$ in the ring of integers of $L$. Hence $u=\tau(f)/f$ is integral.

Every conjugate of $u$ has absolute value one because $\tau$ fixes $f\bar f$ and complex conjugation commutes with all these embeddings. Therefore $u$ is a root of unity. For example the characteristic polynomials of its powers have bounded integer coefficients, so only finitely many powers are possible. All roots of unity in $L$ have order dividing 300 by the cyclotomic degree formula. Also $u=(\tau(a)+i\tau(b))/(a+ib)$ is fixed by the automorphism inverting $z,\omega$ and fixing $i$, since $a,b$ are real. Only the fourth roots of unity in $L$ are fixed by that automorphism. As $\tau$ fixes them and $\tau^5=1$, we get $u^5=1$, hence $u=1$.

Taking real and imaginary parts gives $\tau(a)=a$ and $\tau(b)=b$. For either row the coefficient difference under the multiplier 6 now vanishes when evaluated at $z$. Over $\mathbb Q(\omega)$ the minimal polynomial of $z$ is $\Phi_{25}=1+X^5+X^{10}+X^{15}+X^{20}$ by the degree formula for $\mathbb Q(\zeta_{75})$. A polynomial of degree at most 24 divisible by $\Phi_{25}$ has coefficients constant on each residue modulo five. The difference sums to zero on each residue because multiplication by 6 permutes that residue. Hence the difference is identically zero. This forces the already excluded order-five symmetry.

## Scope and checks

Run `python3 -IB symmetry27.py` in this directory. It checks the factorizations, valuations and Frobenius exponents by integer arithmetic, and enumerates the mixed case. The cyclotomic argument is a mathematical proof for review. The obstruction is necessary for error 27 and provides no existence or nonexistence conclusion for pairs with one or both folded rows asymmetric.
