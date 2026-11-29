# No integer is a singular Bernoulli Hankel parameter

For every integer $m$ and $d\ge0$, the determinant of $H_d(m)$ is nonzero. In fact its 2-adic valuation depends only on $d$. Thus at integer $m$ every leading principal minor is also nonzero and ordinary unpivoted symmetric elimination on the Hankel form has no zero pivots.

Write $v_2$ for the exponent of 2 in a nonzero rational, and set $v_2(0)=+\infty$. Since $H_d(m+1)-H_d(m)=v(m)v(m)^T$ with integral entries, the matrix at integer $m$ differs from $H_d(0)$ by an integral matrix, also for negative $m$. In indices $0,\ldots,d$ the entry $(0,0)$ has valuation $-1$. All other entries whose indices have the same parity are integral, because $B_{2j+1}(0)=0$ for $j\ge1$. The entry $(2a,2b+1)$ and its transpose have valuation
$$
-2-v_2(a+b+1).
$$
Indeed $2B_{2r}(0)$ is a 2-adic unit for every $r\ge1$. For a short verification multiply the usual Bernoulli recurrence in degree $2r$ by 2. With $B_1=-1/2$, its right side after solving for $(2r+1)2B_{2r}$ is $-2+(2r+1)-\sum_{j=1}^{r-1}\binom{2r+1}{2j}2B_{2j}$. Inductively this is integral at 2 and congruent to one: the intervening even binomial coefficients sum to $2^{2r}-1-(2r+1)$, an even integer. The denominator $2r+1$ is odd. Adding integers to these strictly negative-valuation entries preserves their valuations.

## A dyadic matching lemma

Let $A,B$ be disjoint intervals of consecutive integers, of the same finite length. Among all bijections matching $a\in A$ to $b\in B$, there is a unique one maximizing $\sum v_2(a-b)$. For modulus $2^s$, the number of matched pairs sharing a residue is at most
$$
M_s(A,B)=\sum_{r\bmod2^s}\min(\#A_r,\#B_r).
$$
The objective equals the sum of these matching counts over $s\ge1$. At a large enough modulus every element lies alone in its residue. Work from that level down towards modulus one, keeping all already matched pairs. In each residue a maximum matching leaves at most one unmatched element: the count difference is at most one since both intervals have the same length. On joining the two child residues there is therefore at most one possible new pair, and it is forced precisely when their residual elements come from opposite intervals. This rule achieves $M_s$ at all levels and matches every element at the root. Conversely any maximizing matching must achieve every level bound, since they can be achieved simultaneously. Starting at the leaves proves uniqueness of the matching, including forced final pairs at modulus one.

## The unique lowest-valuation term

Assign each matrix entry weight minus its valuation. Terms in the determinant with any zero entry may be discarded. For $d+1=2n$, the even-to-odd half of a permutation consists of distinct matches between $A=[0,n-1]$ and $B=[-n,-1]$, identifying $b$ in column $2b+1$ with $-b-1$. Every such entry contributes $2+v_2(a-(-b-1))$. If $s$ even-to-odd matches are used, there are also $s$ odd-to-even matches. In each direction, the sum of $v_2$ over a partial matching is bounded by $T=\sum_{j\ge1}M_j(A,B)$. The total weight is bounded by $4s+2T+1$, since only entry $(0,0)$ can supply positive weight within one parity. If $s<n$, this is strictly less than $4n+2T$. With $s=n$, the lemma gives a unique optimal bijection in each direction and the weight $4n+2T$ is attained.

For $d+1=2n+1$ the even side instead has labels $0,\ldots,n$. Put $A=[1,n]$, $B=[-n,-1]$ and $T=\sum_{j\ge1}M_j(A,B)$. Adding $0$ to $A$ leaves these bounds unchanged: in residue zero modulo any $2^j$ the two original intervals each have $\lfloor n/2^j\rfloor$ elements. Hence even a partial matching using the extra label gives a total $v_2$ at most $T$ in each direction. The maximum weight is $4n+2T+1$, attained by using $(0,0)$ and the unique maximizing bijections on the remaining two equal sides. To reach that value requires all $n$ cross pairs in each direction and the $(0,0)$ entry, so the maximizing term is unique. The empty intervals at $n=0$ give the scalar determinant.

The unique maximal weight in either case is the unique least valuation among the nonzero determinant terms. Such a term cannot cancel: after dividing through by its power of two the sum is a 2-adic unit. All weights in the winning term are independent of the integer $m$, as claimed.
