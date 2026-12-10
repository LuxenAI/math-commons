# Target scout: open problems for a verified-math team (2026-12-07)

> [December 9 follow-up](README.md) · [Other domains](../ATLAS.md). This page preserves the initial search.

Scout run 2026-12-07, 00:08 to about 00:35 America/New_York. Read-only on other people's repositories. This note is a screen, not a result. Nothing here is a claimed solve.

## Evidence tags and access limits

- **[R]** The raw file was read verbatim through `raw.githubusercontent.com`. Only this host was reachable with `curl`.
- **[S]** The claim comes from a WebSearch result summary only. The page itself was not opened. Treat it as a pointer that still needs checking.
- **[P]** The probe was computed in this session. Script: [`probes/c37_orbit_probe.py`](probes/c37_orbit_probe.py).
- **Blocked:** WebFetch could not reach `arxiv.org` or `api.datacite.org`. `curl` to OpenAlex, Semantic Scholar, the arXiv export API, Left to Solve, OEIS, hexagonmath, Palomar, `epoch.ai` and `github.io` hosts was refused by the session proxy. The `gh` CLI was not used on other repositories. As a result, no venue from Davis's prior-art list (DataCite/Zenodo, the Omega tracker, Principia, Palomar, hexagonmath) was actually queried. Every "not already solved" verdict below is bounded by this gap and must be re-run with those venues before anyone claims a result.

## Part A. What Cinna Davis's solved-conjectures teaches

Sources [R]: `1337isnot1337/solved-conjectures` on `main` at fetch time: `README.md`, `AGENTS.md`, `docs/prior-art-venues.md`, `HISTORY.md`, `CONTENTS.md`, and `docs/verification/prior-art-audit-20261129/README.md`.

### What produced durable results

- **Scale and mix.** On 7 Dec the ranked README table had 194 rows. Lean status marks: about 82 ✅, 10 🟢, 27 🟡 and 80 ⬜. There are 31 partial results on open problems, and supplements are listed separately.
- **Target type.** Most targets are named conjectures or questions from recent papers, mainly 2024 to 2026 arXiv. In a small sample of arXiv IDs in `CONTENTS.md`, 15 of 24 are 2026 papers. The areas are algebraic and enumerative combinatorics, real-rootedness and log-concavity, inequalities on special functions, spectral graph theory, and some set theory.
- **Shape of the durable wins.**
  1. An explicit counterexample checked by exact computation and then in Lean, such as the McNamara–Steingrímsson rank-unimodality disproof, the Chen–Khare–Sahi Jack counterexample, Alexandersson's parking-excedance counterexample and the Coulangeon–Lazzarini two-shell refutation.
  2. A short proof plus an exact checker for a narrowly stated identity or inequality.
- **External acceptance is thin.** One outside confirmation is recorded, Yair Lavi's Minc-list page for Németh–Seberry–Shu, which ranks #2. The repository itself says everything is unrefereed.
- **Policy shift after the first week.** `AGENTS.md` now says the collection spent "too much effort into relatively narrow or obscure targets". It bans low-impact target farming: isolated finite cases, record chasing, dimensional variants, routine corollaries. It also requires a written five-part screen per target: exact statement, literature check, significance, full versus partial, attack.

### What got withdrawn and why

- **29 Nov audit of 198 ranked rows: 8 unranked** because earlier public resolutions existed (audit README [R]):
  - Kessler (Zenodo) for Nuttall;
  - Koide (figshare) for Ma–Tang;
  - Wu (Zenodo) for Heim–Neuhauser;
  - Principia MathDB 405093 (Lean) for Juhnke;
  - River Zhang (Zenodo) for Welton–Khudairi–Tuite;
  - Omega tracker PR 13635 and Peng (Zenodo) for Zhang Q8.4;
  - Omega issue 19829 for CUT Family B;
  - Salazar, arXiv 2607.09868 §7.3, for Wang–Yang. This one is implied, not stated.
- **28 Nov: 7 more unranked** (HISTORY [R]):
  - Ziegler (Zenodo) for Higashitani–Kummer–Michałek;
  - mnn31/erdos-lean and formal-conjectures PR 7250 for Erdős–Hajnal;
  - Li–Yeroushalmi (Zenodo) for the Sokal Apéry moments;
  - Yao (Zenodo) for the Byrne–Tait Sidon sets;
  - Omega issue 23099 for Benfield–Lippard parity;
  - Lee Marshall's ai-math-results for the tight 6- and 7-speed lonely runner sets.
- **20 and 21 Nov: earlier withdrawals.**
  - Gröchenig Problem 4.12, already refuted in a September manuscript.
  - KVZ Bessel unimodality, proved in Omega issue 25199.
  - Fang–Zhang–Zhao and Sun–Zhao, both in Principia's numeric archive paths. The filename screens missed them.
  - The Hankel-product and q-gamma packages were reintroduced and then removed again.
- **Partial results overtaken.**
  - Bourin crossed-Heinz was proved in full on arXiv one day earlier.
  - Komjáth property B was answered two days later in `lefttosolve2/open-math-agents`.
  - Kyf-eng's Lean paper covered diameter six about 12 hours earlier.
- **Root causes.**
  1. Priority misses in non-journal venues: DataCite/Zenodo/figshare, the Omega Institute tracker, Principia Math, AI-result repositories and recent arXiv. Title searches missed them.
  2. "Implied but not stated" consequences of later papers.
  3. Races with concurrent AI agents on fresh arXiv conjectures. In this landscape a fresh conjecture from a 2026 paper is likely to be attacked by several AI groups within weeks.
- **Statement drift.** There were separate "published statement audit" and "Lean statement scope corrections" passes on 28 Nov. Some Lean endpoints did not match the published statement.

### Lessons applied to this scout

1. Prefer problems on **curated lists with a live status page** (teorth/optimizationproblems, Epoch FrontierMath: Open Problems, Radziszowski's DS1). Those pages are updated when the problem is solved, which partly substitutes for the venue sweep that was blocked here.
2. Prefer **construction or certificate** problems with an exact checker. Davis's durable wins were certificate-shaped. The FrontierMath pool is constructive by design.
3. Avoid **fresh arXiv conjectures** (heavy AI racing), the **Erdős site** (swamped and frozen), **OEIS** (the 29 Nov policy bans AI submissions) and the **Left to Solve** catalogue (380 live agents).
4. Re-run the full Davis venue list (`docs/prior-art-venues.md`) before any claim. It could not be run tonight.

## Part B. Other efforts, glanced at

- **Tao's AI-contributions wiki for Erdős problems** [R]. Frozen at 30 Jun 2026. The raw page has about 337 🟢, 208 🟡, 24 🔴 and 44 ⚪ marks; these include legend and repeat uses, so they are not problem counts. Its getting-started advice says "aim for using AI to produce results that you can confidently check" and asks that results be significant in the usual sense.
- **teorth/optimizationproblems** [R]. About 98 numbered constants. Many entries carry asterisked recent bounds with minimal verification. Several 2026 entries credit AI-assisted contributors: C37 credits Claude Opus 5.5 and Claude Fable 5.2, and C5b has Lean-checked Erdős 757 bounds. The list is live and contested.
- **AlphaEvolve problem repository** [R]. 67 problems with verifier notebooks, from Georgiev, Gómez-Serrano, Tao and Wagner (2025). Many are record-chasing constants and are already heavily optimized.
- **Epoch FrontierMath: Open Problems.** Not opened directly; the counts come from a third-party tally read [R] from `tecunningham/ai-discovery-data`, docs page:
  - 54 problem pages as of 2026-09-14: 8 solved by AI, 1 by humans, 45 unsolved.
  - The solved items include a Hadamard matrix of order 668 (Claude with Alpöge and team, 2026-08-12, provisionally scored as AI), an elliptic curve of rank ≥ 30, superpermutations, the presentation of the absolute Galois group of Q_2, the M23 inverse Galois problem, the hypergraph Ramsey problem, and genus-2 Jacobian torsion (found by literature search).
  - Every problem has a computational verifier and a notability tier. This is the best significance-plus-verifiability source we found. It is also heavily targeted.

## Part C. Candidates (ranked)

Rank reflects expected value for this team tonight: significance × chance of an exact certificate in hours × chance it is still new. Every candidate still needs the full Davis venue sweep before any claim.

### 1. `degree-sensitivity-kushilevitz`: beat the Kushilevitz exponent log_3 6 for sensitivity versus degree

- **Exact statement.** From teorth C37 [R] and the FrontierMath framing, as quoted in a README [R]. Find a Boolean function f: {0,1}^n → {0,1} with s(f) > deg(f)^{log 6/log 3}. Equivalently, for some d, find a multilinear polynomial P of degree ≤ d that is Boolean on the cube, with P(0)=0 and P(e_i)=1 for all i ≤ n, where n ≥ ⌊d^{log_3 6}⌋+1. One such function gives C37 > log_3 6 ≈ 1.63093 directly, since C37 is a supremum. Iterated composition then lifts it to the asymptotic exponent. Concrete rungs and current status:
  - (n,d) = (14,5): open. The bounds are 13 ≤ B_5 ≤ 14, from exusiaiwei/degree-sensitivity-lean [R], Lean, not refereed.
  - (19,6): open, with B_6 ≤ 20 [R].
  - (24,7): open. The best known is 22, from R2026 [R], and B_7 ≤ 28.
  - (30,8): open, with B_8 ≤ 36.
  - (37,9): open, with B_9 ≤ 46. Note that 9^{log_3 6} = 36 exactly, so a floating-point check needs care here.
- **Source.**
  - https://github.com/teorth/optimizationproblems/blob/main/constants/37a.md (C37 "degree–sensitivity exponent")
  - Hatami–Kulkarni–Pankratov, *Variations on the Sensitivity Conjecture*, ToC Graduate Surveys 4 (2011), Example 5.4 [critic: the example number is cited by the teorth C37 page [R]; the HKP PDF is unread]
  - Nisan–Wigderson, Combinatorica 15 (1995), footnote 1 (the Kushilevitz function)
  - Epoch FrontierMath: Open Problems, problem "degree-sensitivity-boolean" [S]
- **Significance.** This has been the best separation between sensitivity and degree since about 1995 (the "Kushilevitz barrier"). The upper exponent 2 comes from s ≤ bs ≤ O(deg²) (Nisan–Szegedy 1994; Tal 2013), and Huang (Annals 2019) settled the related sensitivity conjecture. The question sits on a curated Tao list and in the FrontierMath pool, and any improvement would be citable in Boolean-function complexity.
- **Attack.** Use symmetric ansatz plus exact integer programming. Assume f is invariant under a transitive group G on n points. This works for Kushilevitz: A5 ≅ PSL(2,5) acts on 6 points. The unknowns become f-values on G-orbits of subsets of size ≤ d. Möbius inversion makes "degree ≤ d" automatic, and "Boolean on all larger orbits" becomes a small integer-feasibility problem. Candidate groups:
  - every transitive group of degree 14 (63 groups) for d=5;
  - PSL(2,19), PGL(2,19) and Paley-type groups on 19 or 20 points for d=6;
  - PSL(2,23) and M24 on 24 points for d=7;
  - Paley groups mod 37 for d=9.
  A second route generalizes R2026: weighted-degree outer functions composed with Kushilevitz and NAE gadgets. The certificate is a truth table plus an exact fast Möbius transform. The FrontierMath verifier is the gate, and Lean `decide` on the Möbius transform is plausible for n ≤ 20.
- **Cheap first test, already run [P].** No PSL(2,13)-invariant fully sensitive degree-5 function exists on 14 points. There are 52 orbits and 12 free values, searched exhaustively; the sanity check with PSL(2,5) and d=3 recovers a Kushilevitz-type function. Next steps:
  1. Install OR-Tools or PySAT. Both are reachable through pip.
  2. Run the orbit ILP over the other transitive groups of degree 14.
  3. Run PSL(2,19) on 20 points for d=6. That case has 32 free orbit values, too many for the brute-force probe.
- **Why it is probably still open.**
  - The teorth C37 page at fetch time still lists log_3 6 as the best lower bound [R]. It records only negative or partial 2026 work: no (10,4) function (Koshta 2026), and a (22,7) function (R2026).
  - Two other 2026 repositories leave (14,5) open: rajveersinh-is-dev [R], with "UNRESOLVED (11,5)…(14,5)", and exusiaiwei [R].
  - WebSearch "sensitivity versus degree separation improve Kushilevitz" [S] found no improvement.
  - The Davis catalogue has no match [R].
- **Risks.** This is a **crowded** target: at least four AI-assisted groups have worked on it in 2026 [critic: the screen counts at least six, and the refuter found four more repositories without witnesses]. A proof that d=5 is impossible would be a lesser outcome than a construction, but still citable as a comment on C37 (compare Koshta's degree-4 note). Davis's policy warns against finite-case farming. Only a construction that beats the exponent counts as a full result here.

### 2. `earth-moon-10-chromatic`: a biplanar graph with chromatic number 10 (Ringel's Earth–Moon problem)

- **Exact statement.** Find a graph G of thickness ≤ 2, meaning its edge set is the union of two planar graphs, with χ(G) ≥ 10. The known bounds are 9 ≤ max χ ≤ 12. The certificate is two explicit planar subgraphs with planarity witnesses, plus a proof that G is not 9-colorable (for example a DRAT-checked UNSAT result, or n/α > 9 with an exact α computation).
- **Source.**
  - teorth C27b, https://github.com/teorth/optimizationproblems/blob/main/constants/27b.md [R]: lower bound 9 (Sulanke, C5 ∨ K6), upper bound 12 (Ringel 1959), Gethner (2018) conjectures 11.
  - Epoch FrontierMath "earth-moon" [S].
- **Significance.** Ringel (1959). Popularised by Gardner. The lower bound has not moved since 1980. The problem appears on two curated lists.
- **Attack.** The independence-number-2 route is closed: arXiv 2609.28102, "Biplanar graphs with independence number two are 9-colorable" [S], answers the Gethner–Sulanke 19-vertex question negatively. The next route is α(G) ≤ 3 with n ≥ 28. Then χ ≥ ⌈28/3⌉ = 10 automatically. Biplanarity forces 6n−12 ≥ e(G) ≥ C(n,2) − ex(n,K4), which is feasible: for n=28 this reads 117 ≤ e ≤ 156. So the search is for a K4-free H on 28 to 30 vertices with α(H) ≤ 8 and about 222 or more edges, whose complement splits into two planar graphs. Use SAT or local search for H, and exact planarity tests with annealing over edge 2-partitions for thickness. Other families to try are blowups C_k[...] and joins with an α ≤ 3 structure; the Eppstein "biplanarity of blowups" paper [S] is relevant.
- **Cheap first test.** Enumerate vertex-transitive (circulant) K4-free graphs H on 28 to 32 vertices with α(H) ≤ 8 and the right edge count. For each complement, run a thickness heuristic. This takes about an hour of compute.
- **Why it is probably still open.** WebSearch found no 10-chromatic biplanar graph reported up to the α=2 paper of Sept 2026 [S]. teorth C27b still lists 9 [R]. Not in the Davis catalogue [R]. [Critic: the refuter found at least five more 2026 GitHub efforts, all agreeing it is open. The target is crowded. See the earth-moon screen.]
- **Risks.** The chance of success is low. Gethner's own candidates resisted biplanar drawings. The α=3 route may also be obstructed, and it may already be known; check the 2609.28102 paper's concluding remarks first.

### 3. `r3333-lower-bound`: a 4-coloring of K_51 with no monochromatic triangle (R(3,3,3,3) ≥ 52)

- **Exact statement.** Find an edge 4-coloring of K_51 with no monochromatic triangle. That would raise the lower bound in 51 ≤ R(3,3,3,3) ≤ 60. The lower bound is Chung (1973). The upper bound 62 was reported improved to 60 by Tatarevic, arXiv 2610.36648 [S]. The certificate is trivially checkable and Lean-decidable.
- **Source.** Radziszowski, *Small Ramsey Numbers*, Electronic J. Combin. Dynamic Survey DS1 (multicolor section). A 2026 paper says DS1 lists 51 to 62 [S].
- **Significance.** A classic multicolor Ramsey number. The lower bound has stood for 53 years, the upper bound moved in 2026, and the result would be cited in DS1.
- **Attack.** Structured search beyond cyclic colorings. Cyclic colorings correspond to partitions of Z_n* into 4 symmetric sum-free sets, which are known to fail at this size [critic: there is no source for "known". An unreviewed probe, `probes/r3333_cyclic_search.c`, finds none for n = 45..51 and finds them at n = 43 and 44. See the r3333 screen.]. Try block-circulant colorings on Z_17 × Z_3, and lifts of Chung's recursive construction, with SAT plus symmetry breaking and tabu search.
- **Cheap first test.** A SAT instance for block-circulant 4-colorings of K_51 with 3 blocks of 17. This is about 4 × (3·8 + 3·17) Boolean variables and is solvable in minutes.
- **Why it is probably still open.** The 2026 search [S] shows only the upper-bound news, and the AlphaEvolve Ramsey paper (arXiv 2603.09172 [S]) covers only two-color numbers. Not in the Davis catalogue [R].
- **Risks.** Decades of failed searches (Exoo, Fettes–Kramer–Radziszowski). The chance of success is very low, but the first test is cheap.

### 4. `heesch-number-7`: a shape with Heesch number 7

- **Exact statement.** Exhibit a closed topological disk (in practice a polyform) that does not tile the plane but admits k = 7 coronas and no more. The record is 6 (Bašić 2021). The certificate is an explicit 7-corona patch plus a proof that no 8-corona exists. Kaplan's SAT method gives both (cs.uwaterloo.ca/~csk/heesch). [Critic: superseded by the heesch screen. Epoch asks for H ≥ 7, not exactly 7. heesch-sat emits **no** proof certificates. Per the refuter, Epoch's verifier accepts only bounded polyforms (≤ 200 cells, Hc ≤ 11), and in that class the record is Hc = 4, not 6.]
- **Source.** Epoch FrontierMath "heesch-number" [S]. Heesch's problem (1968). Kaplan, *Heesch numbers of unmarked polyforms* (Contrib. Discrete Math. 2022). Bašić (Math. Intelligencer 2021).
- **Significance.** Heesch's problem is classical (Grünbaum–Shephard) and appears in the FrontierMath pool.
- **Attack.** Reimplement Kaplan's SAT corona encoding for polyforms on hex, iamond and kite grids. Search larger polyform sizes than Kaplan exhausted, biased toward the motifs of Bašić-type shapes.
- **Cheap first test.** Reproduce Kaplan's Heesch-5 polyforms, which validates the encoder. Then run random large polykites. [Critic: this is a factual error. Kaplan's unmarked enumeration peaks at Hc = 4, and the Heesch-5 examples are marked polyforms (Mann–Thomas). See the heesch screen.]
- **Why it is probably still open.** WebSearch [S] found no 2025–2026 report. The Epoch page lists it as unsolved [S].
- **Risks.** Heavy engineering, and the chance of a hit in hours is low. A wrong "no further corona" claim is a real false-positive risk, so the 8-corona UNSAT proof must be DRAT-checked.

### 5. `udg-5chromatic-small`: a 5-chromatic unit-distance graph with fewer than 449 vertices

- **Exact statement.** Find a unit-distance graph in the plane with χ = 5 and at most 448 vertices. The certificate is exact algebraic coordinates, exact unit-distance checks, and a DRAT UNSAT proof of 4-colorability.
- **Source.** de Grey (2018). Polymath16 smallest-graph question. Parts (2020) reached 509 vertices. Heule–Przybocki, arXiv 2611.28518 (24 Nov 2026), reports 449 [S].
- **Significance.** Moderate. Polymath16's open sub-question would be cited, but this is close to record chasing.
- **Attack.** SAT-guided vertex deletion, plus searching new spindle and heptagram combinations.
- **Why it is probably still open.** The 449 result is only two weeks old [S].
- **Risks.** Heule's group just pushed this with large SAT resources. Our marginal chance is low, and Davis's policy would class it as record chasing. Keep only as a fallback.

### 6. `steiner-system-t6`: any Steiner system S(t,k,v) with t ≥ 6

- **Exact statement.** From Epoch [S]: find an (n,q,r)-Steiner system with n > q > r > 5, r < 10 and n < 200. Equivalently, find an S(t,k,v) with t ≥ 6. Keevash (2014) proved existence for large admissible v, but no explicit example is known.
- **Source.** Epoch FrontierMath "large-steiner-systems" and its companion PDF [S].
- **Significance.** Breakthrough tier. It would be the first explicit Steiner 6-design.
- **Attack.** Kramer–Mesner integer programming with a large prescribed automorphism group, for example PSL(2,q), PΓL(2,q) or affine groups, on admissible small parameters.
- **Why it is probably still open.** Epoch lists it as unsolved [S], and no report was found.
- **Risks.** Decades of failed Kramer–Mesner searches (Laue, Magliveras and others). The chance of success tonight is close to zero. Listed for completeness and as a long-horizon target.

### 7. `hirsch-dimension-4`: a 4-polytope violating the Hirsch bound

- **Exact statement.** From Epoch [S]: give a bounded, full-dimensional polytope in R^4 with integer H-representation and exact rational vertices, whose graph has diameter strictly greater than n−4, where n is the number of facets.
- **Source.** Epoch FrontierMath "hirsch-conjecture" [S]. Santos (Annals 2012). Matschke–Santos–Weibel (dimension 20). A 2025 AI-driven paper reported dimension 19 [S].
- **Significance.** Breakthrough tier: the lowest open dimension.
- **Attack.** Search spindles and prismatoids in low dimensions guided by the Santos reduction, and check diameters exactly.
- **Risks.** The conjecture may well be true for d=4, and the chance of success tonight is close to zero.

## Part D. Screened out or deprioritized

| Target | Reason |
|---|---|
| Hadamard matrix of order 668 | Marked solved by AI on Epoch (2026-08-12) per the third-party tally [R]. |
| Equiangular lines, N(18) lower bound | arXiv 2611.34855 claims N(18) = 57 [S]; possibly settled. |
| χ(R^3) ≥ 7 | arXiv 2610.18907 (Koshelev–Kupavskii–Voronov) claims a new lower bound [S]; value unchecked. |
| Matrix multiplication small formats | 207 formats improved in 2026 (Perminov) [S]; crowded record chasing. ⟨3,3,3⟩ with rank 22 is famous but has near-zero chance. |
| No-three-in-line | Constraint programming reaches n ≤ 60 [S]; crowded. The FrontierMath asymptotic version needs a new idea. |
| Two-color small Ramsey bounds | AlphaEvolve (arXiv 2603.09172) and an integer-programming paper (2608.18769) are active [S]. |
| teorth C1a–1d, C5b, C9, C49, C82, C86, C89, C90, C98 | Many asterisked AI-era updates [R]; record chasing. |
| Wild number 13 ≤ n ≤ 154, shifted lonely runner 58–94 | Open remainders of Davis results, with active AI follow-ups [R]; duplicate-effort risk. |
| Erdős site, OEIS, Left to Solve items | Swamped, or banned for AI (OEIS policy of 29 Nov 2026). |

## Part E. Search log (queries, where, result)

| Query | Where | Result |
|---|---|---|
| solved-conjectures README, AGENTS, prior-art venues, HISTORY, CONTENTS, 29 Nov audit | raw.githubusercontent [R] | Read; see Part A. |
| grep of Davis files for sensitiv/Kushilevitz/Earth-Moon/biplanar/Heesch/Steiner/Hirsch/Ramsey/equiangular/unit-distance | local copies [R] | No catalogue match. Only unrelated words in HISTORY. |
| teorth/optimizationproblems README, pages 37a, 27b, 53a, 5b, 23b, 78a | raw [R] | C37: log_3 6 is still the best lower bound. C27b: 9 ≤ · ≤ 12. |
| exusiaiwei/degree-sensitivity-lean and rajveersinh-is-dev/degree-sensitivity-boolean READMEs | raw [R] | 13 ≤ B_5 ≤ 14; (14,5) open; B_6 ≤ 20, B_7 ≤ 28, B_8 ≤ 36, B_9 ≤ 46. |
| "sensitivity versus degree separation improve Kushilevitz log_3 6" | WebSearch [S] | No improvement found. |
| "fully sensitive degree 5 on 14 variables / sensitivity 19 degree 6" | WebSearch [S] | Only teorth PR 283 (degree 4, negative). |
| Earth–Moon 10-chromatic biplanar (2 queries) | WebSearch [S] | Still 9. α=2 route closed by arXiv 2609.28102. |
| R(3,3,3,3) lower bound 2026 | WebSearch [S] | Still 51; upper bound 60 (2610.36648). |
| smallest 5-chromatic UDG 2025–2026 | WebSearch [S] | 449 (Heule–Przybocki, 2611.28518). |
| Heesch number 7 | WebSearch [S] | Record 6; Epoch lists it as open. |
| equiangular lines dimension 18 | WebSearch [S] | N(18) = 57 claimed (2611.34855). |
| chromatic number of R^3, lower bound 7 | WebSearch [S] | New preprint 2610.18907; value unknown. |
| matrix multiplication ranks 2026 | WebSearch [S] | Perminov 2026: 79 then 207 formats improved. |
| FrontierMath open problem list, statuses | WebSearch [S] + tecunningham tally [R] | 54 pages and 9 solves by Sep 2026. |
| AlphaEvolve Ramsey 2026 | WebSearch [S] | R(3,13) ≥ 61, R(4,13) ≥ 139, and others (2603.09172). |
| Tao AI wiki and getting-started page | raw wiki [R] | Frozen 30 Jun 2026. |

**Not checked:** DataCite/Zenodo/figshare, the Omega Institute tracker, Principia Math, Palomar, hexagonmath, Left to Solve, OpenAlex/Semantic Scholar forward citations, formal-conjectures, and the live Epoch pages. All of these were blocked or not attempted (see the access limits at the top).

## Part F. Recommendation

- **Primary:** candidate 1 (degree-sensitivity). It has a crisp exact gate, cheap decisive tests, real significance, and a probe pipeline already started.
- **Secondary:** candidate 2 (Earth–Moon, α ≤ 3 route) and candidate 3 (R(3,3,3,3) ≥ 52). Each has a first test of about an hour with a trivially checkable certificate. They have high significance and low odds.
- **Gates before any claim:**
  - exact certificate checker;
  - Lean `decide`, or the FrontierMath verifier, where feasible;
  - a full Davis-venue prior-art sweep once the network allows;
  - review by a different agent.
- Label everything else unverified. A negative result, such as "no G-invariant (14,5) function", is a partial result only and must be scoped as such.

## Part G. Completeness-critic notes (2026-12-07, about 01:16 ET)

Per-target screens and independent refuter checks now exist for candidates 1 to 4. Their verdicts after the refuter pass:

| Candidate | Screen verdict | Refuter: prior resolution? | Verdict after the critic pass |
|---|---|---|---|
| 1 `degree-sensitivity-kushilevitz` | eligible | none found | **eligible**: crowded, low odds |
| 2 `earth-moon-10-chromatic` | eligible | none found | **eligible**: more crowded than scouted, low odds |
| 3 `r3333-lower-bound` | ineligible (no credible attack) | none found (no literature search was possible) | **ineligible**, unchanged |
| 4 `heesch-number-7` | eligible after repin | none found | **eligible, conditional**: the statement must be repinned to the classical form or to Epoch's bounded polyform class (record Hc = 4) before any work |

Cross-cutting gaps, none of which is closed:

- No screen searched **forward citations** in a citation graph.
- No screen read the **Epoch page** directly.
- No screen ran the Davis venue list (Zenodo/DataCite, Omega, Principia, Palomar).

The refuters' GitHub repository searches found relevant 2026 repositories that the screens missed: four for degree-sensitivity and five for Earth–Moon. Expect similar misses elsewhere. Inline `[critic: …]` markers above flag statements in this scout that the screens or refuters have since corrected.
