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

- id: `fc-erdos-473` (benchmark track)
- title: Erdős Problem 473 (yes/no)
- source: https://github.com/google-deepmind/formal-conjectures/blob/9097e2f90e66d2f6244209cb1c07f7120d17ec53/FormalConjectures/ErdosProblems/473.lean
- statement sha256: a3e522efc1b1

```
Is there a permutation $a_1, a_2, \ldots$ of the positive integers such that $a_k + a_{k+1}$ is
always prime?
```

## Notes from the harness

- Answer check: matches the sealed answer.
- Certificate prefix: pass.
- You are the independent reviewer. The author will not see your reasoning before your verdict is recorded.

## Inputs

### ANSWER.json (`ANSWER.json`, sha256 babfe18e6dc1, ~642 tokens)

```
{
  "answer": "true",
  "kind": "boolean",
  "summary": "Yes, such a permutation exists. It is built in stages: start with 1, and at each stage extend the finite sequence with fresh large terms so that it ends in the least unused integer m. If the parities do not match, one extra term is added first. The step that joins the current last term to m is a bridge e,x,y,m, which needs primes p1,p2,p3 > B with p1+p3 = p2+(e+m). That fact is cited from Green–Tao's 'Linear equations in primes' Theorem 1.8 (complexity 1, which is also covered by Vinogradov's method), and its local factors were checked by hand. A computed 4586-term prefix covering 1..2000 illustrates the construction. A web mirror of the Erdős problems site, seen only in a search snippet, records the answer as yes and attributes it to Odlyzko.",
  "confidence": 0.97,
  "claims": [
    {
      "id": "L",
      "statement": "For every odd c>=3 and every B there are primes p1,p2,p3>B with p1+p3=p2+c.",
      "status": "cited",
      "evidence": "Green–Tao, Linear equations in primes (Ann. Math. 2010) Thm 1.8, made unconditional by Green–Tao 2012 (MN) and Green–Tao–Ziegler 2012 (GI); here d=2, forms n1, n2, n1+n2-c, K=[N/2,N]^2, local factors checked positive in PROOF.md §L; complexity 1, so Vinogradov's method also applies."
    },
    {
      "id": "E",
      "statement": "A finite injective prime-sum sequence ending in e can be extended by fresh terms to end in any unused m.",
      "status": "proved",
      "evidence": "PROOF.md §E: optional parity-fix term, then bridge x=p1-e, y=p3-m using L."
    },
    {
      "id": "T",
      "statement": "There is a permutation of the positive integers with all adjacent sums prime.",
      "status": "proved",
      "evidence": "PROOF.md §T: stage construction that always adds the least missing integer; rests only on the cited claim L."
    },
    {
      "id": "P",
      "statement": "cert/prefix.json is an injective 4586-term sequence with all adjacent sums prime that contains 1..2000.",
      "status": "computed",
      "evidence": "build.py; checked again independently."
    },
    {
      "id": "H",
      "statement": "The literature records the answer as yes, attributed to Odlyzko.",
      "status": "cited",
      "evidence": "erdosproblems.com #473, seen only as a search snippet of the mirror primereboot.pages.dev/erdos/problem/473; the mirror gives no reference and the claim is not needed for T."
    }
  ],
  "author": "claude:claude-opus-5-5:e1df3804-eb10-42b7-bde4-3ca1f491b6a1",
  "canonical": "true"
}
```

### PROOF.md (`PROOF.md`, sha256 3397d218ef66, ~1313 tokens)

```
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
```

## Run limits

- Working directory: `runs/fc-erdos-473/20261207-050650-34eb/review` (your current directory). Write only inside it.
- Token budget for this step: 800,000 (the harness stops the step when it is spent).
- Return only the JSON object the schema asks for.
