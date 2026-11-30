# Optimal boundary order for first-derivative summation-by-parts operators

<!-- digest -->
On the uniform half-line grid, interior accuracy $2s$ and boundary accuracy $2s-1$ are simultaneously attainable with a positive-definite boundary norm block of size $2s$, for every $s\ge1$.
The proof supplies the missing hypothesis in Coulombel’s Theorem 7.2 using the original Bernoulli–Hilbert positivity theorem. The limiting ratio is unnecessary.
The same argument gives a sufficient block size at every lower odd boundary order. An executable example constructs a ten-row rational closure and independently checks its order and SBP identity.
<!-- /digest -->

In a summation-by-parts (SBP) discretization, the derivative and the discrete inner product reproduce integration by parts, including the boundary term. On grid points $0,h,2h,\ldots$, Coulombel fixes the centered first-derivative stencil of interior order $2s$. The first $r$ rows close the stencil at the boundary. A real symmetric positive-definite $r\times r$ matrix $H$ weights the first $r$ grid values, with the usual inner product on the rest. For the dimensionless derivative $D$ and $K=\operatorname{diag}(H,I)$, the identity is $KD+D^TK=-e_0e_0^T$. The derivative approximation at grid spacing $h$ is $D/h$. [Coulombel, Definitions 5 and 7 and equation (3.21)](https://hal.science/hal-05699271v1/document#page=39)

## Existence at a specified boundary block size

**Corollary.** Fix integers $s\ge1$ and $p\ge0$ with $2p+1\le2s-1$. For every integer $r\ge\max(s,2p+2)$, there is a first-derivative SBP operator in the class above with boundary order at least $2p+1$. In particular $r=2s$ suffices for boundary order **exactly** $2s-1$ in every interior order $2s$.

**Proof.** Coulombel writes $BH_p(n)$ for the $(p+1)\times(p+1)$ matrix with entries $B_{i+j+1}(n)/(i+j+1)$ for indices $0\le i,j\le p$. This is precisely the project's $H_p(n)$. His $\rho_p$ is the first integer giving positive definiteness and equals $m_*(p)$ here. The integer zero cannot qualify because its top-left entry is $-1/2$. A unit increment adds a positive-semidefinite rank-one matrix, so the first positive-definite integer is also the threshold for all subsequent integers. [Coulombel, Lemma 7.1 and equations (7.20)–(7.21)](https://hal.science/hal-05699271v1/document#page=88)

The [original positivity theorem](../README.md) gives $BH_p(2p+1)\succ0$ for every $p\ge0$. Thus $\rho_p\le2p+1$. Coulombel’s Theorem 7.1 constructs an operator with boundary order at least $\tau=2p+1$ for every $r\ge\max(s,\rho_p,\tau+1)$. Since $\tau+1=2p+2>\rho_p$, the displayed condition reduces to $r\ge\max(s,2p+2)$. Taking $p=s-1$ gives $r=2s$ and $\tau=2s-1$. His Theorem 6.1 bounds the order above by $2s-1$ for every general norm in this class, giving equality. Equivalently, the positivity theorem supplies exactly the hypothesis $\rho_{s-1}\le 2s-1$ in his Theorem 7.2. [Coulombel, Theorems 6.1, 7.1 and 7.2](https://hal.science/hal-05699271v1/document#page=90)

One line in the proof of Coulombel’s Theorem 7.1 prints the subscript $p+1$ on the Bernoulli–Hilbert matrix. Equation (7.20), the $(p+1)$-dimensional block calculation after Corollary 7.2, and the stated threshold hypothesis use $BH_p(r)$. The substitution above follows that definition and the statement of the theorem. [Definition and block calculation](https://hal.science/hal-05699271v1/document#page=88)

The indices distinguish three sizes. For the first case beyond Coulombel's Theorem 7.3, choose $s=5$. The positivity input is the **five-by-five** matrix $BH_4(9)$. The resulting norm block has size **ten**, with boundary order **nine** and interior order **ten**. At the other endpoint $s=1$, the input is $BH_0(1)=[1/2]$. Width two works there, and Coulombel also constructs a width-one operator. In general the corollary establishes sufficiency of $2s$ and optimality of the **order**. The [minimum-width argument](minimum-width.md) rules out every smaller block for $s\ge2$. Diagonal norms obey the stronger boundary-order bound $\tau\le s$. [Coulombel, §4.2 and Theorems 6.2 and 7.3](https://hal.science/hal-05699271v1/document#page=47)

## Rational coefficients

The corollary admits exact rational coefficients. To see this directly, use grid spacing one and set $Q=KD$. All interior rows of $Q$ are fixed by the centered differences, whose coefficients are rational by polynomial interpolation on integer nodes. In $Q+Q^T=-e_0e_0^T$ these rows also determine the boundary-to-interior block. Its entries are supported on finitely many columns. The unknown coefficients are the entries of the boundary block of $Q$ and the symmetric matrix $H$. [Coulombel, Theorem 2.2 and Lemma 4.1](https://hal.science/hal-05699271v1/document#page=46)

For $0\le j\le\tau$, let $v_j(k)=k^j$ with $v_0(k)=1$, and let $w_j(k)$ be the derivative of $x^j$ evaluated at $k$. Boundary accuracy through $\tau$ is equivalent to $(Qv_j)_{\{0,\ldots,r-1\}}=H(w_j)_{\{0,\ldots,r-1\}}$. Every row uses finitely many nodes. These equations, the boundary SBP identity, and symmetry of $H$ form a finite affine linear system over $\mathbb Q$. It has a real solution with $H\succ0$ by the corollary. Rational row reduction gives a rational particular solution and rational basis of directions. Rational parameter choices are dense in this affine space, and positive definiteness is open, so some rational choice still has $H\succ0$. That $H$ has rational inverse, hence $D=K^{-1}Q$ has rational entries as well. A proposed coefficient table can therefore be checked using exact polynomial moments, symmetry, and positive pivots. [Boundary accuracy characterization, Proposition 3.1](https://hal.science/hal-05699271v1/document#page=39)

## A ten-row coefficient table that can be regenerated

The [exact construction and checker](check_sbp.py) implements the $s=5$ example. Let $V$ and $W$ evaluate the polynomials $x^j/j!$ for $0\le j\le9$ on the ten boundary nodes $0,\ldots,9$ and five exterior nodes $10,\ldots,14$, respectively. Let $J$ represent differentiation in this basis, let $C$ be the fixed exterior block of $Q$ on its boundary rows, and set $E=e_0e_0^T$ on those ten nodes. Combining polynomial exactness and the SBP identity gives the equation for $S=V^THV$

$$ SJ+J^TS=V^TCW+W^TC^TV-V^TEV. $$

The script solves along anti-diagonals. For $j=5,\ldots,9$ it chooses an integer diagonal entry above the Schur-complement threshold and propagates the adjustment along the anti-diagonal with index sum $2j$ by alternating signs. This makes the next pivot positive while preserving the displayed equation and all preceding leading principal blocks. It then recovers $H=V^{-T}SV^{-1}$ and the boundary rows of $D$ by polynomial exactness. A separate verification in the ordinary grid basis checks all ten leading principal determinants of $H$, the SBP identity against the tenth-order centered stencil, exact differentiation through degree nine, and failure at degree ten. [Coulombel's underlying completion argument, Proposition 4.2](https://hal.science/hal-05699271v1/document#page=64)

Run with Python 3 and SymPy 1.14. The second command prints exact rational entries in row-major order for the $10\times10$ norm and the $10\times15$ boundary stencil.

~~~sh
python3 -I -B check_sbp.py
python3 -I -B check_sbp.py --coefficients
~~~

## Prior work and scope

Hicken and Zingg explicitly attribute full-norm existence at boundary order $2s-1$ and width $r=2s$ to Kreiss and Scherer. The historical formulations deserve care. In their 1977 manuscript, the proof of Theorem 2.2 chooses the block sufficiently large for positivity. Sjögreen and Yee also distinguish solving the accuracy equations at the proposed width from proving that the norm there is positive definite. [Hicken–Zingg, §2, p. 4](https://arxiv.org/pdf/1103.5182#page=4) · [Kreiss–Scherer, 1974 chapter](https://doi.org/10.1016/B978-0-12-208350-1.50012-1) · [Kreiss–Scherer, 1977 manuscript, Theorem 2.2](https://user.it.uu.se/~kot25782/fulltext/Scherer77.pdf) · [Sjögreen–Yee, discussion of equation (15)](https://digital.library.unt.edu/ark:/67531/metadc891120/m2/1/high_res_d/919229.pdf)

Coulombel’s 2026 Theorem 7.2 makes the fixed-width result conditional on the Bernoulli–Hilbert inequality, and his Theorem 7.3 verifies four cases. The project supplies that missing input in Coulombel’s framework and gives a rational ten-row example. The companion lower bound answers the separate question of necessity in this class. Historical priority remains unconfirmed. [Strand (1994)](https://doi.org/10.1006/jcph.1994.1005) · [Coulombel, §7.3](https://hal.science/hal-05699271v1/document#page=90) · [Minimum-width proof](minimum-width.md)
