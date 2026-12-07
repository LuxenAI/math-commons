# Erdős Problem 1080 (yes/no)

**Label: verified** · problem `fc-erdos-1080` (benchmark) · run `20261207-052943-ef3e`

Label notes:
- review came from the same runtime (allowed by policy for this label)
- boolean answer: the commitment check alone has a 50% guess rate

Policy: a review from the same runtime was allowed for this label (`--allow-same-runtime`).

## Statement

Let $G$ be a bipartite graph on $n$ vertices such that one part has $\lfloor n^{2/3}\rfloor$
vertices. Is there a constant $c>0$ such that if $G$ has at least $cn$ edges then $G$ must
contain a $C_6$?

Source: https://github.com/google-deepmind/formal-conjectures/blob/9097e2f90e66d2f6244209cb1c07f7120d17ec53/FormalConjectures/ErdosProblems/1080.lean (Apache-2.0 (formal-conjectures)). Statement sha256 81ceee42703b.

## Answer

Submitted: `false` (boolean). Matches the sealed answer.

The answer is no: no constant c works. Take n = 2q^5 with q = 2^k. The small part is m = ⌊n^{2/3}⌋ points of the elliptic quadric Q^-(5,q), all with x1 ≠ 0. The large part is the (q^3+1)(q^2+1) totally singular lines of the quadric, padded with isolated vertices. The quadric has no totally singular 3-space, so its incidence graph has no C6. Every point lies on q^2+1 lines, so the graph has at least 2^{-4/3} q^{1/3} n ≈ n^{16/15} edges, which exceeds cn once q is large enough.

## Checks

| Check | Result | Detail |
|---|---|---|
| Answer commitment | pass | matches the commitment |
| Independent review | pass | by `claude:manual:wf-review-1` (same-runtime), bound to 30a11dd9ee5e |

## Steps and tokens

| # | Role | Runtime | Status | Tokens | Budget |
|---|---|---|---|---|---|
| 1 | attack | claude (claude-opus-5-5) | ok | 152,028 | 2,500,000 |
| 2 | review | manual | ok | n/a | 800,000 |

Total: 152,028 tokens (runtime-reported; zero-token stages are deterministic; 1 manual step(s) report no usage, so this undercounts).

## Review defects

- **minor** (PROOF.md §C4 last line ('e(G) >= ½ n^{2/3} q^2 = 2^{-4/3} n^{16/15}') and the Result paragraph ('about 2^{-4/3} n^{16/15}')) D1. The equality is false. With q = (n/2)^{1/5}, ½ n^{2/3} q^2 = 2^{-7/5} n^{16/15}, which is about 0.379 n^{16/15}, not 2^{-4/3} n^{16/15} (about 0.397). The actual edge count is m(q^2+1), about 2^{-2/5} n^{16/15}; the exact ratio e/n^{16/15} is at least 0.7579 for q = 2^k. So the inequality e(G) >= 2^{-4/3} n^{16/15} still holds, but not by the displayed chain, and 'about 2^{-4/3}' misstates the constant. This side remark does not affect the main result (e(G) > cn). Repair: write 2^{-7/5} n^{16/15}, or state e(G) ~ 2^{-2/5} n^{16/15}.
- **minor** (PROOF.md §S and ANSWER.json claim S) D2. Claim S says 'computed' and points to scripts/check_quadric.py, but the script is not in the review packet, so the claim cannot be reproduced from the submitted files; at most the stated output supports it. It is labelled illustration only and the proof does not use it. My own independent script reproduced the q = 2, 3, 5 numbers and added q = 4 (char 2), with incidence girth 8 in every case. Repair: include the script, or drop or mark the claim as unverifiable.
- **minor** (PROOF.md §C4, 'The large part fits') D3. 'The gap grows with q' is asserted without argument. Repair, one line: divide by q^5; the right side becomes 2^{2/3} q^{-5/3} + q^{-2} + q^{-3} + q^{-5}, which decreases in q and is about 0.237 <= 1 at q = 4.
- **minor** (PROOF.md, Result and the remark that no claim is cited) D4. The write-up never says that the answer 'no' is already known. The source statement's docstring credits De Caen and Szekely (1992) and lists Lazebnik, Ustimenko and Woldar (1994). The fact that Q^-(5,q) is the generalized quadrangle GQ(q,q^2), whose incidence graph has girth 8, is classical. The first-principles proof is valid as a replication, but its evidence level should be stated relative to the literature. Repair: add a one-line attribution.

## Proof (as submitted)

### Erdős Problem 1080: the answer is **no**

**Result.** No constant works. For every $c>0$ there are infinitely many $n$ and bipartite graphs $G$ on $n$ vertices with no $C_6$, where one part has exactly $\lfloor n^{2/3}\rfloor$ vertices and $G$ has more than $cn$ edges. In fact the edge count can be about $2^{-4/3}n^{16/15}$. The graphs are subgraphs of the point–line incidence graph of the elliptic quadric $Q^-(5,q)$.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | The quadratic space $V$ (defined below) has no totally singular subspace of dimension 3. | proved | §C1 |
| C2 | The point–line incidence graph $\Gamma_q$ of $V$ has no $C_6$. | proved | §C2, uses C1 |
| C3 | $\Gamma_q$ has $(q+1)(q^3+1)$ points and $(q^3+1)(q^2+1)$ lines. Every line has $q+1$ points, and every point lies on exactly $q^2+1$ lines. At least $q^4$ points (those with $x_1\neq0$) have degree $q^2+1$. | proved | §C3 |
| C4 | For every $c>0$, a large enough $q=2^k$ gives $n=2q^5$ and a $C_6$-free bipartite $G$ on $n$ vertices. One part of $G$ has exactly $\lfloor n^{2/3}\rfloor$ vertices, and $G$ has at least $(q^{1/3}/2^{4/3})\,n>cn$ edges. | proved | §C4, uses C2 and C3 |
| S | Sanity check: for $q=2,3,5$ the counts in C3 and the absence of $C_6$ in $\Gamma_q$ were confirmed by computer (`scripts/check_quadric.py`). | computed | illustration only; not used by the proof |

The main result rests only on C1–C4. All four are proved below from first principles, and no claim is cited or assumed.

## Setup

Let $q$ be a prime power and $F=\mathbb F_q$, $K=\mathbb F_{q^2}$. Let $N(z)=z^{q+1}$ and $\mathrm{Tr}(z)=z+z^q$ (maps $K\to F$). Set $V=F^4\oplus K$, which is 6-dimensional over $F$, and define
$$Q(x,z)=Q_0(x)+N(z),\qquad Q_0(x)=x_1x_2+x_3x_4 .$$
The polar form is $B(u,v)=Q(u+v)-Q(u)-Q(v)=B_0(x,x')+\mathrm{Tr}(z z'^{\,q})$, where $B_0(x,x')=x_1x_2'+x_2x_1'+x_3x_4'+x_4x_3'$.

Facts used below:
- (F1) $N$ is $F$-valued and $N(z)=0\iff z=0$. On $K^*$, $N$ is a surjective homomorphism onto $F^*$ with kernel of size $q+1$, since $K^*$ is cyclic of order $q^2-1$.
- (F2) $B_0$ is nondegenerate on $F^4$ because its Gram matrix is a permutation matrix. $B_K(z,w)=\mathrm{Tr}(zw^q)$ is nondegenerate on $K$: if $z\ne0$ and $\mathrm{Tr}(zw^q)=0$ for all $w$, then $\mathrm{Tr}\equiv0$ on $K$. That is impossible, because $t+t^q$ has degree $q<q^2$. Hence $B$ is nondegenerate on $V$.
- (F3) If $u,v$ are singular and $B(u,v)=0$, then $Q(\alpha u+\beta v)=\alpha^2Q(u)+\beta^2Q(v)+\alpha\beta B(u,v)=0$, so $\langle u,v\rangle$ is totally singular. This identity holds in every characteristic.

**Points** are the 1-dimensional subspaces spanned by nonzero singular vectors. **Lines** are the 2-dimensional totally singular subspaces. A point and a line are incident when the point is contained in the line. $\Gamma_q$ is the bipartite incidence graph.

## C1. No totally singular 3-space

Suppose $W\le V$ is totally singular with $\dim W=3$.

1. Let $\psi:W\to F^4$ be the projection $(x,z)\mapsto x$. It is injective: if $(0,z)\in W$ then $N(z)=Q(0,z)=0$, so $z=0$ by (F1). Hence $W_0=\psi(W)$ has dimension 3. Write $\zeta:W_0\to K$ for the linear map with $(x,\zeta(x))\in W$.
2. Because $W$ is totally singular, every $x,x'\in W_0$ satisfies $Q_0(x)=-N(\zeta(x))$ and $B_0(x,x')=-\mathrm{Tr}(\zeta(x)\zeta(x')^q)$.
3. Let $K_0=\ker\zeta$. Since $\dim W_0=3>2=\dim_F K$, we have $K_0\ne0$. For $k\in K_0$ and $x\in W_0$, step 2 gives $B_0(k,x)=0$, so $K_0\subseteq W_0^{\perp}$ (with respect to $B_0$). By (F2), $\dim W_0^\perp=1$, so $K_0=W_0^\perp=\langle v\rangle$ and $W_0=v^\perp$. Moreover $Q_0(v)=-N(0)=0$.
4. **Lemma.** If $v\ne0$ and $Q_0(v)=0$, then there is $x\notin\langle v\rangle$ with $Q_0(x)=0$ and $B_0(x,v)=0$.
   *Proof.* The map $M(x)=\begin{pmatrix}x_1&x_3\\-x_4&x_2\end{pmatrix}$ is a linear bijection $F^4\to M_2(F)$ with $\det M(x)=Q_0(x)$. Since $M(v)\ne0$ is singular, it has rank 1, so $M(v)=ab^{T}$ with $a,b\neq0$. Choose $c\notin\langle b\rangle$ and let $x=M^{-1}(ac^T)$. Every element of $\langle v,x\rangle$ maps to $a(\lambda b+\mu c)^T$, which has rank $\le1$. So $Q_0$ vanishes on $\langle v,x\rangle$, which gives $B_0(v,x)=0$. Finally, $x\notin\langle v\rangle$ because $c\notin\langle b\rangle$. $\square$
5. Apply the Lemma to $v$. Then $x\in v^\perp=W_0$ and $0=Q_0(x)=-N(\zeta(x))$, so $\zeta(x)=0$ by (F1). That puts $x$ in $K_0=\langle v\rangle$, which is a contradiction. $\blacksquare$

## C2. $\Gamma_q$ has no $C_6$

First, two distinct points span a 2-space, so they lie on at most one common line.

Suppose $\Gamma_q$ contains a 6-cycle $P_1L_1P_2L_2P_3L_3P_1$ with distinct points $P_i=\langle p_i\rangle$ and distinct lines $L_i$. Then $p_1,p_2\in L_1$, $p_2,p_3\in L_2$ and $p_3,p_1\in L_3$. So each $p_i$ is singular and $B(p_i,p_j)=0$ for all $i\neq j$, because each pair lies in a common totally singular line. For a general vector this gives
$$Q\Big(\sum\lambda_ip_i\Big)=\sum_i\lambda_i^2Q(p_i)+\sum_{i<j}\lambda_i\lambda_jB(p_i,p_j)=0,$$
so $W=\langle p_1,p_2,p_3\rangle$ is totally singular.

- If $\dim W=3$, this contradicts C1.
- Otherwise $\dim W=2$, since $P_1\ne P_2$. Then $W=\langle p_1,p_2\rangle=L_1$ and also $W=\langle p_2,p_3\rangle=L_2$. So $L_1=L_2$, which is a contradiction.

$\blacksquare$

## C3. Counting

**Points.** We need the number of $x\in F^4$ with $Q_0(x)=\gamma$:
- For each $d$, the equation $x_1x_2=d$ has $2q-1$ solutions if $d=0$ and $q-1$ solutions if $d\ne0$.
- For $\gamma=0$: $(2q-1)^2+(q-1)^2(q-1)=q^3+q^2-q$.
- For $\gamma\ne0$: $(q-1)(2q-1)+(q^2-q+1)(q-1)=q^3-q$.

By (F1), the number of singular vectors (including 0) is
$$(q^3+q^2-q)+(q-1)(q+1)(q^3-q)=q^5-q^3+q^2 .$$
So there are $(q^5-q^3+q^2-1)/(q-1)=(q+1)(q^3+1)$ points.

**Each line has $q+1$ points.** A line is 2-dimensional and all of its nonzero vectors are singular, so it contains exactly $(q^2-1)/(q-1)=q+1$ points.

**Lines through a point $\langle p\rangle$.** Each line through $p$ contains $q^2-q$ vectors outside $\langle p\rangle$, all singular and in $p^\perp$. Conversely, each singular $y\in p^\perp\setminus\langle p\rangle$ lies on exactly one line through $p$, namely $\langle p,y\rangle$, which is totally singular by (F3). So
$$\deg\langle p\rangle=\#\{y\in p^\perp\setminus\langle p\rangle:\ Q(y)=0\}/(q^2-q).$$

For $e_1=(1,0,0,0;0)$ we have $e_1^\perp=\{x_2=0\}$, and $Q(y)=y_3y_4+N(z)$ there.
- The number of $(y_3,y_4,z)$ with $y_3y_4+N(z)=0$ is $(2q-1)+(q^2-1)(q-1)=q^3-q^2+q$.
- Multiplying by $q$ for the free coordinate $y_1$ and removing the $q$ vectors of $\langle e_1\rangle$ gives $q(q-1)(q^2+1)$.
- Hence $\deg\langle e_1\rangle=q^2+1$.

**Isometries.** The following maps are linear and preserve $Q$. Any such map preserves $B$, so it is injective by (F2) and hence bijective. It therefore maps lines through $p$ bijectively onto lines through its image.

- **Eichler map.** Let $e_2=(0,1,0,0;0)$, so $B(x,e_2)=x_1$. Take $w=(0,0,w_3,w_4;c)$, so $B(w,e_2)=0$, and define
  $$E_w(x)=x+x_1w-\big(B(x,w)+x_1Q(w)\big)e_2 .$$
  Put $a=x_1$ and $b=B(x,w)+aQ(w)$. Then $Q(E_wx)=Q(x)+a^2Q(w)+aB(x,w)-ab=Q(x)$. Also $E_w(e_1)=(1,-Q(w),w_3,w_4;c)$. As $(w_3,w_4,c)$ ranges over $F^2\times K$, this covers every point with $x_1\ne0$, and there are exactly $q^4$ such points. So all of them have degree $q^2+1$.
- **Coordinate swaps.** The maps $x_1\leftrightarrow x_2$ and $(x_1,x_2)\leftrightarrow(x_3,x_4)$ preserve $Q$. Every point has some $x_i\neq0$ with $i\le4$: if $x=0$ then $N(z)=0$, so $z=0$. Hence a composition of swaps maps it to a point with $x_1\ne0$. So **every** point has degree $q^2+1$.

**Lines.** Double counting incidences gives
$$\#\text{lines}=(q+1)(q^3+1)(q^2+1)/(q+1)=(q^3+1)(q^2+1).$$
$\blacksquare$

## C4. The counterexample family

Fix $c>0$. Take $q=2^k\ge4$ with $q^{1/3}>2^{4/3}c$ (equivalently $q>16c^3$). Set
$$n=2q^5,\qquad m=\lfloor n^{2/3}\rfloor,\qquad L=(q^3+1)(q^2+1).$$

- **The small part fits.** $m\le 2^{2/3}q^{10/3}\le q^4$, which holds because $q\ge2$.
- **The large part fits.** For $q\ge4$, $q^5\ge 2^{2/3}q^{10/3}+q^3+q^2+1$; at $q=4$ this reads $1024\ge 243$, and the gap grows with $q$. Hence $n-m\ge q^5+q^3+q^2+1=L$.

Define $G$ as follows:
- part $A$: any $m$ points with $x_1\ne0$;
- part $B$: all $L$ lines together with $n-m-L\ge0$ isolated vertices;
- edges: incidences between $A$ and $B$.

Then:
- $G$ has $n$ vertices and one part has exactly $\lfloor n^{2/3}\rfloor$ vertices.
- $G$ has no $C_6$, because it is a subgraph of $\Gamma_q$ plus isolated vertices (C2).
- By C3, each point of $A$ has degree $q^2+1$. Since $n\ge8$ gives $m\ge n^{2/3}-1\ge n^{2/3}/2$,
  $$e(G)=m(q^2+1)\ \ge\ \tfrac12 n^{2/3}q^2=\frac{q^2}{2n^{1/3}}\,n=\frac{q^{1/3}}{2^{4/3}}\,n>cn .$$

Since $q$ can be made arbitrarily large, no constant $c$ forces a $C_6$; this holds even when restricted to large $n$. Also $e(G)\ge \tfrac12 n^{2/3}q^2=2^{-4/3}n^{16/15}$. $\blacksquare$

## S. Computer sanity check (illustration only)

`python3 scripts/check_quadric.py 2 3 5` builds the quadric with the anisotropic form written as $a^2+ab+\beta b^2$; this is equivalent to $N$. It checks the point and line counts, that every point lies on exactly $q^2+1$ lines, and that there are no three lines pairwise meeting in three distinct points (that is, no $C_6$).

Output:
```
q=2: points=27 lines=45 all degrees 5, no C6: OK
q=3: points=112 lines=280 all degrees 10, no C6: OK
q=5: points=756 lines=3276 all degrees 26, no C6: OK
```

The proof does not depend on this check. No certificate files are needed.

