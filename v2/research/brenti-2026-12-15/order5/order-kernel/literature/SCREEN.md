**Decision:** eligible (2026-12-15)

The order-five case is not resolved, and neither is the B-spline order-kernel route, as far as a snippet-level search can show. The route is a natural higher-order extension of a 1960 Karlin–Proschan theorem. That theorem already gives the order-two case of the conjecture, which is my own observation. One premise in the task text is wrong. Exact negative values of $K_{m,a_0}$ exist at $(4,4)$, $(5,5)$, $(6,5)$ and $(7,5..8)$. For $m=5$ the first admissible candidate is $a_0=7$ or larger, not 5 (see Attacks).

## Exact target

Pinned in `STATEMENT.md` (same directory).

- **Conjecture.** Brenti, Conjecture 2.12, *Some open problems on Coxeter groups and unimodality*: arXiv:2410.09897v1; PSPUM 110 (2024) 23–37; proceedings PDF p. 10. It was originally Conjecture 6.10 of Brenti's 1995/96 survey. It states that $(A(n+1,k))_{n,k\ge0}$ is totally positive, meaning all minors are $\ge0$. The wording comes from search snippets. The primary PDF could not be fetched (see Search failures).
- **Target.** TP$_5$ of $E(n,k)=A(n+1,k)$, i.e. every minor of order 5, given orders $\le4$. By harness lemma C3 this is equivalent to $D_m(n,k)>0$ for $m\le5$ and $0\le k\le n$, where $D_m(n,k)=\det(E(n+i,k+j))_{i,j<m}$. C4 certifies this for $n+m-1\le600$.
- **Route under test.** Write $E(N,k)=(N+1)!M_{N+2}(k+1)$ and $M_{a_0+i}*M_p=M_{n+2+i}$ with $p=n+2-a_0\ge1$. Continuous Cauchy–Binet then gives
  ```math
  D_m(n,k)=\prod_i(n+i+1)!\int_{s_0<\dots<s_{m-1}}K_{m,a_0}(s)\,\det[M_p(k+1+j-s_l)]\,ds.
  ```
  The second factor is an integer-knot collocation determinant and is $\ge0$ (Karlin 1968; de Boor 1976). So $K_{m,a_0}\ge0$ on the ordered region implies $D_m(n,k)\ge0$ for all $n\ge a_0-1$ and all $k$.

  I re-derived both identities and the symmetry step $M_p(k+1+j-s)=M_p(s-(k+1+j-p))$ by hand. Spot checks: $E(1,0)=2!M_3(1)=1$ and $E(2,1)=3!M_4(2)=4$.

  Strictness also looks within reach. For $k=n$ the Schoenberg–Whitney window forces $s_l>a_0-1+l$, which makes $K$ upper triangular with positive diagonal $\prod_l M_{a_0+l}(s_l)$. For $k=0$ and $s\in(0,1)^m$, $K$ is a positive multiple of a generalized Vandermonde determinant. A general-$k$ strictness lemma is still needed.

## Prior-resolution search

All searches used the WebSearch tool on 2026-12-15. WebFetch was unavailable (see Search failures), so every literature finding below is a search snippet.

| query | where | result |
|---|---|---|
| Brenti conjecture Eulerian triangle totally positive | web | Mao 2608.29224 (TP$_3$); CDDGS 2012.03629; Deb–Sokal 2507.18959; Chen–Fu–Ruan 2512.08369. The conjecture is called open everywhere. |
| "Eulerian triangle is totally positive of order 3" Mao | web | Mao abstract: TP$_3$ and strict positivity of admissible minors of order $\le3$. Applications to type B, $m$-Stirling and $r$-colored triangles. No order 5. |
| Mao 2608.29224 Eulerian triangle order 4 Remark computer-assisted citing | web | Remark 1.2 describes an argument assisted by GPT-5.6 Sol and Rethlas that is "suggesting" TP$_4$. It is explicitly not regarded as a proof. No citing paper claims TP$_4$ or TP$_5$. |
| "Eulerian triangle" "totally positive" proof 2026 (extended) | web | Only Mao. Mu–Wang–Zhu (Discrete Math. 349 (2026) 115247) treats a different refined-Eulerian matrix. Vishnyakova 2607.06207 is unrelated. |
| "Eulerian triangle" "TP_4" OR "order four"… (extended) | web | Nothing beyond Mao's remark. A 2026 refined-Eulerian note lists Eulerian TP as open (its Conjecture 4.1). |
| "Eulerian triangle" totally positive "order 5" OR "TP_5" | web | No hit for order 5. |
| Eulerian numbers cardinal B-spline total positivity minors different orders | web | Wang–Xu–Xu 0808.2349 gives $A_{d,k}=d!B_{d+1}(k)$. Novaković–Singer–Singer 1004.4014 covers collocation TN. Nothing across different orders. |
| "Eulerian" "B-spline" "totally positive" kernel order variable Irwin-Hall density determinant | web | No joint $(q,x)$ total-positivity result. |
| "Eulerian numbers" "totally positive" "B-splines" "Cauchy-Binet" integral representation minors | web | No combined result. Johnson–Richards 2412.03000 (a hyperdeterminantal basic composition formula) and Díaz–Mainar 2601.19998 are tangential. |
| "cardinal B-splines" "totally positive" kernel in the order and the variable (extended) | web | Nothing found. |
| Karlin Proschan "Pólya type distributions of convolutions" TP in n and x | web | Nahmias–Proschan (1979) snippet cites Karlin–Proschan (1960, p. 724): $f^{*n}(x)$ is TP$_k$ in $(n,x)$ when $f$ is PF$_k$ on $[0,\infty)$. The OCR is garbled. |
| Karlin Proschan 1960 AMS theorem n-fold convolution TP_k (extended) | web | Bibliographic only: Ann. Math. Statist. 31 (1960) 721–736. |
| Irwin-Hall density TP in number of summands n and x, TP3 | web | Nothing on joint TP$_3$ or higher. |
| is the cardinal B-spline a PF function of finite order | web | No PF-order statement found. arXiv 2602.20313 (on the de Bruijn–Newman kernel) is unrelated. |
| Curry Schoenberg "On Pólya frequency functions IV" | web | Bibliographic: J. Analyse Math. 17 (1966) 71–107. B-splines as frequency functions; no cross-order TP. |
| Karlin "Total Positivity" 1968 spline kernel… degree | web | Bojanov chapter and de Boor 1976. Nothing indexed by degree or order. |
| Euler–Frobenius polynomials matrix total positivity rows | web | Only row-wise (Toeplitz) Pólya frequency results. |
| Wronskian of B-splines of consecutive orders Chebyshev system | web | Floater covers B-spline Wronskians of a single order, plus ECT and multi-degree spline literature. Nothing on consecutive orders at a common point. |
| hypersimplex volumes matrix totally positive minors | web | Nothing on TP. |
| "Eulerian numbers" TP2/log-concave in n… Karlin–Proschan MLR | web | Only log-concavity in $k$ (Bóna, Wang–Xu–Xu). |
| "Eulerian triangle" TP2 known Brenti 1995… | web | No explicit TP$_2$ attribution. An EJC 33(3) P3.43 snippet says column log-concavity in $n$ "appears open". That is not a minor condition. |
| Zhang 2025 dissertation Notre Dame Eulerian minors; "10.7274/28786115"; Zhang "initial minors"; curate.nd.edu… | web | The thesis was not located. It is known only through Mao's [27] and the repository note. |
| Chen Deb Dyachenko Gilmore Sokal coefficientwise TP Eulerian | web | Conjecture 1.1 is open. Only $T(a,c,0,e,0,0)$ is proved. |
| Deb positivity register Eulerian… Dyachenko 512 | web | Deb's 2023 UCL thesis. The register itself did not surface. |
| Brenti "Combinatorics and total positivity" JCTA 71 (1995) Conjecture 6.10; Brenti "applications of total positivity…" | web | Citations only. The 2410.09897 snippet confirms the matrix form and the check through 44. |
| "Some open problems on Coxeter groups and unimodality" Conjecture 2.12 (extended) | web | Bibliographic and arXiv records. The statement text was not shown. |
| "The Higher-order Stirling Triangles" 2610.09362 | web | Restates Brenti's conjecture as open (Oct 2026). |
| "A unified planar network approach…" Eulerian Brenti | web | Chen–Fu–Ruan does not cover the Eulerian triangle. |
| "Total non-negativity of some combinatorial matrices" 1807.08658 | web | Galvin–Pacurar (JCTA 2020) restate the conjecture. No proof. |
| mathoverflow Eulerian numbers triangle totally positive minors; mathoverflow Brenti question | web | No MathOverflow page surfaced. |
| site-restricted mathoverflow.net | web (domain filter) | **Refused by the search API** ("domains not accessible"). Not checked. |
| site-restricted math.stackexchange.com: Eulerian numbers totally positive matrix minors | web (domain filter) | Zero results. |
| github Brenti Eulerian total positivity solved AI | web | No repository found. |
| Eulerian triangle total positivity Brenti | github.com, github.io | RealRooted issues #2506/#1091, lean4human publications (step-$m$ Eulerian parity; Eulerian matrix square), trureturing and open-math-research issues. None is on Brenti TP. |
| B-spline order kernel total positivity Eulerian Cauchy-Binet | github.com | Unrelated issues only. |
| "Eulerian triangle" "totally positive" order four five minors issue | github.com | None on Brenti TP. One unrelated solved-conjectures issue (#1344). |
| Brenti conjecture 6.10 Eulerian TP | github.com | Only Brenti–Sentinelli Wachs conjectures (a different paper). |
| trureturing Eulerian triangle totally positive Brenti Mao; lefttosolve open-math-agents Eulerian | github.com | None. |
| solved-conjectures wang-yang-eulerian-square; itsdavis.com solved-conjectures Eulerian; "1337isnot1337" solved-conjectures; "Wang-Yang" Eulerian square | web | The repository exists (Digg post), but no Eulerian TP entry surfaced. The repository's earlier note says its Wang–Yang page applies spline integral Cauchy–Binet to a *different* array. Not read. |
| google-deepmind formal-conjectures Eulerian totally positive Brenti | web | The repository exists. No Brenti entry surfaced. Repository files were not searched directly. |
| Mathlib Eulerian numbers descents | web | No Mathlib hit. A Rocq/MathComp Eulerian project exists. Mathlib has no B-spline or collocation TP to my knowledge (not checked directly). |
| Rethlas AI mathematics system Eulerian total positivity | web | Rethlas (frenzymath) exists. No Eulerian TP record. |
| arXiv 2412.03000; 2601.19998; Colombo's determinant problem 2609.00101; FPSAC 2026 Vecchi; TNN Report 12andrew13; Polynomials interpolated TP sequences | web | All checked and irrelevant to this target. |

## Sources read

**External, all at snippet level:**
- https://arxiv.org/pdf/2608.29224 (Mao). TP$_3$; Remark 1.2 (unverified TP$_4$); cites Zhang [27].
- https://arxiv.org/pdf/2410.09897 (Brenti). Conjecture 2.12 matrix form; finite check through 44.
- https://pdf.arxiv.org/pdf/2012.03629 and https://www.mat.univie.ac.at/~slc/wpapers/FPSAC2021/30.html (CDDGS). Conjecture 1.1 is open.
- https://arxiv.org/pdf/2507.18959 (Deb–Sokal). Calls the conjecture major and open as of 2025.
- https://arxiv.org/pdf/2610.09362. Still open in Oct 2026.
- https://arxiv.org/pdf/2512.08369 (Chen–Fu–Ruan). Not the Eulerian triangle.
- https://www.sciencedirect.com/science/article/abs/pii/S0012365X26002712 (Mu–Wang–Zhu). Different matrix.
- https://arxiv.org/pdf/0808.2349 (Wang–Xu–Xu). Spline identity.
- https://arxiv.org/pdf/1004.4014. Cardinal collocation TN.
- https://msp.org/pjm/1961/11-3/pjm-v11-n3-p20-p.pdf and https://www.maths.tcd.ie/EMIS/journals/HOA/IJMMS/Volume2_1/689572.abs.html. The Nahmias–Proschan restatement of Karlin–Proschan.
- https://projecteuclid.org/euclid.aoms/1177705798 (Karlin–Proschan, metadata).
- https://portal.mardi4nfdi.de/wiki/Publication:2524110 (Curry–Schoenberg, metadata).
- https://www.mn.uio.no/math/english/people/aca/michaelf/papers/wronskian.pdf (Floater). Same-order Wronskians.
- https://arxiv.org/pdf/1807.08658 (Galvin–Pacurar).
- https://discovery.ucl.ac.uk/10179955/1/BishalDeb_PhDThesis_Final.pdf (Deb thesis, snippet).
- The GitHub issues and repositories listed in the table.

**Local, read-only:**
- `/home/user/math-commons/research/brenti-eulerian/README.md`, `order-four.md`, `order-five.md`
- `/home/user/math-commons/v2/runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md` (C3, C4, C7)
- `/home/user/math-commons/v2/runs/brenti-order5/20261215-073521-c4e1/steps/01-screen/answer.json` (earlier harness screen; same conclusion with narrower coverage)
- `/home/user/math-commons/v2/research/brenti-2026-12-15/order5/README.md`, `monotone-3/README.md`
- `/home/user/math-commons/v2/bank/open/brenti-order5.json`

**Sibling scratch outputs, read only to check the task's numerical premise; unreviewed and not my results:**
- `order-kernel/hunter/witnesses_final.json`
- `order-kernel/theory/wronsk_table.txt`
- `order-kernel/theory/wronsk_m5.txt`

### Comparison with `order-four.md` and `order-five.md`

- **`order-four.md`** proves strict positivity of admissible order-4 minors. It uses Mao's real-root seed expansion, subset inversion into 126 local polynomials $\Phi_U(L)$ with Muirhead balancing, and Toeplitz/bidiagonal TN. It is discrete and root-parameter based, and uses no splines. Mao's Remark 1.2 is prior art for its strategy.
- **`order-five.md`** shows that this termwise route *fails* at order 5. One local term is negative for positive roots: $84+1310t+606t^2+117t^3-2t^4<0$ at $t=64$.
- **The order-kernel route** is independent of both. It replaces root parameters with the continuous order variable of B-splines and needs one finite-dimensional sign certificate per $m$, with no grouping of local terms. It is the order-$m$ analogue of the repository's monotone-3 B-spline proof (`v2/research/brenti-2026-12-15/monotone-3/README.md`), which uses the same integral Cauchy–Binet and collocation step.
- **The `order-five.md` obstruction does not transfer.** It concerns arbitrary root parameters. The spline route uses the actual Eulerian rows exactly.
- **No collision with existing notes.** No repository note claims an order-kernel certificate. `order5/README.md` says certification is "in progress".

## Search failures

- **WebFetch:** `https://www.samuelfhopkins.com/OPAC/files/proceedings/brenti.pdf` and `https://arxiv.org/abs/2608.29224` both failed with getaddrinfo ENOTFOUND (outside the allowed network). Following the tool guidance, I made no further fetch attempts. **Not checked:** full texts of Brenti 2024, Mao 2026 (including its reference list and any later versions), Karlin–Proschan 1960, Karlin 1968, Curry–Schoenberg 1966, de Boor 1976 and the Zhang thesis.
- **MathOverflow:** site-restricted search was refused by the search API. Unrestricted queries returned no MathOverflow pages. **Not checked.**
- **Zhang 2025 thesis (doi 10.7274/28786115):** not located by search. **Not checked.**
- **Citing literature of Mao 2608.29224:** no citation index was available. Only generic searches were run, and these found no citing paper claiming order 4 or higher. **Incompletely checked.**
- **Mathlib, formal-conjectures, solved-conjectures:** only web search was used, not repository code search. **Not checked directly.**
- **zbMATH and MathSciNet:** not checked.

The novelty statement is bounded by this coverage. Within these snippet-level searches I found no TP$_4$ or TP$_5$ proof and no use of a cross-order B-spline kernel for Eulerian minors. Unindexed preprints, theses and the full text of Mao's reference list could still contain either.

## Significance

- **Status of the conjecture.** Brenti's conjecture (1996, restated in 2024) is described by Deb–Sokal (2025) as "a major longstanding open problem in the theory of total positivity". Published progress stops at TP$_3$ (Mao, Aug 2026 preprint). TP$_4$ exists only as Mao's unverified AI-assisted remark and the repository's unreviewed certificate. A checked TP$_5$ would be the first result beyond order 4.
- **Why the route matters beyond the record.** The route reduces "TP$_m$ of the Eulerian triangle for $n\ge a_0-1$" to a single statement about B-splines: the functions $M_{a_0},\dots,M_{a_0+m-1}$ form a TP system on $\mathbb R$. Classically, Karlin–Proschan (1960) give TP$_k$ in $(n,x)$ for $f^{*n}$ when $f$ is PF$_k$. Since the uniform density is only PF$_2$, this yields exactly TP$_2$ for $(q,x)\mapsto M_q(x)$. Combined with $E(N,k)=(N+1)!M_{N+2}(k+1)$, it already proves the order-two case of Brenti's conjecture (my own observation; hypotheses checked only via the snippet).
- **Consistency with the evidence.** The small-$a_0$ failures (e.g. $(3,2)$ and $(3,3)$) match $M_1$ not being PF$_3$. A Gaussian heuristic explains why large $a_0$ should work: $M_q(x)\approx c_q e^{-6x^2/q+6x}$, and $e^{-6x^2/q}$ is TP in $(q,x^2)$ for $x>0$. So a certified $K_{m,a_0}\ge0$ is a restricted-range TP$_m$ extension of Karlin–Proschan, of interest in total positivity and spline theory in its own right.
- **Why this is not a narrow target.** The same certificate template works for every fixed $m$, and a uniform threshold $a_0(m)$ with an asymptotic proof would bear on the full conjecture.
- **Caveats on impact.** TP$_5$ alone is an incremental fixed-order case. The proof would be computer-assisted and use real integrals, so it cannot be written in core Lean without spline infrastructure. The chain for $m\le4$ still rests on a preprint and an unreviewed note unless the route also re-proves them, which is cheap.

## Full vs partial

- **Full resolution:** TP of every order. The route does not give this by itself. It would need two things: (a) a proof that $K_{m,a_0(m)}\ge0$ for every $m$, an infinite family that needs an analytic, for example Edgeworth-type, argument; and (b) strict positivity of $D_m(n,k)$ for $n<a_0(m)-1$ for every $m$. The second region grows with $m$, since the sibling Wronskian table suggests $a_0(m)$ grows faster than $m$: 4, 5, 7, 8, 11, 13 for $m=3..8$.
- **Order five, a complete fixed-order result:** this needs
  1. certified $K_{m,a_0}\ge0$ for $m=5$, and for $m=3,4$ unless Mao and `order-four.md` are accepted;
  2. a strictness lemma giving $D_m>0$;
  3. C4 for $n<a_0-1$, already done through $n\le600$;
  4. C3.

  This is a finite, checkable programme.
- **Useful partial results:**
  1. $K_{3,4}\ge0$ and $K_{4,5}\ge0$ certificates, giving an independent proof of orders 3 and 4.
  2. $D_5(n,k)\ge0$ for $n\ge a_0-1$ without strictness.
  3. A clean negative result, if $K_{5,a_0}$ has negatives for every $a_0$ tested. The route would then need the integrated form rather than the pointwise one.

## Attacks

**Correction to the premise first.** The task text says there are no negatives at $(4,4)$, $(5,5)$, $(6,5)$ or $(7,5..8)$. A sibling agent's file `okr/hunter/witnesses_final.json` lists exact rational points with $K<0$ at all of these, though the values are tiny: for example $K_{5,5}\approx-8.0\times10^{-20}$ near $s\approx3$, and $K_{4,4}\approx-3.0\times10^{-13}$ near $s\approx2$. The repository README independently reports negatives at $(5,6)$ and $(6,6)$. The sibling Wronskian table (`okr/theory/wronsk_table.txt`) proves the confluent Wronskian $\ge0$ only from $a_0=4,5,7,8,11$ for $m=3,4,5,6,7$, and finds it negative below those values. That condition is necessary for $K\ge0$, not sufficient. I did not recompute any of these. **Recheck one $(5,5)$ witness in exact arithmetic before building any certificate.**

1. **Cell-wise Bernstein certificate of $K_{m,a_0}\ge0$, the direct route.** Split $[0,a_0+m-1)^m\cap\{s_0<\dots<s_{m-1}\}$ into ordered unit-cell multisets. On each cell, $K$ is a polynomial. Divide out $\prod(s_j-s_i)$ for variables sharing a unit cell, since $K$ vanishes there. Certify the quotient by exact Bernstein coefficients with subdivision. Cells where the support pattern makes the matrix triangular reduce to products of positive B-splines.
   - *Cheap first test:* $(m,a_0)=(3,4)$. That is 56 ordered cells on $[0,6)^3$ with degree $\le5$ per variable, the same cell count as the monotone-3 certificate. It should take minutes in exact Python.
   - *Then:* $(4,5)$, 330 cells; then $(5,7)$, $\binom{15}{5}=3003$ cells with degree $\le10$ per variable. Expect zero sets, since the sibling log reports $W\equiv0$ on 4 intervals at $a_0=7$, so plan exact handling of boundary zeros.
2. **Integrated rather than pointwise positivity, the fallback if $(5,7)$ or $(5,8)$ shows negatives.** Since $D_m$ only needs $\int K\cdot C_{n,k}\,ds\ge0$, group cells, or pair $K$ with the collocation factor's own cell structure (integer knots). Alternatively, raise $a_0$ through the semigroup $K_{m,a_0+b}(s)=\int K_{m,a_0}(t)\det[M_b(s_l-t_j)]\,dt$ whenever $M_b$ is PF$_m$ on $\mathbb R$.
   - *Cheap first test:* a random search for negative $3\times3$ and $5\times5$ translation determinants $\det[M_b(x_i-y_j)]$ for $b=2..8$. If $M_b$ is PF$_5$ for some small $b$, positivity at one $a_0$ propagates upward.
3. **Uniform threshold toward the full conjecture.** Use the Gaussian/Edgeworth model $M_q(x)\approx c_qe^{-6x^2/q+6x}(1+\dots)$ with explicit error to prove $K_{m,a_0}\ge0$ for $a_0\ge a_0(m)$, and handle the edge layer $x<1$ (generalized Vandermonde) separately.
   - *Cheap first test:* extend the Wronskian threshold table to $m=9,10$ and fit the growth of $a_0(m)$. Quadratic growth would make the finite remainder $n<a_0(m)-1$ the bottleneck and redirect effort to a uniform small-$n$ argument.
