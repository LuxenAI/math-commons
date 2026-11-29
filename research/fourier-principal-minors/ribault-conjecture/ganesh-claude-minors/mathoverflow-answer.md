<!-- Draft answer to https://mathoverflow.net/questions/55007 . Not posted. -->

**Yes, the conjecture is true, and the factors are explicit:**

$$s_E=(-1)^{\sum_{e\in E}e}\;\frac{\overline{\det\Phi}}{M^{M-N}},\qquad \Phi=\big(\zeta^{ke}\big)_{0\le k,e\le M-1},\quad \zeta=e^{2\pi i/M}.$$

The proof is Jacobi's complementary-minor identity applied to the Fourier matrix $\Phi$.

**1. Antisymmetric functions are functions on subsets.** Polynomials in $z_1,\dots,z_N$ modulo $z_i^M=1$ are functions on $\mu_M^N$. An antisymmetric one is determined by its values on increasing tuples, so for $K=\{k_1<\dots<k_N\}\subset\mathbb Z_M$ put $f[K]=f(\zeta^{k_1},\dots,\zeta^{k_N})$. This identifies $F_N$ with the functions on $N$-element subsets of $\mathbb Z_M$, and the triple product becomes pointwise: $(fgh)[K]=f[K]\,g[K]\,h[K]$.

**2. The basis consists of minors.** $f_E[K]=\det\big(\zeta^{k_ie_j}\big)$ is the minor $\Phi[K,E]$. (These form a basis because the compound matrix of the invertible matrix $\Phi$ is invertible.)

**3. Jacobi.** For invertible $A$, $\det A[I,J]=(-1)^{\Sigma I+\Sigma J}\det A\cdot\det (A^{-1})[J^c,I^c]$. Since $\Phi^{-1}=\overline{\Phi}^{\,T}/M$,

$$f_E[K]=(-1)^{\Sigma K+\Sigma E}\,\frac{\det\Phi}{M^{M-N}}\;\overline{f_{E^c}[K^c]} .$$

**4. Conjugation.** $\overline{f_E[K]}=\rho(K)\,f_E[-K]$, where $-K=\{-k \bmod M\}$ and $\rho(K)=\pm1$ is the sign of the permutation sorting $(-k_1,\dots,-k_N)$, with the residues taken in $\{0,\dots,M-1\}$.

**5.** Conjugating 3 and using 4, with $\varepsilon(K)=(-1)^{\Sigma K}\rho(K)\in\{\pm1\}$,

$$s_E\,f_{E^c}[K^c]=\varepsilon(K)\,f_E[-K]\qquad\text{for all }K,E .$$

So the map $\varphi(f_E)=s_Ef_{E^c}$ is given on every $f\in F_N$ by

$$(\varphi f)[L]=\varepsilon(L^c)\,f[-L^c] ,$$

i.e. *evaluate $f$ on the complex conjugates of the complementary roots, times a sign*. Therefore

$$\varphi(fgh)[L]=\varepsilon\,f\,g\,h=\varepsilon^3 f\,g\,h=\varphi(f)[L]\,\varphi(g)[L]\,\varphi(h)[L],$$

because $\varepsilon^3=\varepsilon$.

**Remarks.**

* The sign $\varepsilon$ takes both values (for $N=1$, $\varepsilon(\{k\})=(-1)^k$), which is why this works for triple products and not for products of two: the same computation gives $\varphi(f_1\cdots f_k)=\varphi(f_1)\cdots\varphi(f_k)$ for every odd $k$, since $\varepsilon^k=\varepsilon$.
* Rotating all variables, $z_i\mapsto\zeta^t z_i$, is an automorphism of the three-algebra and multiplies $f_E$ by $\zeta^{t\Sigma E}$, so $\pm\zeta^{t\Sigma E}s_E$ also work. In all small cases I computed ($M\le 6$, and $M=7,8$ with $2\le N\le 4$) these $2M$ choices are the only ones.
* $|s_E|=M^{N-M/2}$; only the sign $(-1)^{\Sigma E}$ depends on $E$.

The identity in step 5 is a form of the known complementary-minor duality for the discrete Fourier matrix; compare Lemma 2.3 of Oudompheng, [arXiv:0805.1738](https://arxiv.org/abs/0805.1738), and, for Schur functions, Lemma 4.4 of Rietsch, [arXiv:math/0112022](https://arxiv.org/abs/math/0112022). The only thing added here is that, read as a statement about functions on subsets, it says $\varphi$ is a signed composition operator.

I checked the identity in step 5 in exact arithmetic for all $M\le 10$ and all $N$, and the three-algebra property directly from its definition on all triples of basis elements for every $(M,N)$ with $M\le 6$ and for $(7,3)$, and on random triples up to $(M,N)=(10,5)$.
