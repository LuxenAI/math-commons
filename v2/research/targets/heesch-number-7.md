**Decision:** eligible once the statement is repinned to Epoch's form (finite Heesch number at least 7); low odds of a full result (2026-12-07). **Refuter check: verdict stands but is now conditional on a repin.**

- The refuter found no prior resolution.
- The refuter did find a **statement-fidelity problem**. Two independent third-party mirrors of Epoch's prompt describe its acceptance class: HALO SPEC.md, retrieved 2026-10-25, and Layr-Labs CONVENTIONS.md. That class is a connected, hole-free, unmarked polyform on a heesch-sat grid, with at most 200 cells and span_x + span_y ≤ 29, scored by `sat -isohedral -maxlevel 12`, with isohedral tilers rejected and 7 ≤ hc ≤ 11.
- So the screen's "T7≥ (Epoch form)" is **not** Epoch's form. Within Epoch's class the record is **Hc = 4**, not 6, so the gap is 4 → 7.
- Attack A1 (285 cells, drafter grid) falls outside Epoch's class.
- Pick one of two targets before any work:
  - (i) the classical Heesch problem, with Epoch used only as a status source;
  - (ii) Epoch's bounded polyform class, with its limits stated.
- See "Refuter check" at the end.

# Screen: `heesch-number-7`: a non-tiling shape with Heesch number 7

This is a screen. It claims no result. Evidence tags:

- **[R]**: the file was opened through `raw.githubusercontent.com` or a github.com page. WebFetch returns a model-written reading, so quotes are exact only where marked as verbatim.
- **[S]**: the claim comes from a WebSearch result summary. The page itself was not opened.
- **[D]**: derived in this screen. It is unreviewed.

## Statement (exact, with source)

**Primary source (curated list) [S].** Epoch AI, *FrontierMath: Open Problems*, problem "A shape with Heesch number 7", slug `heesch-number`, https://epoch.ai/frontiermath/open-problems/heesch-number. The page could not be fetched (epoch.ai is ENOTFOUND in this session), so the text below is the search engine's paraphrase. It is **not verbatim**.

- "asks for a shape with finite Heesch number at least seven."
- A submission is "a drawing certifying that the shape has Heesch number at least seven."
- The verifier "also checks whether the shape tiles the plane, in which case it has infinite Heesch number and is rejected."
- The record, "a shape with Heesch number exactly 6, is due to Bašić from 2021."
- The page notes that "there may be no shapes with Heesch number 7".
- **No version, date, or statement number is shown, and the snippets do not give the allowed shape class (polygon, polyform or general disk) or the verifier's input format.**

**Status cross-check [R].** tecunningham/ai-discovery-data, `docs/math-frontiermath-open.html` (branch main, fetched 2026-12-07). Row "A shape with Heesch number 7": status "unsolved", notability tier "Solid result", row date 2026-08-14, pages read 2026-09-14. The pool held 54 pages: 8 solved by AI, 1 by humans, 45 unsolved.

**Classical problem [S].**

- *Heesch's problem* (Heesch, 1968) asks which positive integers are Heesch numbers, and whether finite Heesch numbers are bounded in the plane. Source: Kaplan's framing in "Heesch numbers of unmarked polyforms", *Contributions to Discrete Mathematics* 17(2) (2022) 150–171, arXiv 2105.09438.
- Definition [D, the standard Mann/Grünbaum–Shephard form, not quoted from a primary text]:
  - Let T be a closed topological disk. A k-patch is a chain {T} = P0 ⊂ P1 ⊂ … ⊂ Pk of finite sets of congruent copies of T (reflections allowed) with disjoint interiors.
  - Each union ∪Pi is a closed topological disk containing ∪P(i−1) in its interior.
  - H(T) is the largest such k, and H(T) = ∞ if T tiles the plane.
- heesch-sat distinguishes two versions [R]. **Hc** requires every corona to be hole-free and is the default. **Hh** lets the outermost corona have holes.

**Record chain [S].**

| Heesch number | Shape | Source |
|---|---|---|
| 3 | Ammann | Senechal 1995 |
| 5 | Mann's infinite family; also marked polyforms | Mann; Mann–Thomas |
| 6 | Bašić's figure: 6 regular hexagons, 11 equilateral triangles and half an equilateral triangle | "A Figure with Heesch Number 6: Pushing a Two-Decade-Old Boundary", *Math. Intelligencer* 43(3) (2021) 50–53, doi 10.1007/s00283-020-10034-w |

For Bašić's figure, non-tiling is proved by hand and the six coronas are computer-checked.

**Pinned target (Epoch form, T7≥).** (Critic: the label "Epoch form" is wrong according to the refuter's mirrors of Epoch's verifier rules. T7≥ as written is the **classical** form. It is broader than Epoch in shape class and stricter in proof. See the Decision line and "Refuter check".) Exhibit a closed topological disk T, in practice a polygon or polyform, together with:

1. an explicit 7-patch in exact coordinates;
2. a proof that T does not tile the plane.

Together these give 7 ≤ H(T) < ∞. A shape with H = 8 or more also counts.

**Stronger variant (the candidate's form, T7=).** Additionally prove that no 8-patch exists, so H(T) = 7 exactly. This settles "7 is a Heesch number". T7= implies T7≥, but the converse fails.

**Corrections to the candidate.**

1. **Statement.** "Exactly 7" is narrower than the source. Epoch asks for finite H ≥ 7, so a certified non-tiler with H ≥ 8 would solve the listed problem but fail the candidate's wording. Repinned as T7≥, with T7= as the stronger variant.
2. **Attack path, factual error.** Kaplan's exhaustive unmarked enumeration did not produce Heesch-5 polyforms.
   - The enumeration covered 19-ominoes, 17-hexes and 24-iamonds, about 4.16 billion non-tilers.
   - It found "seven new examples with Heesch number 4" [S]: six polyhexes and one polyiamond.
   - Its tables stop at H = 4 [S], and a citing paper says "examples with Heesch numbers up to 4" [S].
   - Heesch-5 examples come from *marked* polyforms (Mann; Mann–Thomas) [S]. There is nothing of Kaplan's at H = 5 to "reproduce".
3. **Attack path, no reimplementation needed.** Kaplan's encoder is public as `isohedral/heesch-sat` (BSD-3-Clause, 167 commits) [R].
   - It supports omino, hex, iamond, octasquare, trihex, abolo, drafter (kisrhombille), kite, halfcairo and bevelhex grids.
   - It computes Hc, and Hh with `-hh`.
   - Its default `-maxlevel` is 7.
   - It **emits no proof certificates**.
4. **Certificate gap.** The candidate's certificate does not mention grid alignment [D].
   - heesch-sat places copies only on the grid. A grid-restricted 7-corona is a valid lower bound.
   - A grid-restricted UNSAT at level k+1 proves H ≤ k for the geometric shape only if off-grid placements are ruled out, for example by sliding along a long straight edge. The same applies to grid-restricted "non-tiling".
   - Kaplan's paper, which was not opened here, must be read on this point before any upper-bound or non-tiling claim.

## Verdict

**Eligible** after repinning to T7≥, with low odds of a full result.

**Open.** No source reports a planar non-tiler with H ≥ 7.

- Epoch lists the problem as unsolved: page snippet [S]; tally row dated 2026-08-14 [R].
- Bašić's own E³ paper, arXiv 2610.24281 (16 Oct 2026), says 6 is still the largest known finite planar Heesch number [S].
- MathWorld, as surfaced in search, still calls 6 "the largest finite value currently known in the plane" [S].
- The only public AI-style effort found, Digital-Defiance/HALO, has a best certified result of Hc = 4. Its repair pilot found no Hc = 5 [R].

**Significant.** See below. Epoch rates it "Solid result", a higher tier than Earth–Moon's "Moderately interesting".

**Credible attack.** Yes: an open, validated encoder; a record shape to perturb; and a near-tiler heuristic that has not been tested publicly.

**Odds.** Low.

- Exhaustive unmarked search peaks at 4.
- 5 needed marked polyforms.
- 6 needed hand engineering, and it took about 20 years after 5.
- Competition: Bašić is active (Oct 2026), HALO is running, and the problem sits in the heavily targeted Epoch pool.

**Not `misstated`.** The candidate's "exactly 7" is a legitimate, stronger form of the same open question (is 7 a Heesch number?). The errors are in framing and in the attack path, and both are corrected above. (Critic: the screen's own repin is also mislabelled as Epoch's form. It is a faithful statement of the classical problem, not of Epoch's verifier class. Either relabel it as classical or repin it to Epoch's bounded polyform class.)

## Prior-resolution search

All queries were run on 2026-12-07. "WebSearch" is the session's general web search tool.

**Blocked hosts.** Direct fetches of these non-GitHub hosts failed with ENOTFOUND (host not allowed in this session):

- epoch.ai
- cs.uwaterloo.ca
- isohedral.ca
- en.wikipedia.org
- mathworld.wolfram.com
- api.openalex.org

Those venues were reached only through search snippets.

| # | Query | Venue | Date | What it returned |
|---|---|---|---|---|
| 1 | Epoch FrontierMath open problems Heesch number | WebSearch [S] | 2026-12-07 | Epoch pool pages. "6 is still the largest known finite Heesch number in the plane." Surfaced arXiv 2610.24281. |
| 2 | "Heesch number" 7 shape new record | WebSearch [S] | 2026-12-07 | The Epoch page "A shape with Heesch number 7" (open), Kaplan's paper, Bašić 2021, 2610.24281. **No claim of 7.** |
| 3 | WebFetch `epoch.ai/frontiermath/open-problems/heesch-number` | Epoch, direct | 2026-12-07 | ENOTFOUND (blocked). |
| 4 | "A shape with Heesch number 7" epoch.ai (extended) | WebSearch [S] | 2026-12-07 | Task "finite Heesch number at least seven". Drawing certificate; the verifier rejects tilers. Also surfaced the HALO repo. |
| 5 | epoch.ai … heesch-number prompt verifier polygon "Heesch number at least" (extended) | WebSearch [S] | 2026-12-07 | Same snippet, plus "there may be no shapes with Heesch number 7". No shape-class or format details. |
| 6 | `docs/math-frontiermath-open.html` | tecunningham/ai-discovery-data, raw [R] | 2026-12-07 | heesch-number: "unsolved", tier "Solid result", row date 2026-08-14, read 2026-09-14. Not among the 9 solved. |
| 7 | `CUMULATIVE.md` grep Heesch/tiling/Bašić | tecunningham/ai-discovery-data, raw [R] | 2026-12-07 | NO MATCH. Aggregate counts only. |
| 8 | arXiv 2610.24281 "Heesch number" E^3 unbounded | WebSearch → arXiv [S] | 2026-12-07 | Bašić, 16 Oct 2026: for every h there is a ball-like E³ shape with h ≤ H < ∞, extending to all d ≥ 3. **The planar case is stated as still open with record 6.** |
| 9 | arxiv Heesch number polyform 2026 (extended) | WebSearch → arXiv [S] | 2026-12-07 | 2603.27827 (Maiti: hyperbolic convex monotiles, unbounded; v3 Aug 2026); 2610.02579 (density method, E³); 2406.16407 (Kaplan, isohedral SAT). No planar H ≥ 7. |
| 10 | "Heesch number" arXiv 2611 OR 2612 Nov/Dec 2026 tiling | WebSearch [S] | 2026-12-07 | No Nov–Dec 2026 hits. The index looks thin for the newest arXiv IDs. |
| 11 | "Heesch" plane figure "Heesch number" 2025 OR 2026 new construction (extended) | WebSearch [S] | 2026-12-07 | Zenodo 24124523, "A Convex Pentagon with Heesch Number Two" (Nov 2026, unreviewed): a different question (convex polygons). Nothing on 7. |
| 12 | "Heesch number seven" OR "Heesch number of 7" OR "Heesch number 7" found claim (extended) | WebSearch [S] | 2026-12-07 | **No claim found.** Only the Epoch page and background. |
| 13 | `site:mathoverflow.net Heesch number` | WebSearch, MathOverflow [S] | 2026-12-07 | **Zero MathOverflow hits.** Background pages only. |
| 14 | "Heesch's problem" mathoverflow OR math.stackexchange … bounded | WebSearch, MathOverflow and Math.SE [S] | 2026-12-07 | Zero MathOverflow or Math.SE hits. One source notes that a bound on finite Heesch numbers would imply decidability of single-tile tiling. |
| 15 | Kaplan "Heesch numbers of unmarked polyforms" abstract …; "Heesch number 4" seven new examples … | WebSearch → arXiv 2105.09438, CDM [S] | 2026-12-07 | Exhaustive to 19-ominoes, 17-hexes and 24-iamonds (about 4.16 billion non-tilers). "Seven new examples with Heesch number 4". The tables stop at H = 4. Hc and Hh both computed. |
| 16 | Mann Thomas "Heesch numbers of edge-marked polyforms" | WebSearch [S] | 2026-12-07 | Marked polyforms with bumps and nicks give H up to 5 (AMS preliminary abstract, Experimental Math paper). Journal details unverified. (Refuter, via HALO `refs/README.md`, a secondary source: *Experimental Mathematics* 25(3) (2016) 281–294, doi 10.1080/10586458.2015.1096867.) |
| 17 | Bašić "A figure with Heesch number 6" … Mathematical Intelligencer | WebSearch → Springer [S] | 2026-12-07 | Math. Intell. 43(3) 50–53. The figure is 6 hexagons + 11 triangles + ½ triangle. Coronas checked by computer; non-tiling proved without a computer. |
| 18 | "Heesch Number Atlas" Bakker | WebSearch [S] | 2026-12-07 | MathWorld cites A. Bakker, "Heesch Number Atlas" (15 Aug 2026, heesch-atlas.netlify.app), covering 2D and 3D computed constructions. **Not opened.** No planar 7 reported in snippets. |
| 19 | "A Density Method for Bounding Heesch Numbers" 2610.02579 Bakker | WebSearch [S] | 2026-12-07 | Only acknowledgements (a Bakker tile in Fig. 1) and references. The paper is about E³; no planar claim. |
| 20 | polykites Heesch numbers largest … hat monotile Smith Kaplan software | WebSearch [S] | 2026-12-07 | Hat shown to have Hc ≥ 16 before it was proved to tile. Smith used Kaplan's software. No polykite non-tiler records surfaced. |
| 21 | "The Path to Aperiodic Monotiles" 2509.12216 | WebSearch [S] | 2026-12-07 | Expository (Eureka). Restates the problem; nothing new. |
| 22 | combinatorics.org v30i2p50 Heesch | WebSearch [S] | 2026-12-07 | Bašić–Džuklevski–Slivková, "Solutions to seven and a half problems on tilings", EJC 30(2) P2.50 (2023). Multi-tile and higher-dimensional context; no planar 7. (Refuter, via HALO SPEC §2, secondary: this paper shows that **every** m is reached by a two-tile protoset and by a single tile made of two disconnected parts. So the single, connected and unmarked conditions are essential, and the pinned target keeps them.) |
| 23 | Akhmedov Heesch number | WebSearch [S] | 2026-12-07 | Cayley graphs with infinite Heesch number (EJC 2016). A different setting. |
| 24 | `isohedral/heesch-sat` README | GitHub raw [R] | 2026-12-07 | Tool scope as summarised under "Corrections to the candidate" item 3. "The code is experimental." Integer arithmetic. No records listed. |
| 25 | `github.com/isohedral/heesch-sat` | GitHub [R] | 2026-12-07 | 167 commits, BSD-3-Clause, `data/hex`, `src/`, `grids/`. |
| 26 | `Digital-Defiance/HALO` README and repo page | GitHub raw [R] | 2026-12-07 | Goal "a single polyform tile whose Heesch number is at least 7". Best certified Hc = 4 (21-cell). "All 18 bounded models were UNSAT; no Hc=5 was found." Polyhexes and polyominoes with a learned scorer on top of heesch-sat. 55 commits, 0 stars. No drafter or polykite work. |
| 27 | Digital-Defiance HALO "Heesch Annuli via Learned Optimization" | WebSearch [S] | 2026-12-07 | Not indexed. The repo is visible only through GitHub. |
| 28 | solved-conjectures README grep Heesch/corona/polyform/tiling/monotile/Bašić/Kaplan | 1337isnot1337/solved-conjectures, raw [R] | 2026-12-07 | NO Heesch match. The only hits were the unrelated "Lángi–Wang convex tilings" and "Cyrusian–Kaplan ordinarization" entries (194 entries). |
| 29 | solved-conjectures HISTORY.md, all four 100k-character chunks, same terms | raw [R] | 2026-12-07 | NO MATCH for Heesch, corona or polyform. Chunk 1 was partly truncated by the reader. |
| 30 | solved-conjectures `prior-art-audit-20261129/verdicts.tsv` | raw [R] | 2026-12-07 | NO Heesch row. This is the withdrawn and audit list. |
| 31 | openai/math README | raw [R] | 2026-12-07 | NO MATCH. `CONTENTS.md` was not read this time. |
| 32 | formal-conjectures Heesch problem Lean google-deepmind | WebSearch [S] | 2026-12-07 | No Heesch file mentioned. |
| 33 | formal-conjectures `FormalConjectures/Wikipedia` listing; raw `Wikipedia/Heesch.lean` and `Wikipedia/HeeschProblem.lean`; API recursive tree | GitHub [R] | 2026-12-07 | The first 100 files (A–J) show no Heesch, Tiling or Monotile file. Both guessed paths returned 404, and the API returned 403. **Absence is not proven.** |
| 34 | zenodo Heesch number polyform coronas dataset; zenodo "Heesch number" 2026 | WebSearch, Zenodo [S] | 2026-12-07 | No Heesch-7 record. Only Zenodo 24124523 (pentagon, see #11) surfaced in a related query. |
| 35 | lefttosolve Heesch number problem | WebSearch, Left to Solve [S] | 2026-12-07 | No Left to Solve hit. Background only. |
| 36 | OpenAlex `cites:` API | OpenAlex [blocked] | 2026-12-07 | ENOTFOUND. **Not checked.** |
| 37 | semanticscholar "A Figure with Heesch Number 6" citations | WebSearch as a stand-in for forward citations [S] | 2026-12-07 | No citation list returned. Same background pages. |
| 38 | Curtis Bright Heesch number SAT talk certified proof | WebSearch [S] | 2026-12-07 | A slide deck exists at cs.uwaterloo.ca/~cbright/talks/cam/heesch.pdf, but its content was not visible and the host is blocked. No certified-Heesch paper found. |
| 39 | github Heesch number search polyform SAT "heesch-sat" fork AI agent 2026 | WebSearch [S] | 2026-12-07 | Nothing relevant. GitHub is poorly indexed by this tool. |

**Sources read.** Opened sources are tagged [R]; sources relied on through search snippets are tagged [S].

- [R] https://raw.githubusercontent.com/tecunningham/ai-discovery-data/main/docs/math-frontiermath-open.html: Epoch status "unsolved", tier "Solid result".
- [R] https://raw.githubusercontent.com/isohedral/heesch-sat/master/README.md and https://github.com/isohedral/heesch-sat: encoder scope and lack of certificates.
- [R] https://raw.githubusercontent.com/Digital-Defiance/HALO/main/README.md and https://github.com/Digital-Defiance/HALO: competing effort, best Hc = 4.
- [R] https://github.com/1337isnot1337/solved-conjectures (README.md, HISTORY.md, docs/verification/prior-art-audit-20261129/verdicts.tsv): no match.
- [R] https://github.com/openai/math (README.md): no match.
- [R] https://github.com/google-deepmind/formal-conjectures/tree/main/FormalConjectures/Wikipedia: partial listing, no match.
- [S] https://epoch.ai/frontiermath/open-problems/heesch-number: statement and status.
- [S] https://arxiv.org/abs/2610.24281: Bašić, E³ unbounded; planar record still 6.
- [S] https://arxiv.org/abs/2105.09438 and https://cdm.ucalgary.ca/article/view/72886: Kaplan 2022.
- [S] https://link.springer.com/article/10.1007/s00283-020-10034-w: Bašić 2021.
- [S] https://arxiv.org/abs/2603.27827: hyperbolic convex monotiles.
- [S] https://arxiv.org/abs/2610.02579: density method in E³.
- [S] https://arxiv.org/abs/2303.10798: hat, Hc ≥ 16.
- [S] https://zenodo.org/records/24124523: convex pentagon with H = 2 (different question).
- [S] https://mathworld.wolfram.com/HeeschNumber.html: record statement and the Bakker atlas citation.

## Significance

- **A classical problem.** Heesch's problem (1968) is one of the standard open problems of tiling theory. Kaplan states it as "which positive integers are Heesch numbers" [S].
  - The record has moved rarely: 5 (Mann, early 2000s) stood for about two decades before 6 (Bašić, 2021).
  - A 7 would be the first change in five years and the third this century, after Mann's 5 in the early 2000s and Bašić's 6 in 2021. (Critic: the earlier wording, "only the second this century", contradicted the preceding line.)
- **Now the main open case.** In 2026 finite Heesch numbers were shown to be unbounded in E³ and every E^d with d ≥ 3 (Bašić, 2610.24281) and for hyperbolic convex monotiles (2603.27827). Unboundedness for multiple prototiles is older (Bašić 2015) [S]. The Euclidean plane with a single tile is the case left.
  - One source notes that a bound on finite planar Heesch numbers would imply that single-tile tiling is decidable [S]. Each new value is evidence against small bounds.
- **Externally tracked.** The problem is on Epoch's FrontierMath list with tier "Solid result" [R], and it has a verifier. A result would be recognised and checked by outsiders.
- **Not mere record-chasing.** The target is the next integer in the spectrum of an integer-valued invariant, and that spectrum is itself the content of Heesch's problem. This is not a decimal improvement on a constant.
- **Limitations.**
  - A 7 does not settle boundedness.
  - Epoch itself allows that 7 may not exist.
  - A computer-found polyform with H = 6 (a second example) or the first unmarked Hc = 5 are **low impact**. They should not be pursued as headline results.

## Full vs partial

**Full (Epoch, T7≥).** A non-tiling shape T with an explicit 7-patch. It requires:

1. Exact coordinates, for example in Z[ω] or Q(√3), with an independent exact checker that verifies three things:
   - interiors are disjoint;
   - each ∪Pi is a closed disk;
   - each ∪Pi contains ∪P(i−1) in its interior.
2. A **non-tiling proof** that covers off-grid placements. Options:
   - a hand argument, as Bašić gave for 6;
   - a DRAT/LRAT-checked UNSAT for some level k ≥ 8, from an independently written encoder, plus a lemma that every corona of T is grid-aligned.

**Stronger full (T7=).** The above plus a certified UNSAT at level 8 under the same alignment lemma.

**Gate fit.**

- *Exact checker:* the patch check is finite exact geometry, so it fits well.
- *Lean:* expensive.
  - Mathlib has no faithful Heesch definition, and none was found in formal-conjectures (partial check).
  - A grid-combinatorial version of the 7-patch is `decide`-able.
  - Importing an LRAT non-tiling proof needs the encoding to be audited against the geometric definition. This faithfulness risk is the main false-positive channel, together with "inconclusive" shapes that actually tile anisohedrally or aperiodically, as the hat did.

**Partial results.** All are low impact, and none should be claimed as progress on the problem itself:

- an independent, certified re-verification of Bašić's H = 6 (DRAT plus exact patch), which is useful infrastructure;
- a second H = 6 shape;
- the first unmarked Hc = 5 polyform beyond Kaplan's exhaustive sizes.

## Attacks

**A1. Perturbation search around Bašić's record on the drafter (kisrhombille) grid.** (Critic, from the refuter: A1 is **outside Epoch's acceptance class**. 285 cells is more than the 200-cell cap, the drafter grid is not confirmed as accepted, and HALO notes that the half-triangle blocks a straightforward cell conversion. A1 applies only to the classical target (i).)

- *Representation [D, unverified].*
  - Each equilateral triangle of the triangular lattice of side s splits into 6 cells along its altitudes.
  - Half a triangle, cut along an altitude, is 3 cells. Bašić's figure (6 hexagons + 11 triangles + ½ triangle, all side s, lattice-aligned) is then a 6·36 + 11·6 + 3 = **285-cell** polyform on heesch-sat's `drafter` grid.
  - This holds only if the half-triangle sits lattice-aligned, which must be checked against the published figure.
- *Cheap first test, about 1 hour.*
  1. Build heesch-sat.
  2. Reproduce Kaplan's seven Hc = 4 examples from his data files to validate the setup.
  3. Encode Bašić's figure and confirm Hc = 6 plus UNSAT at 7.
  4. Record wall time.
- *Stop condition for the first test.* If heesch-sat cannot reproduce 6 in about 1 hour (because of the 285-cell size or a grid mismatch), A1 is not viable at scale.
- *Search.* Hill-climb on boundary edits (add or remove 1 to 3 cells, keeping simple connectivity) with `-maxlevel 9`. Score by Hc, then by the number of distinct satisfying 6-coronas ("slack"). Any Hc ≥ 7 hit goes to certification.

**A2. Non-tiling perturbations of tilers on the polykite grid (near-tiler heuristic).**

- *Rationale.* The hat had Hc ≥ 16 while unproven [S]. Shapes one or two cells away from rigid aperiodic or anisohedral tilers (hat, turtle, the Tile(a,b) family discretised on kites) may keep many coronas while failing to tile. HALO searches polyhexes and polyominoes, not this [R].
- *Cheap first test, about 1 hour.*
  1. Enumerate all polykites within edit distance 2 of the hat (8 kites) and the turtle (10 kites), a few hundred shapes.
  2. Run heesch-sat with `-maxlevel 9 -isohedral`.
  3. Histogram Hc.
- *Stop condition.* Max Hc ≤ 4 across the neighbourhood.
- *Risk.* Any "inconclusive" shape may actually tile (aperiodically). Treat inconclusive as unknown, never as a hit.

**A3. Marked-polyform route (Mann–Thomas) at larger sizes, then geometric realisation.**

- *Search.* An edge-matching SAT over polyhexes and polyiamonds with bump/nick/flat edge marks. The combinatorial space is far smaller than geometric shapes at equal size, and it is the historical route to 5.
- *Realisation.* Realise marks as bumps and nicks on a refined grid, then re-run A1's checker on the realised shape, because realisation can create unintended fits.
- *Cheap first test.* Reproduce one published Mann–Thomas Heesch-5 marked polyform in the encoder. Their paper was not read here, so first obtain their size ranges to avoid repeating exhaustive work.
- *Odds.* Lowest of the three. Mann–Thomas already searched this space systematically.

**Priority.** Run A1's first test, then A2's; both are cheap and decisive for their class. Run A3 only if both stall.

**Gates before any claim.**

- An exact patch checker written independently of heesch-sat.
- A written alignment lemma, or an off-grid-aware encoding.
- DRAT/LRAT for every UNSAT used.
- Opening the Epoch page for the accepted shape class and format.
- Review by a different agent.

## Limits of this search

- **Blocked hosts.** These failed with ENOTFOUND, so they were seen only through search snippets:
  - epoch.ai: the exact prompt, shape class, verifier and statement wording are **unknown**;
  - cs.uwaterloo.ca: Kaplan's PDF, data files and the Bright slide deck;
  - isohedral.ca: Kaplan's blog;
  - en.wikipedia.org;
  - mathworld.wolfram.com;
  - api.openalex.org.

  arXiv was not fetched. Every arXiv claim, including 2610.24281's "plane still 6", is [S].
- **Not checked:**
  - Google Scholar, OpenAlex and Semantic Scholar forward citations of Bašić 2021 and Kaplan 2022 (no list returned);
  - the arXiv listing and full-text search for Nov–Dec 2026;
  - MathSciNet;
  - Palomar, the Omega tracker and Principia;
  - the Left to Solve API;
  - a clone or grep of formal-conjectures (only A–J listing and two 404 guesses);
  - the openai/math `CONTENTS.md`;
  - Bakker's "Heesch Number Atlas" (Aug 2026), which could list computed planar constructions and **must be opened before any claim**.
- **Primary texts unread.**
  - Kaplan 2022: the grid-alignment discussion and exact maxima. "Max 4" rests on three consistent snippets plus HALO.
  - Bašić 2021: the exact figure geometry, which A1's 285-cell encoding depends on.
  - Mann–Thomas: search ranges.
  - Heesch 1968 and Grünbaum–Shephard.
- **Time gap.** About 7 weeks separate Bašić's 16 Oct 2026 statement from today, and about 16 weeks separate the Epoch tally row (2026-08-14). A planar 7 published in that window would likely appear on Epoch or MathWorld, neither of which could be opened.
- **Derived material.** The 285-cell encoding, the alignment caveat, and the near-tiler heuristic are this screen's own and unreviewed.

## Refuter check (2026-12-07)

An independent refuter returned **foundPriorResolution: false**. It **partly refuted the statement's fidelity to its source**. The verdict stays **eligible, conditional on repinning**. It is not downgraded, because no prior resolution was found and the problem is not trivial: no construction of a 7 is known, and Epoch itself says one may not exist.

- **Prior resolution: none.** No source reports a planar, connected, unmarked non-tiler with finite H ≥ 7.
  - `Layr-Labs/heesch` (947f057, 2026-09-09) is an AI-agent challenge using Epoch's limits verbatim. Its incumbent is a 15-hex with Hc = 4 (score 4.988), and `docs/records` says "None filed yet".
  - `Digital-Defiance/HALO` (d1966a2, 2026-10-28) states: "Best qualifying unmarked Hc is still 4 … No six/seven witness or qualifying unmarked Hc>=5."
  - `tecunningham/ai-discovery-data` (a491b38, **2026-12-05**) lists the CSV row "heesch-number … Solid result, unsolved". This is newer than the screen's 2026-08-14 row.
  - `lefttosolve2/open-math-agents` (1c8925476, 2026-12-07) lists it as open with record 6. It has a sorry'd Lean statement and no attempts.
  - Full-content greps for "heesch" found no match in any of these repositories:
    - `solved-conjectures` (3dea54fb);
    - `formal-conjectures` (28503fd), which closes this screen's row-33 gap;
    - `alphaevolve_repository_of_problems` (8f44745);
    - `teorth/optimizationproblems` (5ace500);
    - `openai/math` `CONTENTS.md`, which closes the screen's "not read" gap. Its only tiling entry, #155, is unrelated.
  - `isohedral/heesch-sat`'s last commit (d12a527, 2026-08-30) is docs only.
- **Statement fidelity (main finding).** Epoch's verifier rules, from the two mirrors:
  - the shape is one connected, hole-free, unmarked polyform on a heesch-sat grid (O, H and I are named; other grids are unconfirmed);
  - at most 200 cells, and span_x + span_y ≤ 29 (the span definition is ambiguous);
  - the submission is the record exactly as `sat -isohedral -show -maxlevel 12` prints it;
  - isohedral tilers are rejected;
  - hc must be at least 7, and reaching level 12 counts as "inconclusive" and is rejected.

  Consequences:
  1. The class record visible to Epoch's verifier is Hc = 4 (Kaplan 2022). Mann's 5 and Bašić's 6 are not polyforms.
  2. A1 is outside the class.
  3. T7≥ is broader than Epoch in shape class and stricter in proof. Epoch checks non-tiling only against isohedral tilings and grid placements. So an Epoch acceptance would **not** by itself prove classical finite H ≥ 7: an anisohedral or aperiodic tiler could pass. In the other direction, a non-polyform T7≥ would not be Epoch-verifiable.
- **Relaxations already solved.** Every m is reached by two-tile protosets and by disconnected single tiles (BDS, EJC 2023). Marked tiles reach H = 11 (DeWeese and Coronaldi 2010, unpublished, cited in BDS). In E³, finite Heesch numbers are unbounded (2610.24281 [S]).
- **Refuter limits.**
  - WebSearch was refused (budget exhausted).
  - epoch.ai, Wikipedia and cs.uwaterloo.ca returned ENOTFOUND.
  - The Epoch wording is known only through third-party mirrors dated 2026-10-25 and 2026-10-26.
  - No forward-citation list was obtained, and arXiv for Nov–Dec 2026 was not checked.

## Completeness-critic notes (2026-12-07, about 01:15 ET)

- **Forward citations were not searched** for Bašić 2021 or Kaplan 2022 by the screen or the refuter (OpenAlex was blocked, and row 37 is a stand-in). The refuter's clone-and-grep of the AI-result repositories is the strongest prior-art evidence in this file.
- **Statement exactness: not yet exact.** The source the screen calls primary (Epoch) was never read. The refuter's two mirrors contradict the screen's "Epoch form" label. The pinned statement must be repinned (i) or (ii) before any attempt. Until then this screen's statement section should be treated as unpinned.
- **Significance.** It is argued from evidence: the classical problem (Heesch 1968), the record history, E³ unboundedness making the plane the remaining case, and the Epoch "Solid result" tier [R, refuter CSV at a491b38]. One internal inconsistency ("only the second this century") has been fixed. Under (ii) the significance case changes: an Epoch-class Hc ≥ 7 would beat the polyform record of 4 by three levels, and it might not settle the classical question.
- **Still open before any claim.**
  - Read Epoch's page directly.
  - Open Bakker's Heesch Number Atlas.
  - Read Kaplan 2022 on grid alignment.
  - Decide between (i) and (ii).
