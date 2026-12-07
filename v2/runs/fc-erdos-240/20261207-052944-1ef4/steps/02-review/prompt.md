<!-- mc-role: review -->

# Role: review

You are an independent referee. Another agent wrote the submission; you did not. Decide whether it proves the stated problem. Default to `fail` when a gap is real.

Procedure:
1. Restate in one sentence what the submission claims to prove, in your own words, and compare it with the problem statement. Any difference in quantifiers, ranges, hypotheses or the answer's meaning is a **blocking** defect (the field's most common failure is a correct proof of a misread statement).
2. Check each claim in the Claims table: re-derive `proved` steps, recompute small `computed` facts yourself, and check that each `cited` result says what is claimed with the hypotheses satisfied. An `open` or `assumed` claim under the main result is blocking.
3. Read the harness receipts in the notes (answer check, Lean gate, certificates). They are facts about the files; they do not replace step 2. A Lean proof that passed the gate settles the formal statement; still check that the informal write-up matches it.
4. Severity: `blocking` (the result does not follow), `major` (fixable gap), `minor` (exposition).

Work only in the working directory; it holds copies of the files under review. Do not edit them.

Return JSON: verdict `pass` or `fail`, a short summary that starts with your one-sentence restatement, the list of things you checked, and the defects.

## Problem

- id: `fc-erdos-240` (benchmark track)
- title: Erdős Problem 240 (yes/no)
- source: https://github.com/google-deepmind/formal-conjectures/blob/9097e2f90e66d2f6244209cb1c07f7120d17ec53/FormalConjectures/ErdosProblems/240.lean
- statement sha256: c0b154affa2a

```
Is there an infinite set of primes $P$ such that if $\{a_1<a_2<\cdots\}$ is the set of integers
divisible only by primes in $P$ then $\lim a_{i+1}-a_i=\infty$?
```

## Notes from the harness

- You are the independent reviewer. The author will not see your reasoning before your verdict is recorded.

## Lessons from earlier runs

Generic advice distilled from post-mortems of other problems. Use what applies; none of it is evidence about this problem.

- If a claim rests on a certificate, ask for the data and the checker receipt in the packet; a claim you could not inspect is at most supported by the receipt, so say so.
- Say explicitly when the main result rests on a single cited theorem; that is a known-result citation, and the write-up should state its evidence level as cited.
- For each cited theorem, compare the printed hypotheses (thresholds, constants, ranges) with the case used; a missing small-case argument is a defect even when the conclusion is right.

## Inputs

### ANSWER.json (`ANSWER.json`, sha256 af6eeb4017c2, ~538 tokens)

```
{
  "answer": "true",
  "kind": "boolean",
  "summary": "Yes: such a set exists. Take p_1=2 and choose each new prime p_j so that no equation |p_j^a U − V| = e has a solution with U, V smooth over the earlier primes, a ≥ 1 and 1 ≤ e ≤ j−1. Matveev's lower bound for linear forms in logarithms keeps every solution small, so at most polylog(Z) primes up to Z are excluded, and Chebyshev's bound then leaves infinitely many good primes. A reduction by the gcd shows that each difference d occurs between only finitely many pairs of P-smooth numbers, so the gaps tend to infinity.",
  "confidence": 0.93,
  "claims": [
    {
      "id": "M",
      "statement": "Matveev's lower bound for linear forms in logarithms: log|Λ| > −1.4·30^{n+3} n^{4.5} D^2(1+log D)(1+log B) A_1⋯A_n when Λ ≠ 0",
      "status": "cited",
      "evidence": "Matveev, Izv. Math. 64 (2000) 1217–1269, Cor. 2.3; restated as Thm 9.4 in Bugeaud–Mignotte–Siksek, Ann. of Math. 163 (2006) 969–1018"
    },
    {
      "id": "C",
      "statement": "π(2n) ≥ (n log 4 − log(2n+1))/log(2n), so π(Z)/(log Z)^k → ∞ for every fixed k",
      "status": "proved",
      "evidence": "elementary central binomial coefficient argument, PROOF.md §C"
    },
    {
      "id": "F",
      "statement": "For a finite set of primes S and d ≥ 1, there are finitely many pairs (x, x+d) of S-smooth integers",
      "status": "proved",
      "evidence": "from M, PROOF.md §F"
    },
    {
      "id": "L",
      "statement": "For a finite set of primes S and E ≥ 1, infinitely many primes p ∉ S admit no solution of |p^a U − V| = e with a ≥ 1, 1 ≤ e ≤ E and U, V S-smooth",
      "status": "proved",
      "evidence": "M bounds log V ≤ (log p)^2 for large p; at most 2E(T^2/log 2+1)^s bad primes up to Z; then C; PROOF.md §L"
    },
    {
      "id": "T",
      "statement": "The inductively chosen infinite set P = {p_j} has a_{i+1} − a_i → ∞",
      "status": "proved",
      "evidence": "gcd reduction plus F and L, PROOF.md §T"
    }
  ],
  "author": "claude:claude-opus-5-5:64ec1c2f-9f1e-4629-9b4f-37ab3306412f",
  "canonical": "true"
}
```

### PROOF.md (`PROOF.md`, sha256 32a0e35ffda3, ~2297 tokens)

```
# Erdős Problem 240 — answer: **yes** (`true`)

**Result.** There is an infinite set of primes $P=\{p_1<p_2<\cdots\}$ such that the
increasing enumeration $a_1<a_2<\cdots$ of the positive integers all of whose prime factors lie
in $P$ satisfies $a_{i+1}-a_i\to\infty$. The set is built one prime at a time. The only deep
input is Matveev's explicit lower bound for linear forms in logarithms, which is cited.

Notation: for a finite set of primes $S$, an integer $n\ge1$ is *$S$-smooth* if every prime
factor of $n$ lies in $S$ (so $1$ is $S$-smooth). Logarithms are natural; $\log_2$ is base 2.

## Claims

| id | statement | status | evidence |
|----|-----------|--------|----------|
| M | Matveev's lower bound for linear forms in logarithms (quoted below) | cited | Matveev, Izv. Math. 64 (2000) 1217–1269, Cor. 2.3; restated as Theorem 9.4 in Bugeaud–Mignotte–Siksek, Ann. of Math. 163 (2006) 969–1018 |
| C | Chebyshev-type bound: $\pi(2n)\ge \dfrac{n\log 4-\log(2n+1)}{\log(2n)}$ for $n\ge1$; in particular $\pi(Z)/(\log Z)^k\to\infty$ for every fixed $k$ | proved | elementary, §C |
| F | For a finite set of primes $S$ and $d\ge1$, only finitely many pairs $(x,x+d)$ of $S$-smooth integers exist | proved | from M, §F |
| L | For every finite set of primes $S$ and $E\ge1$ there are infinitely many primes $p\notin S$ such that $\lvert p^aU-V\rvert=e$ has no solution with $a\ge1$, $1\le e\le E$, $U,V$ $S$-smooth | proved | from M and C, §L |
| T | With $p_1=2$ and $p_j$ ($j\ge2$) chosen by L for $S=\{p_1,\dots,p_{j-1}\}$, $E=j-1$, $p_j>\max(p_{j-1},j)$, the set $P=\{p_j\}$ is infinite and $a_{i+1}-a_i\to\infty$ | proved | from F and L, §T |

The answer rests only on the cited claim M (a standard, published theorem). No claim is `open`
or `assumed`. No computation is used, so there are no certificates.

## M. Matveev's theorem (cited, load-bearing)

Quoted in the form of Bugeaud, Mignotte, Siksek, *Classical and modular approaches to exponential
Diophantine equations I. Fibonacci and Lucas perfect powers*, Ann. of Math. (2) **163** (2006),
969–1018, Theorem 9.4, which restates E. M. Matveev, *An explicit lower bound for a homogeneous
rational linear form in logarithms of algebraic numbers II*, Izv. Ross. Akad. Nauk Ser. Mat. **64**
(2000), no. 6, 125–180; English transl. Izv. Math. **64** (2000), 1217–1269, Corollary 2.3:

> Let $\mathbb L$ be a number field of degree $D$ over $\mathbb Q$, $\alpha_1,\dots,\alpha_n$
> positive real numbers of $\mathbb L$, and $b_1,\dots,b_n$ rational integers. Put
> $\Lambda=b_1\log\alpha_1+\cdots+b_n\log\alpha_n$ and $B\ge\max\{|b_1|,\dots,|b_n|\}$. Let
> $A_i\ge\max\{Dh(\alpha_i),|\log\alpha_i|,0.16\}$ for $i=1,\dots,n$. Then, if $\Lambda\ne0$,
> $$\log|\Lambda|>-1.4\cdot30^{n+3}\cdot n^{4.5}\cdot D^2(1+\log D)(1+\log B)\,A_1\cdots A_n .$$

**How it is used.** We always take $\mathbb L=\mathbb Q$ ($D=1$, so $1+\log D=1$). The $\alpha_i$
are distinct primes $q$, with $h(q)=\log q$, and we take $A_i=\log q\ (\ge\log2>0.16)$. The
$b_i$ are integers (zeros allowed), and $B\ge1$. Hypothesis check: $\alpha_i$ are positive real
elements of $\mathbb Q$ ✓, $b_i\in\mathbb Z$ ✓, $A_i=\log q=\max\{h(q),|\log q|,0.16\}$ ✓,
$\Lambda\ne0$ is checked each time ✓.

All we need is the shape $\log|\Lambda|>-K_n(1+\log B)\prod\log\alpha_i$. In particular the
bound depends on the new prime $p$ only through the factor $\log p$. Tijdeman (below) used an
earlier Baker-type bound of this shape.

## C. A Chebyshev bound (proved)

For $n\ge1$, $\binom{2n}{n}$ is the largest of the $2n+1$ terms of $(1+1)^{2n}$, so
$\binom{2n}{n}\ge4^n/(2n+1)$. By Legendre's formula, the exponent of a prime $q$ in
$\binom{2n}{n}$ is $\sum_{k\ge1}(\lfloor 2n/q^k\rfloor-2\lfloor n/q^k\rfloor)$. Each term is 0 or
1, and the term is 0 once $q^k>2n$. So $q^{v_q}\le2n$, and only primes $q\le2n$ occur. Hence
$\binom{2n}{n}\le(2n)^{\pi(2n)}$, which gives $\pi(2n)\ge(n\log4-\log(2n+1))/\log(2n)$. For real
$Z\ge2$, put $n=\lfloor Z/2\rfloor$; then $\pi(Z)\ge\pi(2n)$, and $\pi(Z)\ge cZ/\log Z$ for some
$c>0$ and all large $Z$. So $\pi(Z)/(\log Z)^k\to\infty$ for every fixed $k$. ∎

## F. Finite sets of primes (proved from M)

Let $S=\{q_1,\dots,q_t\}$ and $d\ge1$. Suppose $x$ and $y=x+d$ are both $S$-smooth, with
$x=\prod q_i^{u_i}$ and $y=\prod q_i^{v_i}$.

- If $x<2d$, there are fewer than $2d$ possibilities.
- If $x\ge2d$, put $\Lambda=\log(y/x)=\sum(v_i-u_i)\log q_i$. Since $y\ne x$, $\Lambda\ne0$, and
  $0<\Lambda=\log(1+d/x)\le d/x$. Every $|v_i-u_i|\le\max(u_i,v_i)\le\log_2y$, and $y\ge2$, so
  $B=\log_2y\ge1$ is allowed. Claim M gives
  $\log(x/d)\le-\log\Lambda<K(1+\log\log_2y)$, where
  $K=1.4\cdot30^{t+3}t^{4.5}\prod\log q_i$. Since $y\le2x$, this gives
  $\log y<\log(2d)+K(1+\log\log_2 y)$. The left side grows faster than the right, so $y$ is
  bounded.

Either way $y$ is bounded, so there are finitely many pairs. ∎

## L. Choosing a new prime (proved from M and C)

Fix a finite set $S=\{q_1,\dots,q_s\}$ ($s\ge1$) and $E\ge1$. Call a prime $p\notin S$ **bad** if
there are $a\ge1$, $1\le e\le E$ and $S$-smooth $U,V$ with $|p^aU-V|=e$.

*Step 1: size bound.* Let $p$ be bad, with a witness $(a,U,V,e)$, and put $Y=\max(p^aU,V)\ge p\ge2$.

- If $V<2e$, then $Y\le V+e<3e$.
- If $V\ge2e$, put $t=p^aU/V-1$, so $|t|=e/V\le1/2$, and put
  $\Lambda=\log(p^aU/V)=a\log p+\sum(u_i-v_i)\log q_i$, where $U=\prod q_i^{u_i}$ and
  $V=\prod q_i^{v_i}$. Then $\Lambda\ne0$ because $e\ne0$. Also
  $|\Lambda|=|\log(1+t)|\le|t|/(1-|t|)\le2e/V$. The exponents satisfy
  $a\le\log_2Y$ and $|u_i-v_i|\le\log_2Y$, so we may take $B=\log_2Y\ge1$. Apply claim M with
  $n=s+1$ and the primes $p,q_1,\dots,q_s$:
  $\log(V/2e)<C\log p\,(1+\log\log_2Y)$, where $C=1.4\cdot30^{s+4}(s+1)^{4.5}\prod_i\log q_i$
  depends only on $S$. Since $Y\le V+e\le2V$,
  $\log Y\le\log(4e)+C\log p\,(1+\log\log_2Y)$.

In both cases, with $L=\log Y$:
$$L\le c_1+C\log p\,\bigl(1+\log(L/\log2)\bigr),\qquad c_1=\log(4E).\tag{1}$$

*Step 2: bad primes up to $Z$ give small $V$.* Let $T=\log Z$ and suppose $p\le Z$, so
$\log p\le T$. Put $f(L)=L-CT(1+\log(L/\log2))$. This function is increasing for $L>CT$. Choose
$T_0\ge C$ so large that $f(T^2)>c_1$ for $T\ge T_0$; this is possible because
$f(T^2)=T^2-CT(1+2\log T-\log\log2)$. Now take $T\ge T_0$. If $L>T^2\ (\ge CT)$, then
$f(L)>f(T^2)>c_1$, which contradicts (1). Hence $L\le T^2$, and so $V\le Y\le e^{T^2}$.

*Step 3: counting.* If $p$ is bad with witness $(a,U,V,e)$, then $p^aU=V+\sigma e$ with
$\sigma\in\{\pm1\}$. Here $p$ divides $V+\sigma e>0$, and every other prime factor of
$V+\sigma e$ lies in $S$. So $p$ is *determined* by the triple $(V,e,\sigma)$: it is the unique
prime factor of $V+\sigma e$ outside $S$.

An $S$-smooth $V\le W$ has each exponent at most $\log_2W$, so there are at most
$(\log_2W+1)^s$ of them. By Step 2, for $Z\ge e^{T_0}$,
$$\#\{\text{bad }p\le Z\}\le2E\,(T^2/\log2+1)^s=O\big((\log Z)^{2s}\big).$$
By claim C, $\pi(Z)-s-\#\{\text{bad }p\le Z\}\to\infty$. So infinitely many primes
$p\notin S$ are not bad. ∎

## T. The construction (proved from F and L)

Let $p_1=2$. For $j\ge2$, let $S_{j-1}=\{p_1,\dots,p_{j-1}\}$ and let $p_j$ be a prime that is
not bad for $(S_{j-1},E=j-1)$ in the sense of L, with $p_j>\max(p_{j-1},j)$. Such a prime exists
because L gives infinitely many. The $p_j$ are strictly increasing, so $P=\{p_j:j\ge1\}$ is an
infinite set of primes. Write $S_j=\{p_1,\dots,p_j\}$.

**Claim.** For every $d\ge1$, only finitely many pairs $(x,x+d)$ have both $x$ and $x+d$
$P$-smooth.

*Proof.* Take such a pair and put $y=x+d\ge2$. Let $j$ be the largest index with $p_j\mid xy$;
it exists because $y\ge2$. Then $x$ and $y$ are $S_j$-smooth.

- *Case $j\le d$.* Both numbers are $S_d$-smooth. By claim F (with $S=S_d$) there are only
  finitely many such pairs.
- *Case $j\ge d+1$.* Then $j\ge2$ and $E=j-1\ge d$. Let $g=\gcd(x,y)$, so $g\mid d$, and put
  $X=x/g$, $Y=y/g$. Then $\gcd(X,Y)=1$ and $Y-X=e:=d/g\in[1,E]$. Since $p_j>j>d\ge g$, we have
  $p_j\nmid g$. Because $p_j\mid xy$, the prime $p_j$ divides $XY$, and by coprimality it divides
  exactly one of $X,Y$. Write that one as $p_j^aU$ with $a\ge1$ and $p_j\nmid U$. Then $U$ and
  the other number $V$ are $S_{j-1}$-smooth, and $|p_j^aU-V|=e$. This makes $p_j$ bad for
  $(S_{j-1},j-1)$, which contradicts its choice. So this case never occurs. ∎

**Conclusion.** Every gap $a_{i+1}-a_i=d$ gives the pair $(a_i,a_i+d)$ of $P$-smooth numbers. So
by the Claim, each value $d$ occurs as a gap only finitely often. Hence for every $N$, only
finitely many $i$ have $a_{i+1}-a_i\le N$, that is, $\lim_{i\to\infty}(a_{i+1}-a_i)=\infty$.
Since $P$ is infinite, the answer to the question is **yes**.

## Prior art (context only, not load-bearing)

From memory, without checking a source: R. Tijdeman, *On integers with many small prime factors*,
Compositio Math. **26** (1973), 319–330, proves via Baker's method that for finite $P$ the gaps
grow like $a_i/(\log a_i)^{C}$. He also answered this question (attributed to Wintner/Erdős)
affirmatively by a construction of the same kind as above. The proof in this file does not depend
on this citation.
```

## Run limits

- Working directory: `runs/fc-erdos-240/20261207-052944-1ef4/review` (your current directory). Write only inside it.
- Token budget for this step: 800,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
