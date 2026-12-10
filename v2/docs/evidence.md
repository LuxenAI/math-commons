# Which claims did the machine check?

A benchmark commitment checks the submitted answer. A certificate checker tests a
specific claim about data. Lean checks the formal statement. A reviewer must still
decide whether those claims imply the result and whether the formal and informal
statements agree. The v2 label alone does not establish priority or independent
acceptance on the shared research ledger.

## What did the review settle?

Open-track reviewers return `scope` alongside `verdict`. Use `full` for the exact question, `partial` for a narrower result, and `undetermined` for an unresolved implication. A correct restricted theorem can receive a passing review and still leave the run unverified. A full pass also needs an eligible screen bound to the statement, a nonempty proof and a proved or computed claim. Benchmark answers keep their original schema. Manual reviewers use the same rule as CLI reviewers.

## A minimal attack record

When a proof depends on computation, mark the claim `computed`. Start its
`evidence` field with `cert:<name>` followed by a space and an explanation. Put
the data in the working directory. Here is the relevant part of an attack answer.

```json
{
  "claims": [
    { "id": "C2", "status": "computed", "statement": "All 36 pairs have distinct sums.", "evidence": "cert:pairs Enumerate the unordered pairs." }
  ],
  "certificates": [
    { "name": "pairs", "dataFile": "cert/pairs.json", "claim": "The nine given integers have 36 distinct pair sums.", "format": "JSON array of nine integers. Use distinct indices i < j." }
  ]
}
```

Use unique names of up to 40 ASCII letters, digits, underscores or hyphens,
starting with a letter or digit. Names differing only by case collide. Match
the spelling in the evidence exactly. Multiple claims can reference the same
certificate. The checker receives every linked statement with the data format.
Place illustrative computations outside the claims table when the proof does
not rely on them. A pure proof or an answer that needs no computation can use
an empty certificate list.

## What blocks verification

- A computed claim lacks a matching certificate, a declaration lacks a claim,
  or the data file is missing, a link, a directory or outside the work tree.
- The submitted answer, the data or the checker changes between stages.
- A declared certificate lacks a passing receipt, or its author, claim or
  hashes disagree with the receipt. An unrecognized extra receipt also blocks
  the label.

A failed checker normally stops later paid checks and review. The run records
the failure and marks later checks skipped. A missing file or a failed checker
does not by itself disprove the mathematical statement. Inspect the claim
and the checker before drawing that conclusion.

## Historical runs

`node bin/mc.mjs metrics --json` reports `verifiedEvidence` for each track, tag
and the overall set, plus `evidence` for each run. Only verified runs enter these
coverage counts. `certificates` requires at least one declaration and matching
positive receipts for all declarations. `either` is the union of that set and
runs with a passing Lean gate. `answerOnly` means a matching commitment without
certificates or a passing Lean gate. This count concerns machine checks only.
An answer-only run may have a strong written proof and review.

The [December 7 run](../runs/overnight-2026-12-07/SUMMARY.md) illustrates the
difference. Of eight verified benchmarks, four had passing certificate receipts
and four had only the answer commitment as a machine check. None passed Lean.
The metrics read stored receipts without rerunning checkers or changing old
labels. Older submissions may lack explicit claim links or file paths. Their
receipt counts cannot establish that every computation was covered.

Run `node --test test/evidence.test.mjs` from the v2 directory for corruption,
omission, collision, early-stop and positive controls. These tests use local
fixtures and require no model credentials.
