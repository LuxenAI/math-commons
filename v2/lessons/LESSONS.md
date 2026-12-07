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
