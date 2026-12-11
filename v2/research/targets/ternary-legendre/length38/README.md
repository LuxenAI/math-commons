# When can one ternary word supply both components?

<!-- digest -->
Length 38 has a ternary Legendre pair. Every such pair requires two words inequivalent under affine index permutations and alphabet permutations. The [finite replay](check.py) rules out constant agreement at 38. A separate argument excludes affine partners for infinitely many lengths, starting at 62. Local proof and computation, priority under review.
<!-- /digest -->

Use exponent words $a,b$ over $\mathbb F_3$, with digit $r$ representing $\omega^r$ for a primitive cube root of unity. A ternary Legendre pair has combined periodic autocorrelation $-2$ at each nonzero shift. At length $n=3h-1$, normalize each word to counts $(h-1,h,h)$ by rotating its alphabet, using [Kotsireas, Liu and Winterhof, Theorem 4](https://arxiv.org/pdf/2611.31067v1). The [length-38 certificate of Michael Hamor](https://github.com/michaelhamor/ternary-legendre-pair-38) passes all 37 shifts in our replay. The question here concerns the relation between the components.

## From an affine partner to a single constraint

Write $M_a(s)$ for the number of indices with $a_j=a_{j+s}$. Since the real part of an unequal-symbol product is $-1/2$, a pair satisfies $M_a(s)+M_b(s)=2(h-1)$ for $s\ne0$. Suppose

$$b_j=\sigma(a_{uj+c}),\qquad \gcd(u,n)=1,$$

where $\sigma$ is any permutation of the three symbols. Then $M_b(s)=M_a(us)$. Thus $M_a(s)-(h-1)$ changes sign under $s\mapsto us$, yet is unchanged by negating the shift. If $u^k=\pm1\bmod n$ for some odd $k$, every nonzero shift must have $M_a(s)=h-1$. Conversely, such a word paired with its complex conjugate always works.

For $n=2p$ with $p$ prime and $p\equiv3\pmod4$, take $k=(p-1)/2$ by Euler's criterion and the Chinese remainder theorem. This includes $38=2\cdot19$. The reduction also works for any unit of odd order modulo sign at any admissible length.

## The modular constraint

Put $R_a(s)=\sum_j a_j a_{j+s}$ in $\mathbb F_3$. Squaring a difference tests inequality in this field. Consequently

$$ M_a(s)\equiv n-4h+2R_a(s)\pmod3. $$

For constant agreement this gives $R_a(0)=2h$ and $R_a(s)=h$ at every other shift. In cyclic polynomial notation this reads

$$ a(X)a(X^{-1})=h(1+J_n),\quad J_n=1+X+\cdots+X^{n-1},\quad X^n=1. $$

### An infinite exclusion

If $3\mid h$ and $3^d\equiv-1\pmod n$, this product vanishes. At each $n$th root $z$ over the algebraic closure of $\mathbb F_3$, the left side is $a(z)^{1+3^d}$. All $n$ roots are distinct because $3\nmid n$. The polynomial has degree below $n$, forcing every digit to be zero in contradiction with the composition.

In particular take $p\equiv31\pmod{36}$ prime and $n=2p$. Then $9\mid n+1$, $p\equiv3\pmod4$, and $p\equiv7\pmod{12}$ implies $(3/p)=-1$ by quadratic reciprocity. Hence $3^{(p-1)/2}\equiv-1\pmod{2p}$. This excludes every affine partner at lengths 62, 134, 206 and infinitely many more by Dirichlet's theorem. The first examples use $p=31,67,103$. These are restrictions on the construction.

### A second obstruction for pairs with reflection symmetry

For the same primes, the two words of any pair satisfy $R_a+R_b=0$ over $\mathbb F_3$ by the combined match equation and $3\mid h$. Suppose each word after independent translation satisfies $a_{-j}=\epsilon a_j$ and $b_{-j}=\epsilon b_j$ with the same sign $\epsilon\in\{1,-1\}$ in normalized digits. At each root $z$ this gives $a(z)^2+b(z)^2=0$. If $b(z)\ne0$, the quotient $a(z)/b(z)$ is fixed by raising to $3^{(p-1)/2}$ since both transform by the same sign. It would square to $-1$ in a field of size $3^{(p-1)/2}\equiv3\pmod4$, which is impossible. Thus both vanish at every root, again a contradiction. In particular the two components cannot both be ordinary reflection-symmetric. An ordinary reflection on these even lengths must fix two positions because two symbol counts are odd, so its axis can be translated to zero.

## A finite exclusion at 38

Here $h=13\equiv1\pmod3$. Split the word into rows $x_i=a_{2i}, y_i=a_{2i+19}$ on $\mathbb Z_{19}$. Put $U=x+y$ and $V=x-y$. For each $s$, their autocorrelations are $R_a(2s)\pm R_a(2s+19)$ respectively. Thus, writing $J=J_{19}$ and $f^*=f(X^{-1})$,

$$ UU^*=1+2J,\qquad VV^*=1. $$

Evaluation at 1 gives $U(1)=0$ and $V(1)=\pm1$. Exchanging the rows by a shift of 19 allows $V(1)=1$. Define $G$ as the set of length-19 polynomials over $\mathbb F_3$ with $gg^*=1$ and $g(1)=1$. Then $V\in G$ and $U\in G-J$, using $J^2=J$ and $fJ=f(1)J$ in this ring.

There are exactly $3^9+1=19{,}684$ elements in $G$. Indeed $3^9=-1\bmod19$ and $3^6\ne1\bmod19$, giving order 18. The nontrivial factor of $X^{19}-1$ is therefore irreducible over $\mathbb F_3$. The Chinese remainder decomposition gives $\mathbb F_3\times\mathbb F_{3^{18}}$, with inversion acting as the $3^9$ power on the second field. Its nonzero elements form a cyclic group. The first coordinate is fixed at 1 and the second satisfies $z^{3^9+1}=1$. The checker exhibits one generator and verifies all 19,684 powers are distinct.

Reduce $U$ by $U_i\mapsto\pm U_{di+c}$ for nonzero $d\bmod19$. These actions lift to common affine permutations of the original 38 positions by choosing an odd lift of $d$ and shift $2c$. Negating all digits can be combined with exchanging rows, so the sign of $U$ can change while $V(1)=1$ is retained. These operations preserve agreement and normalized counts. For each of the 32 representatives of $U$, keep every $V\in G$. Recover $x=(U+V)/2$ and $y=(U-V)/2$ in $\mathbb F_3$.

Run `python3 -IB check.py`. Among $32\cdot19{,}684=629{,}888$ combinations, 123,038 have the required counts. Zero have twelve agreements at every shift from 1 through 19. Reversal of the shift covers the others. This establishes the length-38 exclusion, independently of any full census. The result is a local computational proof.
