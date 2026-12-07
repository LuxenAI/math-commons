# Erdős Problem 24 — answer: **yes**

**Result.** Every triangle-free graph on $5n$ vertices contains at most $n^5$ (unlabelled) copies of $C_5$; equality is attained by the balanced blow-up of $C_5$. This is a known theorem (Grzesik 2012; independently Hatami–Hladký–Král'–Norine–Razborov 2013), proved with Razborov's flag algebras. The answer rests on a **cited** theorem. I did not re-derive the flag-algebra certificate in this run.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| C1 | For every $N$, every triangle-free graph on $N$ vertices has at most $(N/5)^5$ copies of $C_5$. | cited | Grzesik, JCTB 102 (2012) 1061–1066, main theorem; Hatami, Hladký, Král', Norine, Razborov, JCTA 120 (2013) 722–732, Theorem 1 |
| C2 | Taking $N=5n$ in C1 gives at most $n^5$ copies, so the answer is yes. | proved | substitution (below) |
| C3 | The bound is sharp: the balanced blow-up $C_5[n]$ is triangle-free and has exactly $n^5$ copies of $C_5$. | proved | short argument below |
| C4 | Sanity check for $n=1$: the maximum over all triangle-free graphs on 5 labelled vertices is 1. | computed | `cert/check_n1.py`, output `cert/check_n1.txt` (illustration only; the main result does not use it) |

## C1 (cited)

- A. Grzesik, "On the maximum number of five-cycles in a triangle-free graph", *J. Combin. Theory Ser. B* 102 (2012), no. 5, 1061–1066, doi:10.1016/j.jctb.2012.04.001 (arXiv:1102.0962). Main theorem: every triangle-free graph on $n$ vertices contains at most $(n/5)^5$ cycles of length five. For $n$ divisible by 5, the balanced blow-up of $C_5$ is the only graph attaining the bound.
- H. Hatami, J. Hladký, D. Král', S. Norine, A. Razborov, "On the number of pentagons in triangle-free graphs", *J. Combin. Theory Ser. A* 120 (2013), no. 3, 722–732, doi:10.1016/j.jcta.2012.12.008 (arXiv:1102.1634). This is an independent proof of the same bound, which resolves the conjecture of Erdős (1984) stated here.

Hypothesis check: both theorems hold for every finite simple triangle-free graph on $N$ vertices, with no lower threshold on $N$. Our graph has $N=5n$ vertices and is triangle-free, so the theorems apply.

These citations are from memory; this was a closed-book run with no network access. The DOIs and arXiv numbers should be checked by the reader.

## C2

Substituting $N=5n$ gives $(5n/5)^5=n^5$.

## C3

Replace each vertex $i\in\mathbb Z_5$ of $C_5$ by an independent set $V_i$ of size $n$. Join every vertex of $V_i$ to every vertex of $V_{i\pm1}$.
- **No triangles.** A triangle would need three vertex classes that are pairwise adjacent in $C_5$, and $C_5$ has no triangle.
- **Each 5-cycle uses all five classes once.** Every edge moves between consecutive classes, so a closed walk of length 5 changes the class index by a total of $\pm1$ five times. That total must be $\equiv 0 \pmod 5$, so all five steps go the same way. Hence the cycle visits $V_0,\dots,V_4$ once each in cyclic order.
- **Count.** Every choice of $v_i\in V_i$ gives a 5-cycle, and different choices give different cycles. That makes exactly $n^5$ copies.

## C4

The script `cert/check_n1.py` goes through all $2^{10}$ graphs on vertex set $\{0,\dots,4\}$. It discards those containing a triangle, and for each remaining graph counts the distinct 5-cycles (as edge sets; $K_5$ has 12 of them). The maximum is 1, which matches $n^5=1$. This check is an illustration only; the main result does not use it.

There is also a hand argument for $n=1$. Two distinct 5-cycles on 5 vertices together have at least 6 edges. A triangle-free graph on 5 vertices has at most $\lfloor 25/4\rfloor = 6$ edges (Mantel). With exactly 6 edges it is $K_{2,3}$, which is bipartite and so contains no 5-cycle.
