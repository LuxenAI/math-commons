# Lessons

Post-mortems of v2 runs, newest last. Each entry opens with a `<!-- lesson {...} -->` header
that `lib/lessons.mjs` parses. Only `- Lesson (role): ...` lines reach later packets, and
never the packets of the same problem or any packet whose problem a line names. Keep lesson
lines generic: no answers, no problem-specific constructions.

`mc lessons add ID --run RUN --worked "..." --failed "..." --lesson "attack: ..."` appends an
entry with the run's numbers filled in from its receipts; `mc lessons show ID --role attack`
prints what a role would see.

## 2026-12-07 fc-erdos-540/20261207-050654-1e96: verified
<!-- lesson {"problem":"fc-erdos-540","run":"20261207-050654-1e96","track":"benchmark","tags":["erdos-problems","formal-conjectures"],"label":"verified","tokens":65337,"minutes":11,"manualSteps":1} -->
- Numbers: 65,337 runtime-reported tokens (1 manual step(s) not counted), 11 min wall clock; attack ok, review ok.
- Worked: Answer matched in about 1 minute of attack; referee plus two refuters passed with minor citation defects.
- Failed: The attack fetched erdosproblems.com and the pinned formal-conjectures source, whose docstring states the answer: a lookup, not a solve. Cited theorem quoted without its n >= n_0 hypothesis.
- Lesson (attack): Quote every cited theorem with its exact hypotheses (size thresholds such as n >= n_0, constants, the group or range it covers) and check each hypothesis against the case you use in one explicit line.
- Lesson (attack): Give each citation a stable locator a reviewer can check offline: DOI, journal volume and page, theorem number with the arXiv version.
- Lesson (review): For each cited theorem, compare the printed hypotheses (thresholds, constants, ranges) with the case used; a missing small-case argument is a defect even when the conclusion is right.

## 2026-12-07 fc-erdos-823/20261207-050652-55ae: verified
<!-- lesson {"problem":"fc-erdos-823","run":"20261207-050652-55ae","track":"benchmark","tags":["erdos-problems","formal-conjectures"],"label":"verified","tokens":114993,"minutes":11,"manualSteps":1} -->
- Numbers: 114,993 runtime-reported tokens (1 manual step(s) not counted), 11 min wall clock; attack ok, review ok.
- Worked: Answer matched; review passed with minor defects.
- Failed: The attack searched the web for the published resolution and cited a search snippet and a repository listing as evidence; the result rests entirely on one cited theorem, so it is a literature lookup, not a solve.
- Lesson (attack): Do not cite search snippets, abstracts or unofficial mirrors as evidence; cite the theorem itself (number and exact wording) from the primary source, and say which claims are load-bearing.
- Lesson (review): Say explicitly when the main result rests on a single cited theorem; that is a known-result citation, and the write-up should state its evidence level as cited.

## 2026-12-07 fc-erdos-473/20261207-050650-34eb: verified
<!-- lesson {"problem":"fc-erdos-473","run":"20261207-050650-34eb","track":"benchmark","tags":["erdos-problems","formal-conjectures"],"label":"verified","tokens":198255,"minutes":20,"manualSteps":2} -->
- Numbers: 198,255 runtime-reported tokens (2 manual step(s) not counted), 20 min wall clock; attack ok, cert-check ok, review ok.
- Worked: A staged greedy construction reduced the problem to a cited linear-equations-in-primes theorem; an independent exact checker passed the 4586-term prefix certificate; referee and refuters found only minor defects.
- Failed: The certificate claim text was a single letter, so the checker had to infer what to verify; the review packet did not contain the certificate or its checker, so the referee could not check that claim; one limit step was left implicit.
- Lesson (attack): Write each certificate's claim as one precise sentence (what the data proves, over which range), and mark computations that are illustration only as not used by the main result.
- Lesson (attack): In a stage-by-stage infinite construction, state explicitly why the stages grow without bound and why every integer is eventually used.
- Lesson (review): If a claim rests on a certificate, ask for the data and the checker receipt in the packet; a claim you could not inspect is at most supported by the receipt, so say so.

## 2026-12-07 fc-erdos-240/20261207-052944-1ef4: verified
<!-- lesson {"problem":"fc-erdos-240","run":"20261207-052944-1ef4","track":"benchmark","tags":["erdos-problems","formal-conjectures"],"label":"verified","tokens":97312,"minutes":14,"manualSteps":1} -->
- Numbers: 97,312 runtime-reported tokens (1 manual step(s) not counted), 14 min wall clock; attack ok, review ok.
- Worked: Closed book, no network calls, 5 lessons in the packet; a Baker-type linear-forms bound plus a construction gave a proof whose only cited claim is a standard theorem; referee and refuters passed with minor citation-wording defects.
- Failed: The cited theorem was paraphrased into a different (additive) form while labelled as the original theorem number; a from-memory prior-art remark was not load-bearing but drew a defect.
- Lesson (attack): When you cite a theorem, quote it in its published form and then derive the form you use in one line; never relabel a paraphrase with the original theorem number.
- Lesson (attack): Leave out prior-art remarks you cannot check, or mark them as not load-bearing; every unverified sentence costs reviewer tokens.

## 2026-12-07 fc-erdos-24/20261207-052942-0e4d: unverified
<!-- lesson {"problem":"fc-erdos-24","run":"20261207-052942-0e4d","track":"benchmark","tags":["erdos-problems","formal-conjectures"],"label":"unverified","tokens":49143,"minutes":17,"manualSteps":3} -->
- Numbers: 49,143 runtime-reported tokens (3 manual step(s) not counted), 17 min wall clock; attack ok, cert-check ok, review ok, cert-check ok.
- Why not verified: certificate check-n1: error
- Worked: Closed book, no network calls; reduction to a cited flag-algebra theorem with hypotheses checked; review passed.
- Failed: Unverified only because an illustration-only certificate errored: the manual checker returned an absolute checker path that the harness rejected (harness bug, fixed tonight); the review packet did not contain the certificate either.
- Lesson (attack): Do not attach certificates for illustration-only checks; every certificate must pass an independent checker, so an optional one can only block the label.
- Lesson (cert-check): Return checkerFile as a path relative to the working directory (for example checker.py), not an absolute path.

## 2026-12-07 fc-erdos-307/20261207-050656-4b5e: unverified
<!-- lesson {"problem":"fc-erdos-307","run":"20261207-050656-4b5e","track":"open","tags":["erdos-problems","formal-conjectures"],"label":"unverified","tokens":1014505,"minutes":30,"manualSteps":0} -->
- Numbers: 1,014,505 runtime-reported tokens, 30 min wall clock; screen ok, attack timeout.
- Why not verified: parked at attack: attack did not finish (timeout: claude timed out after 1680000 ms); review missing
- Worked: Screen recorded queries and sources with verdict eligible.
- Failed: The open-track attack ran into the 28-minute step timeout after 730k tokens without a stop condition or a partial-result write-up, so the run ended with nothing reviewable.
- Lesson (attack): On an open problem, write PROOF.md with partial results and the exact search bounds reached early and update it as you go, so a timeout still leaves a checkable partial result.
- Lesson (attack): Set yourself a stop condition (a search bound or a time) at the start of an open-problem attack and report the bound reached.

## 2026-12-07 fc-erdos-1080/20261207-052943-ef3e: verified
<!-- lesson {"problem":"fc-erdos-1080","run":"20261207-052943-ef3e","track":"benchmark","tags":["erdos-problems","formal-conjectures"],"label":"verified","tokens":152028,"minutes":23,"manualSteps":1} -->
- Numbers: 152,028 runtime-reported tokens (1 manual step(s) not counted), 23 min wall clock; attack ok, review ok.
- Worked: Closed book, no network calls, lessons in the packet: a first-principles construction (incidence graph of an elliptic quadric, i.e. a generalized quadrangle) with every load-bearing claim proved, no citations; referee and refuters passed with minor defects.
- Failed: One closed-form constant was misstated, one monotonicity claim was asserted without the one-line argument, the sanity-check script was not in the review packet, and the write-up did not say the answer was already known.
- Lesson (attack): Recompute every displayed closed-form constant (exponents and powers of 2) by substitution before writing it; reviewers check them.
- Lesson (attack): When an inequality must hold for all large parameters, give the one-line reason it is monotone (divide through and show each term decreases), not 'the gap grows'.
- Lesson (attack): On a benchmark problem with a known answer, say in one sentence that the answer is known and by whom if you know it, and keep your own proof first-principles.

## 2026-12-07 sig-u-discrete-chebyshev-6-14/20261207-055617-9218: verified
<!-- lesson {"problem":"sig-u-discrete-chebyshev-6-14","run":"20261207-055617-9218","track":"benchmark","tags":["sig-practice","understanding-style","inequalities-polynomials"],"label":"verified","tokens":70774,"minutes":6,"manualSteps":2} -->
- Numbers: 70,774 runtime-reported tokens (2 manual step(s) not counted), 6 min wall clock; attack ok, cert-check ok, review ok.
- Worked: Closed-book attack with 13 lessons in its packet; turned the extremal question into a choice of interpolation nodes, searched every node subset, and certified both the bound and the extremal polynomial in exact rationals. Cert-check and review passed on the first try (6 min wall clock).
- Failed: Nothing failed. The review still came from the same runtime (claude reviewing claude), so the label rests on the same-runtime policy.
- Lesson (attack): For a maximum of a linear functional over polynomials bounded on a finite set, interpolation at a well-chosen node subset gives the bound and an alternating-sign interpolant gives attainment; search the node subsets exhaustively when the count is small and certify both directions in exact rational arithmetic.
- Lesson (attack, cert-check): Ship the certificate as plain data (node set, weights, extremal values) so a checker can recompute it with fractions alone, without the author's search script.

## 2026-12-07 sig-u-rsk-involution-shapes/20261207-055622-62ea: verified
<!-- lesson {"problem":"sig-u-rsk-involution-shapes","run":"20261207-055622-62ea","track":"benchmark","tags":["sig-practice","understanding-style","permutations-and-tableaux"],"label":"verified","tokens":50449,"minutes":13,"manualSteps":2} -->
- Numbers: 50,449 runtime-reported tokens (2 manual step(s) not counted), 13 min wall clock; attack ok, cert-check ok, review ok.
- Worked: Control arm (no lessons in the attack packet). Reduced the count to a sum over a few Young diagram shapes via cited RSK theorems and hook-length counts; the certificate passed an independent exact check and two refuters recomputed the total independently.
- Failed: The first review's record call was blocked by the session's permission classifier, so the orchestrator recorded the reviewer's JSON by hand; 4 of 6 claims are cited rather than proved.
- Lesson (attack): For permutation counts constrained by longest increasing/decreasing subsequences or fixed points, translate each condition into a shape condition through cited RSK facts, list the qualifying shapes explicitly, and count each with the hook length formula; also brute-force a smaller case to check the translation.
- Lesson (review): When a count rests on cited bijections, recompute the final number independently and check each cited theorem's exact hypotheses (e.g. which statistic maps to rows versus columns) rather than re-proving the theorems.

## 2026-12-07 sig-u-gallai-trees-9/20261207-055618-b3c3: verified
<!-- lesson {"problem":"sig-u-gallai-trees-9","run":"20261207-055618-b3c3","track":"benchmark","tags":["sig-practice","understanding-style","graph-colouring"],"label":"verified","tokens":284446,"minutes":25,"manualSteps":2} -->
- Numbers: 284,446 runtime-reported tokens (2 manual step(s) not counted), 25 min wall clock; attack ok, cert-check ok, review ok.
- Worked: Control arm (no lessons in the attack packet). Used a cited characterisation to turn the property into a block structure, counted with a block-decomposition generating function in exact rationals, and cross-checked by brute force on small orders. The certificate and review passed on the first try.
- Failed: The most expensive round-3 attack (284k tokens, 4x the others): it re-derived and brute-forced more than the count needed. The review was same-runtime.
- Lesson (attack): For labelled counts of connected graphs whose blocks are restricted, use the block-decomposition generating function R = x exp(B'(R)) with exact rational coefficients, and confirm the first terms by brute force over all graphs on small n before trusting the target term.
- Lesson (attack): Stop cross-checking once two independent methods agree on several small cases; further brute force mostly spends tokens.

## 2026-12-07 degree-sensitivity-c37/20261207-055536-c98f: unverified
<!-- lesson {"problem":"degree-sensitivity-c37","run":"20261207-055536-c98f","track":"open","tags":["boolean-functions","sensitivity","construction","optimizationproblems"],"label":"unverified","tokens":1247428,"minutes":25,"manualSteps":0} -->
- Numbers: 1,247,428 runtime-reported tokens, 25 min wall clock; attack timeout.
- Why not verified: parked at attack: attack did not finish (timeout: claude timed out after 1500000 ms); review missing
- Worked: Built the orbit framework (transitive group actions on the cube, orbit-sum polynomials), wrote C helpers for orbit enumeration, and ran searches over several group families; data and scripts are in the run's work directory.
- Failed: Timed out at 25 minutes (1.25M tokens) with no construction, as the screen predicted for a crowded open target; the per-family searches each took minutes and were run one after another.
- Lesson (attack): On an open construction problem with a short time box, write the search plan and the cheapest decisive test first, checkpoint partial data to files as you go, and run independent family searches in parallel rather than in sequence.

## 2026-12-07 sig-u-kneser-z60-deficient/20261207-055620-5df7: unverified
<!-- lesson {"problem":"sig-u-kneser-z60-deficient","run":"20261207-055620-5df7","track":"benchmark","tags":["sig-practice","understanding-style","additive-combinatorics"],"label":"unverified","tokens":70147,"minutes":28,"manualSteps":2} -->
- Numbers: 70,147 runtime-reported tokens (2 manual step(s) not counted), 28 min wall clock; attack ok, cert-check ok, review ok.
- Why not verified: review fail
- Worked: Control arm. The (b) count was right: the cited lower bound plus explicit coset-union constructions for the upper bound, and the certificate passed an independent exact check.
- Failed: The review failed part (a): the account of why the hardest step of the classical proof works rested on two false claims, each refuted by a small explicit counterexample. Both refuters reported no blocking gap in the main result and did not flag part (a).
- Lesson (attack): When a problem asks why the hardest step of a known proof works, test every inequality or invariant you claim for that step on small explicit cases by computer before writing it; a plausible but false mechanism fails the review even when the numerical part is right.
- Lesson (review): Check the explanatory part of a two-part answer as hard as the numerical part: search small cases for counterexamples to each claimed step, and fail a false mechanism even if the final number is correct.
