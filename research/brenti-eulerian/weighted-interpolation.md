# A quasilinear sufficient bound for Eulerian minors

For the ordinary Eulerian triangle, any $s$ columns among the first $K\ge2$ and any $s$ consecutive rows form a positive minor once the starting permutation size $t$ satisfies
$$
                   t\ge12K\log(2K).
$$
Its determinant then increases strictly under a one-row shift, except for the constant first column. The logarithm is natural. For large $K$ this improves the independent quadratic estimate; for any given $K$ either sufficient cutoff can be used. The argument also applies to Zhang's two-parameter family as specified below. Zhang obtained a cubic-logarithmic sufficient bound for initial minors and suggested improving it. [Zhang, Theorems 3.2.1 and 3.4.1 and p. 51](https://doi.org/10.7274/28786115.v1)

## The row formula

Use zero-based column indices $j$. In the ordinary case set $x_j=j+1, c_j=1, B=1, L=K$. The entry at permutation size $u$ is
$$
 A_u(j)=\sum_{m=0}^j(-1)^m\binom{u+B}{m}c_{j-m}(x_j-m)^u. \tag{1}
$$
Indeed Worpitzky's identity gives $\sum_{j\ge0}(j+1)^u z^j=(\sum_j A_u(j)z^j)/(1-z)^{u+1}$; multiplying out yields (1).

For Zhang's positive integer parameters $b,d$ set $B=b+d,\ x_j=d+j,\ c_j=(B)_j/j!$ (rising factorial). Here $u$ is the one-based row number minus one, and $A_u(j)=T_{b,d}(u+1,j+1)$. The formal generating-series calculation in [the generalized proof](generalized.md) gives (1) with these parameters. Take $L=K+B$. For fixed positive real $b,d$ the same formula holds and one may take $L=\lceil K+B+\max(1,1/B)\rceil$. In every case $L\ge K$, $B\le L$, $x_j\le L$, and $c_{j-m}/c_j\le L^m$. In the real case the last inequality follows from $c_{j-1}/c_j=j/(j+B-1)\le\max(1,1/B)$ for $j\ge1$.

## A weighted bound in the Lagrange basis

Choose $s$ eligible columns with node set $X$, consisting of positive reals with integer gaps of at least one. Write the nodes in increasing order as $x_i$, indexing only the selected columns in this section. Define
$$
 W_{a,i}=x_i^a\ (0\le a<s),\qquad
 w_i=1/\prod_{h\ne i}(x_i-x_h),\qquad S=\operatorname{diag}(w_i).
$$
The polynomial $\ell_i(z)=w_i\prod_{h\ne i}(z-x_h)$ is the $i$-th Lagrange cardinal polynomial. Its ascending coefficients are row $i$ of $W^{-1}$. Let $H_L=\sum_{h=1}^{L}1/h$ for our integer $L$. The operator
$$
 D=S^{-1}W^{-1}\operatorname{diag}(0,1,\ldots,s-1)WS
$$
has off-diagonal entries $D_{i,l}=x_l/(x_l-x_i)$, since the unconjugated entry is $x_l\ell_i'(x_l)$. Its diagonal is $x_l\sum_{h\ne l}(x_l-x_h)^{-1}$. Each side of a selected node contributes at most $H_L$ to the reciprocal-distance sum. For the largest absolute column sum this gives $\|D\|_1\le4L H_L$.

The inclusion–exclusion terms also require evaluation at a node shifted down by $m$, including shifts to unselected nodes. Fix a selected node $x_l$. Write $v_i(y)=\ell_i(y)$, so $v(y)=W^{-1}(y^a)_{0\le a<s}$. For $m\ge1$,
$$
 \|w_l S^{-1}v(x_l-m)\|_1
 \le (1+2mH_L)\exp(2mH_L)\le\exp(4mH_L). \tag{2}
$$
For $i=l$, bound the product for $\ell_l(x_l-m)$ by $\prod_{h\ne l}(1+m/|x_l-x_h|)\le e^{2mH_L}$. For $i\ne l$, cancellation of the barycentric weights leaves an extra factor $m/|x_l-x_i|$ times the same product with factors $i,l$ omitted. Summing over $i$ proves (2). This works on arbitrary gapped selections.

## The error bound

For consecutive rows $t+a$, divide column $j$ by $c_jx_j^t$, obtaining $W+R$. Its determinant is $\det W\det(I+F)$, with $F=S^{-1}W^{-1}RS$. In column $j$, the $m$-th correction in (1) has scalar factor $(-1)^m(c_{j-m}/c_j)(1-m/x_j)^t$. After the change of basis its remaining vector is
$$
 \binom{(t+B)I+D}{m}\, w_l S^{-1}v(x_l-m),\quad x_l=x_j,
$$
where $l$ is the selected-node index and $j$ is the original column. This follows by conjugating each factor of the polynomial in $\operatorname{diag}(a)$. Since $m\le j<K$, the operator norm of the matrix binomial is at most $(t+B+4L H_L+K)^m/m!$. Also $0\le(1-m/x_j)^t\le e^{-mt/L}$, because $x_j-m>0$. The column ratios, (2), and submultiplicativity now give
$$
 \|F\|_1\le e^z-1,\qquad
 z=L e^{4H_L}(t+2L+4LH_L)e^{-t/L}. \tag{3}
$$
The summation producing the exponential retains the factor $1/m!$ and starts at $m=1$.

For $t\ge12L\log(2L)$, the bound in (3) decreases with $t$. At the lower endpoint use $e^{4H_L}\le e^4L^4$, $H_L\le2\log(2L)$ and $2\le2\log(2L)$. These give $z\le22e^4 L^6\log(2L)/(2L)^{12}<1/(20L)$. Indeed $\log(2L)\le L$ for $L\ge2$ and $440e^4<2^{12}2^4\le2^{12}L^4$. It follows that $\|F\|_1<1/(5L)$. Expansion in principal minors and Hadamard's inequality give
$$
 |\det(I+F)-1|\le(1+\|F\|_1)^s-1<e^{1/5}-1<1/3.
$$
Thus both consecutive normalized determinants lie strictly between $2\det W/3$ and $4\det W/3$. Undoing the positive factors gives positivity, and strict increase if the node product is at least two. In the ordinary and positive integer cases this includes every minor except the constant first column when its node equals one. For positive real parameters this proves tail positivity; once $d\ge1$, every multi-column node product is at least two and the first column alone is exactly $d^t$. The generalized bound therefore also has order $K\log K$ for each fixed positive $b,d$.

The [coefficient-extraction proof](quasilinear.md) yields the same cutoff directly. The [rational checker](check_quasilinear.py) exercises this second derivation.
