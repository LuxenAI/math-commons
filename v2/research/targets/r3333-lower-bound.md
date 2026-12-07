**Decision:** ineligible as a campaign target: open and significant, but no credible attack (2026-12-07). **Refuter check:** no prior resolution found, and the verdict is unchanged. The refuter's web search budget was exhausted before it ran a single query, so it added no new literature evidence. See "Refuter check" at the end.

# Screen: `r3333-lower-bound`: a 4-colouring of K_51 with no monochromatic triangle

This is a screen. It claims no result. Evidence tags:

- **[R]**: the file was opened through `raw.githubusercontent.com`. WebFetch returns a model-written reading, so quotes are exact only where marked.
- **[S]**: the claim comes from a WebSearch result summary. The page itself was not opened. Every arXiv, DS1 and RIT page in this screen is [S], because those hosts are blocked in this session.
- **[D]**: derived in this screen. It is unreviewed.

## Statement (exact, with source)

**Pinned target.** Exhibit a map c : E(K_51) → {1,2,3,4} such that no three distinct vertices x, y, z have c(xy) = c(yz) = c(xz). Equivalently, partition E(K_51) into four triangle-free graphs. Such a map is a (3,3,3,3;51)-colouring. It proves R(3,3,3,3) ≥ 52.

**What the target really is.** The target refutes a named conjecture. It is not a gap waiting to be closed.

- **Conjecture.** Xu and Radziszowski, "Some open questions for Ramsey and Folkman numbers", in *Graph Theory: Favorite Conjectures and Open Problems 1*, Springer 2016, DOI 10.1007/978-3-319-31940-7_4. Preprint at cs.rit.edu/~spr/PUBL/sur14.pdf.
  - Abstract, verbatim [S]: "Two concrete conjectured cases, R(3, 3, 3, 3) = 51 and R(3, 3, 4) = 30, are discussed in some detail."
  - The chapter's section and page numbers were not visible.
  - The second case, R(3,3,4) = 30, was later proved (Codish–Frank–Itzhakov–Miller, 2016). R(3,3,3,3) = 51 is the one that still stands.
- **Restated in 2025.** Radziszowski's talk "Four-Color Ramsey Number R4(3)" (cs.rit.edu/~spr/COURSES/CCOMP/r3333.pdf) [S] contains:
  - "Conjecture: R4(3) = 51";
  - "Heuristics don't come close to 50". A second snippet of the same deck reads "why don't heuristics come close to 51 ≤ R4(3)?";
  - the research goal "Describe and understand the structure of most (3, 3, 3, 3; 50)-colorings";
  - the expectation that "≤ 60 is very likely achievable by extending the work in FKR'2004".
- **Shetler–Wurtz–Radziszowski, arXiv 1201.0554** [S].
  - "It is conjectured in [14] that R_4(3) = 51."
  - They build a (K3,K3,K3,K3+e;51)-colouring by extending Chung's (K3,K3,K3,K3;50)-colouring.
  - They prove: if R4(K3) = 51 then R4(K3+e) = 52; otherwise R4(K3+e) = R4(K3).

**Current bounds.** 51 ≤ R(3,3,3,3) ≤ 60.

- **Lower bound 51.** Chung, "On the Ramsey numbers N(3,3,...,3;2)", *Discrete Math.* 5 (1973) 317–321, DOI 10.1016/0012-365X(73)90125-8 [S]. Radziszowski's history table credits "1973 Chung, Porter 51" [S].
  - The construction is a block Cayley colouring: 3 blocks of 16, built from the (3,3,3;16)-colouring, plus 2 extra vertices, giving 50 vertices [S, Wesley 2509.03784].
  - Chung's recursion is R_r(3) ≥ 3R_{r−1}(3) + R_{r−3}(3) − 3, which gives 3·17 + 3 − 3 = 51 [S, D].
- **Upper bound 62.** Fettes, Kramer and Radziszowski, *Ars Combin.* 72 (2004), computer-assisted [S].
- **Upper bound 60 (unrefereed).** Tatarevic, "An upper bound of 60 for the Ramsey number R(3,3,3,3)", arXiv 2610.36648 (Oct 2026) [S].
  - Main theorem, per the abstract snippet: "every four-coloring of the edges of K_60 contains a monochromatic triangle".
  - The same snippet says the dynamic survey "lists 51 ≤ R(3,3,3,3) ≤ 62" as of 2026.
- **Survey.** Radziszowski, *Small Ramsey Numbers*, Electron. J. Combin. DS1, revision #18, dated 2026-01-06 [S].
  - The multicolour section gives 51 ≤ R_4(3) ≤ 62.
  - The item number and page were **not verified**, because combinatorics.org and cs.rit.edu are blocked.

**Check of the candidate's wording.** The candidate is **not misstated**. Its bounds, dates and attributions match the sources above. Four corrections or omissions:

1. **Missing conjecture.** The candidate omits the Xu–Radziszowski conjecture R(3,3,3,3) = 51 and Radziszowski's 2025 note that heuristics "don't come close to 50". This changes the odds: the field's main surveyors expect the construction not to exist.
2. **Cyclic colourings are unsourced.** The claim that cyclic colourings "fail at this size" has no source here. No paper was found that states it. It is cheap to check (A1).
   - **Critic update [P, unreviewed].** The refuter ran an exhaustive search over cyclic 4-colourings, and the critic re-ran it and reimplemented it. There is **no** cyclic (3,3,3,3;n)-colouring for n = 42 or for any n from 45 to 51. Cyclic colourings **do** exist at n = 43 and n = 44, and a brute-force count confirms both have 0 monochromatic triangles.
   - Code: [`probes/r3333_cyclic_search.c`](probes/r3333_cyclic_search.c) and [`probes/r3333_cyclic_recheck.py`](probes/r3333_cyclic_recheck.py). The two share a search order, so the cross-check is at code level, not method level; node counts match exactly (n = 51: 832,003 nodes, UNSAT).
   - The claim is now supported by computation but still has no published source. Cite it as an unreviewed probe, not as "known".
3. **Cyclic and Cayley are the same here** [D]. 51 = 3·17 and 3 ∤ 16, so Z_51 is the only group of order 51. At n = 51 the Cayley family is therefore exactly the cyclic family.
4. **"About 300 variables" is correct** [D]. A block-circulant colouring on 3 × Z_17 has 3·8 within-block orbits plus 3·17 between-block orbits. That is 75 edge orbits, or 300 one-hot variables.

## Verdict

**Ineligible as a campaign target, because there is no credible attack. It is open, significant and well stated.**

- **Open.** Every 2025–2026 source found still gives 51 as the lower bound [S]: Tatarevic (Oct 2026), the Radziszowski 2025 talk, Wesley (Sep 2025) and the Erdős-problems page at UCSD. None reports a (3,3,3,3;51)-colouring. A refutation of R4(3) = 51 in the 8 weeks since Oct 2026 would be prominent news. None was found, but arXiv listings could not be browsed.
- **Not already solved, and not misstated.** See above.
- **Why the attack is not credible.**
  - The target is a counterexample to a conjecture held by the surveyors who track it. Both Xu–Radziszowski (2016) and Radziszowski (2025) state it.
  - The proposed search families are the standard ones of the people active on this number:
    - block-circulant colourings are Exoo–Tatarevic's signature lower-bound method;
    - block Cayley colourings were searched with SAT by Wesley (2025);
    - Tatarevic himself moved the upper bound in Oct 2026.
  - The one reported heuristic signal is negative: heuristics do not reach even 50 [S].
  - Probability of success: well under 1% [D, judgement].
- **What is still worth doing (optional).**
  - Attack A1's sweep is cheap: under 1 hour, exact certificates, decisive for each symmetry class. It is acceptable as a **time-boxed lottery side-run** if compute is idle. It must not displace a target with a credible path.
  - The recast partial target in A3, new non-Chung (3,3,3,3;50)-colourings, is the only piece with a plausible publishable payoff. It should be screened separately if anyone wants it.

## Prior-resolution search

All queries were run on 2026-12-07.

- "WebSearch" is the session's general web index.
- These hosts were not reachable (DNS ENOTFOUND, outside the session allowlist): arxiv.org, combinatorics.org, cs.rit.edu, api.openalex.org and api.semanticscholar.org.
- The GitHub code-search and tree APIs returned 403.

| # | Query | Venue | Date | What it returned |
|---|---|---|---|---|
| 1 | R(3,3,3,3) upper bound 60 Tatarevic arXiv | WebSearch → arXiv 2610.36648 [S] | 2026-12-07 | Tatarevic: every 4-colouring of K_60 has a monochromatic triangle, so ≤ 60 (from FKR's 62). DS1 lists 51–62 as of 2026. Lower bound unchanged. |
| 2 | "R(3,3,3,3)" lower bound 51 new coloring K_51 monochromatic triangle | WebSearch [S] | 2026-12-07 | No (3,3,3,3;51)-colouring anywhere. Wesley 2509.03784 describes Chung's colouring as block Cayley (3×16 + 2). SWR 1201.0554 has a 51-vertex colouring only for (K3,K3,K3,K3+e). |
| 3 | Wesley "New bounds for some small multicolor Ramsey numbers" 2509.03784 R(3,3,3,3) block Cayley | WebSearch → arXiv [S] | 2026-12-07 | SAT search over structured (Cayley, block Cayley) colourings; new bounds for R(K4,K4−e,K4−e) and R(K3,K4,C4,C4). Credits block-circulant colourings to Exoo–Tatarevic. Whether it reports a negative 51-vertex search for R4(3) is **unknown** (body not visible). |
| 4 | Tatarevic "R(3,3,3,3)" 60 four-coloring K_60 lower bound 51 conjecture equals 51 | WebSearch [S] | 2026-12-07 | Radziszowski's slides list "Conjecture R4(3) = 51". No lower-bound movement. |
| 5 | Radziszowski "Small Ramsey Numbers" dynamic survey "R_4(3)" 51 62 conjecture Chung 1973 | WebSearch → RIT slides, DS1 [S] | 2026-12-07 | DS1 revision #18 (2026-01-06). History table: Chung and Porter 1973, 51; Kramer 1995, 62; FKR 2004, 62. Talk: "Heuristics don't come close to 50"; goal to describe the structure of (3,3,3,3;50)-colourings. |
| 6 | circulant/cyclic Ramsey 4 colours triangles, Harborth–Krause, symmetric sum-free partition | WebSearch [S] | 2026-12-07 | Nothing specific on the largest cyclic (3,3,3,3)-colouring. A Paley-type construction gives only 42. The candidate's "cyclic fails" claim is unsourced. |
| 7 | mathoverflow R(3,3,3,3) Ramsey four colours triangle 51 | WebSearch, MathOverflow [S] | 2026-12-07 | No MathOverflow thread. Returned SWR's theorem relating R4(K3+e) to R4(K3). |
| 8 | `site:mathoverflow.net "R(3,3,3,3)"` | WebSearch, MathOverflow [S] | 2026-12-07 | **Zero mathoverflow.net hits.** Other hits: Erdős-problems page (UCSD mirror), Boza 2603.10851 (cites ≤ 62). |
| 9 | AlphaEvolve Ramsey 2603.09172 multicolor lower bounds | WebSearch → arXiv, CatalyzeX [S] | 2026-12-07 | Nagda–Raghavan–Thakurta (Mar 2026): two-colour R(r,s) only (R(3,13) ≥ 61, R(4,13) ≥ 139, and others). **No multicolour results.** |
| 10 | "(3,3,3,3;50)" OR "(K3,K3,K3,K3;50)" colorings enumeration structure | WebSearch [S] | 2026-12-07 | No enumeration of (3,3,3,3;50)-colourings exists in the results. Radziszowski lists understanding their structure as open. |
| 11 | solved-conjectures README, searched for Ramsey / R(3,3,3,3) / multicolour / Schur / sum-free / Chung | 1337isnot1337/solved-conjectures [R] | 2026-12-07 | **NO MATCH.** No Ramsey entries at all; the closest is a Steiner-triple "sail" entry. |
| 12 | solved-conjectures HISTORY.md, all 4 chunks (373,764 chars), same terms plus Radziszowski, Tatarevic, Exoo | 1337isnot1337/solved-conjectures [R] | 2026-12-07 | **NO MATCH.** Only unrelated "Ramsey consequence" (Steiner sail) and unrelated "Schur-positivity" hits. The reader flagged internal truncation in chunks 1–3. |
| 13 | github google-deepmind formal-conjectures Ramsey multicolour triangles R(3;k) Lean | WebSearch, formal-conjectures [S] | 2026-12-07 | Repo found, but no file for R(3,3,3,3) or R_4(3) surfaced. **Absence not proven** (no clone or grep). |
| 14 | erdosproblems multicolour Ramsey triangles R(3;k) k-th root | WebSearch → UCSD Erdős-problems pages [S] | 2026-12-07 | Erdős's $250 and $100 problems on lim R_k(3)^{1/k}: asymptotic, not this value. The page says r(3,3,3) = 17 is the only known exact multicolour value. |
| 15 | zenodo Ramsey number R(3,3,3,3) coloring certificate 2026 | WebSearch, Zenodo [S] | 2026-12-07 | No Zenodo record for R(3,3,3,3). Unrelated 2026 records (w(2;4,4), and others). Tatarevic's paper cites a GitHub "source and evidence repository" for the upper bound. |
| 16 | github milostatarevic Ramsey R(3,3,3,3) repository upper bound 60 | WebSearch [S] | 2026-12-07 | Repository not located. Paper affiliation is "Impossible Research". |
| 17 | Fettes Kramer Radziszowski "upper bound of 62" R(3,3,3,3) Ars Combinatoria 2004 "believe" 51 | WebSearch [S] | 2026-12-07 | Confirms the 62 history (Kramer 1995 by hand; FKR 2004 by computer; Fettes 2001 RIT thesis). "Conjectured in [14] that R_4(3) = 51" via SWR. |
| 18 | Rowley multicolour Ramsey lower bounds SAT "R(3,3,3,3)" OR "R_4(3)" | WebSearch → arXiv 2203.13476, AJC [S] | 2026-12-07 | SAT and template methods improve R_r(k) for k ≥ 5. Nothing on R_4(3). |
| 19 | LLM OR FunSearch OR AlphaEvolve Schur sum-free multicolour triangle lower bound 2025 2026 | WebSearch [S] | 2026-12-07 | S(6) ≥ 537 (arXiv 2610.31362, Chen–Zhu–Long): a six-colour Schur result. No AI multicolour triangle colouring for four colours. |
| 20 | circulant 4-coloring Z_n symmetric sum-free 49 OR 50 vertices | WebSearch [S] | 2026-12-07 | No source for the largest cyclic (3,3,3,3)-colouring. Found Coniglio et al. (IP on circulant two-colour R(3,n), arXiv 2608.18769) and "RAMSEY IS BACK" (Optimization Online, Aug 2026, circulant RC(m,n)): two-colour only. |
| 21 | openai/math README + CONTENTS.md (7 chunks, 652,637 chars) for Ramsey / R(3,3,3,3) / multicolour / Schur / sum-free / monochromatic triangle | openai/math [R] | 2026-12-07 | **NO MATCH** for the target. Ramsey hits are unrelated entries 170, 171, 172 and 189 (off-diagonal exponents, hypercube, Euclidean, cycle–clique). |
| 22 | Chung "On the Ramsey numbers N(3,3,...,3;2)" 1973 | WebSearch → MaRDI portal, CRC MathWorld mirror [S] | 2026-12-07 | Discrete Math. 5 (1973) 317–321, DOI 10.1016/0012-365X(73)90125-8. No forward-citation list returned. |
| 23 | Exoo heuristic search four-colouring K_50 "R(3,3,3,3)" | WebSearch [S] | 2026-12-07 | No Exoo-specific source. Radziszowski: heuristics don't reach 50. |
| 24 | `site:github.com "R(3,3,3,3)" OR "R_4(3)"` | WebSearch, GitHub [S] | 2026-12-07 | No GitHub repo for R(3,3,3,3). Only ekuznetsov139/ramsey (two-colour lower limits, 2015). |
| 25 | "2610.36648" OR "upper bound of 60 for the Ramsey number" method | WebSearch [S] | 2026-12-07 | Abstract only. The method and any remarks on the lower bound were not visible. |
| 26 | lefttosolve Ramsey number R(3,3,3,3) | WebSearch, Left to Solve [S] | 2026-12-07 | No Left to Solve hit. Background only. |
| 27 | Shetler Wurtz Radziszowski "K3+e" 51 extending Chung "conjectured" | WebSearch → arXiv 1201.0554 [S] | 2026-12-07 | Conditional theorem; 51-vertex K3+e colouring from Chung's 50; "conjectured … R_4(3) = 51". Xu–Radziszowski 2014 survey names R(3,3,3,3) = 51 as a conjectured case. |
| 28 | Xu Radziszowski "Some open questions for Ramsey and Folkman numbers" R(3,3,3,3)=51 | WebSearch → Springer, RIT [S] | 2026-12-07 | Abstract verbatim: "Two concrete conjectured cases, R(3, 3, 3, 3) = 51 and R(3, 3, 4) = 30, are discussed in some detail." |
| — | Direct fetches: arxiv.org/abs/2610.36648, arxiv.org/html/2509.03784v1, DS1 on combinatorics.org, cs.rit.edu r3333.pdf, OpenAlex API, Semantic Scholar API, GitHub code-search and tree APIs | various | 2026-12-07 | **All failed** (ENOTFOUND or 403). Not checked. |

**Sources read** (opened [R], or relied on as [S]):

- [R] https://github.com/1337isnot1337/solved-conjectures (README.md, HISTORY.md): no match.
- [R] https://github.com/openai/math (README.md, CONTENTS.md): no match.
- [S] https://arxiv.org/abs/2610.36648: Tatarevic, upper bound 60.
- [S] https://arxiv.org/abs/2509.03784: Wesley, block Cayley description of Chung's colouring.
- [S] https://arxiv.org/abs/1201.0554: Shetler–Wurtz–Radziszowski, conjecture citation and K3+e extension.
- [S] https://www.cs.rit.edu/~spr/COURSES/CCOMP/r3333.pdf: Radziszowski 2025 talk, conjecture and heuristics remark.
- [S] https://www.cs.rit.edu/~spr/PUBL/sur14.pdf and https://link.springer.com/10.1007/978-3-319-31940-7_4: Xu–Radziszowski conjecture.
- [S] https://arxiv.org/abs/2603.09172: AlphaEvolve Ramsey, two-colour only.
- [S] https://mathweb.ucsd.edu/~erdosproblems/erdos/newproblems/MulticolorR3.html: Erdős multicolour triangle problem.
- [S] https://portal.mardi4nfdi.de/wiki/Publication:2559388: Chung 1973 bibliographic record.
- [S] https://repository.rit.edu/article/667: FKR 62.

## Significance

- **A classical, not artificial, number.** R_4(3) is the smallest open diagonal multicolour classical Ramsey number. R_3(3) = 17 is the only known exact multicolour value. The number is tracked in DS1, the Xu–Radziszowski open-questions chapter and Radziszowski's talks.
- **A real qualitative payoff.** A (3,3,3,3;51)-colouring would:
  - refute a named conjecture;
  - be the first change to the lower bound in 53 years;
  - by SWR's theorem, give R4(K3+e) = R4(K3) ≥ 52.
  - It would also tighten R_r(3) lower bounds for r ≥ 5 through Chung's recursion, though those are dominated by Schur-type constructions for large r [D].
- **Not record-chasing in the lower direction.** A 51-vertex colouring changes the conjectured answer. Moving the upper bound from 60 to 59 would be record-chasing with heavy compute; it is out of scope.
- **Odds.** Significance is high, but the expected value is dominated by a very low success probability (see Verdict).

## Full vs partial

**Full (this target).**

- An explicit (3,3,3,3;51)-colouring, which gives R4(3) ≥ 52 and refutes R4(3) = 51.
- It is gate-friendly:
  - an exact checker over C(51,3) = 20,825 triangles;
  - a Lean statement `∃ c : Fin 51 → Fin 51 → Fin 4, symmetric ∧ no monochromatic triangle`, decidable by `decide` or a verified checker.
- Determining R4(3) exactly is **not** in scope.
  - Proving R4(3) = 51 would need an exhaustive nonexistence proof at n = 51. The upper bound only just reached 60, with large computation.

**Partial results, ranked by value.**

1. **New non-Chung (3,3,3,3;50)-colourings** (A3). This addresses Radziszowski's stated question about the structure of (3,3,3,3;50)-colourings and why heuristics do not reach 50. It has modest but real value, and it seeds the full target.
2. **Measured minimum** of monochromatic triangles in 4-colourings of K_51 reachable from Chung-type seeds (A2). Internal calibration only; low impact.
3. **Certified nonexistence** for symmetry classes at n = 51 (cyclic Z_51, block-circulant 3×Z_17, Chung lifts 3×16+3). Internal and low impact. It is likely already known to Exoo, Tatarevic or Wesley, but this is unverified.
4. **Lean certificate of Chung's R4(3) ≥ 51.** Useful only as a harness gate test, with no novelty.

## Attacks

All three are lottery-grade for the full target. Run them only time-boxed. Gates before any claim:

- an independent exact checker, separate from the search code;
- the Lean `decide` gate;
- re-opening arXiv 2610.36648, 2509.03784 and DS1 once the hosts are reachable;
- review by a different agent.

**A1. Exact symmetric SAT sweep at n = 51.**

- *Families.*
  - Cyclic Z_51, the only group of order 51 [D]: 25 inverse-pair orbits, 100 variables.
  - Block-circulant 3×Z_17: 75 orbits, 300 variables.
  - 2×(Z_25 or Z_5²) plus 1 fixed vertex: 12+12+25 orbits plus the fixed vertex's edge orbits.
  - Chung lifts: 3×(each of the 14 groups of order 16) plus 3 free vertices.
- *Pruning facts* [D]:
  - every colour degree is at most R_3(3) − 1 = 16 and the four sum to 50;
  - in the cyclic case colour degrees are even.
- *Cheap first test (under 1 hour).*
  1. Calibrate the encoder: it must find Chung's 50-vertex colouring in the 3×Z_2⁴+2 family, and must return UNSAT for a 3-colouring of K_17.
  2. Run Z_51 and 3×Z_17. (Critic: the Z_51 part has already been run by the refuter and re-run by the critic. It is UNSAT, unreviewed, and recorded under correction 2 above. Only 3×Z_17 and the other families remain.)
- *Stop condition.* All UNSAT. Record this as an internal negative result with DRAT proofs if cheap; it is not publishable alone.
- *First check.* Whether Wesley (2509.03784) or Tatarevic already reports these classes.

**A2. Seeded large-neighbourhood SAT repair.**

- *Seeds.*
  - All Chung-type 50-colourings, from both (3,3,3;16)-colourings and the block and colour permutations, plus a 51st vertex.
  - SWR's (K3,K3,K3,K3+e;51)-colouring, whose monochromatic triangles are isolated in one colour.
- *Search.* Repeatedly free all edges at k = 4–8 vertices around the remaining monochromatic triangles (about 200–400 edge variables) and re-solve exactly.
- *Cheap first test.*
  1. Rebuild SWR's 51-vertex colouring and count its monochromatic triangles.
  2. Run LNS for 1 hour.
  3. Metric: the minimum number of monochromatic triangles reached.
- *Stop condition.* A plateau above 0 after 1 hour.

**A3. New (3,3,3,3;50)-colourings under prescribed automorphisms (the recast partial).**

- *Search.* SAT with an imposed automorphism group not used by Chung: 2×Z_25 (49 orbits, 196 variables), Z_5 with 10 orbits, Z_7 with 7 orbits plus 1 fixed vertex. Add the colour-degree constraints.
- *Classification.* Classify the solutions by invariants (colour-degree sequences, triangle and K4 counts per colour pair) against Chung-type colourings.
- *Cheap first test.* 2×Z_25 at n = 50, minutes.
- *Payoff.* Any non-Chung class answers part of Radziszowski's structure question and feeds A2. Screen this separately before investing.

## Limits of this search

- **Blocked hosts.** arxiv.org, combinatorics.org (DS1), cs.rit.edu, api.openalex.org and api.semanticscholar.org were blocked (ENOTFOUND). The GitHub search and tree APIs returned 403. As a result:
  - The full text of Tatarevic 2610.36648, Wesley 2509.03784, SWR 1201.0554, the Xu–Radziszowski chapter, the Radziszowski 2025 talk and DS1 rev. #18 was **not** opened. All quotes from them are search-summary snippets [S].
  - The two snippets of the 2025 talk disagree on wording: "come close to 50" versus "come close to 51".
- **Not checked:**
  - Google Scholar, OpenAlex and Semantic Scholar forward citations of Chung (1973), FKR (2004) and Xu–Radziszowski (2016);
  - arXiv listings for Oct–Dec 2026;
  - MathSciNet;
  - Palomar, the Omega tracker and figshare;
  - the Left to Solve API;
  - a grep of a formal-conjectures clone;
  - the Davis `CONTENTS.md` and the withdrawn-audit `verdicts.tsv` (README and HISTORY were read);
  - Tatarevic's GitHub evidence repository (not located).
- **Unverified prior negative searches.** It is unknown whether Exoo, Tatarevic or Wesley published negative results for the A1 classes. If they did, A1 has no novelty even as a negative.
- **Unsourced recollection.** The counts of (3,3,3;16)- and (3,3,3;15)-colourings used for pruning ideas come from recollection, not a source read today. They must be re-verified before use.
- **Before any claim.** Re-run this screen with arXiv and DS1 reachable.

## Refuter check (2026-12-07)

An independent refuter returned **foundPriorResolution: false**. The verdict stays **ineligible**: open, significant and well stated, with no credible attack. This check was weak on literature.

- **No new web evidence.** All three of the refuter's searches were refused because the shared search budget of 200 per turn was used up: a "≥ 52"/K_51 phrase search, a 2026 four-colour lower-bound search, and an S(4)/R4(3) search. Wikipedia and MathWorld returned ENOTFOUND. So none of the following was checked by either agent:
  - forward citations of Xu–Radziszowski 2016, Chung 1973 and FKR 2004;
  - arXiv for Oct–Dec 2026;
  - MathOverflow beyond the screen's zero-hit query;
  - formal-conjectures.
- **Local repository grep.** It found only this screen and SCOUT.md. Nothing in the repository records a (3,3,3,3;51)-colouring.
- **Triviality check (refuter's own computation, unreviewed).**
  - Exhaustive cyclic search with colour-permutation symmetry breaking.
  - Calibration matches known facts: 2 colours, exists at n=5 and not at 6; 3 colours cyclic, exists at n=13 and 14 and not at 15 or 16.
  - 4 colours: exists at n = 43 and 44, and does not exist at n = 42 or at 45 to 51.
  - Z_51 is the only group of order 51, so this rules out every Cayley colouring at n = 51.
  - The critic re-ran it at 01:07 ET and got identical output. The code is now in `probes/`.
  - Consistency note: S(4) = 44 gives a 4-colouring of K_45 with no monochromatic triangle, the Schur colouring by |i − j|. That colouring is not cyclic, so it does not contradict the cyclic negative at n = 45.
- **Misstatement check, by reasoning.**
  - The pinned target is exactly the negation of R4(3) = 51.
  - Chung's recursion gives 3·17 + 3 − 3 = 51.
  - Z_51 is the only group of order 51 (3 ∤ 16).
  - Each colour has degree at most 16, and the four degrees sum to 50.
- **Refuter caveats, adopted.**
  - (a) This is a disproof hunt against the surveyors' own conjecture.
  - (b) The ≤ 60 bound (2610.36648) is unrefereed and seen only as a snippet.
  - (c) "Cyclic fails" should cite the probe, not "known"; done above.
  - (d) The two snippets of the 2025 talk disagree ("50" versus "51").
  - (e) "Open as of Dec 2026" rests on snippets plus the absence of contrary hits.

## Completeness-critic notes (2026-12-07, about 01:13 ET)

- **Forward citations were not searched** by the screen or the refuter, and arXiv for Oct–Dec 2026 was not browsed. Of the four screens this one has the weakest prior-resolution evidence. The verdict is already "ineligible", so this does not change the decision. It does mean that nobody should start the optional A1 or A3 side-runs without first re-running the search with arXiv and DS1 reachable.
- **Statement exactness.** It is exact and verified by reasoning. The DS1 item number and page are still unverified.
- **Significance.** It is argued from evidence: the named conjecture in an abstract quoted verbatim [S], DS1 [S], and a lower bound unchanged for 53 years. "Probability well under 1%" is a judgement and is labelled as one.
- **Possible gap.** Whether Exoo, Tatarevic or Wesley already published negative results for the cyclic and block-circulant classes is still unknown. The new cyclic negative should not be presented as new without that check.
