# Brenti's conjecture for the Eulerian triangle at order five: partial results only

**Result.** The full claim is **not proved**. What is proved: every 5×5 (and every smaller) minor of the Eulerian triangle whose row indices are all at most 600 is nonnegative. It is strictly positive exactly when it is "admissible", meaning $b_s\le a_s$ for all $s$. Every 5×5 minor whose columns are $0,1,2,3,4$ is positive, for arbitrary rows. I also prove a reduction lemma: the order-five claim is **equivalent** to the strict positivity of the two-parameter family of contiguous minors $D_m(n,k)=\det(E(n+i,k+j))_{0\le i,j<m}$, $m\le5$, $0\le k\le n$. That family is verified for $n+m-1\le 600$ and remains **open** for larger $n$ (claim C9). The main theorem therefore rests on an open claim and is not established. No Lean proof is given.

Notation: $[\alpha|\beta]=\det(E(a_i,b_j))$ for $\alpha=(a_1<\dots<a_m)$ and $\beta=(b_1<\dots<b_m)$. A minor is *admissible* if $b_s\le a_s$ for all $s$. The *dispersion* is $d(\alpha)=a_m-a_1-(m-1)$, so $d(\alpha)=0$ means the indices are consecutive. Recall that $E(n,k)>0$ for $0\le k\le n$ (immediate from the recurrence) and $E(n,k)=0$ for $k>n$.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | Every inadmissible minor of $E$ is $0$. | proved | Zero block (below) |
| C2 | Three-term identity: for $i<j<l$ and $\omega$ disjoint from them with $\lvert\omega\rvert=m-2$, and $\beta'=\beta$ minus one element (first or last), $[\omega i l\mid\beta][\omega j\mid\beta']=[\omega ij\mid\beta][\omega l\mid\beta']+[\omega jl\mid\beta][\omega i\mid\beta']$, and its transpose. Holds for any matrix. | proved | Plücker relation (below); also checked on random integer matrices (`scripts/ident.py`) |
| C3 | Reduction lemma. Let $L$ be a lower-triangular-supported matrix (finite $0..N$ or infinite) with $L(n,k)>0$ for $k\le n$. If every admissible minor of order $m\le r$ with consecutive rows and consecutive columns is $>0$, then every admissible minor of order $\le r$ is $>0$. Step 1 alone: for a fixed consecutive column block starting at $k$, positivity of all $D_{m'}(n,k)$ ($m'\le m$, all $n$) gives positivity of all admissible minors on columns $k..k+m-1$ with arbitrary rows. | proved | Fekete-type induction using C1 and C2 (below) |
| C4 | $D_m(n,k)>0$ for all $1\le m\le5$, $0\le k\le n$, $n+m-1\le600$. | computed | `cert/contiguous_minors_N600.txt`, `scripts/verify_cert.py` (exact integer Bareiss) |
| C5 | Every minor of order $\le5$ of $E$ with all row indices $\le600$ is $\ge0$, and $>0$ iff it is admissible. | proved | C1 + C3 applied to the truncation $(E(a,b))_{0\le a,b\le600}$ + C4 |
| C6 | $E(N,j)=\sum_{t=0}^{j}(-1)^t\binom{N+2}{t}(j+1-t)^{N+1}$. | cited | Graham, Knuth, Patashnik, *Concrete Mathematics*, 2nd ed., eq. (6.38), with $\langle{N+1\atop j}\rangle=E(N,j)$. Also cross-checked against the recurrence for $N\le 40$. |
| C7 | $I_m(n):=D_m(n,0)>0$ for all $n\ge0$ and $1\le m\le5$. | proved | Dominant-term bound for $n\ge 602-m$ (C6) + C4 for smaller $n$ |
| C8 | Every minor of order $m\le5$ whose column set is $\{0,\dots,m-1\}$ is positive, for arbitrary rows. In particular every $5\times5$ minor with $b=(0,1,2,3,4)$ is $>0$. | proved | C3 (Step 1) + C7 |
| C9 | $D_m(n,k)>0$ for all $m\le5$ and all $0\le k\le n$ with $n+m-1>600$. | **open** | Not proved. By C1 and C3 the full order-5 claim is equivalent to C4 together with C9. |
| C10 | Brute force: for the truncation $0\le a,b\le13$, every minor of order 2–5 is $>0$ if admissible and $=0$ otherwise. | computed | `cert/all_minors_N13.txt`, `scripts/brute.py`. This is an independent sanity check of C1, C3 and C4. |
| C11 | Heuristic, not used: write row $n$ as $P(t)=\prod_{i=1}^n(t+r_i)$ and generate the next rows by the recurrence operator. Then $D_m$, as a polynomial in the indeterminates $r_i$, has only nonnegative (in fact $\ge1$) coefficients for $(n,m)\in\{(2..4,2),(3..5,3),(4..5,4)\}$ and all $k$. | computed | `scripts/coefpos.py`. This is only a possible route to C9. |

**Status of the main claim:** it is open, because it depends on C9.

## C1. Inadmissible minors vanish
Suppose $b_s>a_s$ for some $s$. For $p\le s$ and $q\ge s$ we have $a_p\le a_s<b_s\le b_q$, so $E(a_p,b_q)=0$. The minor therefore contains an $s\times(m-s+1)$ zero block. Since $s+(m-s+1)>m$, the Frobenius–König theorem gives determinant $0$. (Equivalently, the first $s$ rows are supported on only $s-1$ columns, so they are linearly dependent.)

## C2. The three-term identity
Let $x_s\in\mathbb R^m$ be row $s$ restricted to the columns $\beta$. Let $W$ be the rows of $\omega$ in increasing order. Let $e$ be the unit vector of the deleted column $t\in\beta$, which sits at position $p$. Define $F(u,v)=\det(W,u,v)$.

- For $x<y$ not in $\omega$, $[\omega xy|\beta]=\sigma(x)\sigma(y)F(x_x,x_y)$, where $\sigma(x)=(-1)^{\#\{w\in\omega:w>x\}}$ is the sorting sign.
- $[\omega x|\beta\setminus t]=(-1)^{m+p}\sigma(x)F(x_x,e)$, by Laplace expansion along the appended row $e$.

Every term of the identity carries the same factor $(-1)^{m+p}\sigma(i)\sigma(j)\sigma(l)$. After cancelling it, the identity becomes
$$F(u,w)F(v,z)=F(u,v)F(w,z)+F(v,w)F(u,z)\qquad(u,v,w,z)=(x_i,x_j,x_l,e).$$

- If $W$ is dependent, then $F\equiv0$ and there is nothing to prove.
- Otherwise $F$ is an alternating bilinear form that vanishes on $\operatorname{span}W$. It therefore factors as $c\cdot\det_2$ on the 2-dimensional quotient $\mathbb R^m/\operatorname{span}W$. The displayed equation is then the classical 2×2 Plücker relation $[uw][vz]=[uv][wz]+[uz][vw]$.

The transposed identity, which deletes the first or last *row* $\alpha'$ instead of a column, follows by applying this to $A^T$.

## C3. Reduction lemma (order-restricted, triangular Fekete criterion)
The proof is by induction on the order $m$. For $m=1$ the claim is $L(n,k)>0$. Assume every admissible minor of order $m-1$ is positive. By C1, every minor of order $m-1$ is then $\ge0$.

**Step 1: consecutive columns $\beta$, arbitrary rows.** The induction is on $d(\alpha)$, and the base case $d=0$ is the hypothesis. Let $\alpha$ be admissible with $d(\alpha)>0$. Pick $j\notin\alpha$ with $a_1<j<a_m$, and set $i=a_1$, $l=a_m$, $\omega=\alpha\setminus\{i,l\}$, $\beta'=\beta\setminus\{b_m\}$. Apply C2 and check each term:

- **Denominator** $[\omega j|\beta']$. Its rows are $\{a_2..a_{m-1},j\}$. Elementwise these are $\ge(a_1..a_{m-1})$, because $j>a_1$ replaces $a_1$. Hence the row in position $s$ is $\ge a_s\ge b_s$, so the minor is admissible and $>0$ by the order hypothesis.
- **$[\omega l|\beta']$**, with rows $a_2..a_m$ and columns $b_1..b_{m-1}$, is admissible, so $>0$.
- **$[\omega i|\beta']$**, with rows $a_1..a_{m-1}$ and columns $b_1..b_{m-1}$, is admissible, so $>0$.
- **$[\omega jl|\beta]$** has rows $\{a_2..a_m,j\}$. These are elementwise $\ge\alpha$, so the minor is admissible. Its dispersion is smaller, so it is $>0$ by the dispersion induction.
- **$[\omega ij|\beta]$** has smaller dispersion. By the induction and C1 it is $\ge0$.

So the right-hand side is $>0$, and $[\alpha|\beta]>0$.

Only minors on columns $\beta$ and on $\beta'=\beta$ minus its last column appear in this step. This gives the "Step 1 alone" form stated in the table, used for C8.

**Step 2: arbitrary $\beta$.** The induction is on $d(\beta)$, with Step 1 as the base case. Pick $j\notin\beta$ with $b_1<j<b_m$, and set $i=b_1$, $l=b_m$, $\omega=\beta\setminus\{i,l\}$, $\alpha'=\alpha\setminus\{a_1\}$. Apply the transposed identity C2 and check each term:

- **Denominator** $[\alpha'|\omega j]$. Its columns are $\{b_2..b_{m-1},j\}$, elementwise $\le(b_2..b_m)\le(a_2..a_m)$, so it is admissible and $>0$.
- **$[\alpha'|\omega l]$** (columns $b_2..b_m$) and **$[\alpha'|\omega i]$** (columns $b_1..b_{m-1}$, with $b_s\le a_s<a_{s+1}$) are both admissible, so $>0$.
- **$[\alpha|\omega ij]$** has columns elementwise $\le\beta$, so it is admissible. Its dispersion is smaller, so it is $>0$.
- **$[\alpha|\omega jl]$** is $\ge0$.

Hence $[\alpha|\beta]>0$.

All auxiliary indices $j$ lie between existing indices, so the argument works verbatim inside a finite truncation $0..N$. ∎

## C4. Computation
`scripts/verify_cert.py N m out` does the following:
1. Builds $E(n,k)$ for $n\le N$ exactly from the recurrence (Python big integers).
2. Computes every $D_m(n,k)$ with $0\le k\le n$, $n+m-1\le N$ by fraction-free Bareiss elimination.
3. Checks that each value is $>0$.

It was run with $N=600$ and $m=1..5$, giving 0 failures. The total number of minors is $\sum_{m=1}^5\sum_{n=0}^{601-m}(n+1)$.

**Certificate format** (`cert/contiguous_minors_N600.txt`). Lines starting with `#` are comments. Each data line is `m n count hash mindigits`, one per pair $(m,n)$ with $1\le m\le5$ and $0\le n\le 601-m$:
- `count` $=n+1$;
- `hash` is computed as $h=0$, then for $k=0..n$: $h\leftarrow(h\cdot1000003+(D_m(n,k)\bmod 10^9{+}7))\bmod(10^9{+}7)$;
- `mindigits` is the minimum over $k$ of the number of decimal digits of $D_m(n,k)$.

A checker should recompute every $D_m(n,k)$ exactly, confirm it is $>0$, and match `hash` and `mindigits`.

## C5. Bounded order-five theorem
Apply C3 with $r=5$ to the finite lower-triangular-supported matrix $(E(a,b))_{0\le a,b\le600}$. Its contiguous admissible minors are exactly the $D_m(n,k)$ of C4. If some column index exceeds 600 while every row index is $\le600$, then $b_{m}>a_{m}$, so the minor is inadmissible and equals $0$ by C1.

## C7. Initial-column minors, all $n$
Expand $I_m(n)=\det(E(n+i,j))$ multilinearly in the columns using C6. Each term is indexed by $t=(t_0,\dots,t_{m-1})$ with $0\le t_j\le j$; there are $m!$ such terms.

- **The $t=0$ term** is $\det((j+1)^{n+i+1})=(m!)^{n+1}V_m$, where $V_m=\prod_{s<m}s!$ is a Vandermonde determinant, so $V_5=288$.
- **Every other term** has $\prod_j(j+1-t_j)\le m!\,\frac{m-1}{m}$. By the permutation-expansion bound $|\det M|\le m!\prod_j\max_i|M_{ij}|$, its absolute value is at most $m!\,(n+m+1)^{m(m-1)/2}(m!)^{n+m}(\frac{m-1}{m})^{n+m}$, using $\binom{n+i+2}{t}\le(n+m+1)^t$ and $\sum t_j\le m(m-1)/2$.

The non-leading terms are therefore at most $R(n)$ times the leading term, where
$$R(n)=\frac{(m!)^{m+1}(n+m+1)^{m(m-1)/2}}{V_m}\Big(\frac{m-1}{m}\Big)^{n+m}.$$

At $n=602-m$ exact rational arithmetic (`scripts/tail.py`) gives $\log_{10}R=-177.5,-94.9,-52.7,-20.5$ for $m=2,3,4,5$. The trivial case $m=1$ gives $R=0$. The ratio $R(n+1)/R(n)=(\frac{n+m+2}{n+m+1})^{m(m-1)/2}\frac{m-1}{m}$ is decreasing in $n$ and already $<1$ at $n=602-m$. Hence $R(n)<1$ and $I_m(n)>0$ for all $n\ge602-m$. The values $n\le601-m$ are covered by C4.

## C8
For a column block starting at $k=0$, every row set is admissible. Step 1 of C3, applied with $\beta=\{0..m-1\}$ (which needs only $I_{m'}$ for $m'\le m$), together with C7 gives positivity.

## C9 (open) and what is missing
By C1 and C3, the order-five conjecture is equivalent to $D_m(n,k)>0$ for $m\le5$ and all $0\le k\le n$. That is a two-parameter family of $5\times5$ determinants with no product formula; for example, $D_3(4,1)=2\cdot5\cdot7\cdot149\cdot359$.

C7 handles the edge $k=0$. The bulk, where $k$ and $n-k$ are both large, would need one of the following:
- a uniform Edgeworth-type expansion of the Irwin–Hall density to about tenth order with explicit errors, since $E(n,k)=(n+1)!\,f_{n+2}(k+1)$;
- a structural proof, for instance of the coefficientwise positivity observed in C11.

I did neither, so **the claim remains unproved**.

## Reproduction
Scripts are in `scripts/`. The `scratch/` directory holds logs and the per-$m$ fingerprints that were concatenated into the certificate.
