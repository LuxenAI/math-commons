**Decision:** eligible, with low odds of a full result (2026-12-07). **Refuter check:** no prior resolution found, and the verdict stands. The refuter found the target **more crowded than this screen says**: at least six public AI or SAT efforts in 2026, all unreviewed and all agreeing the problem is open. See "Refuter check" at the end.

# Screen: `earth-moon-10-chromatic`: a biplanar graph with chromatic number 10

This is a screen. It claims no result. Evidence tags:

- **[R]**: the file was opened through `raw.githubusercontent.com`. WebFetch returns a model-written reading, so short quotes are exact only where marked.
- **[S]**: the claim comes from a WebSearch result summary. The page itself was not opened.
- **[D]**: derived in this screen. It is unreviewed.

## Statement (exact, with source)

**Primary source (curated list) [R].** teorth/optimizationproblems, file `constants/27b.md`, branch `main`, fetched 2026-12-07. No commit hash was available through raw fetch. URL: https://github.com/teorth/optimizationproblems/blob/main/constants/27b.md

- Title: "# Maximum Chromatic Number of Biplanar Graphs"
- Definition, verbatim: "$C\_{27b}$ is the highest possible chromatic number for any biplanar graph."
- Upper-bound row, verbatim: "| 12 | Trivial [R1959] | In fact, every biplanar graph has a vertex of degree at most 11. |"
- Lower-bound rows, verbatim: "| 8 | [R1959] |  |" and "| 9 | Sulanke [G1980] | Constructed as the join of a 6-vertex complete graph and a 5-vertex cycle graph. |"
- Note, verbatim: "- Conjectured to be 11 by Gethner [G2018]."
- References on that page: Ringel (1959), *Färbungsprobleme auf Flächen und Graphen*; Gardner (1980), *Mathematical Games*, Scientific American; Gethner (2018), "To the Moon and Beyond", in *Graph Theory: Favorite Conjectures and Open Problems II* (Springer), chapter DOI 10.1007/978-3-319-97686-0_11 [S].

**Target framing [S].** Epoch FrontierMath: Open Problems, slug `earth-moon` (https://epoch.ai/frontiermath/open-problems/earth-moon). The page could not be fetched. The search snippet reads: "This problem asks for an improvement to the lower bound: specifically, a construction of a biplanar graph with chromatic number at least 10." It adds that biplanar graphs may in fact all be 9-colourable, "in which case the desired construction does not exist".

**Pinned target.** Exhibit a finite simple graph G = (V, E1 ∪ E2) such that (V, E1) and (V, E2) are both planar, together with a proof that χ(G) ≥ 10.

- "Biplanar" means thickness ≤ 2. This is the graph form of Ringel's 1959 Earth–Moon map problem.
- Current bounds: 9 ≤ C27b ≤ 12.

**Accepted certificate.**

1. For each layer, an explicit combinatorial planar embedding: a rotation system per connected component with V − E + F = 1 + (number of components).
   - **Critic correction to the checker spec.** If faces are traced from the rotation system of each component separately, which is the natural way to code it, the right check is V_i − E_i + F_i = 2 **for every component i**. An isolated vertex counts as one face. A single global check of V − E + F = 1 + c is unsafe with per-component face counts, because the sum is 2c − 2·(total genus). With c = 2 the global check rejects every valid embedding. With c = 3 it *accepts* a layer with one toroidal component (2·3 − 2 = 4 = 1 + 3).
   - The checker must also verify that E1 ∪ E2 = E(G) exactly, and that every layer edge is an edge of G.
2. One of the following:
   - (a) n/α(G) > 9, with α(G) computed exactly by exhaustive check. The upper bound on α must be proved by the exhaustive check, not merely witnessed by one independent set (refuter);
   - (b) a DRAT- or LRAT-checked UNSAT proof that G has no proper 9-colouring.

**Named sub-problems that bear on the target.** They are pinned only through Szeider's paraphrase [S], since the original paper is paywalled and was not read. Source: Gethner and Sulanke, "Thickness-two graphs part two", *Graphs and Combinatorics* 25 (2009) 197–217.

- **Open Problem 1(a).** Does a 19-vertex biplanar graph with α ≤ 2 exist? Szeider answers **no**: arXiv 2609.28102, Sep 2026.
- **Open Problem 1(b).** Does a biplanar graph on 28 vertices with K4-free complement exist? Equivalently, with α ≤ 3. Such a graph would have χ ≥ ⌈28/3⌉ = 10. Status: **open** per 2609.28102.
- **Open Problem 2.** Find a biplanar graph with independence ratio α/n < 2/17. Status: **open** per 2609.28102. That paper says that for α = 2 only order 18 remains.

**Check of the candidate's wording.** Every factual claim in the candidate checks out:

- the bounds 9 and 12;
- Sulanke's C5 ∨ K6;
- Ringel (1959) for the upper bound;
- Gethner's conjecture of 11;
- the arithmetic for n = 28: e(G) ≤ 6n − 12 = 156, C(28,2) − t(28,3) = 378 − 261 = 117, and e(H) ≥ 378 − 156 = 222.

Two corrections:

- The "next route" in the candidate is not new. It is exactly Gethner–Sulanke Open Problem 1(b), open since 2009 and flagged as open again by Szeider in Sep 2026.
- The most natural vertex-transitive candidate on this route, C7[K4] (Thomassen's suggestion, also Gethner's C_7 ⊠ K_4), is already known not to be biplanar. Its 112 edges between copies form a triangle-free graph, and two triangle-free planar graphs on 28 vertices carry at most 2(2·28 − 4) = 104 edges [S, 2609.28102].

The statement is therefore not misstated. The attack path needs the filters below.

## Verdict

**Eligible**, with a low probability of a full result. The verdict is bounded by the access limits listed at the end.

- **Open.** No source found reports a 10-chromatic biplanar graph.
  - teorth C27b, live, still lists 9 [R].
  - The Epoch page snippet lists the problem as open [S].
  - The newest research item, Szeider's arXiv 2609.28102 (Sep 2026), is a negative partial result. It shows that biplanar graphs with α ≤ 2 have n ≤ 18 and are 9-colourable, so a 10-chromatic biplanar graph needs α ≥ 3 [S].
- **Significant.** See below.
- **Credible attack.** The attacks below are concrete, have cheap first tests, and produce certificates that can be checked exactly. Odds are low.
  - The α ≤ 3 route has resisted Gethner and Sulanke since 2009.
  - A SAT group (Kirchweger, Scheucher, Szeider at TU Wien) is actively on this problem with the right infrastructure.
  - (Critic, from the refuter.) At least five more public 2026 repositories work on it: Volkopat, mrcord77, EpsilonPhoenix, dicipler-pixel and jfairfaxball-348, as well as ivanspog. They report order lower bounds for any 10-chromatic biplanar graph of n ≥ 17 to n ≥ 20, and exclusions of whole candidate families. All of this is unreviewed. See "Refuter check".
  - The problem is also in the FrontierMath pool, which many AI groups target.
- **Expected value.** The value comes from (i) a cheap, decisive structured search and (ii) meaningful partial targets (Open Problem 2), not from a realistic expectation of χ = 10.

## Prior-resolution search

All queries were run on 2026-12-07. "WebSearch" is the session's web search tool, a general index. Direct fetches of arxiv.org, epoch.ai and other non-GitHub hosts failed with DNS errors (ENOTFOUND, host not allowed in this session), so those venues were reached only through search snippets.

| # | Query | Venue | Date | What it returned |
|---|---|---|---|---|
| 1 | `constants/27b.md` (raw read) | teorth/optimizationproblems, curated list [R] | 2026-12-07 | 9 ≤ C27b ≤ 12. Sulanke join; Gethner conjectures 11. No new lower bound. |
| 2 | "Biplanar graphs with independence number two" 9-colorable arXiv | WebSearch → arXiv 2609.28102 [S] | 2026-12-07 | Szeider: every biplanar graph with α ≤ 2 is 9-colourable, so such graphs have ≤ 18 vertices. The main computation is that there is no 19-vertex biplanar graph with α ≤ 2, which answers Gethner–Sulanke Open Problem 1(a) negatively. Corollary 4: a 10-chromatic biplanar graph has α ≥ 3. |
| 3 | arXiv 2609.28102 … open problem 19 vertices independence number three | WebSearch (extended) [S] | 2026-12-07 | Same paper, plus a ResearchGate copy, a Zenodo supplement (doi 10.5281/zenodo.22913639: Lean sources, 3275 SAT instances with cuts, LRAT re-check, enumeration data) and the GitHub repo ivanspog/earth-moon-alpha2. Open Problem 1(b) (28 vertices, K4-free complement) and Open Problem 2 (independence ratio < 2/17) are listed as open. |
| 4 | Szeider "biplanar" C7[K4] Thomassen 28 vertices triangle-free planar edge bound | WebSearch → 2609.28102 text [S] | 2026-12-07 | C7[K4] (28 vertices, suggested by Thomassen) is not biplanar: the 112 edges between copies are triangle-free and exceed 2(2·28 − 4) = 104. Its thickness is exactly 3. Open Problem 1(b) is restated as open. |
| 5 | Earth-Moon problem 10-chromatic thickness-two graph 2026 | WebSearch [S] | 2026-12-07 | No 10-chromatic example. Hits: Epoch `earth-moon` page (open), Wikipedia, Rose-Hulman UMJ 24(2) heuristic-search paper (an attempt, no result), Leiden thesis, Ringel's generalized problem (math/0504564). |
| 6 | "Earth-Moon" biplanar chromatic number lower bound 10 new construction | WebSearch [S] | 2026-12-07 | No construction. Epoch says the bounds 9 and 12 are still the best known. The only recent item is 2609.28102. |
| 7 | "thickness two"/"biplanar" "10-chromatic" arXiv 2025 2026 | WebSearch [S] | 2026-12-07 | Only older background: Boutin–Gethner–Sulanke JGT 2008 (40 new 9-critical graphs on 12 to 16 vertices; "only one known color-critical" before them), geometric-thickness papers. Nothing new. |
| 8 | biplanar "independence number 3" 28 vertices chromatic 10 SAT search 2026 | WebSearch [S] | 2026-12-07 | Nothing on 28-vertex α = 3 constructions. Kirchweger–Scheucher–Szeider (SAT 2023) "show the absence of biplanar graphs with certain order and at least a certain chromatic number". The thresholds were not visible. |
| 9 | Kirchweger Scheucher Szeider SAT-based generation of planar graphs biplanar Earth-Moon | WebSearch → LIPIcs SAT 2023 paper 14 [S] | 2026-12-07 | SMS planarity encodings applied to the Earth–Moon problem; code in markirch/sat-modulo-symmetries. The ivanspog README credits KSS 2023 with showing C5[3,4,4,4,4] non-biplanar. This matches the Wikipedia note that a candidate was "confirmed not biplanar in 2023". |
| 10 | Gethner Sulanke "thickness-two graphs" part two … 28 vertices K4-free complement | WebSearch → unpaywall, crossref, 2609.28102 [S] | 2026-12-07 | Graphs Combin. 25 (2009) 197–217: 9-critical thickness-two graphs on 17, 25 and 33 vertices, as counterexamples to Albertson's independence-ratio conjecture. The wording of the open problems is available only through Szeider's paraphrase. |
| 11 | Eppstein "On the biplanarity of blowups" Gethner | WebSearch → arXiv 2301.09246, JGAA 2024 [S] | 2026-12-07 | Disproves Gethner's conjecture that 2-blowups of planar graphs are biplanar (iterated Kleetopes). It also gives positive constructions. No 10-chromatic graph. |
| 12 | mathoverflow Earth-Moon problem thickness two chromatic number; `site:mathoverflow.net` biplanar chromatic Ringel | WebSearch, MathOverflow [S] | 2026-12-07 | **Zero MathOverflow hits** for either query. The results were Wikipedia, arXiv, and the Barbados 2018 open-problem list ("unknown whether every biplanar graph is 11-colourable"). |
| 13 | zenodo Earth-Moon biplanar chromatic number Lean certificate | WebSearch, Zenodo [S] | 2026-12-07 | Only Szeider's supplement (22913639). It records `native_decide` use, trusts CaDiCaL and the encoders, and keeps some arguments on paper. No other machine-assisted claim. |
| 14 | lefttosolve Earth-Moon problem biplanar chromatic number | WebSearch, Left to Solve [S] | 2026-12-07 | No Left to Solve hit. Background only. |
| 15 | formal-conjectures Earth-Moon biplanar chromatic Lean; `site:github.com formal-conjectures EarthMoon OR biplanar`; raw paths `FormalConjectures/Wikipedia/EarthMoon.lean` and `EarthMoonProblem.lean` | WebSearch + raw GitHub [R] | 2026-12-07 | No formal-conjectures file found. Both guessed paths returned 404. This is **not** a proof of absence, because no clone or grep was possible. |
| 16 | solved-conjectures README and HISTORY.md (all four 100k-character chunks), grep-style read for Earth-Moon / biplanar / thickness / Ringel / Gethner / Sulanke / Szeider | 1337isnot1337/solved-conjectures, raw [R] | 2026-12-07 | NO MATCH. README has 194 ranked entries. HISTORY's only "thickness" hit is the unrelated "general thickness theorem" in a Lüroth entry. |
| 17 | openai/math README + CONTENTS.md (all 7 chunks, 652k characters) for the same terms | OpenAI Oct 2026 AI-math release, raw [R] | 2026-12-07 | NO MATCH. Some chunks were reported as internally truncated by the reader, so coverage is high but not certain. |
| 18 | ivanspog/earth-moon-alpha2 README | GitHub AI-style result repo, raw [R] | 2026-12-07 | Independent α ≤ 2 small-order results on 14 to 19 vertices with SAT certificates. Gives a 10-chromatic non-biplanar G₀ and says "among all odd-cycle inflations only C₇⊠K₄ remains open". That claim is superseded by Szeider's 104-edge argument [S]. Has its own novelty caveat. No α = 3 or 28-vertex work. |
| 19 | FrontierMath open problems earth-moon solved AI biplanar | WebSearch (extended) [S] | 2026-12-07 | Epoch announcements list 3 AI solves by Jul 2026, and the Hadamard 668 solve in Aug 2026. Earth–Moon is not among them. |
| 20 | "AI Discovery in Combinatorics" 2610.16555 Earth-Moon | WebSearch [S] | 2026-12-07 | No abstract visible, and no Earth–Moon link found. |
| 21 | Palomar / Principia / Omega tracker Earth-Moon biplanar 2026 | WebSearch [S] | 2026-12-07 | Irrelevant hits (NASA imagery). These venues were effectively **not checked**. |
| 22 | Gethner "To the Moon and Beyond" … cited by | WebSearch as a stand-in for Scholar forward citations [S] | 2026-12-07 | No citation list returned. Found the chapter DOI, the Barbados 2018 list, and the D. West open-problems page. |
| 23 | Leiden student thesis Earth-Moon; Vermeulen 2025 edge flips Sulanke algorithm | WebSearch [S] | 2026-12-07 | Bachelor thesis (Jul 2022). Master thesis by B. Vermeulen (Sep 2025): Sulanke's lost flip algorithm recovered and proved complete for the graphs of interest. The snippets report no 10-chromatic result. |
| 24 | Weaver Rose-Hulman heuristic thickness 10-chromatic circulant / vertex-transitive | WebSearch [S] | 2026-12-07 | The abstract lists graphs that "may or nearly have" thickness 2. The candidate list was not visible, so it is unknown whether circulants were already tried. |

**Sources read** (opened [R], or relied on as [S]):

- [R] https://github.com/teorth/optimizationproblems/blob/main/constants/27b.md: statement and bounds.
- [R] https://github.com/1337isnot1337/solved-conjectures (README.md, HISTORY.md): no match.
- [R] https://github.com/openai/math (README.md, CONTENTS.md): no match.
- [R] https://github.com/ivanspog/earth-moon-alpha2 (README.md): α ≤ 2 work only.
- [S] https://arxiv.org/abs/2609.28102 (Szeider, Sep 2026): main prior-art item; snippets only.
- [S] https://zenodo.org/records/22913639: Szeider supplement.
- [S] https://epoch.ai/frontiermath/open-problems/earth-moon: open.
- [S] https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2023.14: KSS 2023.
- [S] https://arxiv.org/abs/2301.09246: Eppstein, blowups.
- [S] https://unpaywall.org/10.1007%2FS00373-008-0833-5: Gethner–Sulanke part two.
- [S] https://academics.hamilton.edu/mathematics/dboutin/ThicknessTwo.pdf: Boutin–Gethner–Sulanke part one.
- [S] https://scholar.rose-hulman.edu/rhumj/vol24/iss2/5: Weaver.
- [S] https://studenttheses.universiteitleiden.nl/access/item%3A4262846/view: Vermeulen 2025.
- [S] https://en.wikipedia.org/wiki/Earth%E2%80%93Moon_problem

## Significance

- **A classical problem with a frozen lower bound.** Ringel posed it in 1959, and Gardner popularised it in Scientific American (1980). The lower bound of 9 is Sulanke's C5 ∨ K6, dated 1973–74 per Wikipedia [S] and published through Gardner in 1980. It has not moved in about 50 years. A 10-chromatic biplanar graph would be the first change to either bound since then. It would rule out "9 colours suffice", which Epoch explicitly leaves open.
- **Curated and externally tracked.** The problem is on Tao's optimization-constants list (C27b) and in Epoch's FrontierMath: Open Problems pool. Both pages are live, so a result would be recognised and checked by outsiders.
- **Not record-chasing.** The step from 9 to 10 is a qualitative threshold for a classical extremal question, not an increment on a numerical constant. The partial target (Gethner–Sulanke Open Problem 2) is a named, 17-year-old question.
- **Area impact.** A result would cite into topological graph theory: thickness, empire and m-pire colouring, and Ringel's generalised Earth–Moon problem for thickness t. It would also cite into SAT-based graph search, which has just been used on the α = 2 case.
- **Limitation.** Even a full result leaves the true value (10, 11 or 12) open. Gethner conjectures 11.

## Full vs partial

**Full (for this target).**

- An explicit biplanar G with χ(G) ≥ 10, with planarity witnesses for both layers and an exact non-9-colourability proof: exact α with n/α > 9, or a checked DRAT/LRAT proof.
- This settles "is C27b ≥ 10?" but not the Earth–Moon problem itself.
- It is gate-friendly:
  - α ≤ 3 on 28 vertices means checking C(28,4) = 20,475 four-sets, which suits Lean `decide`;
  - a rotation-system Euler check is simple exact code.
- One Lean risk: Mathlib may not have a faithful planarity definition. Szeider's Zenodo development states "K9 is not biplanar" in Lean, so its definitions should be reused and audited rather than reinvented.

**Meaningful partial results.**

1. **Gethner–Sulanke Open Problem 2, positive.** A biplanar graph with α/n < 2/17, for example n = 26 or 27 with α = 3. This is a named open problem and a rung on the same ladder: 25 vertices (a known 9-critical example; its α still needs checking), then 26 (answers Open Problem 2), then 27 (χ_f ≥ 9), then 28 (χ ≥ 10).
2. **Open Problem 1(b), negative.** No biplanar graph with α ≤ 3 on 28 vertices. With Lemma A below, closing n = 28, 29 and 30 kills the whole α = 3 route.
   - This needs a large, fully certified SAT computation.
   - Szeider's group, with SMS and Lean-LRAT tooling, is the obvious competitor.
   - This is partial, not full.

**Not worth pursuing** (low impact; Davis's policy calls this kind of target farming):

- more 9-critical biplanar graphs;
- non-biplanarity of one more ad hoc candidate;
- small-order exhaustive "no 10-chromatic biplanar graph on ≤ n vertices" records.

**Structural facts for the α ≤ 3 route** [D]. These are unreviewed, and Lemma A depends on Szeider's unrefereed theorem.

- **Lemma A (order window).**
  - *Claim.* If G is biplanar with α(G) ≤ 3, then for every v the graph G − N[v] has α ≤ 2 and is biplanar. By 2609.28102 it therefore has at most 18 vertices. So deg(v) ≥ n − 19.
  - *Consequence.* Summing degrees gives n(n − 19) ≤ 2e ≤ 12n − 24, so n² − 31n + 24 ≤ 0, so **n ≤ 30**.
  - *Window.* The route lives on exactly n ∈ {28, 29, 30} (n ≥ 28 is needed for n/α > 9).
  - *Sharper case.* If no 18-vertex biplanar graph with α = 2 exists (open, per Szeider), then deg(v) ≥ n − 18 and n ≤ 29.
- **Lemma B (triangle-free filter, Szeider's argument).** Any triangle-free subgraph of a biplanar n-vertex graph has at most 4n − 8 edges. Each planar layer contributes at most 2n − 4 triangle-free edges. This filter kills C7[K4].
- **Lemma C (degree window).** Let H be the K4-free complement of G.
  - Andrásfai–Erdős–Sós for K4-free graphs: if δ(H) > 5n/8, then H is 3-partite. Then V(G) is covered by 3 cliques of size ≤ 8 (K9 is not biplanar), so n ≤ 24.
  - Hence for n = 28: Δ(G) ≥ 10 and δ(G) ≥ 9.
  - Regular candidates: n = 28 needs degree 10 or 11; n = 29 needs degree 10 (odd n forces even degree); n = 30 needs degree exactly 11.

## Attacks

**A1. Symmetric α ≤ 3 search on n ∈ {28, 29, 30}.**

- *Graphs.* Cayley graphs on Z_28, Z_7×Z_4, Z_2×Z_14, D_14, Z_29, Z_30 and D_15.
- *Filters, applied in order:*
  1. α ≤ 3 and ω ≤ 8;
  2. the degree window from Lemmas A and C;
  3. Lemma B: reject if any explicit triangle-free subgraph (from max-cut or greedy) has more than 4n − 8 edges;
  4. local density: e(G[X]) ≤ 6|X| − 12.
- *Exact test for survivors.* A thickness-2 test by SAT, with layer variables per edge and planarity by lazy Kuratowski CEGAR or the KSS/SMS encodings. A positive answer yields the certificate directly; a negative answer needs DRAT only if we want to publish it.
- *Cheap first test, about 1 hour.*
  1. Enumerate all symmetric connection sets on Z_28 (2^14), Z_29 (2^14) and Z_30 (2^15), and record the counts after each filter.
  2. Sanity check: C7[K4] must be rejected by Lemma B.
  3. Run the thickness SAT on at most 20 survivors.
- *Stop condition.* Zero survivors, or all survivors are UNSAT for thickness 2. Then record this as a negative structured result: internal, low impact, not publishable alone.
- *Unknown.* Whether Gethner–Sulanke or Weaver already tried circulants. Read Weaver's candidate list first.

**A2. Ladder by vertex extension: Open Problem 2 first, then χ = 10.**

- *Seed.* Start from biplanar graphs with α = 3 and many vertices, such as the Gethner–Sulanke 25-vertex 9-critical graph. Its α = 3 must be verified.
- *Search.* Run a SAT/CEGAR search for 1-, 2- and 3-vertex extensions that keep α ≤ 3 and thickness 2, with layers re-optimised.
- *Pruning by Lemma A.* Every non-neighbourhood must be a biplanar α ≤ 2 graph on ≤ 18 vertices. If Szeider's Zenodo enumeration data covers orders 16–18, use it to seed G − N[v] directly.
- *Cheap first test.*
  1. Obtain the 25-vertex graph (from the Vermeulen thesis data or a Sulanke-algorithm regeneration, since the paper is paywalled).
  2. Verify α and biplanarity exactly.
  3. Run the single-vertex extension SAT: 25 adjacency bits, layer bits for about 160 edges, and planarity cuts. This should take minutes.
- *Outcomes.* A hit at 26 answers Open Problem 2 (partial, citable). A hit at 28 is the full target.

**A3. Flip search over pairs of triangulations with a fractional objective.**

- *Search space.* Pairs (T1, T2) of triangulations on the same n vertices, for n = 20–40, moved by Sulanke-style edge flips (Vermeulen 2025 proves the flip graph covers the graphs of interest). Every state is biplanar by construction, so there is no thickness test in the loop.
- *Objective.* Maximise χ_f(T1 ∪ T2) by exact LP over independent sets, or n/α. Use a 9-colouring SAT call as a secondary score.
- *Targets.* χ_f > 9 is the full result. α/n < 2/17 answers Open Problem 2.
- *Cheap first test.* From random starts with n = 11–17, the search must rediscover χ_f = 8.5 within an hour (C5 ∨ K6 and the 17-vertex Gethner–Sulanke examples). If it cannot, abandon it.
- *Risk.* This is closest to methods that have failed for decades (Sulanke; Weaver 2023). The fractional objective is the only new ingredient.

**Priority.** Run A1 first: it is cheapest and decisive for its class. Run A2 second: it has a named partial payoff. Run A3 only if A1 and A2 stall. Gates before any claim:

- an exact certificate checker written independently of the search code;
- the Lean statement audited against a faithful biplanarity definition;
- a full venue sweep (see limits below);
- review by a different agent.

## Limits of this search

- **Blocked hosts.** WebFetch to arxiv.org and epoch.ai failed (ENOTFOUND, host not allowed in this session), and no further hosts were tried. As a result:
  - The full text of arXiv 2609.28102 was **not** opened. Everything attributed to it (Corollary 4, the C7[K4] argument, the status of Open Problems 1(b) and 2, "18 is the only order left") comes from search snippets.
  - The Epoch page was not opened.
  - Zenodo 22913639 was not opened. It is unknown whether its enumeration data covers α ≤ 2 graphs on 16–18 vertices.
- **Not checked:**
  - Google Scholar, OpenAlex and Semantic Scholar forward citations of Gethner–Sulanke (2009), Gethner (2018) or Szeider (2026). No citation list was returned.
  - arXiv listing and full-text search for Oct–Dec 2026.
  - MathSciNet.
  - Palomar, the Omega tracker, Principia, hexagonmath, figshare and DataCite.
  - The Left to Solve API.
  - A grep of a formal-conjectures clone. Two guessed paths 404'd; absence is unproven.
  - The Davis `CONTENTS.md` and withdrawn-audit `verdicts.tsv` (only README and HISTORY were read).
- **Primary texts unread.** The Gethner–Sulanke wording of Open Problems 1(b) and 2 is known only through Szeider's paraphrase. Ringel (1959), Gardner (1980) and Gethner (2018) were not read.
- **Time gap.** About 10 weeks separate Szeider's Sep 2026 preprint from today. A 10-chromatic biplanar graph published in that window would most likely show up on teorth C27b, which still lists 9 [R]. Epoch could not be checked.
- **Derived lemmas.** Lemmas A–C are this screen's own derivations. They are unreviewed, and Lemma A depends on an unrefereed preprint.
- **Before any claim.** Re-run the blocked venues and open 2609.28102 in full.

## Refuter check (2026-12-07)

An independent refuter returned **foundPriorResolution: false**. The verdict stays **eligible**, with low odds and heavy crowding. None of the items below is peer-reviewed. All of them say the problem is unsolved.

- **Lower-bound source unchanged.** teorth `constants/27b.md` has only three commits, all on 31 Jan 2026: c4446fa (PR #23), e67216e and 9ec2112. No PR or issue raises the lower bound.
- **Repositories this screen missed**, found by a GitHub repository search the screen did not run:
  - `jfairfaxball-348/Earth-Moon-problem` (README dated 5 Dec 2026): "No certified ten-chromatic biplanar witness has yet been reported". Its runs left 219 biplanarity cases UNKNOWN.
  - `mrcord77/earth-moon-biplanar-19`: every biplanar graph on at most 19 vertices is 9-colourable, conditional on Szeider 2609.28102; unconditionally the claim holds only up to 17. It also lists 120 nine-critical biplanar graphs.
  - `Volkopat/earth-moon-biplanar` (about Aug 2026) claims:
    - n ≥ 17 for any 10-chromatic biplanar graph, credited to Alessio Doria (6 Aug 2026). The refuter did not locate that paper.
    - n ≥ 19 modulo five edge values.
    - SAT/DRAT exclusion of "every known 10-chromatic candidate".
    - C_m⊠K_t is not biplanar for m ≥ 5 and t ≥ 4.
    - C5(3,4,3,4,3) has thickness exactly 3.
  - `EpsilonPhoenix/earth_moon_small_order`: every biplanar graph on at most 18 vertices is 9-colourable. The proof is computer-assisted with a partial Lean formalisation.
  - `dicipler-pixel/earth-moon-kakeya-certificates` (manuscript v2, 17 Sep 2026):
    - θ(C_n[K4]) = 3 for n ≥ 4, and every biplanar subgraph of C7[K4] is 9-colourable.
    - In a family of 24,976 graphs, every graph is excluded.
    - A separate 100-edge graph with χ = 10 has unknown thickness and is not certified biplanar.
  - `ivanspog/earth-moon-alpha2`: G₀ (18 vertices) is not biplanar (UNSAT, 13.3 h). The claim there that "C7⊠K4 is open" is stale, as this screen already notes.
- **Effect on this screen.**
  - Lemmas A to C and the α ≤ 3 window n ∈ {28, 29, 30} are unaffected. Those order bounds sit below 28.
  - Before running A1, check the families that dicipler-pixel and Volkopat already excluded: their 24,976-graph family, and C_m⊠K_t. A1 circulants on 28 to 30 vertices that fall inside those families would repeat known negatives.
  - The checker-spec tightening (per-component Euler check, E1 ∪ E2 = E(G), α proved exactly) has been adopted above.
- **Refuter limits.** The shared WebSearch cap was hit after 7 queries. Wikipedia, arXiv, epoch.ai, the AMS abstract, Rose-Hulman and cryptobriefing were unreachable. Doria's paper was not located.

## Completeness-critic notes (2026-12-07, about 01:12 ET)

- **Forward citations were not searched.** Neither the screen nor the refuter queried a citation graph for Gethner–Sulanke 2009, Gethner 2018 or Szeider 2609.28102. Row 22 is a keyword stand-in. The refuter's GitHub repository search found five relevant repositories the screen had missed. That shows the screen's venue sweep was incomplete, and similar gaps on arXiv and Zenodo are likely.
- **Statement exactness.** The teorth definition is verbatim [R]. The Epoch framing is snippet-only. The pinned target matches both.
- **Certificate spec.** The rotation-system Euler check, as first written, could accept a toroidal layer. It is corrected above. Any checker written from the original line must be fixed before use.
- **Significance.** It is argued from evidence: a lower bound frozen since Sulanke (about 1974), two curated lists, and a named partial (Gethner–Sulanke Open Problem 2). The statement that biplanar graphs may all be 9-colourable comes from Epoch's own page [S]. "Eligible" should be read as "open and high-risk", not "tractable".
- **Still open before any claim.**
  - Open 2609.28102 in full.
  - Check Doria (Aug 2026).
  - Read the dicipler-pixel exclusion family and Volkopat's candidate list before A1.
  - Re-run the blocked venues.
