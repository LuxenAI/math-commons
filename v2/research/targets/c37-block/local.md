# The pair graph rules out the remaining block

Assume the normalized sign and coefficients from the [aggregate reduction](README.md). The only computation below is a graph count on eleven vertices, replayed by `python3 -IB check.py`. The graph counts are sorted assignments, so no graph isomorphism software is needed.

## Turn the cubic into a weighted graph

Identify a set with its indicator vector. Expand the Walsh characters in $T$ using $\chi_i=1-2x_i$. The empty and singleton values determine the constant and linear terms. Thus

$$T(S)=1-|S|+\sum_{ij\subseteq S}t_{ij}-\sum_{ijk\subseteq S} b_{ijk},\qquad
t_{ij}=\frac12\sum_{k\ne i,j} b_{ijk}=1+T(ij).$$

Each unordered subset is counted once. We have $t\in\{0,1,2\}$, at most $z$ doubled edges, $\sum t=27$ and $a_i=4-\sum_j t_{ij}$ by the singleton equations. Let $G$ be the graph of **zero** weights. It has at least 28 edges. Every triangle of $G$ forces $b_{ijk}\le-1$ by the ternary range of $T$. More generally, a positive $b$ needs at least two units of pair weight on its triple.

Write $A=\sum a_i^2\ge10$ and $L=\sum_{b<0}|b|$. Since $\sum b^2\ge18+2L$, the budgets give $L\le3$ at $z=0$ and $L\le1$ at $z=1$.

## If G has no triangles

A triangle-free graph with 28 edges on eleven vertices must be bipartite. Indeed, a shortest odd cycle of length $r\ge5$ is chordless and every outside vertex meets it at most twice. Otherwise some odd gap between consecutive neighbors on the cycle gives a shorter odd cycle. Thus on $n$ vertices the edge count is at most $r+2(n-r)+\lfloor(n-r)^2/4\rfloor$ by Mantel's theorem on the remaining vertices. This gives at most 26 for $n=11$ and 13 for $n=8$.

A bipartition of $G$ must have sizes 4 and 7 or 5 and 6. All within-part pairs have positive weight. Sizes 4 and 7 consume all 27 units inside the parts and give $A=4+7\cdot4=32$, already too large once the cost of $b$ is included.

With sizes 5 and 6 the two internal cliques use 25 units and give initial $a$ values 0 and $-1$ respectively. Two weight units remain.

* At $z=1$, two units across the cut give $A\ge14$, exceeding $31-18$. With one internal double and one crossing unit, $A\ge12$, with equality only when the double lies inside the smaller part and the crossing edge avoids its endpoints. Any larger $A$ is at least 14 since $A\equiv\sum a\pmod 2$. Equality forces $\sum b^2\le19$, hence $b\in\{0,1\}$. Every zero-weight pair now forbids positive $b$ on every containing triple by the pair equation. The doubled pair needs four triples, but has only three possible common neighbors.
* At $z=0$ both extra edges cross. If they are disjoint, $A=14$ and $L\le1$. Summing the pair equations across the cut gives total signed weight 2 on mixed triples, since each such triple crosses twice. Positive mixed weight is therefore at most 3. But the two crossing edges each need weight 2 and cannot lie in one triple. If they meet, $A=16$ and $b\in\{0,1\}$. Both positive mixed triples would have to contain both edges, which determine only one triple.

## If G contains a triangle

Delete a distinguished triangle and let $m$ count the edges remaining on eight vertices. In any eight-vertex graph with $m\ge17$ edges, summing the common-neighbor lower bound $d_i+d_j-8$ over edges gives at least $(4m^2/8-8m)/3>2$ triangles. Together with the deleted triangle this is impossible. Thus $m\le16$.

There are at least $28-3-m$ edges to the distinguished triangle. A vertex meeting it $j$ times adds $\binom j2\ge j-1$ triangles, so there are at least $1+(28-3-m)-8=18-m$ triangles overall. In particular $z=1$ is impossible, $m\ge15$, and $G$ has exactly 28 edges since $z=0$. If $m=15$ the eight-vertex graph must be triangle-free. If $m=16$ it has at most one triangle. A unique triangle would leave at most six edges on the other five vertices by Mantel, and at most five links to the triangle, allowing only 14 edges. Thus the eight-vertex graph is triangle-free and by the odd-cycle bound above it is bipartite. The only possibilities are $K_{4,4}$, $K_{4,4}$ minus one edge and $K_{3,5}$.

There are at least two negative units, so $A\le13$, hence $A\le12$. Since $\sum a=-10$, we have $\sum a_i(a_i+1)\le2$. No $a_i$ can equal 1, as all ten others would have to lie in $\{-1,0\}$ and could not sum to $-11$. Thus each $a_i=d_G(i)-6$ lies between $-2$ and 0.

[The checker](check.py) assigns each of the eight vertices a subset of the three distinguished vertices. Within each part, vertices of the same internal degree are interchangeable, so their masks can be sorted. It prunes degrees outside 4 through 6 on the eight vertices, more than three triangles, and excess edges. Of 126 assignments with the required edge count, 12 meet $A+18+2\#\{\text{triangles of }G\}\le35$. Every one gives $A=12$, two triples with zero positive edges and 110 with exactly one positive edge.

## The residual Fourier coefficients cannot fit

The two triangles force two $b=-1$ and all remaining coefficients are zero or one, since $\sum b(b-1)\le35-12-18=5$ and every summand is even. There are 20 positive coefficients. The zero-weight pair equations require exactly six positive triples with two positive edges, balancing the six negative incidences. The other 14 positive triples have all three edges positive.

Consequently $T=-1$ on the two empty triples, all 110 one-edge triples and the six two-edge triples with positive $b$. This already forces 118 negative values of $g_0$ on triples. The expanded function has exactly 234 negative triples by its layer profile. Of these, 33 use two block positions and one ordinary singleton. Another $3\cdot27=81$ use one block position and an ordinary pair with $t=1$, since $g_0(ij)=-1$ and $g_1(ij)=-1$ exactly when $t_{ij}=1$. The all-block triple has positive sign. Hence exactly 120 ordinary triples have $g_0=-1$. On at least 12 of the 14 all-positive-edge triples with $b=1$, we must therefore have $g_0=g_1=1$ because $T=0$ there.

Let $R=4(g_0+3g_1)$ be the part of $16h$ with no block frequency, and denote its cubic and quintic coefficients by $v_P,w_Q$. For an ordinary set $I$ write $r_I$ for the sum of all coefficients of $R$ on frequency sets containing $I$. We have $R(\varnothing)=-8$ and $R(i)=-16$, hence $r_i=4$. On any positive edge $R(ij)=-16$, so $r_{ij}=2$. Thus at each of the 12 or more triples $P$ just found,

$$16=R(P)=-8-2\cdot3\cdot4+4\cdot3\cdot2-8r_P,
\qquad v_P+\sum_{Q\supset P}w_Q=r_P=-3.$$

The block frequencies cost $3(12+22)=102$. The residual singleton cost is at least 26, and the sums of $v,w$ are $-74,50$. Hence

$$\sum v_P(v_P+1)+\sum w_Q(w_Q-1)\le256-102-26-74-50=4.$$

By integrality there are at most two units of deficit in total below $v\ge-1$ and $w\ge0$, since each unit costs at least two. Each unit affects at most $\binom53=10$ triples. The required equations demand at least $12\cdot2=24$ units counted with incidence, exceeding 20. This contradiction finishes the exclusion.
