Status: unverified, computer-assisted, same operator, no Lean, not reviewed by a different GitHub owner.

# Certifier return value (order10plus)

The certifier agent's structured return value, persisted verbatim by the operator (the agent wrote README.md itself; this file only records what it reported back to the workflow). Second certifier session, resumed after a container restart at about 23:50 UTC on 2026-12-15.

| r | theta | outcome |
|---|---|---|
| 7 | 11 | certified |
| 8 | 13 | certified |
| 9 | 15 | certified |
| 10 | 17 | certified |
| 11 | 19 | certified |
| 12 | 22 | certified |
| 13 | 24 | certified |
| 14 | 26 | certified |
| 15 | 0 | not-attempted |

## r = 7, theta = 11: certified

Validation chain, re-run in full in the resumed session and reproduced the certificates byte for byte. theta=11 is the threshold: theta' 8-10 are rejected by exact W_7(x)<0 at the top stage, and an audit recomputes each witness by a third route. (A): 6 items, 27 Wronskians, 347 Bernstein leaves, 0 splits; second route check_chain.check_ect verified. (C_ae): 15 items, 422 cells, all primary and secondary H>0, no zero or negative values; Bareiss replay matches. S2: 385 values >0, margin to n<=19 >0. S1: 77 values >0.

Files: `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/threshold_r7.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/ect_r7_t11.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/cae_r7_t11.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/s1s2_r7_t11.json`

## r = 8, theta = 13: certified

Validation chain, re-run in full and byte-identical. theta' 9-12 are rejected exactly. (A): 7 items, 35 W, 532 leaves, verified by the second route. (C_ae): 21 items, 1,422 cells, all H>0 at both points; replay matches. S2: 624 values >0 (margin to n<=21). S1: 104 values >0.

Files: `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/threshold_r8.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/ect_r8_t13.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/cae_r8_t13.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/s1s2_r8_t13.json`

## r = 9, theta = 15: certified

Validation chain, re-run in full and byte-identical. theta' 10-14 are rejected exactly. (A): 8 items, 44 W, 772 leaves, verified by the second route. (C_ae): 28 items, 4,853 cells, all H>0; replay matches. S2: 945 values >0 (margin to n<=23). S1: 135 values >0. The negative controls (6,7), (7,10), (8,12) and ECT(5,6) are rejected at exact points 57/32, 9/4, 165/64 and 95/64. The synthetic gate and replay controls are also rejected (14/14).

Files: `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/threshold_r9.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/ect_r9_t15.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/cae_r9_t15.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/s1s2_r9_t15.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/controls.json`

## r = 10, theta = 17: certified

theta' 11-16 are rejected exactly. ../order7plus/check_chain.py --ect-only re-verified the ECT items of order7plus chain_m10_a17_leafc.json (9/9, ALL ECT ITEMS VERIFIED). Our own ECT certificate (9 items, 54 W, 1,074 leaves) has the same degrees and split codes and passes the second route. (C_ae): 36 items, 16,786 cells, all H>0 at both points; replay matches. S2: 1,360 values >0 (margin to n<=25). S1: 170 values >0. Re-run in full and byte-identical.

Files: `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/threshold_r10.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/ect_r10_t17.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/cae_r10_t17.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/s1s2_r10_t17.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/logs/r10_check_chain_ect_order7plus_cert.log`

## r = 11, theta = 19: certified

theta' 12-18 are rejected exactly. (A): 10 items, 65 W, 1,446 leaves; only one split anywhere (W_11 of ECT(11,19) on [3,4], at 7/2); second route verified. (C_ae): 45 items, 58,775 cells, all H>0 at both points; replay matches. S2: 1,881 values >0 (margin to n<=27). S1: 209 values >0. Re-run in full and byte-identical.

Files: `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/threshold_r11.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/ect_r11_t19.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/cae_r11_t19.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/s1s2_r11_t19.json`

## r = 12, theta = 22: certified

The theta=2r-3 pattern breaks here: theta' 13-21 are rejected exactly, e.g. ECT(12,21) fails with W_12(255/64)<0. (A): 11 items, 77 W, 1,969 leaves; second route verified. (C_ae): 55 items, 208,000 cells, all H>0 at both points. The replay was in flight at the restart and its log was incomplete; it was re-run in full this session (291 s, ALL ITEMS REPLAYED). Threshold, ECT, gate and S1/S2 were re-run this session and are byte-identical. S2: 2,772 values >0 (margin to n<=30). S1: 264 values >0.

Files: `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/threshold_r12.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/ect_r12_t22.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/cae_r12_t22.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/s1s2_r12_t22.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/logs/cae_replay_r12_t22.log`

## r = 13, theta = 24: certified

theta' 14-23 are rejected exactly. (A): 12 items, 90 W, 2,512 leaves; second route verified (first session, 501 s). (C_ae): 66 items, 742,887 cells, all H>0 at both points. The first-session replay log is complete: the current cae_replay.py replayed all 66/66 items. It was not re-run, to save 37 min; the certificate is unchanged. Threshold, ECT and S1/S2 were re-run this session and are byte-identical. The gate was not re-run; the replay reproduces every digest line. S2: 3,588 values >0 (margin to n<=32). S1: 312 values >0.

Files: `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/threshold_r13.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/ect_r13_t24.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/cae_r13_t24.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/s1s2_r13_t24.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/logs/cae_replay_r13_t24.log`

## r = 14, theta = 26: certified

theta' 15-25 are rejected exactly. (A): 13 items, 104 W, 3,146 leaves; second route verified. (C_ae): 78 items, 2,674,426 cells. The gate used primary points only (--no-secondary): every primary H>0, with no zero or negative value. The replay ran in 2 balanced parts that together cover all 78 items. Secondary sanity points were not computed for r=14. Threshold, ECT and S1/S2 were re-run this session and are byte-identical. S2: 4,550 values >0 (margin to n<=34). S1: 364 values >0. The r=14 chain cost about 103 min on one core.

Files: `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/threshold_r14.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/ect_r14_t26.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/cae_r14_t26.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/certs/s1s2_r14_t26.json`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/logs/cae_replay_r14_t26_part0of2.log`, `/home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/logs/cae_replay_r14_t26_part1of2.log`

## r = 15, theta = 0: not-attempted

theta was not determined; 0 is a placeholder. The r=14 top-stage rejection witnesses show only theta(15) >= 26. Not attempted because: (C_ae) has 9,694,830 cells, 7,020,404 of them needing 14x14 determinants. Estimated cost: gate about 1 h, independent Bareiss replay about 5.7 h, ECT second route about 35 min; about 7.5 h for the chain. This exceeds the 1 h limit for a further order and the 2 h per-step limit, and the about 4 h total compute budget is used up (about 4.1 h of process time over both sessions).

## Details

I resumed the certifier after the container restart (same operator, second session). All finite inputs of GLUING-AE Theorem 7.3 are certified for (r, theta) = (10,17), (11,19), (12,22), (13,24), (14,26). Validation on (7,11), (8,13) and (9,15) passes, and the ECT step rejects the negative controls (6,7), (7,10) and (8,12) at exact points.

What I found and did after the restart:
- **Status of the surviving files.** Every certificate up to r=14 was complete. The only incomplete second-route log was the r=12 (C_ae) replay, killed about 2 min in. I re-ran it in full: 291 s, all 55 items replayed. The r=13 replay log was already complete: 66/66 items, produced by the current cae_replay.py (identified by its final-line format). I kept it rather than spend 37 min re-running it.
- **Code review.** I read every script in full and checked it against GLUING-AE Lemma 3.3/3.4 and Corollary 5.1 (cells, the n0 = 2..mu-1 range, the two-sided derivative columns, b >= mu+1) and against ADDENDUM sections 4.1/4.2 (S1 staircase points, S2 range).
- **Validation re-run.** I re-ran the full pipeline for r = 7..11, the negative controls and the order7plus check_chain.py --ect-only step on chain_m10_a17_leafc.json (9/9 ECT items). Every certificate came out byte-identical to the operator's snapshot commit 7114c65.
- **Determinism, r = 12..14.** Threshold and S1/S2 re-runs (in place), chain_ect.py (to scratch, compared with cmp) and the r=12 gate (to scratch, cmp) all reproduced the certificates byte for byte. The r=13 and r=14 gates were not re-run; their content is reproduced line by line by the independent replays.
- **New audit_certs.py.** It checks that each certificate is complete, in canonical JSON and free of timing fields. It recomputes every theta-rejection witness with check_chain.py's own primitives (a third route) and every S2 value from the explicit Eulerian formula with Fraction elimination (a third route). It also checks that Bareiss equals Laplace on all pieces of ECT(7,11) and ECT(8,13). Result: ALL CERTIFICATES COMPLETE AND CONSISTENT for r = 7..14.

Results:
- **Thresholds:** theta(7..14) = 11, 13, 15, 17, 19, 22, 24, 26. Every smaller theta' is rejected by an exact negative Wronskian value at the top stage, with x in [141/64, 299/64].
- **(C_ae):** no zero and no negative H at any cell for any r, so no input failure was found.
- **S2:** all values are > 0, with a margin to n <= theta+8.
- **S1:** cross-check only; all values > 0.
- **Secondary points:** computed for r <= 13 only.

I finished README.md (no placeholders): results, methods, the audit, validation and determinism, per-r dependencies, costs, what was not done (r >= 15 is estimated at about 7.5 h; secondary points at r=14; the runs not repeated after the restart; lost runs), the status boundary (unverified, same operator, no Lean, no review by a different GitHub owner) and provenance. run_all.sh now has an audit step and ends by checking the certificates and code against SHA256SUMS. SHA256SUMS covers 105 files (code, certificates, logs, README), and sha256sum -c passes. The repository .gitignore excludes *.log, so committing logs/ needs git add -f (noted in the README).

Compute: about 17 min of process time in this session, about 4.1 h over both sessions, at most 2 processes at a time. Nothing outside order10plus/ was written, and nothing was committed or pushed. No processes of mine are left running; the operator's census is untouched.

Main files are under /home/user/math-commons/v2/research/brenti-2026-12-15/order10plus/: README.md, run_all.sh, SHA256SUMS, audit_certs.py, certs/summary.json and logs/audit_certs.log.
