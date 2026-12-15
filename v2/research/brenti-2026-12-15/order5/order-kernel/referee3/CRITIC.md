# Completeness critic on MANUSCRIPT.md sha256 ad652fdc... (workflow wf_48a8ba6f-a44)

Verbatim structured return. Same operator.

## ready_for_external_review

True

## reviewed_hash_is_current

True

## missing

```json
[
 "The round-2 review record is not saved. referee3/round2/ has no REPORT.md or verdict file, so the 'pass' on ad652fdc (defects D1-D3) exists only in the workflow output. Ten round-2 evidence files are untracked in git: referee3/round2/fresh_SHA256SUMS, fresh_hash_check.py, fresh_hash_check_out.txt, fresh_l4_check.py, fresh_l4_check_out.txt, fresh_ms_checks.py, fresh_ms_checks_out.txt, fresh_my_kcheck_rerun.txt, fresh_rerun.sh and fresh_rerun_out.txt. They do match fresh_SHA256SUMS. The operator should save the verdict and commit these files at handoff.",
 "Referee D1 is not repaired yet. ../README.md records only 1c039262/24d0e7c. It does not record 67b1651 (sha256 5529a684...) or 50814a3 (manuscript ad652fdc..., supplement 1b01e161...). Its L4 row still says L4 is a 'cited classical theorem ... seen only in secondary sources', and it calls the appendix an 'attempt' still being refereed. The handoff note or README should name the full SHA 50814a34e1814b63d3e4de263f01da334fdc30a5 as the immutable artifact.",
 "Stale statements inside the hashed file, all understatements and none overclaiming: lines 124, 137 and 1146 (\u00a70.4, \u00a70.5, \u00a77.2(6)) say this revision, the revised supplement and referee3/ are not committed, but all of them are in 50814a3. Lines 1136 and 1325 say the reworded supplement Remarks 6.3 and 6.5(iii) have not been reviewed, but the round-2 referee has since reviewed supplement 1b01e161. The handoff note should flag these. Fixing them in the file would need a new hash.",
 "Referee D2 is open (minor). The 'Appendix L4' heading says 'Self-contained proof', but the proof itself is only in supplement/L4-PROOF.md, which \u00a78 pins.",
 "Referee D3 is open (minor). literature/primary-quotes.md gives only an elided URL ('.../arxiv/arxiv/pdf/...') for the two PDFs whose sha256 it pins (2410.09897v1, 2608.29224v1). Exact object paths and page numbers are missing, and the PDFs are not archived.",
 "Minor provenance caveat: 50814a3 is on the feature branch origin/ishaan/brenti-2026-12-15, not on main. Its commit message calls it 'errata in progress ... snapshot'. Cite the full SHA so a rebase cannot orphan the reference."
]
```

## hash_mismatches

```json
[]
```

## details

Verdict: ready to hand to a different GitHub owner, provided the handoff note records commit 50814a3 and the open minor defects. Every check the task asked for passed. Nothing was edited, committed or pushed; the only files written were three manuscript copies taken from git into the scratchpad.

Hash binding:
- sha256 of MANUSCRIPT.md is ad652fdc3ade1e36be56c47a6134b8ad6bd8ccdd2153585ae822634663cc711b, the hash the referee passed. Both round-2 hash logs (referee3/round2/hash_check_out.txt and fresh_hash_check_out.txt) record this hash, and fresh_rerun_out.txt shows it before and after its re-runs.
- The same bytes are in commit 50814a3, which is pushed to origin/ishaan/brenti-2026-12-15. supplement/L4-PROOF.md at 1b01e161... is in the same commit.
- The working tree has no tracked changes under order-kernel/. Nothing changed after the review, so no diff is needed.

§8 hashes: all 105 rows match sha256sum, with 0 missing files. The history claims check out against the git copies:
- 24d0e7c has 55 rows; 67b1651 has 93 (3 changed, 38 added, the last three being supplement/); 50814a3 has 105.
- From 67b1651 to now, only supplement/L4-PROOF.md changed, and the 12 referee3/round1 rows were added.
- referee3/round1/hash_check_out.txt has 93 OK lines.
- The round-2 SHA256SUMS and fresh_SHA256SUMS both verify.

Cited files: I extracted 165 path tokens. Every one resolves:
- bare names resolve through their stated directory (certifier/, checker/, referee2/round1/, referee3/round1/, manuscript-aux/);
- the run-directory files exist (checkers/contiguous-minors-N600/data.txt, receipts/cert-contiguous-minors-N600.json, scripts/ident.py, scripts/verify_cert.py);
- the outside files ../README.md, strip.md, ../../order6-kernel/ and ../../monotone-3/README.md exist.

Numbers:
- I recomputed with my own exact Fraction code all 17 S1 staircase values of K (§5.2), including minimum = prod M_{θ+l}(1/2) at σ=θ-1/2, and all 37 S2 values of D_m(n,k) (§5.3). All match.
- The §4.5 and §4.7 tables are consistent with each other and with the logs. For example, 1539+1529=3068 leaves and 100171918+99949575=200,121,493 leaf minors (certifier/check.py and my_kcheck). Also 3068+18=3086 nodes, 200,121,493+113,454=200,234,947 minors, and the tops are C(15,5)=3003, C(11,4)=330, C(8,3)=56 and 3.
- The Appendix and §7.3 counts match their logs: 1,074,888 checks, 282,707 checks with 52 s, 18,000 half-Z minors, and the 54 s, 154 s and 71 s run times.
- The §7.2(5) claim holds: `git diff 23387bc 50814a3` on the supplement shows only the added status paragraph and Remarks 6.3 and 6.5(iii).
- Quotations: the round-2 quote_check reports 'mismatches 4', but all four are regex false positives, spans between two separate quotations. All quoted passages match literature/primary-quotes.md.

Status line: line 1 reads 'unverified candidate, computer-assisted, no Lean formalisation, not reviewed by a different GitHub owner'. That is accurate. §7.1 and §7.2(7) say the same, and every review and checker run is labelled same-operator. The only inaccuracies are stale understatements (referee D1): the file says it is not committed and that the supplement rewording is unreviewed, but both have since happened.

Housekeeping for the handoff, none of it mathematical (see `missing`):
1. Save the round-2 verdict as a report file and commit the 10 untracked referee3/round2/fresh_* files.
2. Record 50814a34e1814b63d3e4de263f01da334fdc30a5 as the immutable artifact for ad652fdc and 1b01e161, and 67b1651 for 5529a684. Do this in ../README.md, which is stale on both the hashes and L4 status, or in the handoff note.
3. Pass referee D1-D3 to the external reviewer as known minor defects.

Main paths:
- /home/user/math-commons/v2/research/brenti-2026-12-15/order5/order-kernel/MANUSCRIPT.md
- /home/user/math-commons/v2/research/brenti-2026-12-15/order5/order-kernel/referee3/round2/
- /home/user/math-commons/v2/research/brenti-2026-12-15/order5/README.md

