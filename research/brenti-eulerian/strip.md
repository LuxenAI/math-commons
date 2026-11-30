# A finite test for the infinite Eulerian column strip

For any fixed number $K\ge2$ of leading columns, the following argument gives a computable cutoff beyond which every solid minor in these columns increases strictly under a one-row shift, apart from the constant first column. The same tail argument works for gapped column indices and consecutive rows. The finite replay tests solid minors. Throughout, $t=n+1$ is the permutation size for starting row $n$.

The [quasilinear theorem](quasilinear.md) improves the asymptotic rate. This simpler quadratic argument also gives the integer stopping test used in the 48-column replay.

## A quantitative tail estimate

Take an order $s$ and columns $b_1-1<\cdots<b_s-1$ with $1\le b_j\le K$. Sort a word of length $u$ with letters in $[b]$ by letter, breaking ties by original position. In the resulting permutation the sorted letters are weakly increasing, with strict increases at descents. Stars and bars gives Worpitzky's identity
$$
 b^u=\sum_{h=0}^{b-1}\binom{u+b-1-h}{u} E(u-1,h).
$$
In particular $0\le b^u-E(u-1,b-1)\le (u+1)(b-1)^u$ for $u\ge1$. The terms with $h\le b-2$ are bounded using $\binom{u+\ell}{u}/\binom{u+\ell-1}{u}=(u+\ell)/\ell\le u+1$. The column $b=1$ has zero error.

Divide column $j$ of the solid-row matrix by $b_j^t$. In row $a=0,\ldots,s-1$ its entry is $b_j^a(1-\epsilon_{a,j})$, where $0\le\epsilon_{a,j}\le(t+K)(1-1/K)^t$ and $\epsilon_{a,j}\le1$. With all errors set to zero its determinant is $V=\prod_{i<j}(b_j-b_i)>0$.
Let $W_{a,j}=b_j^a$ and let $H$ be the entrywise perturbation to $W$. Row $i$ of $W^{-1}$ consists of the power-basis coefficients of the Lagrange polynomial
$$
 \ell_i(x)=\prod_{v\ne i}(x-b_v)/(b_i-b_v).
$$
Write $F=W^{-1}H$ and let $\eta=(t+K)(1-1/K)^t$. For column $j$,
$$
 \sum_i |F_{ij}|
 \le \eta \sum_{i=1}^s\frac{\prod_{v\ne i}(b_j+b_v)}
 {\prod_{v\ne i}|b_i-b_v|}
 \le \eta\,\frac{(4K)^{s-1}}{(s-1)!}.
$$
Indeed the denominator is at least $(i-1)!(s-i)!$ by the integer gaps, while every numerator factor is at most $2K$. This product bound controls the errors **after** changing basis, avoiding a factorial-sized determinant expansion.

If the maximum column sum is below $1/(5K)$ then $|\det(I+F)-1|\le(1+\|F\|_1)^s-1<e^{1/5}-1<1/3$. Expand $\det(I+F)$ in principal minors and use Hadamard's bound on each minor by its product of column $1$-norms. The normalized determinant thus lies strictly between $2V/3$ and $4V/3$. Undoing the normalization multiplies the next-row determinant by an additional $\prod b_j\ge2$ relative to its predecessor, except for $s=b_1=1$. The bound on $\eta$ decreases with $t\ge1$. This proves both positivity and strict increase on the tail.

**An explicit quadratic bound.** Every starting permutation size $t\ge 8K^2$ suffices simultaneously for every order and column selection among the first $K$ columns. In fact $(4K)^{s-1}/(s-1)!\le e^{4K}$, $(1-1/K)^t\le e^{-t/K}$, and $5K(8K^2+K)\le45K^3<e^{4K}$ for $K\ge2$. The last inequality holds at two and $e^{4K}/K^3$ increases thereafter. The computational checker uses the sharper integer test with $(4K)^{K-1}/(K-1)!$, which bounds all the smaller orders.

Zhang’s Theorem 3.2.1 gives positivity on the first $k$ consecutive columns from permutation size $Ck^3\log k$. Zhang specifically suggests improving this dependence at the end of Chapter 3. The bound $8k^2$ improves the sufficient growth rate in the classical Eulerian case, also covers every column subset of that strip, and controls monotonicity. The [two-parameter extension](generalized.md) gives an explicit quadratic bound for Zhang’s Theorem 3.4.1 as well. [Zhang’s thesis, pp. 31 and 51](https://doi.org/10.7274/28786115.v1)

## Joining the finite and infinite ranges

The supplied checker computes outwards-rounded intervals with separate floor and ceiling contexts. Addition and multiplication of nonnegative quantities preserve the endpoint order. In condensation the subtracted product is rounded upwards for the lower endpoint and downwards for the upper endpoint. Both the numerator and center divisor must have positive lower endpoints before division. A comparison passes only when the current lower endpoint exceeds the previous upper endpoint, allowing equality solely in the constant first column. The finite calculation includes bottom row $T+K-2$, hence every order through $K$ checks the transition into the analytic tail starting at row $T-1$. If a solid starts above the diagonal its determinant is zero, and if it starts on the diagonal it equals one.

Consequently every admissible solid minor in a strip passing this test is positive, and all the solid minors in it satisfy Brenti’s monotonicity conjecture. Every admissible minor with arbitrary row and column gaps in the strip is then positive as well. To see the last implication, apply Mao’s consecutive-minor criterion on any finite row truncation. Its proof uses Fekete’s lemma on the selected column block and then fills gaps between selected columns; all those columns stay inside the strip. Equivalently, apply those same two induction steps directly to the rectangular truncation. [Mao, Theorem 2.5 and proof](https://arxiv.org/html/2608.29224v1#S2.SS1)

Use Python 3 and [check_strip.py](check_strip.py). The procedure provides a finite decision for positivity and monotonicity of solids at each fixed width if one uses exact integers for its finite part. The interval implementation may request more precision by failing a sign check. A uniform argument covering the finite parts for arbitrarily large $K$ would be needed for the full conjectures.

**Verified strip.** Run `python3 -I -B check_strip.py 48 --precision 260`. The integer inequality gives $T=6144$. The finite part certifies 7,242,592 comparisons, covering columns 0 through 47 and joining the analytic tail. The [integer square check](check_box.py) separately verifies all orders through index 128.
