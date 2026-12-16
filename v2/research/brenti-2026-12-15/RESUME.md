# Paused 2026-12-16 at about 04:55 UTC (operator request). How to resume

Status of everything here: unverified, same operator, no Lean, not reviewed by a different GitHub owner.

## State at pause

- Orders 5, 6, 7–9 and 10–14 are written up, certified and refereed by the same operator. See `order5/README.md`, section "Orders 6 to 14".
- `order10plus/CRITIC.md` says "not ready" for external review, for editorial and provenance reasons only:
  - B1: errata for `gluing-ae/GLUING-AE.md`, keyed to `fe475b76…`, including the missing (C_ae) hypothesis in Lemma 4.4.
  - B2: errata for `order10plus/ADDENDUM.md`, keyed to `c8f5d9ef…`: referee D1–D5 and the stale §9.
  - B3: one manifest covering the review packet.
  - B4: one status phrase everywhere, and S1 marked as a required input on route W1.
- The repair workflow was stopped before it wrote any file. Its script is `brenti-order10plus-errata` (run `wf_fbfaefd2-500`). It needs no new computation.
- The strict census of H^(10,17)_2 for the original (non-a.e.) route is optional, because the a.e. route does not need it. It was paused at 14 of 36 parts (`order7plus/certs/leafc_m10_a17_P_part10-3_cells{0..12,14}of36.json`), all PASS with 0 negative minors. Parts 13 and 15–35 remain.

## Resume

- Census: `cd order7plus && setsid nohup ./run_m10_H2.sh >/dev/null 2>&1 &`. Finished parts are skipped. When all 36 exist, join them with `merge_cells.py`.
- Errata: write the four items above as new files: `gluing-ae/ERRATA.md`, `order10plus/ERRATA.md`, `order10plus/STATUS.md` and `order10plus/REVIEW-MANIFEST.sha256`. Do not edit pinned files; their hashes are hard-coded in `verify.py`, `assembly_checks.py` and `summarize.py`. Then get an independent recheck.
- Then ask a different GitHub owner to review, starting from `order5/order-kernel/MANUSCRIPT.md`.
