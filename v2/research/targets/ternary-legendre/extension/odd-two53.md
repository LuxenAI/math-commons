# Two odd winding lags at length 53

<!-- digest -->
Suppose a ternary Legendre pair at 53 has exactly two undirected lags with odd signed winding. Each word has at most one reflection-symmetric color class. If a class is reflection-symmetric, reflecting about its center must split at least three opposed position pairs between the other two colors. For the 17-element class at least four pairs must split. Both conclusions allow an arbitrary mate and any number of nonzero even windings. The unrestricted two-odd-lag case at 53 remains open. The [integer replay](odd-two53.py) includes an unrestricted positive pair at 11.
<!-- /digest -->

Let $E,F,G$ have sizes 17, 18, 18, and let $M(s)$ count agreements. Define $D(s)$ as the count $E\to F$ less $F\to E$ at shift $s$. Using any two distinct colors gives the same winding up to a global sign. The [transition identity](skew-lags.md) gives combined target counts $(34,36,36)$ for agreements and the two unequal transitions. Consequently a mate has $M'(s)=34-M(s)$ and $D'(s)=-D(s)$. We allow any even values at the other lags. The [two-nonreal-lag restrictions](skew-two.md) impose the stronger condition that those other values vanish.

## The two-odd-lag equation

In the binary cyclic ring let $J=1+Z+\cdots+Z^{52}$ and write a bar for inversion of $Z$. For any choice of two different class indicators $A,B$, reduction of the winding equations gives
$$\bar A B+A\bar B=\delta_{tu}=Z^t+Z^{-t}+Z^u+Z^{-u}.$$
For $u\ne\pm t$, this factors as $Z^{-u}(1+Z^{u-t})(1+Z^{u+t})$. At any odd prime period the right side is a unit at every primitive factor in characteristic two. For a reflection-centered $A$ this excludes a primitive zero of $A$. At 53 the primitive factor already has full degree 52.

Assume $A$ and $B$ are individually preserved by reflections. Their centers must differ since a common reflection gives zero winding. The unique affine change of sites sending their reflection maps to $j\mapsto-j$ and $j\mapsto1-j$, respectively, exhausts translation and dilation freedom. In these coordinates $\bar A=A$ and $\bar B=Z^{-1}B$. We can always choose $|B|=18$. With $H=A(1+Z^{-1})+J$, the complete ring equation is $HB=\delta_{tu}$, since $B$ has even augmentation. At the trivial factor $H(1)=1$. At each primitive factor it is invertible for a possible word. Thus $B$ is uniquely determined. An anchor with a noninvertible $H$ cannot contribute. The resulting $B$ has even augmentation and the required reflection by uniqueness, or by directly applying that reflection to the equation.

Every $A$ is the union of $\lfloor |A|/2\rfloor$ opposite site pairs, with zero included exactly for odd size. For each $A$ the [program](odd-two53.cpp) forms $H^{-1}(Z^t+Z^{-t})$ for all 26 undirected lags and tries **all 325** unordered choices $\{t,u\}$. It checks disjointness and size. No extra dilation reduction of the lag pair is available here. Equal-size anchors may count a word more than once.

| Ordered class sizes | Anchors | Binary candidates | Disjoint | Balanced | Within the outward spectral bound |
| --- | ---: | ---: | ---: | ---: | ---: |
| $(17,18)$ | 1,562,275 | 507,739,375 | 72,492 | 5,685 | 0 |
| $(18,18)$ | 3,124,550 | 1,015,478,750 | 92,081 | 5,666 | 0 |

The direct digit checker recomputes every winding and proves that each of these 11,351 balanced records has an individual Fourier power above 108. Their numbers of *nonzero* undirected windings range from 5 to 26 in the first row and 6 to 26 in the second.

## One reflected color and few split pairs

Now normalize only the center of $A$ to zero. On the remaining 26 opposite site pairs, let $R=B+\bar B$ in characteristic two. Its support consists of those pairs with exactly one site of $B$; these are called split pairs. Because the sites of $A$ come in complete opposite pairs, the other color has the same split pairs. Then $AR=\delta_{tu}$. If there are no splits, the syndrome vanishes. If there are one or two, $R$ is a primitive unit: a single symmetric binomial has no primitive zero and the preceding product factorization handles two.

Here a dilation is still available. Normalize the odd-lag signature to $\{1,t\}$ up to sign and exchange, keeping $2\le t\le26$ with $t\le\min(t^{-1}\bmod53,-t^{-1}\bmod53)$. This leaves 13 signatures. For each one, enumerate **all** one- and two-pair choices of $R$. On the primitive factor $A=\delta_{1t}/R$ fixes the anchor; its required parity fixes its augmentation. Equivalently take $(R+J)^{-1}\delta_{1t}$ and add $J$ when $|A|$ is odd. Keep the correct sizes and $A\cap R=\varnothing$. No further dilation normalization of $R$ or $A$ is imposed.

For $r$ splits and $w=|A|$, orient the $r$ split pairs independently. Since $|B|=18$, site zero belongs to $B$ exactly for odd $r$. Odd $r$ is therefore impossible for a 17-site anchor. Among the $26-\lfloor w/2\rfloor-r$ remaining opposite pairs, choose $(18-r-(r\bmod2))/2$ to belong to $B$. The complement is the third class.

| Anchor size | Splits | Admissible anchor/signature assignments | Balanced completions |
| --- | ---: | ---: | ---: |
| 17 | 2 | 117 | 6,023,160 |
| 18 | 1 | 17 | 437,580 |
| 18 | 2 | 146 | 3,758,040 |

The outward spectral filter left 40 records in the first anchor size and ten in the second. They give 15 distinct signed autocorrelation profiles up to dilation, which also includes global color conjugation by reversal of all lags. One profile fails the exact spectral ceiling. Twelve of the other profiles fail the first integer test below, and two fail the resultant congruence. This exhausts the displayed cases with an arbitrary mate.

### A resultant obstruction for any word

Write $\omega=e^{2\pi i/3}$ and $z=e^{2\pi i/53}$. For any frequency $k\ne0$, the ternary Fourier power divided by three is $|F(z^k)-\omega E(z^k)|^2$. Define
$$N=\prod_{k=1}^{52}\left(36-|F(z^k)-\omega E(z^k)|^2\right).$$
If a mate with classes $E',F'$ exists, let $T=\prod_{k=1}^{52}(F'(z^k)-\omega E'(z^k))$. Then $T\in\mathbb Z[\omega]$ and $N=T\bar T$. Moreover, the monic polynomial $\Phi_{53}(Z)$ reduces to $(Z-1)^{52}$ modulo 53, so this resultant satisfies
$$T\equiv(18-17\omega)^{52}\equiv ((1+2\omega)/3)^{52}\equiv-1\pmod {53}.$$
Indeed $(1+2\omega)^2=-3$, and $-3$ is a quadratic nonresidue modulo 53 because the field has no nontrivial cube root of unity. The same congruence holds at every odd prime $p=3h-1$ with normalized counts $(h-1,h,h)$ and exponent $p-1$.

A positive Eisenstein norm cannot have a divisor $g\equiv2\pmod3$ with $\gcd(g,N/g)=1$. Such a $g$ has a prime $q\equiv2\pmod3$ with odd valuation, whereas $q$ remains prime under Eisenstein conjugation and has even valuation in $T\bar T$. The replay checks such a divisor for twelve profiles. For the remaining two, $N$ is a single split prime in one case and a product of two distinct split primes in the other. The script certifies their primality by trial division or Pocklington certificates. It verifies explicit Eisenstein generators of these norms and tries every association by the six units and every choice between the generator and its conjugate. Unique factorization in the Euclidean Eisenstein ring makes this enumeration exhaustive. The two sets of possible residues have sizes 12 and 24; both omit $(-1,0)$.

For exact computation of $N$, write the cyclic polynomial of $36-|F-\omega E|^2$ as $a+b\omega$. Multiply by its coefficient conjugate to obtain $\beta=a^2-ab+b^2$. At $z^k$, this collects both factors at frequencies $k,-k$; its coefficients are symmetric. The rational norm of $\beta$ in $\mathbb Q(z+z^{-1})$ is $N$. With $e_i=z^i+z^{-i}$, $1\le i\le26$, multiplication by $\beta$ has row $j$, column $i$ equal to $\beta_{i-j}+\beta_{i+j}-2\beta_j$, using indices modulo 53 and $1=-\sum_{i=1}^{26}e_i$. The checker uses fraction-free integer elimination with exact division at every step.

## Agreements and windings modulo four without reflection

For fixed $E$, let $a_j$ be its indicator. Use a binary particular solution $f^0$ for a chosen winding parity and disjointness system and let $v_i$ be the homogeneous basis. Then $f=f^0\mathbin{\mathrm{XOR}}\sum_i x_i v_i$ in binary coordinates (the sum here is binary). At each position its lift to $\mathbb Z/4$ is
$$f_j\equiv f^0_j+(1-2f^0_j)\sum_i(v_i)_jx_i
             +2\sum_{i<l}(v_i)_j(v_l)_jx_ix_l\pmod4.$$
This follows from the expansion of XOR; all terms of degree at least three have coefficients divisible by four. The exact formulas
$$D(s)=\sum_j(a_{j-s}-a_{j+s})f_j,$$
$$M(s)=53-2|E|+2\sum_j a_j a_{j+s}
   +\sum_j(a_{j-s}+a_{j+s}-2)f_j+2\sum_j f_j f_{j+s}$$
now give *quadratic* constraints modulo four on every kernel coordinate vector. In the last doubled term only the binary affine coordinates are needed. Every possible mate must have complementary agreement residues and opposite winding residues at every lag. These formulas allow nonzero even windings everywhere else. The period-11 control checks the quadratic evaluations against literal differences throughout a binary fiber with exactly two odd lags.

One can fix a centered dilation-orbit representative for a general asymmetric $E$ and try all 325 syndrome positions, or fix one of the 13 syndrome shapes and enumerate centers and anchors modulo its stabilizer. Applying both reductions independently would miss assignments. A direct extension of the 11.7-billion-anchor homogeneous scan would have up to 325 separate affine fibers per anchor. The two special enumerations above avoid that cost. No full unrestricted search of those fibers is claimed.

## Arithmetic checks and small periods

The C++ filter uses a grid scale $S=2^{24}$. Python certifies the first $3p$th complex root's rounded components with rational intervals. Starting from 1, the recurrence multiplies by the rounded first root and rounds the two components after each multiplication. The grid error $e_j$ obeys $e_{j+1}\le(1+1/S)e_j+2$, since both rounding errors have Euclidean norm less than one grid unit. By induction $e_j\le3j$ for $j<3p\le159$. At nonprincipal frequencies the constant-color transform vanishes. Each selected site in $A,B$ adds a difference of two roots, giving total grid error at most $H=18p(|A|+|B|)$. A candidate is discarded only if its squared grid length exceeds $2(p+1)S^2+2S\lceil\sqrt{2(p+1)}\rceil H+H^2$. Intermediate integer products fit signed 64-bit integers. The Python checker uses the [separate adaptive rational transform test](even-windings53.py) for all balanced two-centered rows and every surviving near-reflection profile.

At periods 5, 11 and 17 the direct enumeration of two centered colors at distinct prescribed centers agrees with the binary inverse on every balanced row. A second, unrestricted small-prime census enumerates every first class up to an affine change and every second class up to the exchange of the equal-sized classes. Integer signed-profile matching, allowing relative dilation and a word matching itself, gives respectively 1, 30 and 2,261 individual two-odd-lag profile orbits, and 0, 1 and 0 complementary profile pairs. At 11 the words `00202111221` and `01101202122` have odd lags 1 and 3 and exactly the required combined transition counts. Separate previously known pairs at 5, 11 and 17 have no odd winding lags. Thus the parity hypothesis alone does not universally preclude a pair.

```sh
c++ -std=c++17 -O3 -Wall -Wextra odd-two53.cpp -o /tmp/odd-two53
python3 -IB odd-two53.py /tmp/odd-two53 --full
```

The C++ double-center pass took about ten seconds on the development host. The full replay additionally checks all balanced records, all near-reflection candidates, their norm obstructions and the small-prime controls. Independent reproduction under a different operator remains available.
