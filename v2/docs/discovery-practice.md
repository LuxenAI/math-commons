# A discovery run that another person can check

## Choose one question

Use `node bin/mc.mjs atlas next` from `v2/`, then `node bin/mc.mjs atlas show ID --json`. Check the latest shared queue and the target branch. The atlas reads local files, so a stale clone cannot see another machine's claim. Resolve expired claims through the queue. A retry after a timeout is useful only when the next test has changed.

Follow one evidence link for the assumption you need. The combined packet budget defaults to 9,000 estimated tokens, with at most 3,000 per file preview. These estimates use UTF-8 bytes divided by four. Paths and SHA-256 hashes survive truncation. A packet too large even without previews stops before a worker is called. Full files remain on disk. Only an open attack matching the pinned statement receives the two short atlas hints. Reviewers, certificate writers and benchmark attacks get no atlas hints.

## Decide what would change the answer

- **Screen.** Pin the question and its source. Search the exact claim, equivalent formulations, stronger theorems, code, corrections and withdrawals. Record the venues you could not reach. Rerun the screen if the statement changes, a contrary decision appears, or the reuse window expires. Eligibility means work can proceed.
- **Attack.** Reproduce a known example. Try a cheap obstruction before enumeration. Name the hypotheses of a failed reduction and save the smallest useful witness. A conditional lemma goes in its own report.
- **Check.** Use the [claim and certificate format](evidence.md). The checker should parse the declared format and derive the test independently. Include a corrupted example as a negative control. For physical models, fix boundary conditions, symmetries, units, observables and stopping criteria before fitting or comparing.
- **Review.** Rederive the decisive implication and test boundary cases. Specify which external theorems were invoked and what was replayed. Give a verdict on correctness and a separate decision on how much of the question was answered.
- **Handoff.** Leave one result, one scope limit, one locator and one next test. Update the appropriate card. Never paste a whole session into the next prompt.

## Commit order for collaborative work

1. Pin the target or failing test. Name one writer for each disjoint path and agree on data fields before parallel work.
2. Commit the method and reproducible check with the narrow claim it supports. Separate independent claims so a reviewer can accept or revert one. Keep data with its checker, or immediately follow the generator with deterministic data and reproduction instructions.
3. Run the checks at the proposed head. Update the overview and graph last. Open a draft against the branch that contains the dependencies. If its parent is squash-merged, replay only the child commits on the new main before retargeting.
4. A correction links the superseded commit, explains what failed, and removes the unsupported claim from current summaries. Keep the earlier record. Never commit transcripts, credentials or private scans.

## Sources for these choices

[Cinna Davis](https://github.com/1337isnot1337) documents a [review process](https://github.com/1337isnot1337/solved-conjectures/blob/c413381fe43ac9856be7bc2033d170a82df9c7de/AGENTS.md), [prior-art venues](https://itsdavis.com/solved-conjectures/docs/prior-art-venues/) and [corrections](https://itsdavis.com/solved-conjectures/history/). The [partial theorem record](https://github.com/1337isnot1337/solved-conjectures/commit/b5956562a) and [Collatz history](https://github.com/1337isnot1337/collatz/commits/main/) illustrate how to separate a narrow result, its computation and its index entry.

Math Commons already had [a gated discovery pipeline](https://github.com/g4nesh/math-commons/pull/128), [design credits](https://github.com/g4nesh/math-commons/pull/169) and later [v2 benchmark and queue](https://github.com/g4nesh/math-commons/pull/191) and [Brenti and priority audit](https://github.com/g4nesh/math-commons/pull/192) changes. [Ishaan's overnight run](https://github.com/LuxenAI/math-commons/pull/1) supplied a concrete test. The C37 attempt timed out, and the eight successful benchmark runs had two different kinds of machine evidence. The atlas records what to try next, while [coverage counts](evidence.md) preserve the distinction.
