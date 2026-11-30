# Minimum boundary width for full-norm summation by parts

**Priority finding, 30 November 2026.** The standard width and the moment equations are already in the literature. I found no earlier proof that a smaller boundary block is impossible at every maximal order, and no earlier derivation of the particular scalar obstruction used here. Two elements of the method also have direct precedents. The compatibility equation goes back to Kreiss and Scherer, and Coulombel uses Gregory coefficients to exclude positive diagonal norms in a different parameter regime. The remaining candidate contribution is the use of a polynomial vanishing on every boundary node to force a nonzero scalar at the first excluded width, together with its all-order evaluation. This is a bounded literature finding. The [previous proof](minimum-width.md) and the extension below await independent mathematical review.

## What previous authors obtained

Here the grid is the uniform half-line, the first derivative uses the standard centered interior stencil of order $2s$ and half-width $s$, and the norm equals $\operatorname{diag}(H,I)$ for a symmetric positive-definite $r\times r$ block. Boundary order at least $\tau$ means every boundary row is exact on polynomials of degree through $\tau$. Width counts grid values in the norm block. The number of nonzero diagonals is another quantity studied in the literature.

| Source and location | What it establishes for the comparison |
| --- | --- |
| Kreiss–Scherer (1974), pp. 209–210, equations (2.25)–(2.26), Lemma 2.3 and Table 2 | Gives general full-norm compatibility equations and explicit positive examples for boundary orders 3 and 5. The finite-order lemma constrains the interior stencil. The scanned text supplies no all-order lower bound on the block width. [Original chapter](https://doi.org/10.1016/B978-0-12-208350-1.50012-1) · [Searchable scan](https://www.scribd.com/document/1040625524/9d0262e6039e17b03a7df6536162b696) |
| Kreiss–Scherer (1977), pp. 2.9–2.10, Lemmas 2.9–2.10 and Theorem 2.2 | Lemma 2.9 lifts a positive-definite moment matrix to the norm block when $r\ge\tau+1$. At smaller width the evaluation matrix has dependent columns, so its Gram matrix need only be positive semidefinite. Lemma 2.10 addresses the extra restriction that the first node decouple. Theorem 2.2 proves existence with $r$ sufficiently large for positivity. [Original manuscript, scans 15–16](https://user.it.uu.se/~kot25782/fulltext/Scherer77.pdf#page=15) |
| Strand (1994), abstract and tables as reported in Sjögreen–Yee | Reports full positive norms at $\tau=3,5$ and optimizes the operator bandwidth. Access to Strand's original article here was limited to its publisher abstract. Sjögreen–Yee attribute the square moment-system solvability at $r=\tau+1$ to Strand. [Strand](https://doi.org/10.1006/jcph.1994.1005) |
| Olsson (1995), Proposition 2.1, p. 1037 | States arbitrary-order existence at boundary order $2p-1$ for interior order $2p$, leaving the block size unspecified. [Article](https://doi.org/10.2307/2153482) · [Proposition in the original scan](https://electronicsandbooks.com/edt/manual/Magazine/M/Mathematics%20of%20Computation/1960-2002/pdf/1995_v064_n211/2153482.pdf#page=3) |
| Sjögreen–Yee, discussion after (15) and Table 1 | Calls $r=p+1$ optimal for a full norm with odd boundary order $p$. Explicitly distinguishes solving the square linear system from positivity at that width. Comparing the counts of equations and unknowns gives no proof of inconsistency at $r=p$. Table 1 lists known full-norm examples up through boundary order seven. [Paper](https://digital.library.unt.edu/ark%3A/67531/metadc891120/m2/1/high_res_d/919229.pdf) |
| Hicken–Zingg, §2, p. 4, immediately after (3) and Proposition 1 | Explicitly credits Kreiss–Scherer with existence for the full norm at $r=2s$, $\tau=2s-1$. Restates the compatibility equations. The cited passage gives a sufficient width. [Paper](https://arxiv.org/pdf/1103.5182#page=4) |
| Coulombel (2026), §3.5 question 1, Theorems 7.1–7.3, Theorem 8.1 and (8.31) | Poses the general $(s,r,\tau)$ existence question. Describes $r\ge\tau+1$ as a sufficient hypothesis in his construction. Proves existence at maximal order conditionally and verifies the first four cases. His diagonal-norm nonexistence theorem uses Gregory coefficients, a Pochhammer integral, and a sign argument at $r=2s$, $\tau=s$. The parameters and norm class differ from the full-norm obstruction here. [Existence question](https://hal.science/hal-05699271v1/document#page=44) · [Conditional result](https://hal.science/hal-05699271v1/document#page=91) · [Gregory formula](https://hal.science/hal-05699271v1/document#page=112) |

The texts give different accounts of fixed-width sufficiency. Historical credit for the width-$2s$ construction should be retained. A narrower, reproducible description of the project's work is that it supplies the positivity input in Coulombel's formulation and proves an explicit obstruction at width $2s-1$. Searches by boundary-block dimension, minimum width, accuracy barriers, general, full and restricted norms, and the citation chain above located no earlier all-order exclusion in the stated class. Literature on diagonal norms includes an exact existence search over triples, with different allowed boundary accuracies. The search did not cover every dissertation, paywalled article or citation index. [Construction in Coulombel's formulation](summation-by-parts.md) · [Albin–Klarmann on diagonal norms](https://arxiv.org/abs/1403.5750)

## Extension to every odd boundary order

Let $R_s(\tau)$ be the least admissible block size $r\ge s$ giving boundary accuracy **at least** $\tau$. If $1\le\tau\le 2s-1$ is odd, then

$$ R_s(\tau)=\max\{s,\tau+1\}, $$

except that $R_1(1)=1$. The maximal-order case is the [earlier theorem](minimum-width.md). The proof below treats every smaller odd accuracy in Coulombel's §3.5 question 1.

**Upper bound.** Write $\tau=2p+1$. The known positivity bound $\rho_p\le 2p+1$ and Coulombel's Theorem 7.1 supply a positive norm and a derivative exact through degree $\tau$ for every $r\ge\max\{s,\tau+1\}$. This also covers $s>\tau$, in which case the definition $r\ge s$ gives the matching lower bound. [Derivation and references](summation-by-parts.md)

**Lower bound for $s\le\tau<2s-1$.** Any smaller feasible block can be padded to $r=\tau$ by adjoining identity weights and leaving the derivative unchanged. Newly reclassified boundary rows already differentiate through degree $2s$. It suffices to exclude $r=\tau$. Put $N=r+1$, which is even and strictly less than $2s$. Let $v_j(x)=x^j/j!$, let $V$ evaluate $v_0,\ldots,v_r$ at $0,\ldots,r-1$, and set $S=V^THV$. The polynomial degree used to form the moment matrix is now $r$. The derivation of equations (1)–(3) in the [maximal-order proof](minimum-width.md) needs only exactness through that degree. It gives

$$ S_{0,j}=M_{0,j+1}\quad(0\le j<r),\qquad S_{0,r}=M_{0,N}-\tfrac12\sum_{i=0}^N(-1)^i M_{i,N-i}. $$

For clarity, write $D(t)=\sum_{h=1}^s\alpha_h(e^{ht}-e^{-ht})$ for the fixed centered stencil. Each positive-degree $M_{0,j}$ is the coefficient of $t^j$ in $e^{rt}D(t)/(e^t-1)$. As $D(t)=t+O(t^{2s+1})$, division by $e^t-1$ leaves an error of order $2s$. Thus $M_{0,j}=B_j(r)/j!$ through $j=N$. In the alternating sum, the finite binomial expansion in the two crossing-node powers produces $2\sum_h\alpha_h h^{N+1}/N!$. This vanishes because $3\le N+1\le 2s-1$ and the centered stencil differentiates $x^{N+1}$ exactly at zero. These identities give $S_{0,j}=L_r(v_j)$ for every $0\le j\le r$, where $L_r(x^j)=B_{j+1}(r)/(j+1)$.

Take $f(x)=\binom{x}{r}$ and let $g$ be its coefficient vector in the $v_j$ basis. Every one of its $r$ boundary samples vanishes, so $Sg=0$. On the other hand $e_0^TSg=L_r(f)$. For $P(x)=\binom{x}{N}$ one has $P(x+1)-P(x)=f(x)$ and $P(r)=0$. The Bernoulli identity $L_r(P(x+1)-P(x))=P(r)-\int_0^1 P(x)\,dx$ now gives

$$ e_0^TSg=-\int_0^1\binom{x}{N}\,dx>0. $$

The strict sign follows because $N$ is even and there are $N-1$ negative factors for $0<x<1$. This contradiction rules out width $\tau$ and, by padding, all smaller admissible widths. For instance, at $s=3$, $r=\tau=3$, the obstruction is $19/720$. Direct rational elimination in the original boundary equations gives coefficient and augmented ranks $(9,10)$ there, and $(25,26)$ for $s=4$, $r=\tau=5$. For $\tau=2s-1$, the centered-stencil error contributes an additional term to this integral, as handled in the [maximal-order argument](minimum-width.md). The ordinary forward boundary difference with norm weight $1/2$ gives $R_1(1)=1$.

**Even target orders.** Monotonicity and the neighboring odd orders imply

$$ \max\{s,\tau\}\le R_s(\tau)\le \max\{s,\tau+2\}\qquad(2\le\tau\le 2s-2,\ \tau\ \text{even}). $$

These bounds coincide when $s\ge\tau+2$. In the remaining range this argument does not decide among the admissible integers within the interval. At $\tau=0$, width $s$ always suffices by the order-one result. The odd-order proof does not assert novelty for individual low-order cases or classify other grids, norm classes or interior stencils.
