# A twenty-bit obstruction from the Turán density of three-graphs

<!-- digest -->
Local proof candidate. Every Boolean function of real degree at most six has sensitivity at most 19. No symmetry or block structure is assumed.
The new step in this argument is to turn a small Fourier energy deficit into a nearly forbidden-subgraph-free triple system. Independent review and a priority check are separate tasks.
A degree-six witness of sensitivity 19 would still improve the C37 exponent.
<!-- /digest -->

Let $B_6$ be the largest sensitivity of a Boolean function of real multilinear degree at most six, over all dimensions. We prove **$B_6\le19$**. If sensitivity were at least 20, choose a witnessing input, translate it to zero by complementing input bits, complement the output if needed, and fix all but twenty sensitive coordinates to zero. These operations do not increase degree. The resulting function $f$ on twenty bits would satisfy $f(0)=0$ and $f(e_i)=1$ for every $i$.

The external result we use is [Baber and Talbot, *Hypergraphs do jump*, Theorem 2.2](https://arxiv.org/pdf/1004.3733#page=8), giving $\pi(K_4^-)\le0.2871$ for the 3-uniform hypergraph with three edges on four vertices. Their theorem uses computer-assisted flag algebra bounds. We invoke the published result without rerunning that computation. [The arithmetic replay](check.py) checks the numerical identities in this note.

## 1. A signed layer inequality with only twelve units of slack

Identify subsets with their indicators and write

$$F=32(1-2f)=\sum_{|S|\le6}c_S\chi_S,\qquad \chi_S(x)=(-1)^{\sum_{i\in S}x_i}.$$

The $c_S$ are integers. Boolean Möbius inversion gives integral multilinear coefficients of $f$, and substituting $x_i=(1-\chi_i)/2$ in $64f$ clears all denominators. Parseval gives $\sum c_S^2=1024$. Set $a=c_\varnothing$ and $A_j=\sum_{|S|=j} c_S$.

Use the following weights on **sums**, with omitted layers weighted zero.

| Input weight $t$ | 0 | 1 | 2 | 18 | 20 |
|---|---:|---:|---:|---:|---:|
| $y_t$ | 1320 | −192 | 15 | 1 | −72 |

Let $L=\sum_x y_{|x|}F(x)$. The prescribed values at zero and singletons and the most favorable signs on the other layers give

$$L\ge32(1320+192\cdot20-15\cdot190-190-72)=65536.$$

A frequency of size $j$ contributes $d_j c_S$, where $d_j=\sum_t y_t [u^t](1-u)^j(1+u)^{20-j}$. In increasing order these multipliers are $(448,64,64,-64,-64,32,64)$. Consequently

$$\frac{L-65536}{64} + \sum_{S\ne\varnothing}\left(c_S^2-\frac{d_{|S|}}{64}c_S\right)=a(7-a)\le12.$$

Each summand on the left is nonnegative by integrality, so $0\le a\le7$. An unaccepted pair would cost 15 in the first term, and an accepted full set would cost 72. Thus every pair is accepted and the full set is rejected.

## 2. Make the sign invariant under complementation

There is at least one accepted input of weight 19. To see this, evaluation at the opposite corners gives $\sum_{j\text{ odd}}A_j=0$. At the origin, each incident sum $\sum_{S\ni i}c_S$ is 32 by flipping bit $i$, so $\sum jA_j=640$. If every complementary singleton were rejected, the analogous sum at the opposite corner would give $\sum(-1)^j jA_j=0$. Hence $\sum_{j\text{ odd}}jA_j=320$, or $A_5-A_1=160$. Yet Section 1 gives $A_5\le24$ and $A_1\ge-6$, since $c^2-c/2\ge |c|/2$ and $c^2-c\ge2\max(-c,0)$ for integral $c$.

Write $F=E+O$ for its even and odd frequency parts. At each input these are the half-sum and half-difference of the two opposite values, so exactly one is nonzero and equals a sign times 32. Choose $i$ with accepted complementary singleton and replace $F$ by $E+\chi_{\{i\}}O$. This is still a sign times 32, has degree at most six since $O$ has degree at most five, and has only even frequencies. The normalization survives since the only potentially changed singleton is $e_i$, where $O(e_i)=0$. Apply Section 1 again to this new function and reuse the notation for it.

## 3. Most four-sets contain at most two rejected triples

For any $I$ put $r_I=\sum_{S\supseteq I} c_S$. Expanding the characters gives
$F(X)=\sum_{I\subseteq X}(-2)^{|I|}r_I$. Thus $r_i=32$, $r_{ij}=16$ and $r_P=8 f(P)$ for each triple $P$. Summing the first two identities and using $F(0)=32$ gives

$$A_2+A_4+A_6=32-a,\qquad 2A_2+4A_4+6A_6=640,\qquad A_2+6A_4+15A_6=3040.$$

Their solution is $(136-3a,-496+3a,392-a)$. The number of accepted triples is $(4A_4+20A_6)/8=732-a$. Let $H$ consist of the **rejected** triples. It has $408+a$ edges.

For a four-set $Q$ with $t$ accepted triples, the same expansion gives

$$r_Q=c_Q+\sum_{S\supset Q,\ |S|=6}c_S=-8+4t-4f(Q).$$

At a four-set put $\max(0,-1-c_Q)$ deficit units, and at a six-set put $\max(0,-c_S)$ units. Each unit costs at least two in Section 1 because quartic coefficients pay $c(c+1)$ and sextic ones pay $c(c-1)$. There are at most six units in total. Every $Q$ therefore has $r_Q\ge-1-6=-7$, ruling out $t=0$. Call $Q$ bad if it contains three edges of $H$. Then $t=1$ and $r_Q\le-4$, so at least three units have supports containing $Q$. Each unit covers at most $\binom64=15$ four-sets. There are at most 30 bad four-sets.

## 4. Repair the hypergraph and blow it up

Delete an edge of $H$ in at least two currently bad four-sets while such an edge exists. Deletion cannot create a bad set, and none initially had four edges. If $u$ bad sets remain, this phase used at most $(30-u)/2$ deletions. The remaining bad sets have disjoint **edge sets**, even if their vertex sets meet.

Each remaining bad set supplies three distinct edges paired with at least three covering units, hence at least nine incidences of the form (edge, unit). No incidence repeats between remaining bad sets. One unit can contain at most $\binom63=20$ edges, so $9u\le120$ and $u\le13$. Deleting one more edge per remaining bad set uses at most $\lfloor(30+13)/2\rfloor=21$ deletions in total. The resulting $K_4^-$-free three-graph has at least 387 edges.

Replace each vertex by $m$ clones, taking all transversal copies of each retained edge. Every pair of vertices of $K_4^-$ belongs to an edge. Thus a copy in this blow-up would use four distinct clone classes and project to a copy in the original graph. These free blow-ups have limiting density at least

$$\lim_{m\to\infty}\frac{387m^3}{\binom{20m}3}=\frac{6\cdot387}{20^3}=0.29025>0.2871,$$

contradicting Theorem 2.2. This proves the claimed bound. It leaves the [sensitivity-19 target](../../../../bank/open/degree-sensitivity-c37.json) open.
