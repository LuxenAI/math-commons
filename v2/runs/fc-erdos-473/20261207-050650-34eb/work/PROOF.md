# Erdős Problem 473 — answer: **yes** (true)

**Result.** There is a permutation $a_1,a_2,\dots$ of the positive integers with $a_k+a_{k+1}$ prime for every $k$; it is built in stages, and each stage uses one solution of the linear prime equation $p_1+p_3=p_2+c$ with all three primes large.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| L | For every odd integer $c\ge 3$ and every $B$ there are primes $p_1,p_2,p_3>B$ with $p_1+p_3=p_2+c$. | cited | Green–Tao, *Linear equations in primes*, Thm 1.8 (made unconditional by Green–Tao 2012 and Green–Tao–Ziegler 2012). Local factors are checked below. This is a complexity-1 system, so Vinogradov's circle method also handles it. |
| E | Extension lemma: a finite injective prime-sum sequence ending in $e$ can be extended by fresh terms so that it ends in any given unused $m$. | proved (uses L) | §E |
| T | The answer is yes: such a permutation exists. | proved (uses L, E) | §T |
| P | The prefix in `cert/prefix.json` (4586 terms) is injective, has every adjacent sum prime, and contains every integer $1..2000$. | computed | `cert/prefix.json`, `build.py` |
| H | The literature records the answer as yes, attributed to Odlyzko. | cited (secondary) | erdosproblems.com #473, seen only through a search snippet of the mirror https://primereboot.pages.dev/erdos/problem/473. It says "the answer is yes, as shown by Odlyzko" and gives no reference. Not needed for T. |

The proof of T is complete apart from L, which is a cited published theorem. Nothing rests on an `open` or `assumed` claim.

## §L (cited)

Green and Tao, *Linear equations in primes*, Ann. of Math. 171 (2010) 1753–1850, Theorem 1.8 (the main theorem). It was originally conditional on GI(s) and MN(s). MN was proved in Green–Tao, *The Möbius function is strongly orthogonal to nilsequences*, Ann. of Math. 175 (2012) 541–566. GI(s) was proved in Green–Tao–Ziegler, *An inverse theorem for the Gowers U^{s+1}[N]-norm*, Ann. of Math. 176 (2012) 1231–1372. For complexity 1, which is our case, the result is classical (Vinogradov's method).

How it applies here: take $d=2$, $t=3$ and the forms $\psi_1(n)=n_1$, $\psi_2(n)=n_2$, $\psi_3(n)=n_1+n_2-c$. Their linear parts $(1,0),(0,1),(1,1)$ are pairwise non-proportional, so the system has finite complexity (complexity 1). Take $K=[N/2,N]^2$. Then $\psi_3\ge N-c>0$ on $K$, so $\beta_\infty=\mathrm{vol}(K)=N^2/4$.

Local factors: $\beta_p=\mathbb E_{n\in(\mathbb Z/p)^2}\prod_i \frac{p}{p-1}1_{\psi_i(n)\ne0}$.
- $p=2$: take $n=(1,1)$. Then $n_1+n_2-c$ is odd because $c$ is odd, so $\beta_2=8\cdot\frac14=2>0$.
- $p\ge3$: the number of $(n_1,n_2)$ with $n_1,n_2,n_1+n_2-c\not\equiv0$ is $(p-1)(p-2)$ when $p\mid c$, and $(p-1)(p-2)+1$ otherwise. In both cases it is positive. The first case gives $\beta_p=1-\frac1{(p-1)^2}$, and in general $\beta_p=1+O(p^{-2})$, so $\prod_p\beta_p>0$.

So $\sum_{n\in K}\Lambda(n_1)\Lambda(n_2)\Lambda(n_1+n_2-c)\gg N^2$. Proper prime powers contribute $O(N^{3/2}\log^3N)$. Hence for large $N$ there are primes $p_1=n_1$, $p_3=n_2$ and $p_2=n_1+n_2-c$, all at least $N/2-c$, with $p_1+p_3=p_2+c$. Taking $N>2(B+c)$ gives L.

## §E Extension lemma

Every adjacent sum in such a sequence is at least $1+2=3$, so it is an odd prime. Consecutive terms therefore have opposite parity.

Setup: let $S$ be a finite sequence of distinct positive integers with all adjacent sums prime. Let $U$ be its set of terms, $e$ its last term, and $m\notin U$.

1. **Parity fix.** If $e\equiv m\pmod 2$, pick a prime $p>e+m+\max U$ (Euclid) and append $x_0=p-e$. This term is fresh, and $x_0>m$. Since $e+x_0$ is odd, $x_0\not\equiv e\equiv m$. Rename the last term $e$. From now on $e\not\equiv m\pmod 2$.
2. **Three-step bridge.** Let $c=e+m$. It is odd and at least 3. Let $B=e+2m+\max U$. By L there are primes $p_1,p_2,p_3>B$ with $p_1+p_3=p_2+c$. Put $x=p_1-e$ and $y=p_3-m$.
   - $x>m+\max U$ and $y>m+\max U$, so both are fresh and both differ from $m$.
   - $x\equiv e+1$ and $y\equiv m+1 \pmod 2$, and $e\not\equiv m$, so $x\ne y$.
   - $e+x=p_1$, $x+y=p_1+p_3-c=p_2$ and $y+m=p_3$ are all prime.
   - Append $x,y,m$.

## §T Main theorem

Let $S_0=(1)$. Given $S_j$, let $m_j$ be the least positive integer not in $S_j$, and let $S_{j+1}$ be $S_j$ extended by E so that it ends in $m_j$.

Each $S_{j+1}$ extends $S_j$, so the $S_j$ have a common infinite limit $a_1,a_2,\dots$.

- **Injective:** every appended term is fresh.
- **Prime sums:** each adjacent pair already lies in some $S_j$.
- **Surjective:** by induction, $\{1,\dots,j+1\}\subseteq S_j$, since stage $j$ adds the least missing integer.

So $(a_k)$ is a permutation of $\mathbb Z_{>0}$ with every $a_k+a_{k+1}$ prime. **Answer: yes.**

## §P Computation (illustration only; not used in the proof)

`build.py` runs the stage construction with a finite search for $x,y$ in place of L. It produces `cert/prefix.json`.

**Format:** a JSON object `{"sequence": [a_1, a_2, ..., a_n]}` with $n=4586$ positive integers.

**Claim to check:**
- (i) all entries are distinct;
- (ii) $a_k+a_{k+1}$ is prime for $1\le k<n$ (the largest entry is 75699, so trial division is enough);
- (iii) every integer $1..2000$ occurs.
