# Citations, primary statement and prior-art re-screen for the order-kernel manuscript

**Decision:** eligible (2026-12-15). No source found proves TP$_5$ (or TP$_4$) of the Eulerian triangle, and none uses the order-kernel B-spline route. `prior_art_conflict = false`.

Two limits on this file, as first written:

- **Primary statement.** Brenti's text was **not** read verbatim. The only fragments are search snippets (section 1). *Resolved on 2026-12-15: the primary text is now quoted in `literature/primary-quotes.md`; see the update section below.*
- **L4.** The citations are pinned to theorem numbers only through secondary citations. No page numbers were obtained from a primary source (section 2). *Still open.*

All paths below are relative to this directory (`order-kernel/`). This session had no shell, so nothing was executed. Every computational statement quoted here comes from an existing log that I only read.

## Update 2026-12-15: primary quotations and new attributions (errata pass)

The operator's errata pass for `MANUSCRIPT.md` added this section. The pass superseded the manuscript with sha256 `1c03926209b3b0b9cbb657f2461e3a9389cbf927570dcaad6e76b4b7258ec630`. Where this section and §1 differ, this section takes precedence. The rest of the file remains the record of the snippet-level pass.

- **Primary text obtained.** `literature/primary-quotes.md` quotes F. Brenti, arXiv:2410.09897v1, and Mao, arXiv:2608.29224v1, verbatim. The quotations come from the PDFs, retrieved from arXiv's public bulk-data mirror; their sha256 values are recorded in that file. `statement_verbatim_found = true`.
- **Conjecture 2.12, verbatim.** "For n ∈ P and k ∈ N let A(n, k) be the corresponding Eulerian number (so, A(n, k) is the number of permutations in S_n that have k descents). The following conjecture was first put forward in [25, Conj. 6.10]. Conjecture 2.12. The matrix A := (A(n + 1, k))_{n,k∈N} is totally positive." Brenti defines TP as: "all the minors of A have nonnegative determinant".
- **Index convention: settled.** Descents are counted from 0, so Brenti's matrix is exactly $E$, with no index shift and no extra zero column or row. The two-reading table in §1.3 no longer matters.
- **Origin: settled.** Brenti's reference [25] is "F. Brenti, Combinatorics and total positivity, J. Combin. Theory Ser. A, 71 (1995), 175–218". The conjecture therefore originates as Conjecture 6.10 of the 1995 JCTA paper. The "1996 Kluwer chapter" reading in §1.2 is withdrawn, together with the manuscript wording recommended there. The 1995 paper itself was not opened.
- **Mao, Theorem 2.5** (the consecutive-minor criterion) is now quoted verbatim, which supersedes §2(g)'s "I did not read Mao's Theorem 2.5". It is the same statement as the manuscript's C3. Mao notes after the proof that it applies to infinite lower triangular matrices through finite truncations. Mao's Theorem 1.1 and Remark 1.2 are also quoted verbatim. Mao's definitions of "admissible" and of TP$_r$ are not among the quoted passages.
- **Unchanged.** L4 (§2(a)–(b)) is still pinned only through secondary sources: `l4_pinned = false`.

The manuscript now carries the attributions below. Access codes are as in §2. None of these sources is load-bearing.

| item | source | access |
|---|---|---|
| Lemma T: a finite nonnegative sequence whose generating polynomial has only real nonpositive zeros has a totally nonnegative Toeplitz matrix | M. Aissen, I. J. Schoenberg and A. M. Whitney, *On the generating functions of totally positive sequences I*, J. Analyse Math. 2 (1952) 93–103; A. Edrei, *On the generating functions of totally positive sequences II*, J. Analyse Math. 2 (1953) 104–109 | M |
| Lemma T: real-rootedness of the type-B Eulerian polynomials | F. Brenti, *q-Eulerian polynomials arising from Coxeter groups*, European J. Combin. 15 (1994) 417–441 | M |
| C3, context: Fekete's criterion (positivity of the minors with consecutive rows and columns gives strict total positivity) | M. Fekete and G. Pólya, *Über ein Problem von Laguerre*, Rend. Circ. Mat. Palermo 34 (1912) 89–120 | M |
| C3, context: total positivity tests through special families of minors and Neville elimination | M. Gasca and J. M. Peña, *Total positivity and Neville elimination*, Linear Algebra Appl. 165 (1992) 25–44 | M |
| C3, context: initial minors of the Eulerian triangle | Zhang, PhD thesis, Univ. of Notre Dame, DOI 10.7274/28786115, cited by Mao | S: cited with page numbers in `../../../../../research/brenti-eulerian/strip.md`; not located by the §3 search, not read here |
| C3 | Mao, arXiv:2608.29224v1, Theorem 2.5 | P (`literature/primary-quotes.md`) |
| L2 | Curry–Schoenberg 1966 (§2(g)) | B |
| §3.5 of the manuscript, as historical origin only | Schoenberg–Whitney 1953 (§2(b)) | B + S |

## 0. Access log (read this first)

| attempt | tool | outcome |
|---|---|---|
| `https://arxiv.org/abs/2410.09897` | WebFetch | `getaddrinfo ENOTFOUND arxiv.org` (host outside the session's allowed network) |
| `https://arxiv.org/pdf/2410.09897` | WebFetch | same ENOTFOUND |
| `https://export.arxiv.org/abs/2410.09897` | WebFetch | `ENOTFOUND export.arxiv.org` |

After two hosts failed this way, the tool's own guidance said to stop trying further sites. I followed it: from then on I used **WebSearch snippets only**. The earlier screen had already reported `samuelfhopkins.com` failing in the same way (`literature/SCREEN.md`).

**Not attempted, so not checked.** Each is a concrete source for a later session if the operator allows the host:

- `pdf.arxiv.org`, `ar5iv.labs.arxiv.org` and `web3.arxiv.org`: Brenti 2410.09897, Mao 2608.29224, Wang–Xu–Xu 0808.2349.
- `www.samuelfhopkins.com`: Brenti, OPAC proceedings PDF, p. 10.
- `www.sciencedirect.com`: Brenti, JCTA 71 (1995), open-archive PDF `pii/0097316595900004`.
- `www.mat.uniroma2.it`: Brenti's paper list.
- `www.iumj.indiana.edu/docs/25043/25043.asp`: de Boor 1976 full text. This is the single most useful page for L4.
- `uio.no` / `mn.uio.no`: Floater's Schoenberg–Whitney notes and his Wronskian paper.
- `www.ams.org`: Schoenberg–Whitney 1953 and de Boor–DeVore 1985.

## 1. Primary statement

*This section records the snippet-level pass. The 2026-12-15 update above supersedes parts of it: the verbatim statement, the index convention and the origin of Conj. 6.10.*

### 1.1 Brenti 2024, Conjecture 2.12 (snippet level)

- **Source.** F. Brenti, *Some open problems on Coxeter groups and unimodality*, arXiv:2410.09897v1 (13 Oct 2024). Published in *Open Problems in Algebraic Combinatorics*, Proc. Sympos. Pure Math. 110 (AMS, 2024). The volume is confirmed by an `pubs.ams.org/ebooks/pspum/110` hit. Pages 23–37 come from the earlier screen and were not re-verified.
- **Location.** Conjecture 2.12, proceedings PDF p. 10. This page pin is the repository's (`../../../../bank/open/brenti-order5.json`) and was not re-read.
- **Fragments returned by search for 2410.09897.** These are verbatim snippet text, not a full quotation:
  - "the matrix $A := (A(n+1,k))_{n,k\in\mathbb N}$ is totally positive"
  - "$(A(n+1,k))_{0\le n,k\le 44}$ is TP" (his finite check)
  - "Conjecture 2.13 implies Conjecture 2.12 by [87, Thm. 2.8]"
  - The conjecture is attributed to an earlier Brenti paper as "Conj. 6.10".
- **What I could not see.** Brenti's definition of $A(n,k)$, i.e. which statistic and whether $k$ is 0- or 1-based, and his definition of "totally positive".
- **"Totally positive" in the citing literature.** It means all minors $\ge0$. Mao (arXiv:2608.29224, snippet): "A matrix is called totally positive if its minors of all orders are nonnegative. It is totally positive of order r (TP$_r$) if its minors of all orders at most r are nonnegative." This is Karlin's convention, i.e. "totally nonnegative" in Fallat–Johnson terminology.

### 1.2 The original Conjecture 6.10: where it lives is unresolved

The task text cites "Brenti 1995 JCTA 71, *Combinatorics and total positivity*, Conjecture 6.10". The snippet evidence does **not** confirm that this paper is the one containing Conjecture 6.10.

**Evidence for the 1996 Kluwer chapter.**
- Gilmore's AEC 2022 slides date the conjecture "Brenti '96".
- Deb–Sokal (arXiv:2507.18959) and Deb's UCL thesis call it "Brenti's conjecture from 1996".
- The 1996 item exists: F. Brenti, *The applications of total positivity to combinatorics, and conversely*, in M. Gasca and C. A. Micchelli (eds.), *Total Positivity and Its Applications*, Math. Appl. 359, Kluwer, 1996, pp. 451–473. Search shows the Springer chapter link `10.1007/978-94-015-8674-0_22`.

**What the citing papers use.**
- CDDGS (arXiv:2012.03629): "Conjecture 1.1 ([3, Conjecture 6.10]). The clean Eulerian triangle A is totally positive."
- Mao: "[4, Conjecture 6.10]".
- Zhu (arXiv:2006.14485): "[11, Conjecture 6.10] The Eulerian triangle is TP".
- One unidentified snippet: "Conjecture 3.2 ([7, Conjecture 6.10]). The Eulerian triangle A = [A(n,k)]_{n,k≥1} is TP."

None of these snippets showed which bibliography entry the bracketed numbers refer to.

**JCTA 1995 itself.** F. Brenti, *Combinatorics and total positivity*, J. Combin. Theory Ser. A 71 (1995) 175–218. This is confirmed bibliographically (Brenti's publication list, MaRDI). Whether it contains a "Conjecture 6.10" was **not** checked.

**Manuscript action.** Cite "Brenti, Conj. 2.12 of PSPUM 110 (2024), originally Conj. 6.10 of [Brenti 1996, Kluwer chapter]". Mark the 1996 attribution "per CDDGS/Deb–Sokal dating; not checked against the primary text", until a session with `sciencedirect.com` or `springer.com` access confirms it. *(Withdrawn on 2026-12-15. Brenti's own text attributes Conj. 6.10 to JCTA 71 (1995); see the update section.)*

### 1.3 Does the campaign statement match?

**Campaign target.** See `../../../../bank/open/brenti-order5.json` and the Lean `Claim` in `../../../../lean/brenti-order5/Statement.lean`. Let $E(n,k)$ count permutations of $[n+1]$ with $k$ descents, with $E=0$ for $k>n$ and $n,k\ge0$. For all $a_0<\dots<a_4$ and $b_0<\dots<b_4$ in $\mathbb N$, $\det(E(a_i,b_j))\ge0$. The Lean recurrence `E (n+1) (k+1) = (k+2) * E n (k+1) + (n+1-k) * E n k` is the standard descent recurrence shifted by one; I checked this by hand.

**Index conventions.** Brenti's matrix is $(A(n+1,k))_{n,k\in\mathbb N}$, and his finite check "$0\le n,k\le44$" shows that $\mathbb N\ni0$. There are two possibilities:

| Brenti's $A(n,k)$ counts | his matrix equals | effect on (total) nonnegativity |
|---|---|---|
| $k$ descents (0-based; the likely reading, since he includes column $k=0$) | exactly $E$ | none |
| $k-1$ descents (classical 1-based) | $[\,0\mid E\,]$: one extra leading zero column | none. Any minor that uses the zero column is 0; every other minor is a minor of $E$. Both TP$_r$ and "all minors of order exactly $r$ are $\ge0$" are unchanged. |

**Other variants.**
- **Starting at $n=1$.** This drops row 0 of $E$, which is $(1,0,0,\dots)$. A minor of $E$ that uses row 0 is either $0$ or equal to a minor of one order lower with rows and columns $\ge1$. So TP$_r$ (all orders $\le r$) is unchanged.
- **The CDDGS "clean" triangle.** It counts permutations of $[n+1]$ with $k$ excedances, starting from $\delta_{k0}$ at $n=0$. Excedances and descents are equidistributed, so this is the same matrix $E$.

**Conclusion.** Under any of these readings, the campaign statement is the order-5 case of Conjecture 2.12 / 6.10. The harmless variants are a leading zero column or the leading row $(1,0,\dots)$. The manuscript proves more: TP$_5$, meaning every minor of order $\le5$ is $\ge0$, and is $>0$ iff it is admissible. The Lean `Claim` covers order exactly 5.

**Verbatim status.** Fragments only. `statement_verbatim_found = false`.

## 2. Citation table for the manuscript

Access levels:
- **P**: primary text seen (none this session).
- **S**: statement seen in a secondary source or search snippet.
- **B**: bibliographic data only.
- **M**: from memory, unverified.

### (a) L4, part TN: total nonnegativity of the collocation factor $G$

**What the proof uses.** $G_{p,k}(s)=\det[M_p(k+1+j-s_l)]_{l,j<m}$. For $p\ge2$, the symmetry $M_p(x)=M_p(p-x)$ holds everywhere. It gives $G=\det[N_j(y_l)]$ with $N_j=M_p(\cdot-j)$ and $y_l=s_l+p-k-1$ increasing. For unit knot spacing, the Curry–Schoenberg normalisation $M_{j,p}=\tfrac{p}{t_{j+p}-t_j}N_{j,p}$ equals the partition-of-unity $N_{j,p}$. So the $N_j$ are the consecutive normalised B-splines of order $p$ on the simple knot sequence $\mathbb Z$. $G$ is a square minor of the collocation matrix $(N_j(y_l))_{l,j}$, with points as rows and B-splines as columns, in the standard orientation. The case $p=1$ is handled elementarily in `theory/PROOF-DRAFT.md` L4.

| source | what was found | access | fits our use? |
|---|---|---|---|
| S. Karlin, *Total Positivity*, Vol. I, Stanford Univ. Press, 1968, **Ch. 10, Theorem 4.1** | arXiv:1212.2777, *Pointwise estimates for B-spline Gram matrix inverses* (snippet; authors not recorded): "the kernel $N_{i,k}(x)$, depending on the variables $i$ and $x$, is totally positive (Theorem 4.1, Chapter 10 in [Kar68])". Floater, *Calcolo* 61 (2024), snippet: Karlin derived TN of B-spline collocation matrices "based on determinant identities" in Ch. 10, Thm 4.1. **Page not found.** | S | Yes. A kernel TP in $(i,x)\in\mathbb Z\times\mathbb R$ on an arbitrary knot sequence gives every minor $\det[N_{j_r}(y_l)]\ge0$ for increasing $j$ and $y$. |
| C. de Boor, *Total positivity of the spline collocation matrix*, Indiana Univ. Math. J. **25** (1976), no. 6, **541–551**; DOI 10.1512/iumj.1976.25.25043; MR 415138 | Snippets: a spline-specific proof of TN. Floater 2024 says de Boor "also specified which minors are positive and generalized to the Hermite case [7, Theorem 2]". I could not confirm that Floater's [7] is this paper. **Theorem number unconfirmed.** | B + S | Yes, this is the primary modern reference for both TN and the positivity criterion. |
| C. de Boor and R. DeVore, *A geometric proof of total positivity for spline interpolation*, Math. Comp. **45** (1985), no. 172, 497–504 | Snippets: a geometric knot-insertion proof of TN of the collocation matrix. "With a bit more care [this] characterizes which of these minors are positive." Floater cites "[8, Theorem 2]" for the step "once enough knots have been inserted … any resulting collocation matrix is diagonal … also positive if the diagonal elements are positive". | S | Yes, as an alternative citation. |
| M. S. Floater, *The Schoenberg–Whitney theorem and total positivity*, lecture notes, Univ. Oslo MAT4170, 18 May 2022, **Theorem 2** | Snippet (verbatim fragment): for increasing points $x_1<\dots<x_m$ and increasing indices $j_1<\dots<j_m$, the matrix $(B_{j_k}(x_i))$ "has non-negative determinant. The determinant is positive if and only if $B_{j_i}(x_i)>0$ for all $i=1,\dots,m$." Proved by knot insertion. A remark covers knots of multiplicity $\le d$ and a half-open endpoint convention. | S (fragment) | **Yes, exactly the statement needed, in the right orientation.** It is a lecture note, so cite it alongside Karlin or de Boor, not instead of them. |
| C. de Boor, *A Practical Guide to Splines*, Appl. Math. Sci. 27, Springer 1978; rev. ed. 2001, **Ch. XIII "Spline Interpolation"** | TOC snippets list "The Schoenberg–Whitney Theorem" at p. 171, "Bandedness of the spline collocation matrix" p. 173, and "Total positivity of the spline collocation matrix" p. 169(?). The snippet gave the pages out of order and the edition is unclear. **Theorem numbers not seen.** | B | Possibly. Do not cite page numbers until checked. |
| L. L. Schumaker, *Spline Functions: Basic Theory*, Wiley 1981; 3rd ed. Cambridge 2007 | The 3rd-edition TOC shows §3.5 "Whitney-type theorems" and §4.1 "Basic properties". **The task's "Thm 4.65/4.67" could not be confirmed.** | B | Unknown. **Do not cite Schumaker theorem numbers.** |

**Recommended wording for L4 (TN).**

> For $p\ge1$, real $y_0<\dots<y_{m-1}$ and integers $j_0<\dots<j_{m-1}$, $\det[M_p(y_l-j_r)]_{l,r}\ge0$ (Karlin 1968, Ch. 10, Thm 4.1; de Boor 1976; see also de Boor–DeVore 1985 and Floater 2022, Thm 2).

**On knots.** Points on knots are allowed in all these statements under the right-continuous convention. They are irrelevant here: for $p\ge2$ every $M_p$ is continuous, and (R1) needs $G\ge0$ only almost everywhere.

### (b) L4, part SW: strict positivity of $G$ at the chosen points

**Which version.** The needed statement is: for consecutive B-splines of order $p\ge2$ on simple integer knots and increasing points, a square minor is $>0$ **if** every diagonal entry is $>0$, i.e. $j_l<y_l<j_l+p$. Only the "if" direction is used. The sources are de Boor 1976 (positivity characterisation), de Boor–DeVore 1985 [Thm 2] and Floater 2022, Thm 2, all from the table above. For $p\ge2$ with simple knots, $N_j(y)>0$ iff $j<y<j+p$ (open support). With $M_1=1_{[0,1)}$, right-continuity gives $N_j(y)>0$ iff $j\le y<j+1$. This matches de Boor's convention, and $p=1$ is handled directly anyway.

**Do not cite Schoenberg–Whitney 1953 for this.**
- The paper is I. J. Schoenberg and A. Whitney, *On Pólya frequency functions. III. The positivity of translation determinants with an application to the interpolation problem by spline curves*, Trans. Amer. Math. Soc. **74** (1953) 246–259 (snippet + AMS record).
- It concerns translation determinants $\det[\Lambda(x_i-y_j)]$ of **PF functions** $\Lambda$, and spline interpolation in truncated-power form.
- $M_p$ is **not** a PF function. The draft's own `theory/pftest.py` finds negative $3\times3$ translation minors for $b\le5$, and `critic/l4_check.py` part N reproduces one at $p=1$. So the 1953 theorem does not apply directly to $G$.
- `theory/PROOF-DRAFT.md` L4 currently cites "Trans. AMS 74 (1953)" for SW. Replace this with de Boor 1976 / Karlin Ch. 10, and keep 1953 only as the historical origin.

**Where SW is actually load-bearing.** This follows the critic's observation, re-derived by hand. At $s^*_l=\sigma+l$:
- If $k\le a_0-1$, take $\sigma=k+\tfrac12$. The entry $M_p(\tfrac12+j-l)$ vanishes for $j<l$, so $G$ is upper triangular with diagonal $M_p(\tfrac12)>0$.
- If $n-k\le a_0-1$, take $\sigma=k-n+a_0-\tfrac12\in\{\tfrac12,\dots,a_0-\tfrac12\}$. Then $c=k+1-\sigma=p-\tfrac12$, so $G$ is lower triangular with diagonal $M_p(p-\tfrac12)>0$.
- In both cases $K(s^*)>0$ is check S1.

So SW is needed only for $k\ge a_0$ and $n-k\ge a_0$, hence only for $n\ge2a_0$. There $G(s^*)$ is the Toeplitz determinant $\det[M_p(c+j-l)]_{l,j<m}$ with half-integer $c=k-a_0+\tfrac32$. `critic/l4_check_out.txt` part C checks this exactly for all $p\le700$ and for $p\in\{1000,1500,2000\}$. That is a bounded check, not a proof for all $p$. **The manuscript should state the case split, so that the citation carries only this residual region.**

**Verdict.** L4 is pinned to theorem *numbers* only via secondary citations (Karlin Ch. 10 Thm 4.1; Floater 2022 Thm 2; de Boor–DeVore Thm 2). The de Boor 1976 theorem number and all page numbers are unconfirmed. `l4_pinned = false`.

### (c) Basic composition formula (L3)

| source | found | access |
|---|---|---|
| Karlin 1968, **Ch. 1, Eq. (2.5), p. 17** | A 2026 arXiv paper (snippet) cites "Karlin [15, Eq. (2.5), p. 17]" for the continuous basic composition formula. A different paper (arXiv:2611.23495) cites "Karlin, p. 98" for the *composition theorem* (if $K,L$ are TP$_r$ then so is $K\circ L$). That is a different statement. | S |
| C. Andréief, Mém. Soc. Sci. Phys. Nat. Bordeaux (3) **2** (1886) 1–14 | Forrester, arXiv:1806.10411: it is usually cited as 1883 but actually appeared in 1886. It is the continuum Cauchy–Binet identity $\det[\int f_ig_j]=\int_{s_0<\dots<s_{m-1}}\det[f_i(s_l)]\det[g_j(s_l)]\,ds$. | S |

**Hypotheses.** Absolute integrability of the products. Here every function is bounded and compactly supported. The draft proves L3 directly by Fubini and a chamber decomposition, so the citation is attribution only and is **not load-bearing**. D5 asks for an exact check of the resulting identity (R1) in place of the midpoint rule; `referee/ref_identity*.py` already covers it.

### (d) Positivity of generalised Vandermonde determinants (certifier leaf test)

**What is used.** $\det[x_l^{j_k}]\ge0$ for $0\le x_1<\dots<x_r$ and integer exponents $0\le j_1<\dots<j_r$ (`certifier/README.md` §2; `checker/VERIFIER.md` C7a). The draft's Prop. R1(ii) uses only the ordinary Vandermonde determinant.

| source | found | access |
|---|---|---|
| Bialternant formula $\det[x_l^{j_k}]=\prod_{l<l'}(x_{l'}-x_l)\,s_\lambda(x)$, with $s_\lambda$ a Schur polynomial, i.e. a nonnegative-integer sum of monomials | Stated in arXiv:math/0508350 (snippet): "determinant of the form $s_\lambda(x)\prod_{i<j}(x_i-x_j)$ … restricting to nonnegative reals makes the Schur functions positive". Standard reference: Macdonald, *Symmetric Functions and Hall Polynomials*, 2nd ed., Ch. I, (3.1) and (5.12). | S; Macdonald M |
| Gantmacher–Krein / Gantmacher, *Theory of Matrices* Vol. 2 | MathWorld (snippet) cites Gantmacher Vol. 2 for "its determinant is always positive". Wikipedia credits the TP of the Vandermonde matrix with positive nodes to Gantmacher–Krein (1941), and gives the generalised version for real exponents. No page number. | S |
| arXiv:1803.08905, a lemma; arXiv:1406.0042 | Positive determinant for $0<x_1<\dots$ and integer (resp. real) increasing exponents. | S |

**Recommendation.** Cite the bialternant formula. It covers exactly integer exponents together with the boundary case $x_1=0$, where both factors are $\ge0$, with no limiting argument. That also makes the certifier's "case $t_r=1$ by continuity" and "$x_1=0$: expand" remarks unnecessary.

### (e) Eulerian / B-spline identity (L1)

| source | found | access |
|---|---|---|
| R.-H. Wang, Y. Xu, Z.-Q. Xu, arXiv:0808.2349 (v1 18 Aug 2008, v2 19 Sep 2008). The arXiv listing and PDF titles differ: "A spline interpretation of Eulerian numbers" vs "Eulerian numbers and B splines". | ar5iv snippet: **Theorem 1.1: $A_{d,k}=d!\,B_{d+1}(k)$**. One snippet lists a J. Math. Anal. Appl. (2010) version. Volume and pages are not seen; my memory of "370 (2010) 486–490" is **unverified**. | S |
| T.-X. He, *Eulerian polynomials and B-splines*, J. Comput. Appl. Math. 236 (2012) 3763–3773 | Title and topic seen (digitalcommons.iwu.edu); volume and pages from memory. | B / M |
| Laplace; R. P. Stanley, *Eulerian partitions of a unit hypercube*, in *Higher Combinatorics* (M. Aigner, ed.), Reidel 1977 | Marichal–Mossinghoff (arXiv:math/0607715) and Lam–Postnikov (math/0501246), snippets: the slab $\{k-1\le\sum x_i\le k\}$ of $[0,1]^n$ has volume $A(n,k)/n!$. This is equivalent to L1 via $M_{n+1}(x)=\int_{x-1}^xM_n$. | S |
| Graham–Knuth–Patashnik, *Concrete Mathematics*, 2nd ed., eq. (6.38) | Already cited as C6 in `../../../../runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md`. | (earlier run) |

**Conventions in Wang–Xu–Xu.** Their convention is only consistent with ours if $A_{d,k}$ counts permutations of $[d]$ with $k-1$ descents and $B_{d+1}$ is the non-centred cardinal B-spline on $[0,d+1]$. I checked $d=1,2$ by hand: $A_{2,1}=2!\,B_3(1)=1$ and $A_{2,2}=2!\,B_3(2)=1$. In that case $E(N,k)=A_{N+1,k+1}=(N+1)!\,M_{N+2}(k+1)$, which is exactly L1. Their centring convention was not seen. The draft proves L1 self-containedly by Cox–de Boor and the recurrence, so the citation is attribution only.

### (f) Karlin–Proschan 1960 and the order-2 case

- **Source.** S. Karlin and F. Proschan, *Pólya type distributions of convolutions*, Ann. Math. Statist. **31** (1960) 721–736 (metadata).
- **Statement, via snippet.** Nahmias–Proschan, citing "Karlin and Proschan (1960, p. 724)": if $f$ is a PF$_k$ density with $f(x)=0$ for $x<0$, then the $n$-fold convolution $f^{*n}(x)$ "is TP$_k$ in $n=1,2,\dots$ and $x>0$". Nahmias–Proschan add that Karlin–Proschan prove "a slightly more general version". **Theorem number not seen.**
- **Use.** $f=1_{[0,1)}$ is log-concave, i.e. PF$_2$. Then $(n,x)\mapsto M_n(x)$ is TP$_2$ on $\{1,2,\dots\}\times(0,\infty)$. By L1, $E(N,k)=(N+1)!\,M_{N+2}(k+1)$, and positive row scaling preserves the signs of minors. So **$E$ is TP$_2$**. This is my own two-line observation and is not seen in print. Mao's §2 proves TP$_2$ by other means (snippet: "The proof goes by first proving total positivity of order 2").
- **Context.** The uniform density is not PF$_3$, which matches the draft's negatives $K_{3,1},K_{3,2},K_{3,3}<0$. Karlin–Proschan therefore stops at order 2, and the order-kernel certificates (Theorem A) are a restricted-range TP$_m$ extension of it.

### (g) Other attributions the manuscript should carry

- **L2 (convolution $M_a*M_b=M_{a+b}$).** H. B. Curry and I. J. Schoenberg, *On Pólya frequency functions IV: the fundamental spline functions and their limits*, J. Analyse Math. **17** (1966) 71–107 (metadata only). Proved in the draft.
- **C3 (Fekete-type reduction for lower-triangular-supported matrices).** The repository notes `../../../../../research/brenti-eulerian/strip.md` and `order-four.md` apply "Mao's consecutive-minor criterion, Theorem 2.5". Its proof is described there as "Fekete's lemma on the selected column block and then fills gaps". C3 is the same kind of statement and should cite Mao, Thm 2.5 as closely related prior art, after comparing hypotheses. I did not read Mao's Theorem 2.5. *(Superseded on 2026-12-15: Theorem 2.5 is now quoted verbatim and is the same statement as C3; see the update section.)* Defect D3 stands: C1 + C3 give "sufficient", not "equivalent". `theory/PROOF-DRAFT.md` §3 gives the counterexample `[[1,0,0],[1,1,0],[1,1,1]]`.
- **Bernstein / de Casteljau positivity.** This is proved inline in `certifier/README.md`, so no citation is needed.

## 3. Prior-resolution search (this session; the earlier screen's 45 queries are in `literature/SCREEN.md`)

| query | where | result |
|---|---|---|
| Brenti "Some open problems on Coxeter groups and unimodality" Conjecture 2.12 Eulerian totally positive A(n+1,k) | web (extended) | Conj. 2.12 matrix form; check through 44; "Conj. 6.10" origin. arXiv:2412.19593 refutes a *different* (Brenti–Carnevale) conjecture. |
| Brenti 1995 "Combinatorics and total positivity" JCTA 71 Conjecture 6.10 … | web (extended) | JCTA 71 (1995) 175–218 confirmed. "Conjecture 3.2 ([7, Conjecture 6.10]) … $[A(n,k)]_{n,k\ge1}$ is TP" from an unidentified paper. |
| "Conjecture 6.10" Brenti Eulerian "is TP" OR "totally positive" "A(n,k)" | web | Zhu 2006.14485 "[11, Conj. 6.10]". Deb–Sokal "from 1996". |
| arXiv 1601.05645 "Total positivity of recursive matrices" Conjecture 3.2 | web | Conj. 3.2 wording not shown. |
| "Conjecture 2.12" Brenti Eulerian "totally positive" "44" | web | Confirms the 44 check and 2.13 ⇒ 2.12. |
| Mao … statement A(n,k) … minor definition | web | Mao's TP / TP$_r$ definitions (quoted in §1.1). TP$_2$ is proved first, then TP$_3$. |
| Brenti "The applications of total positivity to combinatorics, and conversely" Conjecture 6.10 | web | No primary text. |
| CDDGS "Conjecture 6.10" … Gasca Micchelli 1996 | web | Irrelevant hits. |
| bishaldeb.com positivity … 1996 Kluwer | web | Deb thesis: "Brenti's conjecture from 1996". The register page did not surface. |
| Brenti 1996 "Total positivity and its applications" Kluwer pp. 451–473 | web | Chapter confirmed (Math. Appl. 359; Springer chapter `…8674-0_22`). |
| "Combinatorics and total positivity" Brenti "Conjecture 6.10" | web | Location of Conj. 6.10 unresolved. |
| "Total positivity from the exponential Riordan arrays" … | web | Zhu cites Conj. 6.10. Gilmore: "Brenti '96". |
| Gilmore slides AEC 2022 … '96 | web | Same dating. |
| Deb Sokal "Brenti's conjecture from 1996" "Conjecture 1.7" | web | No direct hit. |
| de Boor "Total positivity of the spline collocation matrix" IUMJ 25 1976 … | web (extended) | Bibliographic data, DOI and MR. Full-text URL at iumj.indiana.edu. Positive-minor characterisation attributed to it. |
| Schumaker … Theorem 4.65 / 4.64 / 4.67 … | web (extended) | Theorem numbers not found. |
| de Boor "A Practical Guide to Splines" Schoenberg–Whitney Chapter XIII … | web (extended) | TOC page numbers (edition unclear). Karlin Ch. 10 Thm 4.1 via Floater 2024. |
| "On the positivity of B-spline Wronskians" Karlin "Ch. 10, Theorem 4.1" … | web | Floater, *Calcolo* 61(3) 2024. "[7, Theorem 2]" de Boor. |
| Floater "The Schoenberg–Whitney theorem and total positivity" lecture notes … | web | Theorem 2 fragment (quoted in §2a). |
| Karlin "Total Positivity" 1968 "basic composition formula" "p. 17" | web | Eq. (2.5), p. 17 (secondary). Also p. 98 for the composition theorem. |
| Karlin 1968 … chapter 10 spline functions "Theorem 4.1" … | web | arXiv:1212.2777 statement (quoted in §2a). |
| Schumaker … section 4.8 "total positivity" … "Theorem 4.6" | web | Not found. |
| "de Boor" 1976 "Theorem 2" … "positive if and only if" … Hermite | web | de Boor–DeVore [8, Thm 2] diagonal criterion. The 1976 theorem number is unconfirmed. |
| "A Practical Guide to Splines" revised edition contents "XIII" … | web | Ch. XIII "Spline Interpolation"; SW p. 171 (1978 pagination). |
| Schoenberg Whitney 1953 "On Pólya frequency functions. III" … | web | Trans. AMS 74 (1953) 246–259; full title; PF translation determinants. |
| Karlin Proschan 1960 "Pólya type distributions of convolutions" … | web | Nahmias–Proschan corollary; p. 724. |
| Wang Xu Xu "spline interpretation of Eulerian numbers" arXiv 0808.2349 … | web | Thm 1.1 $A_{d,k}=d!B_{d+1}(k)$; version dates. |
| generalized Vandermonde determinant positive … Gantmacher Krein Karlin | web | Wikipedia, MathWorld, arXiv:1406.0042. |
| Pólya Szegő … Part V Problem 76 generalized Vandermonde | web | Problem not confirmed. arXiv:1803.08905 lemma; math/0508350 bialternant. |
| Andréief identity 1886 Forrester "Meet Andréief" … | web | Forrester 1806.10411 on the 1886 date. |
| Stanley "Eulerian partitions of a unit hypercube" 1977 … | web | Laplace/Stanley slab volumes. |
| Eulerian triangle totally positive of order 4 OR order 5 proof 2026 arXiv Brenti | web (extended) | **Only Mao (TP$_3$; Remark 1.2 not a proof).** |
| "Eulerian triangle" "totally positive" B-spline OR "B-splines" Cauchy-Binet integral minors proof | web (extended) | **No B-spline route for the Eulerian triangle.** |
| cardinal B-spline $M_q(x)$ totally positive kernel in the order q … "consecutive orders" | web (extended) | Nothing on TP in the order variable. |
| "Irwin-Hall" OR "uniform sum" density "totally positive" in n and x … TP3 | web | Nothing. arXiv:1910.02345 (MTP$_2$ convolutions) is tangential. |
| Wronskian B-splines of different orders … "extended complete Chebyshev" … | web | Only same-order Wronskians (Floater 2024) and the general ECT literature. |
| Mao arXiv 2608.29224 cited by … TP_4 … "Remark 1.2" | web (extended) | No citing paper with TP$_4$/TP$_5$. A `pith.science/paper/2608.29224` review page exists (not read). trureturing issue #23018 mentions Mao for a different problem. |
| pith.science "Eulerian triangle is totally positive of order 3" review | web | The page did not surface. Not checked. |
| Zhang 2025 dissertation Notre Dame Eulerian triangle initial minors … | web | Not located. |
| "10.7274/28786115" OR curate.nd.edu Zhang … | web | Not located. A different ND thesis surfaced ("Determinantal Inequalities for Totally Positive Matrices"). |
| mathoverflow Eulerian numbers matrix totally positive Brenti conjecture minors | web | No MathOverflow page. |
| Eulerian numbers totally positive matrix | `mathoverflow.net` (domain filter) | **Refused: API 400, "domains not accessible to our user agent".** |
| B-spline total positivity Eulerian numbers | `math.stackexchange.com` (domain filter) | Zero results. |
| Eulerian triangle total positivity Brenti order 5 B-spline | `github.com` | RealRooted #2506/#1091, polytool #17, lean4human, open-math-research #439: none on Brenti TP. One B-spline hit: `ralfanop/Certifications_Eulerian_polar-curve_computations`. |
| ralfanop Certifications_Eulerian_polar-curve_computations B-spline Eulerian | `github.com` | A "certification package for the Eulerian polar-curve manuscript". PRs on cardinal B-spline log-concavity (#475), integration by parts (#778) and integral residuals (#686). Judging from the titles it is **not** about minors or total positivity; PR bodies not read. |
| "Eulerian" "totally positive" "order 4" OR "TP4" … Brenti github | `github.com`, `github.io` | Unrelated "TP4" coursework; LLM4Rocq/mathcomp-eulerian (descents only); guillochon (Gaetz R-polynomials). |
| ralfanop "Eulerian polar-curve" manuscript … total positivity minors | web | Nothing further. |
| solved-conjectures 1337isnot1337 wang-yang-eulerian-square … | web | The page did not surface. |
| itsdavis.com solved-conjectures wang-yang-eulerian-square | web | The page did not surface. |
| Wang Yang conjecture Eulerian numbers square … B-spline proof solved | web | Nothing. |
| google-deepmind formal-conjectures Brenti Eulerian totally positive | `github.com` | No Brenti or Eulerian-TP entry surfaced. |
| Mathlib B-spline OR "totally positive" … mathlib4 | `github.com`, leanprover docs, zulip | No B-spline or TP API in Mathlib surfaced. Third-party Lean TP projects only (weighted path arrays; Pfaffians). |
| "Pólya frequency" cardinal B-spline … Curry Schoenberg 1966 | web | No PF statement for B-splines. |
| "Eulerian triangle" total positivity preprint November OR December 2026 … | web (extended) | Only Mao. Deb–Sokal report numerical checks only. |
| convolution semigroup … "TP_k in (n,x)" … Karlin uniform B-spline order | web | Jedidi–Simon, *Total positivity in stable semigroups*, arXiv:1412.0132: space–time TP for stable laws, answering a question Karlin asked (Karlin 1968, p. 390). This is a different family. |
| B-splines of different degrees "totally positive" collocation "degree" variable … | web | Nothing on TP in the degree. Mørken: discrete B-spline minors. |
| "Eulerian numbers" "Pólya frequency" OR "TP2" in n and k Karlin–Proschan … | web | Only row-wise PF (Wang–Yeh). |
| Rethlas frenzymath Eulerian triangle TP4 computer-assisted argument … | web | Nothing. Mao's AI-assisted TP$_4$ argument is not public as far as search shows. |
| Karlin "Total Positivity" convolution powers "PF_k" "TP_k" "in n and x" … | web | Karlin p. 390 open question (via Simon). No uniform-law statement. |

## 4. Sources read

**External (all snippet level; no full text this session):**
- https://arxiv.org/pdf/2410.09897: Conj. 2.12 fragments; check through 44; 2.13 ⇒ 2.12.
- https://arxiv.org/pdf/2608.29224: TP / TP$_r$ definitions; TP$_3$; Remark 1.2 (not a proof of TP$_4$); Zhang [27].
- https://pdf.arxiv.org/pdf/2012.03629 and https://www.mat.univie.ac.at/~slc/wpapers/FPSAC2021/30.html: CDDGS Conj. 1.1, "clean Eulerian triangle".
- https://arxiv.org/pdf/2507.18959 and https://discovery.ucl.ac.uk/10179955/1/BishalDeb_PhDThesis_Final.pdf: "Brenti's conjecture from 1996"; open.
- https://www.risc.jku.at/conferences/aec2022/slides/gilmore.pdf: "Brenti '96".
- https://arxiv.org/pdf/2006.14485: "[11, Conjecture 6.10] The Eulerian triangle is TP".
- https://rd.springer.com/chapter/10.1007/978-94-015-8674-0_22 and https://link.springer.com/978-0-7923-3924-3: Brenti 1996 chapter metadata.
- https://www.mat.uniroma2.it/~brenti/pubs.pdf and https://portal.mardi4nfdi.de/wiki/Publication:1899067: JCTA 1995 metadata.
- http://www.iumj.indiana.edu/docs/25043/25043.asp: de Boor 1976 record (full text not opened).
- https://www.ams.org/journals/mcom/1985-45-172/S0025-5718-1985-0804938-2: de Boor–DeVore 1985.
- https://www.mn.uio.no/math/english/people/aca/michaelf/papers/wronskian.pdf and https://link.springer.com/article/10.1007/s10092-024-00613-0: Floater 2024; Karlin Ch. 10 Thm 4.1; "[7, Theorem 2]".
- https://uio.no/studier/emner/matnat/math/MAT4170/v22/undervisningsmateriale/schoenberg-whitney.pdf: Floater 2022 notes, Thm 2.
- https://arxiv.org/pdf/1212.2777: Karlin Ch. 10 Thm 4.1 (kernel $N_{i,k}(x)$ TP in $(i,x)$).
- https://www.prometeus.nsc.ru/acquisitions/13-07-23/cont32f.ssi: Schumaker 3rd ed. TOC.
- https://www.stat.cmu.edu/~brian/valerie/617-2022/week07/spline%20references/pdfcookie.com_a-practical-guide-to-splines.pdf: Practical Guide TOC snippet only. Not opened, and its provenance is doubtful.
- https://www.ams.org/journals/tran/1953-074-02/S0002-9947-1953-0053177-X/: Schoenberg–Whitney 1953.
- https://msp.org/pjm/1961/11-3/pjm-v11-n3-p20-p.pdf and https://emis.univie.ac.at/journals/HOA/IJMMS/Volume2_1/689572.pdf: the Nahmias–Proschan restatement of Karlin–Proschan.
- https://ar5iv.labs.arxiv.org/html/0808.2349: Wang–Xu–Xu Thm 1.1.
- https://digitalcommons.iwu.edu/math_scholarship/52: He, Eulerian polynomials and B-splines.
- https://arxiv.org/pdf/math/0607715 and https://arxiv.org/pdf/math/0501246: Laplace/Stanley slab volumes.
- https://www.arxiv.org/pdf/1806.10411: Andréief date.
- https://arxiv.org/pdf/math/0508350, https://arxiv.org/pdf/1803.08905, https://arxiv.org/pdf/1406.0042, https://mathworld.wolfram.com/GeneralizedVandermondeMatrix.html and https://en.wikipedia.org/wiki/Totally_positive_matrix: generalised Vandermonde.
- https://www.arxiv.org/pdf/1412.0132: space–time TP of stable semigroups.
- https://github.com/ralfanop/Certifications_Eulerian_polar-curve_computations (repository page and PR titles #475, #686, #778): B-spline lemmas for an unrelated manuscript.
- https://github.com/google-deepmind/formal-conjectures: no Brenti entry surfaced.
- https://github.com/LLM4Rocq/mathcomp-eulerian: Eulerian numbers in Rocq, no TP.

**Local (read-only):**
- `../../../../../research/brenti-eulerian/README.md`, `order-four.md`, `order-five.md`, `strip.md`, `generalized.md`, `weighted-interpolation.md`, `quasilinear.md` and `monotone.md`: see §5.
- `../../monotone-3/README.md`, `../README.md`, `../../derangement-tn3/README.md` (grep only) and `../../order6-kernel/` (contains only `bern.py`; not read).
- `theory/PROOF-DRAFT.md`, `certifier/README.md`, `checker/VERIFIER.md`, `critic/l4_check.py`, `critic/l4_check_out.txt`, `literature/STATEMENT.md`, `literature/SCREEN.md`, `literature/sources/snippets.md`, and `checker-c/README.md` (headings only; a sibling's work in progress).
- `../../../../runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md` (C1–C11), `../../../../lean/brenti-order5/Statement.lean` and `../../../../bank/open/brenti-order5.json`.

## 5. Repository notes: does any of them already contain this route or an order-5 proof?

| note | method | order-kernel route? | order-5 proof? |
|---|---|---|---|
| `research/brenti-eulerian/order-four.md` | Mao's real-root seed expansion; 126 local polynomials $\Phi_U(L)$; Muirhead balancing; bidiagonal Toeplitz TN. Discrete, no splines. | no | no; order $\le4$ only |
| `order-five.md` | The termwise seed route **fails** at order 5. There is an exact negative local term ($84+1310t+606t^2+117t^3-2t^4$ at $t=64$), but all 2002 full five-column minors for that seed are positive. | no | no; it records an obstruction to a *different* method |
| `strip.md`, `quasilinear.md`, `weighted-interpolation.md`, `generalized.md` | Worpitzky / Vandermonde-perturbation tails for the first $K$ columns, plus an interval certificate for 48 columns | no | no; only minors in a column strip of width 48 (all orders) |
| `monotone.md` | Derangement transfer through the Pascal matrix; Desnanot–Jacobi with order four | no | no |
| `README.md` | Index. Its "Monotone, size three, second method" row points to the v2 B-spline proof. | points to it | no |
| `../../monotone-3/README.md` (v2) | **Same skeleton at size 3:** $E=(N+1)!M_{N+2}$, basic composition, collocation TN, and a 56-cell Bernstein certificate. The certified kernel is $V=K_{3,4}-\tfrac16\det[\dots]$, which is not a pure $K_{m,a_0}$. | **internal precedent** (same project, same day), acknowledged in `theory/PROOF-DRAFT.md` §8 | no; size-3 monotonicity |
| `../README.md` (order5) | States the order-kernel route as "in progress" | describes this work | no |
| `../../order6-kernel/bern.py` | A sibling attempt at order 6 | probably the same route (not read) | no |

**Conclusion.** No note outside this directory proves order 5. The only prior use of the B-spline / basic-composition / collocation skeleton is the project's own monotone-3 proof. It is internal and disclosed, so it is not an external priority conflict.

## 6. Search failures (not checked)

- **Full texts.** *Brenti 2024 and Mao 2608.29224 were read on 2026-12-15 through arXiv's bulk-data mirror, which settles the location of Conj. 6.10 (JCTA 1995); see the update section.* As first recorded: Brenti 2024 (Conj. 2.12 verbatim), Brenti 1995/1996 (location of Conj. 6.10), Mao 2608.29224 (Thm 2.5, Remark 1.2 and its reference list), Karlin 1968 (Ch. 1 p. 17; Ch. 10 Thm 4.1 page), de Boor 1976 (theorem numbering), de Boor *Practical Guide*, Schumaker, Karlin–Proschan 1960, Wang–Xu–Xu, and Curry–Schoenberg. Reason: the WebFetch hosts are blocked (§0).
- **MathOverflow.** The domain-filtered search was refused by the API, and unrestricted queries returned no MO page.
- **Zhang 2025 Notre Dame thesis** (DOI 10.7274/28786115). Not located.
- **Citing literature of Mao 2608.29224.** No citation index was available. The `pith.science` review page and the PR bodies of the ralfanop repository were not read.
- **Repository code search** (Mathlib, formal-conjectures, solved-conjectures Wang–Yang page). Only web search was used.
- **zbMATH / MathSciNet.** Not checked.

The novelty statement is bounded by this coverage. Within snippet-level search, no TP$_4$/TP$_5$ proof and no cross-order B-spline kernel argument for Eulerian minors was found.

## 7. Significance (brief; the full version is in `literature/SCREEN.md`)

- **Status of the conjecture.** Brenti's conjecture is called "a major longstanding open problem in the theory of total positivity" by Deb–Sokal (2025). It is still described as open in Oct 2026 (arXiv:2610.09362, earlier screen).
- **What would be new.** Published progress stops at TP$_3$ (Mao). TP$_4$ is Mao's unverified remark plus the repository's unreviewed `order-four.md`. A reviewed TP$_5$ would be the first result beyond order 4.
- **Method interest.** The method extends the Karlin–Proschan TP$_2$ phenomenon to TP$_m$ for B-splines of consecutive orders on a restricted range. This has interest in spline and total-positivity theory independent of the record.

## 8. Full vs partial

- **Full resolution** (TP of all orders) is out of reach of this route as it stands, because the Wronskian threshold $a_0(m)$ grows roughly like $2m-3$.
- **Order 5 as a complete fixed-order result** needs:
  - Theorem A for $(5,7)$, plus $(3,4)$ and $(4,5)$ or Mao and `order-four.md`;
  - strictness via S1 and L4-SW, now only in the region $k\ge a_0$, $n-k\ge a_0$;
  - S2 / C4 for small $n$;
  - C3, cited as "sufficient".
- **Partial results that stand on their own:**
  - $D_m(n,k)\ge0$ for $n\ge a_0-1$, which needs only L4-TN;
  - an independent proof of orders 3 and 4.

## 9. Attacks: closing the citation-dependent gaps (each with a cheap first test)

1. **Make the strictness step independent of Schoenberg–Whitney.**
   - In the residual region, $G(s^*)$ is a contiguous Toeplitz minor $\det[a_{h_0+j-l}]$ of the sequence $a_h=M_p(h+\tfrac12)$, $0\le h<p$.
   - Suppose $\sum_ha_hz^h$ has only negative real zeros. That is the classical real-rootedness of shifted Euler–Frobenius / exponential-Euler-spline polynomials, still to be pinned. Then the Toeplitz matrix is a product of bidiagonal factors with positive weights. Lindström–Gessel–Viennot with $h_0$ simultaneous up-steps gives a non-intersecting family of positive weight, hence $G(s^*)>0$ for every $0\le h_0\le p-1$, with no spline theorem needed.
   - *Cheap first test:* an exact Sturm count of real negative roots of $\sum_h M_p(h+\tfrac12)z^h$ for $p\le100$, using `critic/l4_check.py`'s half-integer table (a few seconds). Then search for the classical statement (Schoenberg 1973, *Cardinal Spline Interpolation*; Micchelli 1976).
2. **Pin L4-TN from a primary text.**
   - *Cheap first test:* with `iumj.indiana.edu` and `uio.no` allowed, read de Boor 1976 (≈11 pages) and Floater's notes, Theorem 2. Record the theorem numbers, the knot-multiplicity hypotheses and the point convention.
   - *Fallback:* if neither host is allowed, reproduce Floater's knot-insertion proof specialised to integer knots in an appendix (about one page). TN is the only external fact the $n>600$ range still rests on.
3. **Resolve the conjecture's provenance.**
   - *Cheap first test:* with `arxiv.org` allowed, open 2410.09897 p. 10 and quote Conj. 2.12 together with its definition of $A(n,k)$ and of TP. Then open its reference for Conj. 6.10 to settle JCTA 1995 vs. the Kluwer 1996 chapter.
