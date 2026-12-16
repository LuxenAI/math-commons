# Completeness critic on MANUSCRIPT.md sha256 1c03926209b3... (workflow wf_941bce6b-750)

Verbatim structured return of the completeness critic. Same operator.

## ready_for_external_review

False

## missing

```json
[
 "No immutable artifact commit exists yet. MANUSCRIPT.md and 13 of the 55 files pinned in \u00a78 are untracked in git: CITATIONS.md; checker-c/{kcheck.c, build.sh, run_all.sh, run_all_out.txt, full_xcheck_m5.sh, full_xcheck_m5_out.txt, README.md, manifest.json}; and manuscript-aux/{aux_checks.py, aux_checks_out.txt, rerun.sh, rerun_out.txt}. checker-c/.gitignore and all of referee2/round1/ are also untracked. The operator must commit them and record the commit SHA, because the review procedure requires immutable artifact commits.",
 "The review record is not persisted. No file holds referee2's pass verdict (sha 1c03\u2026, defects D1\u2013D5, status boundary): referee2/round1/ contains only scripts and logs. The earlier referee report whose defects D1\u2013D6 \u00a70.3 answers is also absent from the repository; I searched v2/research, v2/runs and v2/results.",
 "../README.md (order5) is stale relative to the manuscript. It says the manuscript 'is being written'. It names referee/ref_cert.py as the third implementation, whereas the manuscript's third checker is checker-c. It says Theorem G 'gives K_{5,7}>=0 independently', and it describes the L4 check as 'p<=2000 \u2026 4,962,792 minors', although the 4,962,792 minors cover p<=60 and p in {595, 600, 1000}. It should point to MANUSCRIPT.md and its sha256.",
 "Hash decision. Referee2's pass binds sha 1c03926209b3\u2026. Applying the D2 and D3 repairs changes the hash, so the diff would need a fresh check. The alternative is to submit at 1c03\u2026 with D1\u2013D5 listed as known errata.",
 "L4-TN, the only load-bearing external theorem, is still pinned only through secondary sources. No primary text was read, no page numbers were found, and the de Boor 1976 theorem number is unconfirmed. The L4 snippet texts (Karlin via arXiv:1212.2777, Floater Thm 2) are quoted in CITATIONS.md but not archived in literature/sources/snippets.md. Closing this needs access to iumj.indiana.edu, uio.no or ams.org, or a self-contained knot-insertion appendix.",
 "Primary statement not read. Brenti's Conjecture 2.12 is known only from snippets, and whether Conjecture 6.10 comes from JCTA 1995 or the 1996 Kluwer chapter is unresolved. Mao's Thm 1.1 and Remark 1.2 are also snippet-only. This affects attribution only.",
 "Missing attributions. Lemma T: Aissen\u2013Schoenberg\u2013Whitney 1952 and Edrei 1953 are not cited, and the lemma is still called 'new \u2026 not reviewed'. Brenti 1994 is cited 'from memory, not checked'. C3: Mao Thm 2.5 (consecutive-minor criterion), Fekete and Gasca\u2013Pe\u00f1a are not cited, though CITATIONS.md \u00a72(g) recommends this, and Zhang [27] on initial minors is not mentioned. L2: Curry\u2013Schoenberg 1966 is not cited, also recommended by CITATIONS \u00a72(g). \u00a73.5 withdraws Schoenberg\u2013Whitney 1953 entirely as being about PF functions, but its title includes 'an application to the interpolation problem by spline curves', and CITATIONS \u00a72(b) says to keep it as the historical origin. The internal precedent, v2 monotone-3 with the same B-spline skeleton and kernel K_{3,4}, is not disclosed in the manuscript; it appears only in theory/PROOF-DRAFT.md \u00a78 and CITATIONS.md \u00a75. The 48-column result in research/brenti-eulerian/strip.md is not mentioned.",
 "Wrong command for the C4 log. \u00a77.3 row 12 lists `python3 scripts/verify_cert.py 600 m out` as the run behind referee/rerun_C4_N600.txt. That log is the JSON output of ../../../../runs/brenti-order5/20261215-073521-c4e1/checkers/contiguous-minors-N600/checker.py (sha256 8a3941c7\u2026, which matches the harness receipt). verify_cert.py is only the data generator. \u00a78 pins verify_cert.py but not checker.py.",
 "\u00a74.5 says 'the three checkers agree on leaves, leaf minors, all-zero leaves and maximum level'. certifier/check.py prints only leaves, minors and max_level. The all-zero-leaf counts 1/8/55/455 come from checker/verify.py and checker-c only.",
 "\u00a77.2(1) says L4-TN is needed 'only for n+m-1>600', but \u00a73.7 says the proof does not use C4. Within the proof as written, L4-TN is needed for every n>=a0 (p>=2). The 600 bound rests on C4, which referee2 explicitly did not review.",
 "Stale status wording: the \u00a70.2 table, \u00a73.4 Remarks and \u00a77.2(2) still call Lemma T 'unreviewed', but referee2 has since re-derived it (same operator). D3: a_0 is used both as a row index and as the kernel offset. D4: checker/manifest.json has 5 stale entries and certifier/manifest.json 1. D5: the 'separately written' independence claims cannot be checked from the files, and referee2/round1/my_kcheck.py (a fourth checker) is not cited.",
 "Process claims that cannot be checked: \u00a74.6 cites an earlier run (144 s / 67 s) whose log was replaced. Optional: the run's scripts/ident.py (C2) was not re-run, though C2 is covered by referee/ref_misc.py and referee2's my_c3.py.",
 "Independent review by a different GitHub owner has not happened. Everything so far, including referee2, the citations pass and checker-c, ran under one operator."
]
```

## hash_mismatches

```json
[
 "None in the manuscript's own tables: all 55 entries of \u00a78 and all 4 certificate hashes of \u00a74.5 match sha256sum. The only mismatches in the tree are the 6 stale manifest entries that \u00a77.2(4) already discloses, listed next.",
 "checker/manifest.json: checker/verify.py listed f03cd457\u2026, actual 0b71713d\u2026 (disclosed, \u00a77.2(4))",
 "checker/manifest.json: checker/VERIFIER.md listed b69dd242\u2026, actual 1ab2e94e\u2026 (disclosed)",
 "checker/manifest.json: checker/verify_out.txt listed 2d5811d8\u2026, actual d0ec5f46\u2026 (disclosed)",
 "checker/manifest.json: checker/explore33.py listed f2ae5c8b\u2026, actual a05f8ffe\u2026 (disclosed, not used)",
 "checker/manifest.json: checker/mutate_c7.py listed cb8c1183\u2026, actual f3291a06\u2026 (disclosed, not used)",
 "certifier/manifest.json: certifier/README.md listed 83cd5583\u2026, actual 9007d74c\u2026 (disclosed; the other 21 entries match)"
]
```

## details

Verdict: the mathematics is ready for external review, but the submission package is not. Nothing I checked blocks the proof. What blocks submission is procedural: there is no commit, no stored referee report, and the README is stale.

All paths are relative to order-kernel/ unless absolute.

**Checked: sound.**
- **Manuscript hash.** It is 1c03926209b3…, unchanged before and after my work.
- **Hashes.** All 55 §8 hashes and all 4 §4.5 certificate hashes match sha256sum. The §7.2(4) claims about stale manifests are exactly right: the listed and actual prefixes match, the other 21 certifier entries match, and every checker-c manifest entry matches.
- **Every cited path exists**, including those outside the directory:
  - the run's PROOF.md, scripts/ident.py, verify_cert.py and contiguous_minors_N600.txt;
  - Statement.lean and the bank JSON;
  - order-four.md and order-five.md;
  - theory/identity_check.py.
  The short names used in CITATIONS.md resolve as well.
- **Internal § cross-references** all resolve. The PROOF-DRAFT §§3, 4.1, 4.2, 5 and 9 and the certifier README §§3, 4 and 7 references say what the manuscript claims.
- **Target match.** Lean E (with Nat subtraction), det by Laplace expansion and Claim agree with Theorem 1 at order 5, and so does the bank statement.

**Numbers, all consistent.**
- S1: 17/17 values equal manuscript-aux/aux_checks_out.txt.
- S2: 37/37 values equal the same log.
- §4.5 table (leaves, splits, max level, minors, zero minors) and the D4 table (stats.minors = leaf minors + split-node minors) agree with manuscript-aux/rerun_out.txt.
- Every runtime quoted in §2.5, §4.6, §4.7 and §7.3 agrees with the logs.
- Derived counts all check out:
  - top counts C(D+m,m) = 3/56/330/3003;
  - zero-block counts 1/8/55/455;
  - 898,505 = Σ_m (602−m)(603−m)/2;
  - T3's 4100 = 5·Σ_{p≤40} p;
  - part C's 125,100 = Σ ceil(p/2) over the stated p.
- The checker descriptions match the code: check.py uses `--spot` 3 and imports nothing from the generator; checker-c checks the identity at every 31st leaf and cross-checks every 997th minor.

**Inconsistencies found.** These are the four wording/provenance items in `missing`:
- the C4 log was produced by the harness checker.py, not by the verify_cert.py command listed in §7.3 row 12;
- §4.5 credits 'all-zero leaves' to all three checkers, but check.py does not report them;
- §7.2(1) says L4 is needed only for n+m−1>600, contradicting §3.7;
- Lemma T is still described as 'unreviewed'.

**Re-runs.** I ran every cited computation that had not been re-run today, from a scratch copy, under nice and ulimit -v 4000000, with at most 2 of my processes at once. No repository file was modified, and git status is unchanged.
- critic/l4_check.py: 450 s, OVERALL PASS, output identical to critic/l4_check_out.txt apart from timestamps.
- checker-c/full_xcheck_m5.sh (rebuilt kcheck): 430 s, VERIFIED. All 200,121,493 minors were recomputed by GMP, and the identity holds at every leaf. Output is identical to the stored log apart from dates and wall time.
- C4 harness checker on contiguous_minors_N600.txt: 421 s, ok=true, JSON identical to referee/rerun_C4_N600.txt.
- referee/ref_misc.py: 51 s, byte-identical output.
- critic/negctl_p23.py: identical output.
- certifier/negctl.py and certifier/tamper.py: identical apart from wall times.

Together with the earlier re-runs by manuscript-aux/rerun.sh and referee2, every computation the manuscript cites has now been reproduced today, except the run's scripts/ident.py, which only re-checks C2 and is not load-bearing. Logs are in (operator scratch copy) l4_check_rerun.txt, ok/checker-c/full_xcheck_m5_out.txt, c4_rerun.txt, ref_misc_rerun.txt, negctl_rerun.txt and tamper_rerun.txt.

**Citations seen only in snippets.**
- Load-bearing: L4-TN (Karlin Ch. 10 Thm 4.1, de Boor 1976, de Boor–DeVore Thm 2, Floater Thm 2).
- Attribution only:
  - Brenti Conj. 2.12 and the provenance of Conj. 6.10;
  - Mao Thm 1.1, Remark 1.2 and Thm 2.5;
  - Andréief and Karlin Ch. 1;
  - Wang–Xu–Xu;
  - Brenti 1994 (from memory).

**Order of work before submission.** Steps 1–3 are mechanical. The rest are optional repairs; the reviewer can otherwise be handed them as a known-errata list.
1. The operator commits MANUSCRIPT.md, CITATIONS.md, checker-c/, manuscript-aux/ and referee2/, and records the SHA.
2. Persist referee2's verdict, and the earlier D1–D6 report if it is recoverable, as files.
3. Update ../README.md.
4. Either freeze at 1c03… with D1–D5 and the items above as known errata, or apply the repairs and have the diff re-checked.
5. Pin L4 from a primary text, or add a knot-insertion appendix.

