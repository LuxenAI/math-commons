# Verifier checklist for `cert_m6_a8.json` (written before any checker code)

Target claim (from the assignment, not from the generator):

```math
K_{6,8}(s)=\det\bigl[M_{8+i}(s_l)\bigr]_{0\le i,l<6}\ \ge 0
\quad\text{for all real } s_0<s_1<\dots<s_5,
```

where $M_q$ is the cardinal B-spline of order $q$ with knots $0,\dots,q$, defined by
$M_1=\mathbf 1_{[0,1)}$ and $M_{q+1}=M_q*M_1$, i.e. $M_{q+1}(x)=\int_{x-1}^{x}M_q(y)\,dy$.

Certificate: `../cert_m6_a8.json`, sha256
`8af0bc519faafbdd7e368386389293486bfd4c2bef7b05827c714607ed11748e`.
Format (from the order-5 certifier README, section 3): `m`, `a`, `D=a+m-2`, `tops` (all
nondecreasing cell tuples in `{0..D}^m`), `tree[t]` (preorder code list: `-1` leaf, `l>=0` split the
interval at position `l` together with its whole group of equal intervals at the midpoint; children
`k=r,r-1,...,0`, `k` = number of points of the group in the left half).

## Mathematics the checker relies on (derived here, independently of the generator)

1. **Pieces.** $M_q$ is a polynomial $P_{q,c}$ of degree $\le q-1$ on each cell $[c,c+1)$,
   $0\le c<q$, and $M_q=0$ outside $[0,q)$. Recursion from the convolution definition, with
   $u=x-c\in[0,1)$ and $A_{q,c}(v)=\int_0^v P_{q,c}$:
   $P_{q+1,c}(u)=A_{q,c-1}(1)-A_{q,c-1}(u)+A_{q,c}(u)$ ($P_{q,c}=0$ for $c<0$ or $c\ge q$).
   Every $M_q$ with $q\ge 2$ is continuous, so the piece of cell $c$ also gives $M_q$ on the closed cell.
2. **Zero region.** All orders are $8..13$, so every entry of column $l$ vanishes when
   $s_l<0$ or $s_l\ge 13=D+1$. For sorted $s$ that is the case unless
   $0\le s_0<\dots<s_5<13$, so $K=0$ there. The rest is covered by the cell patterns
   $c_0\le\dots\le c_5$ in $\{0..12\}^6$ with $s_l\in[c_l,c_l+1)$.
3. **Leaf identity.** For an interval $I=[\lambda,\lambda+h]$ and local coordinate $t\in[0,1]$, write
   $M_{a+i}(\lambda+ht)=\sum_{j=0}^{D}\beta^{I}_{ij}\,\varphi_j(t)$ with $\varphi_j(t)=t^j(1-t)^{D-j}$.
   For a pattern $(I_0\le\dots\le I_5)$ whose equal intervals form groups $g$ of sizes $r_g$, the
   multilinearity and antisymmetry of the determinant give
   $K(s)=\sum_{J}\det\bigl[\beta^{I_l}_{\cdot,j_l}\bigr]\prod_g\det\bigl[\varphi_{J_g(u)}(t_v)\bigr]_{u,v\in g}$,
   summing over strictly increasing tuples $J_g\subset\{0..D\}$ of length $r_g$ for each group.
   The factors $\det[\varphi_{j_u}(t_v)]$ are $\ge 0$ for $j_1<\dots<j_r$ and $t_1\le\dots\le t_r$ in
   $[0,1]$ (generalized Vandermonde in $x=t/(1-t)$, then continuity at the ends). Hence
   **all minors $\ge 0$ at a leaf imply $K\ge0$ on the leaf region**. Positive per-column scalings of
   $\beta$ (to make the entries integers) do not change any sign.
4. **Splits cover.** If $s$ lies in a parent region and $k$ is the number of group points
   $\le$ the midpoint, then $s$ lies in child $k$. Thus, if children $k=r..0$ are all present,
   the leaves cover each top region.

## Checklist (each item is one printed check)

- [x] C0 certificate sha256 matches the assigned hash; JSON parses; the top-level object has no
      duplicate keys; `m=6`, `a=8`, `D=12=a+m-2`.
- [x] C1 `tops` is exactly the list of all nondecreasing tuples in `{0..12}^6`, with no duplicates or
      extras: count $\binom{18}{6}=18564$, in lexicographic (combinations-with-replacement) order.
- [x] C2 `len(tree) == len(tops)`. Every code list is consumed exactly by the preorder grammar.
      Each code is `-1` or in `0..m-1`. Each split enumerates children `k=r..0`, each the
      midpoint halving of the whole group of equal intervals. Equal intervals are contiguous.
- [x] C3 B-spline pieces derived from the convolution definition. Self-tests:
      (a) $E(N,k)=(N+1)!\,M_{N+2}(k+1)$ for $N\le12$, where $E(N,k)$ is the number of permutations of
      $N+1$ letters with $k$ descents. This is counted by brute force for $N+1\le 10$ and by the
      Eulerian recurrence for all $N\le12$. (b) The pieces agree with the truncated-power formula
      at rational points. (c) $\int M_q=1$ and $M_q=0$ outside $[0,q)$.
- [x] C4 Bernstein-form entries agree exactly with direct evaluation of $M_q$ at random rational
      points of random dyadic intervals.
- [x] C5 The zero region is handled: columns vanish identically outside $[0,13)$. Patterns on which
      $K\equiv0$ (for example two points in cell 12) must still pass as leaves with all minors
      exactly 0. Count them.
- [x] C6 **Every leaf minor is exactly $\ge 0$.** Use exact integer arithmetic. Fixed-width
      two's complement mod $2^{64W}$ is used only with the proven bound
      $|\text{minor}|\le k!\,2^{bk}<2^{64W-1}$. Otherwise fall back to GMP. Zero-prefix pruning is
      justified by generalized Laplace expansion. The pruned minors are counted.
- [x] C7 Report total leaf count, internal-node count, and total minor count, with
      $\sum_{\text{leaves}}\prod_g\binom{13}{r_g}$ checked against the minors enumerated or pruned.
- [x] C8 Self-test: at random rational points of random leaves, $K(s)$ computed directly
      (rational Gaussian elimination) equals the leaf expansion built from the checker's own minors.
      A sample of fast minors must equal GMP Bareiss determinants.
- [x] N1 Negative control: an all-top-leaves certificate for $(m,a)=(6,7)$ must be rejected.
- [x] N2 Negative control: copies of the certificate with one split node turned into a leaf (subtree
      removed, so it still parses) must be rejected. Also reject a copy with the code replaced but the
      subtree left behind (parse error), and a copy with a top pattern removed.
- [x] V Print `VERIFIED` and exit 0 only if every check above passes.
