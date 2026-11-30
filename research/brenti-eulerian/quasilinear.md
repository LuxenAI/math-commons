# A quasilinear bound for Eulerian minors in the first $K$ columns

**Theorem.** Choose any $s$ increasing columns among the first $K\ge2$ of the ordinary Eulerian triangle and take $s$ consecutive rows. If the first row counts permutations of size $t$, then

$$ t\ge 12 K\log(2K) $$

suffices for strict positivity of the minor and strict increase when every row is shifted by one. The sole exception to strict increase is the constant first column taken alone. The logarithm is natural. The cutoff holds uniformly in the order and in the gaps between the selected columns. Zhang proved a sufficient bound of order $K^3\log K$ for initial minors and specifically suggested improving it. This theorem reduces the sufficient growth rate to $K\log K$ and also treats columns with gaps. The finite rows before the cutoff still need a separate argument or computation for each width. [Zhang's thesis, Theorems 3.2.1 and 3.4.1, and p. 51](https://doi.org/10.7274/28786115.v1) · [Finite-strip certificates](strip.md)

## A single row formula

Use zero-based column numbers $j$. Let $A_u(j)$ count permutations of size $u$ with $j$ descents. In the ordinary case put $x_j=j+1$, $c_j=1$, $B=1$, and $L=K$. Then

$$ A_u(j)=\sum_{m=0}^{j}(-1)^m\binom{u+B}{m}c_{j-m}(x_j-m)^u. \tag{1} $$

Indeed the ordinary row-generating polynomial divided by $(1-z)^{u+1}$ equals $\sum_{j\ge0}(j+1)^u z^j$ by Worpitzky's identity. Multiplying back and taking the $j$th coefficient yields (1).

For Zhang's family with positive integers $b,d$, use $A_u(j)=T_{b,d}(u+1,j+1)$, $B=b+d$, $x_j=d+j$, $c_j=(B)_j/j!$, where $(B)_j$ is the rising factorial, and take $L=K+B$. Formula (1) follows from the analogous generating series. Positive real $b,d$ obey the same formula with $L=\lceil K+B+\max(1,1/B)\rceil$. In all cases, $L$ is an integer and $K,B,x_j\le L$ for the selected columns. Also $x_j-m>0$ in (1). In the integer-parameter case $c_{j-m}/c_j\le1$. In the real case $c_{j-1}/c_j=j/(B+j-1)\le\max(1,1/B)$ for $j\ge1$. We use the single bound $c_{j-m}/c_j\le L^m$ throughout. [Generating series for the two-parameter triangle](generalized.md)

## Interpolation at a shifted node

Write $X$ for the selected nodes $x_j$. For $x_i\in X$ put $\Omega_i=\prod_{h\ne i}|x_i-x_h|$ and let $\ell_i(y)=\prod_{h\ne i}(y-x_h)/(x_i-x_h)$ be its Lagrange polynomial. Indices in these products range over the selected nodes. Write $W_{a,i}=x_i^a$, $0\le a<s$. The coefficient row of $\ell_i$ is row $i$ of $W^{-1}$.

Divide the $j$th selected column by $c_jx_j^t$. Formula (1) gives $W+R$, where the terms with $m\ge1$ make up $R$. Let $Q=\operatorname{diag}(\Omega_i)$ and $F=QW^{-1}RQ^{-1}$. Then the normalized determinant equals $\det W\det(I+F)$. For any selected node $x_j$, the contribution of index $m\ge1$ to $F_{ij}$ is

$$ (-1)^m\frac{c_{j-m}}{c_j}\left(1-\frac{m}{x_j}\right)^t [z^m](1+z)^{t+B}\frac{\Omega_i}{\Omega_j}\,\ell_i\big((x_j-m)(1+z)\big). \tag{2} $$

In fact the coefficient that multiplies $(x_j-m)^a$ before applying $W^{-1}$ is $[z^m](1+z)^{t+B+a}$. This proves (2) for arbitrary selected columns. The shifted node $x_j-m$ can be absent from $X$.

Suppose $t\ge12L\log(2L)$ and integrate on $|z|=1/t$. For $y=(x_j-m)(1+z)$, the distance from $x_j$ is at most $m+L/t\le m+1$. For $i=j$, the absolute weighted Lagrange factor in (2) is bounded by $\prod_{h\ne j}(1+(m+1)/|x_j-x_h|)$. For $i\ne j$ its bound is the product over $h\ne i,j$ with an additional factor $(m+1)/|x_j-x_i|\le m+1$. On either side of $x_j$ the distances are distinct positive integers at most $K-1$. Thus each side contributes at most

$$ \prod_{h=1}^{K-1}\left(1+\frac{m+1}{h}\right)=\binom{K+m}{m+1}\le (2L)^{m+1}. $$

These bounds also apply to a single selected node by the empty product. On the circle, $|(1+z)^{t+B}|\le e^{(t+B)/t}\le e^2$. For non-integral $B$ use the branch analytic at zero. Cauchy's coefficient estimate supplies the factor $t^m$ in (2). Together with $(1-m/x_j)^t\le e^{-mt/L}$ and the $c$-ratio bound, the largest absolute column sum satisfies

$$ \|F\|_1\le e^2 L(2L)^2\sum_{m\ge1}(m+1)q^m,\qquad q=L t(2L)^2 e^{-t/L}. \tag{3} $$

The extra factor $L$ outside the sum bounds the number of selected nodes. To check the constants, put $t_0=12L\log(2L)$. For $L\ge2$, $t_0\le(2L)^3$, using $\log(2L)\le L$. The function $t e^{-t/L}$ decreases for $t\ge t_0$, so $q\le\tfrac12(2L)^{-6}<1/8$. Since $\sum_{m\ge1}(m+1)q^m=q(2-q)/(1-q)^2\le3q$ in this range,

$$ \|F\|_1\le\frac{3e^2 L}{2(2L)^4}<\frac1{5L}. $$

The last inequality follows from $15e^2<32L^2$ for $L\ge2$.

## Positivity and strict growth

Expanding $\det(I+F)$ in principal minors and applying Hadamard's bound to each gives

$$ |\det(I+F)-1|\le(1+\|F\|_1)^s-1<e^{1/5}-1<1/3. $$

Hence the normalized determinant lies strictly between $2\det W/3$ and $4\det W/3$, with $\det W=\prod_{i<j}(x_j-x_i)>0$ in increasing node order. This holds at $t$ and at $t+1$. The ratio of the column normalizations from one row shift is $\prod_{x\in X}x$. The unnormalized determinant is therefore positive and increases strictly whenever this product is at least two. In the ordinary and positive-integer cases every selection has this property except the single node $1$, whose column is constant. For positive real parameters the same cutoff $12L\log(2L)$ guarantees positivity, and strict growth under the stated product condition. The first column of the generalized triangle alone is exactly $d^t$.

The [second derivation](weighted-interpolation.md) bounds the same perturbation with differentiation matrices. A [rational replay](check_quasilinear.py) compares it against the original entries and tests row shifts on six parameter choices.
