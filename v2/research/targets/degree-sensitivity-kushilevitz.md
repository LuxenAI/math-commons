**Decision:** eligible (2026-12-07). The target is open, significant and has cheap exact tests. Two strong caveats: it is crowded (at least six AI-assisted groups were active in Oct-Nov 2026), and the chance of success is low. Only a construction counts as a full result. **Refuter check (2026-12-07):** the refuter found no prior resolution, and the verdict stands. See "Refuter check" at the end.

Screen run 2026-12-07 America/New_York. Read-only. Nothing here is a claimed result. Evidence tags: **[R]** raw file fetched from `raw.githubusercontent.com` and read through the fetch summarizer; **[S]** web-search snippet only, page not opened; **[P]** computed in an earlier session tonight and not yet reviewed by another agent.

## Statement (exact, with source)

**Primary source: teorth/optimizationproblems, constant 37 (page `constants/37a.md`), `main` at fetch time 2026-12-07; commit not pinned [R].** Verbatim definition:

> Define the **degree--sensitivity exponent**
> C_{37}:=\sup \frac{\log \ (s(f))}{\log (\deg(f))},
> where the supremum ranges over all $n\geq 2$ and all Boolean functions $f$ on {0,1}^n with $\deg(f)>1$.

Verbatim best lower bound row:

> | $\log_3 6 \approx 1.63093$ | [HKP2011] | Kushilevitz function $h$ on $6$ bits has $s(h)=6$ and $\deg(h)=3$, and hence exponent $\log_3 6$. |

The upper bound is 2, from s ≤ bs ≤ O(deg²) [NS1994; T2013]. Proskurin [P2021] improves the constant but not the exponent. Two 2026 comment-only entries leave the bound unchanged:
- [Kos2026] Koshta with Claude Opus 5.5, "No Boolean function of degree 4 has sensitivity 10", commit 472e2d9; teorth PR #283. (Critic: 472e2d9 is the commit in Koshta's own repository that the teorth page cites [R]. The teorth commit that added the comment is 275ab5e, per the refuter. The two hashes do not conflict.)
- [R2026] rexmhall09 with Claude Fable 5.2, "A degree-7 Boolean function with sensitivity 22", commit 6070897; teorth PR #415. (Critic: 6070897 is in rexmhall09's repository; the teorth commit is 4437d2b, per the refuter.)

**Secondary source: Epoch AI FrontierMath Open Problems, slug `degree-sensitivity-boolean`, "Sensitivity versus Degree for Boolean Multilinear Polynomials".** The page itself could not be reached (`epoch.ai` ENOTFOUND). The statement below is quoted from rajveersinh-is-dev/degree-sensitivity-boolean README [R], not from Epoch directly:

> Construct a multilinear polynomial \(P\) with Boolean values such that \(\sum_i |P(0)-P(e_i)| > \deg(P)^{\omega}\) for some \(\omega > \log 6/\log 3 \approx 1.63093\).

Search snippets of the Epoch page [S] add the answer constraints: "multilinear, integer-coefficient function P, on n variables, with 1 < n ≤ 100, with degree deg(P) > 1, that is Boolean on the cube". The snippets also give the status as unsolved, with tags "Construction - Finite" and "Improved Bound".

**Background citations.**
- Hatami–Kulkarni–Pankratov, *Variations on the Sensitivity Conjecture*, Theory of Computing Graduate Surveys 4 (2011), pp. 1–27 (arXiv 1011.0354). The candidate's "Example 5.4" was **not verified**; arXiv was unreachable. (Critic, 01:09 ET: the teorth page cites it verbatim [R]: "[HKP2011] … See Example 5.4 for Kushilevitz's function and its powering." The refuter also found a search snippet saying the same. The HKP PDF itself is still unread, so this rests on the teorth citation, not on the primary text.)
- Nisan–Wigderson, Combinatorica 15 (1995), footnote 1, which is the first appearance of the Kushilevitz function.

**Working form used by the team (checked here).** For some d ≥ 2, find a multilinear P on n variables with deg P ≤ d, P Boolean on {0,1}^n, P(0)=0 and P(e_i)=1 for all i ≤ n, where n ≥ ⌊d^{log_3 6}⌋+1.
- *Equivalence.* Given s(f) = s at some x, translate x to 0, complement if needed, and fix the insensitive coordinates to 0. This gives an (s, ≤deg f) fully sensitive witness. Conversely, a fully sensitive (n,d) witness with n ≥ 3 forces deg ≥ 2.
- *Composition.* Iterated composition f∘f∘…∘f preserves full sensitivity at 0 and multiplies degree, giving (n^k, d^k). So one witness beats the asymptotic exponent as well as the finite supremum C37; the two are equal by this argument.
- *Thresholds* (log_3 6 = 1.630930):

| d | d^{log_3 6} | n needed | best known n | upper bound on B_d (unrefereed Lean, exusiaiwei) |
|---|---|---|---|---|
| 4 | 9.60 | 10 | 9 | 9: d=4 is closed (Kos2026, unrefereed). Critic: the attribution to "Amano 2010 Thm 3" is **unverified**. It comes only from the rajveersinh README. Proskurin 2021 still posed (10,4) as open, and the teorth page [R] credits Kos2026 with no Amano citation. |
| 5 | 13.80 | 14 | 13 (weighted composition; refuter recomputed the exusiaiwei witness's Möbius transform: degree 5, s=13, unreviewed) | 14 |
| 6 | 18.58 | 19 | 18 (NAE∘K) | 20 |
| 7 | 23.89 | 24 | 22 (R2026) | 28 |
| 8 | 29.71 | 30 | ≥ 27 by plain composition (NAE∘(9,4)); weighted constructions not surveyed | 36 |
| 9 | 36 exactly | 37 | 36 (K∘K) | 46 |
| 16 | 92.01 | 93 | n/a | n/a |

- *FrontierMath gate.* The FM verifier also requires n ≤ 100, so d ≤ 16 (17^{log_3 6} ≈ 101.6). Coefficients are automatically integers for a Boolean multilinear polynomial.

**Corrections to the candidate text.** These are minor, so the verdict is not "misstated".
1. It omits the FM constraint n ≤ 100.
2. It understates the crowd: at least six groups, not four (see the search table).
3. It cites "HKP Example 5.4", which is unverified.
4. The bounds 13 ≤ B_5 ≤ 14, B_6 ≤ 20, B_7 ≤ 28, B_8 ≤ 36 and B_9 ≤ 46 all come from one unrefereed Lean repository.
5. rajveersinh conjectures N(5)=10. This is contradicted by the (13,5) witness reported by exusiaiwei and rexmhall09. Treat it as stale.

## Verdict

**eligible**: open as stated, significant and attackable with cheap exact tests. Bounds on this verdict:
- No source in the search below claims a function with s > deg^{log_3 6}. Every 2026 source that discusses the bound (teorth page, Koshta, rexmhall09, exusiaiwei, rajveersinh, queelius, kyleglsn22 lab) says it stands or that (14,5) is open.
- The Epoch live status was seen only in a snippet. The Omega tracker, Principia and Palomar were not checked; see Limits.
- **Crowding risk is high.**
  - queelius/boolean-degree-sensitivity has Zenodo DOI 10.5281/zenodo.23496542 (v1.5.0, 6 Nov 2026), with Fourier-geometry partial exclusions at (14,5).
  - kyleglsn22-spec/open-problems-lab issues #230–#246 and PRs #420/#423 (29 Nov 2026) ran a 16-chunk CP-SAT search for a (14,5) function with one-permutation symmetry. The visible chunks are UNKNOWN at 2700 s.
  - rajveersinh-is-dev has level-polytope and Farkas analysis at (14,5).
  - exusiaiwei has Lean upper bounds, packaged for Palomar.
  - Koshta has the d=4 result; rexmhall09 has the (22,7) function.
  - There is also a proofatlas.ai collaboration page and a formal-conjectures issue #9099.
- **Do not run a generic symmetric sweep at (14,5).** It duplicates the kyleglsn22 lab. Differentiate as in the Attacks section below.

## Prior-resolution search

All queries were run on 2026-12-07.

| # | Query | Venue | Date | What it returned |
|---|---|---|---|---|
| 1 | `constants/37a.md` (raw, two reads) | teorth/optimizationproblems (curated list) | 2026-12-07 | Best lower bound is still log_3 6 [HKP2011]; upper bound 2. Kos2026 and R2026 are comment-only. [R] |
| 2 | `sensitivity versus degree Boolean function separation improve Kushilevitz log_3 6` | WebSearch (general/Scholar-like) | 2026-12-07 | No improvement. Hits: NU-CS-2022-08 exposition of the Kushilevitz function; Stănică et al., DAM 2025 ("maximum known separation"); arXiv 2005.00566 (Wellens). [S] |
| 3 | `"degree-sensitivity-boolean" FrontierMath open problem` | WebSearch, Epoch FrontierMath pages | 2026-12-07 | Epoch page and PDF exist; status unsolved; answer constraints 1 < n ≤ 100, integer coefficients, deg > 1. [S] |
| 4 | `Boolean function sensitivity larger than degree^{log_3 6} new separation 2026 arXiv` | WebSearch (arXiv-focused) | 2026-12-07 | No new s-vs-deg separation. Related: 2609.23781 (bs vs C for elementary symmetric functions), 2610.17006 (rotation-symmetric; says explicitly "no new separations"), 2102.08348 (C vs deg quadratic; not s). [S] |
| 5 | `mathoverflow sensitivity vs degree Boolean function Kushilevitz best separation`; `site:mathoverflow.net sensitivity degree Boolean function polynomial separation Kushilevitz` | WebSearch restricted to MathOverflow | 2026-12-07 | No MathOverflow page returned. Flagged Balodis 2103.05593 as a possible conflict. [S] |
| 6 | `Balodis "Several Separations Based on a Partial Boolean Function" abstract sensitivity degree` | WebSearch (arXiv/ECCC abstract) | 2026-12-07 | Balodis separates C vs deg^{2-o(1)} (certificate complexity), not s vs deg. No conflict. [S] |
| 7 | README (raw, two reads) | GitHub: rajveersinh-is-dev/degree-sensitivity-boolean | 2026-12-07 | (10,4) UNSAT (re-derives "Amano Thm 3", an attribution that is unverified; see the threshold table); "UNRESOLVED: whether (11,5),…,(14,5) exist"; at (14,5) b2 ∈ [84,91], at most 7 zero-pairs; FM statement quoted. [R] |
| 8 | README (raw, two reads) | GitHub: exusiaiwei/degree-sensitivity-lean (Palomar) | 2026-12-07 | 13 ≤ B_5 ≤ 14 via a (13,5,13) witness and Terwilliger LP/SOS; B_6 ≤ 20, B_7 ≤ 28, B_8 ≤ 36, B_9 ≤ 46; "(14,5) remains open"; no exponent improvement. [R] |
| 9 | `Boolean function degree 5 sensitivity 13 OR 14 "fully sensitive" multilinear polynomial` | WebSearch | 2026-12-07 | Nothing at d=5. Proskurin (degree 4) and Maitra–Mukherjee (no 7-variable function with pdeg 3) only. [S] |
| 10 | `github degree sensitivity C37 Kushilevitz Claude certificate 2026` | WebSearch over GitHub | 2026-12-07 | Found kyleglsn22-spec/open-problems-lab #230/#239/#246, queelius issue #2, formal-conjectures #9099, teorth PR #415 and Koshta's repository. None claims a construction. [S] |
| 11 | `kyleglsn22-spec open-problems-lab C37 degree-5 symmetric search result` | WebSearch over GitHub issues/PRs | 2026-12-07 | 16-chunk CP-SAT search over prime-order cycle types at (14,5); chunks 12, 13 and 14 UNKNOWN at the 2700 s limit; issues dated 29 Nov 2026; chunks 1–3, 10, 11 and 15 not seen. [S] |
| 12 | README (raw) | GitHub: queelius/boolean-degree-sensitivity, with Zenodo DOI 10.5281/zenodo.23496542 | 2026-12-07 | "Status: open problem; verified partial exclusions"; 46 of 73 residual patterns excluded and 27 open; v1.0.0 20 Oct 2026, v1.5.0 6 Nov 2026. [R] |
| 13 | `"formal-conjectures" issue 9099 degree-sensitivity exponent 37a`; `google-deepmind formal-conjectures OptimizationConstants 37a` | WebSearch over formal-conjectures | 2026-12-07 | Issue title only ("OptimizationConstants/37a: degree-sensitivity exponent"); no content and no solved tag seen. [S] |
| 14 | README (raw) | GitHub: DennisKoshta/c37-degree-sensitivity-certificate | 2026-12-07 | "Every Boolean function f of real degree at most 4 has sensitivity s(f) ≤ 9"; "Larger degrees are not touched"; "C37 ≥ log3 6 stands". [R] |
| 15 | README (raw) | GitHub: rexmhall09/c37-degree7-sensitivity22 | 2026-12-07 | (22,7) via outer g on K,K,NAE,NAE and 4 bits with weights 3,3,2,2,1,1,1,1; "Degree 7 would need sensitivity 24 to beat it". [R] |
| 16 | README (raw) | GitHub: kyleglsn22-spec/open-problems-lab | 2026-12-07 | Lean `no_degree4_sensitivity10` (shorter proof of Koshta's result); no d=5 result in the README. [R] |
| 17 | README and HISTORY.md (raw; HISTORY read in 4 chunks covering all 373,764 characters) | AI-results repository: 1337isnot1337/solved-conjectures, including withdrawn/unranked lists | 2026-12-07 | No match for sensitivity, Kushilevitz, C37 or degree-sensitivity. [R] |
| 18 | `teorth optimizationproblems pull request 37a degree-sensitivity new lower bound` | WebSearch over teorth PRs | 2026-12-07 | Only PR #283 (Koshta) and PR #415 (rexmhall09), both "comment only, no bound change". [S] |
| 19 | `"degree-sensitivity" OR "degree–sensitivity" exponent Boolean "log_3 6" OR "log 6/log 3" improved new record github 2026` | WebSearch | 2026-12-07 | No record. New pointer: proofatlas.ai collaboration page (not opened). [S] |
| 20 | `zenodo Boolean function sensitivity degree Kushilevitz exponent improvement` | WebSearch for Zenodo | 2026-12-07 | No Zenodo record surfaced. The queelius DOI was found through its README instead. [S] |
| 21 | `Wellens 2022 LP bound block sensitivity degree ... degree 5 15`; `MFCS 2026 LIPIcs 61 ...` | WebSearch (arXiv/Dagstuhl) | 2026-12-07 | Wellens LP gives bs ≤ 15 at d=5. Chakraborty–Gál, MFCS 2026 (block number vs s), is not about deg. [S] |
| 22 | `"Kushilevitz function" sensitivity degree 2025 OR 2026 paper new construction transitive symmetric` | WebSearch | 2026-12-07 | Only 2103.12355 (transitive pointer functions) and DAM 2025. No new construction. [S] |
| 23 | `Hatami Kulkarni Pankratov ... Kushilevitz example ...` | WebSearch (ToC) | 2026-12-07 | Survey confirmed (ToC GS 4, pp. 1–27). Example number not confirmed. [S] |
| 24 | Direct fetch of `epoch.ai/frontiermath/open-problems/degree-sensitivity-boolean` and `arxiv.org/abs/2103.05593` | Epoch, arXiv | 2026-12-07 | **Failed** (ENOTFOUND: host not allowed in this session). |

## Significance

- **A central relation.** Huang (2019) proved deg ≤ s². The remaining open direction is the converse: is the s-vs-deg relation quadratic (exponent 2, matching s ≤ bs ≤ O(deg²)), or is Kushilevitz's 1.63 close to the truth? The best lower bound log_3 6 has not moved since the Nisan–Wigderson footnote (1995). The question is on Tao's curated list (C37), in Epoch's FrontierMath open-problem pool, and in the HKP survey.
- **One witness moves two separations.** A fully sensitive (n,d) witness with n > d^{log_3 6} improves the best known s-vs-deg separation. Since bs ≥ s, it also improves the bs-vs-deg separation. Proskurin (arXiv 2101.08600) names the (10,4) case as one that "would improve the biggest known gap between degree and block sensitivity". The C-vs-deg gap is already essentially quadratic (deg^{2−o(1)}, Balodis et al. 2021), so that one is not affected. (Critic: changed from "quadratic" for precision.)
- **Not record-chasing at the threshold.** A single finite certificate settles a 30-year-old explicit barrier, with an exact checker. By contrast, sub-threshold records such as (23,7) or (28,8), and isolated finite impossibilities, are record-chasing and should not be pursued for their own sake.
- **Honest odds: low.**
  - The pattern B_2 = 3 < 3.10, B_3 = 6 = 6.00 and B_4 = 9 < 9.60 suggests Kushilevitz may be a local optimum.
  - At d=5 the target n=14 equals the best upper bound.
  - Heavy 2026 search by several groups has produced no witness.
  - At d ≥ 7 the upper bounds leave room (24 vs 28 at d=7; 37 vs 46 at d=9), so a construction is not ruled out.

## Full vs partial

- **Full resolution of this target:** an explicit Boolean f with s(f) > deg(f)^{log_3 6}, with these receipts:
  - the truth table or polynomial;
  - an exact Möbius-transform degree check;
  - a Booleanity check;
  - a full-sensitivity check;
  - the strict threshold n > d^{log_3 6}, equivalently log n · log 3 > log d · log 6, checked with certified interval arithmetic and not with floats. When d = 3^k, d^{log_3 6} = 6^k exactly, so the check is the integer comparison n > 6^k. This matters at d = 9, where 9^{log_3 6} = 36 exactly.
  - For FrontierMath credit, additionally n ≤ 100.

  This raises the lower bound on C37 and solves the FM problem. Determining C37 exactly is out of scope; the upper bound 2 is untouched.
- **Partial (citable, lower value):**
  1. A complete nonexistence proof at (14,5), giving B_5 = 13 and closing d=5. This would be a comment-level entry like Kos2026.
  2. Nonexistence at (19,6)/(20,6), giving B_6 = 18.
  3. Exhaustive negatives for a stated symmetry class or a weighted-gadget class. This is a search-space note only.
  4. Lean formalization of any of the above.

  None of these counts as solving the target, and none should be labeled as such.

## Attacks

1. **Weighted-gadget outer search (generalizes R2026).**
   - *Setup.* Gadget library (weight w = degree, s = full sensitivity at 0): bit (1,1), NAE₃ (2,3), K (3,6), a (4,9) witness, the (5,13) witness and NAE∘K (6,18). Search for an outer Boolean g on m inputs with g(0)=0, g(e_i)=1, and every monomial of weighted degree ≤ D. The composition has deg ≤ D and full sensitivity Σ s_i.
   - *Targets.* D=6: 19; D=7: 24; D=8: 30; D=9: 37; D=10: 43.
   - *Pitfall.* If all weights are equal, the problem reduces to unweighted B_D. For example, K∘K plus one bit at D=9 is equivalent to the impossible (7,3), so only mixed-weight multisets that use slack can win.
   - *Cheap first test (about 30 min).* Build a CP-SAT/ILP over the 2^m truth table of g, with Möbius coefficients forced to 0 on overweight monomials. Reproduce (22,7) with weights (3,3,2,2,1,1,1,1) and (13,5). Then sweep all weight multisets with Σ s ≥ target for D = 6..9 and m ≤ 10.
   - *Kill criterion.* All multisets UNSAT. Record the route as closed for m ≤ 10.
   - *Crowding.* Low; rexmhall09 reports one hand-built instance only.
2. **High-symmetry orbit ILP at d = 7..9, with lazy Booleanity constraints.** This is the candidate's attack, moved off the crowded d=5 rung.
   - *Groups.* M24, PSL(2,23) and PGL(2,23) on 24 points (d=7, target 24); PSL/PGL(2,29) on 30 points (d=8, target 30); groups on 37 or 38 points such as AGL(1,37) subgroups and PSL(2,37) (d=9, target 37).
   - *Method.* Unknowns are f-values on orbits of sets of size ≤ d; the degree bound comes from Möbius inversion. Booleanity on larger orbits is added lazily: solve, check the full table, add the violated orbit constraints, repeat.
   - *Cheap first test (minutes).* M24 at d=7 has only about 10 orbits on sets of size ≤ 7, so about 8 free bits once f(0)=0 and f(e_i)=1 are fixed. Exhaust them and verify on all M24 orbits. Then run PSL(2,23).
   - *Kill criterion.* UNSAT across the listed groups. Record as a search note, not a result.
   - *Prior data point [P].* No PSL(2,13)-invariant (14,5) function exists (52 orbits, 12 free values, exhaustive). This needs independent re-run before citing.
3. **Forced-structure case split at (14,5).** Decisive either way, but crowded.
   - *Inputs, to be re-derived independently, not trusted.*
     - The rajveersinh level analysis: at most 7 zero-pairs, i.e. f(e_i+e_j) = 0 for at most 7 pairs.
     - The exusiaiwei Terwilliger/SOS certificate that B_5 ≤ 14.
   - *Method.* Complementary slackness at n=14 should pin the level counts. The weight-2 layer is then a "zero-pair graph" with ≤ 7 edges: about 291 isomorphism classes (the OEIS A000664 partial sums 1+1+2+5+11+26+68+177; recompute this). Solve each class with CP-SAT/ILP, breaking the remaining stabilizer symmetry.
   - *Cheap first test (1 hour).* Re-derive the ≤ 7 zero-pair bound with an exact LP, enumerate the classes, and time the two largest-stabilizer subproblems (empty graph, single edge).
   - *Outcome.* A (14,5) witness, which is a full result, or a complete UNSAT split with DRAT/VIPR certificates, which is partial (B_5 = 13).
   - *Crowding.* High: queelius, rajveersinh and kyleglsn22 are near this. Pursue only if attacks 1 and 2 die, and check their latest commits first.

## Limits of this search

- **Blocked hosts.**
  - `epoch.ai` and `arxiv.org` were unreachable by WebFetch (ENOTFOUND). Per the session rule, no further new hosts were tried.
  - The Epoch statement is second-hand: quoted in the rajveersinh README plus search snippets. The live Epoch status, the FM verifier code and any Epoch "solved" banner were not seen directly.
  - arXiv full-text and listing search ran only through WebSearch.
- **Not checked:**
  - OpenAlex, Semantic Scholar and Google Scholar forward citations of HKP 2011 and NW 1995 (not run directly; WebSearch only);
  - Zenodo/DataCite search (WebSearch only; the queelius DOI was found indirectly);
  - Palomar registry (exusiaiwei is packaged there; not opened);
  - the Omega Institute tracker, Principia Math and hexagonmath;
  - Left to Solve and lefttosolve2/open-math-agents;
  - the proofatlas.ai collaboration page (pointer only);
  - the formal-conjectures issue #9099 body (title only);
  - Math StackExchange (no query run).
- **Partial reads.**
  - The kyleglsn22 lab issue and PR bodies were seen only as snippets. Chunks 1–3, 10, 11 and 15 are unknown, so a witness posted there after 29 Nov would have been missed.
  - The GitHub repositories were read at `main` HEAD without pinning commits.
  - Raw files were read through a summarizing fetch model, so "quoted" lines are as returned by that tool and should be re-grepped before citation.
- **Unverified details:** the HKP example number; the teorth page commit; the claim B_5 ≥ 13 (witness file not inspected); the unrefereed Lean upper bounds.
  - Critic update. The HKP example number is now backed by the teorth citation [R], but the PDF is still unread. The teorth page bytes read at 01:09 ET have sha256 `797cb67f6301b71f079897d2302e68facff525025013026b9bf8c013bc05bd52`. The refuter reports the latest teorth commit on `constants/37a.md` as 2c83d29 (29 Nov 2026, a typo fix). B_5 ≥ 13 was checked by the refuter's own Möbius transform (unreviewed). The Lean upper bounds remain unrefereed.
- **Bound on novelty.** "Open" here means that no resolution was found in the venues above as of 2026-12-07. Re-run rows 1, 10, 11 and 18 and the blocked venues immediately before any claim. This target was raced by several AI groups in November 2026.

## Refuter check (2026-12-07)

An independent refuter agent tried to refute eligibility on three grounds: already solved, misstated, or trivial. It returned **foundPriorResolution: false**. The verdict stays **eligible**.

- **Still open.**
  - teorth `constants/37a.md` has 14 commits. The last is 2c83d29 (29 Nov 2026, a typo fix). The only research changes are comment-only: 275ab5e (Koshta) and 4437d2b (rexmhall09).
  - teorth PRs and issues for "37" and "sensitivity" turn up only #283 and #415 (comment-only) and #352 (unrelated). None is open.
  - formal-conjectures issue #9099 (opened 2 Dec 2026) is open and only restates the bounds.
  - In the Epoch search index the problem shows as "Unsolved", tagged Construction-Finite, Improved Bound and **Solid result**. The page itself was unreachable [S].
  - The separation table of Aaronson–Ben-David–Kothari–Rao–Tal (arXiv 2010.12629) still gives 1.63 for s vs deg [S].
- **New repositories the screen had not listed.** None of them has a witness above the threshold:
  - serhattunaatalay1/boolean-block-sensitivity-bounds: an upper bound only;
  - Scra1208/deg3-isolation-cert-n8: degree 3 only;
  - istepanovs/deg_sens_gap: a 2014 search with no stated results;
  - OEIS A397074–A397076 (Towell 2026): census counts only.
- **Independent computation (refuter, unreviewed).** The refuter parsed `exusiaiwei/degree-sensitivity-lean` `DegreeSensitivity/Witnesses.lean` (`deg5Sens13Fun`) and computed the exact real Möbius transform over 13 variables. The result is degree 5, f(0)=0 and sensitivity 13 at 0. So B_5 ≥ 13 holds, and the d=5 gap is 13 (known) against 14 (needed).
- **Statement caveats from the refuter, adopted here.**
  - (a) Drop rajveersinh's d=5 status (N(5)=10), which is stale.
  - (b) The "Amano 2010 Thm 3" priority for B_4 = 9 is unverified and may cover only a restricted class.
  - (c) HKP Example 5.4 is now supported second-hand, and the teorth page also cites it [R, critic].
  - (d) The FrontierMath version is strictly stronger than C37 > log_3 6, because n ≤ 100 forces d ≤ 16. The screen already states this.
  - (e) The Epoch status is search-index only.
- **Refuter limits.** epoch.ai, proofatlas.ai, teorth.github.io, arXiv and pdxscholar were unreachable, and the shared WebSearch budget ran out partway through.

## Completeness-critic notes (2026-12-07, about 01:10 ET)

- **Forward citations were not searched.** Neither this screen nor the refuter queried a citation graph (Google Scholar, OpenAlex or Semantic Scholar) for HKP 2011, Nisan–Wigderson 1995 or Proskurin 2021. Every "cited by" check here is a keyword WebSearch stand-in. The GitHub repository search by the refuter is the closest substitute and found four repositories the screen missed. Treat "open" as bounded by this gap.
- **Statement exactness.** The teorth definition is verbatim [R]. The Epoch statement is second-hand: it is quoted from a README plus snippets. The working-form equivalence and the composition lift are sound, and the refuter agrees.
- **Significance.** It is argued from evidence: Tao's curated list [R], the Epoch "Solid result" tier [S, refuter], the ABKRT separation table [S], and Proskurin's remark [S]. The odds paragraph is a judgement, not evidence.
- **Still open before any claim.**
  - Re-run the blocked venues: the Epoch page, Palomar, proofatlas.ai, Omega, Principia and Zenodo.
  - Re-check the kyleglsn22 lab chunks that were not seen.
  - Verify the Amano attribution, or remove it.
