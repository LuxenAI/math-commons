# Review status: orders 7–9

Status: unverified candidate, computer-assisted, no Lean formalisation. Every author, checker and referee
below ran under the same operator (GitHub owner IshaanAyaan). Acceptance needs review by a different
GitHub owner. This work was not submitted through the v2 queue (no Lean gate).

| what | file and sha256 | review | result |
|---|---|---|---|
| Gluing theorem G, Corollary 5.1 | `../gluing/GLUING.md` `e14a5f2a…b3b9` | `../gluing/review2/REPORT.md` | pass (correct), 3 wording defects |
| Theorem G draft (PROOF-DRAFT §5.3) | `../order5/order-kernel/theory/PROOF-DRAFT.md` `de768012…` | `../gluing/review/REPORT.md` | pass, 6 minor defects |
| Stress test of Theorem G | — | `../gluing/stress/` | no counterexample; negative controls fail hypothesis (A) |
| Chain certificates (7,11), (8,13), (9,15) | `certs/`, `SHA256SUMS` (85 rows) | blind verifier `verify/README.md` | VERIFIED, 89 checks, 0 failures |
| Assembly, Theorems T_7, T_8, T_9 | `ADDENDUM.md` `5276a8cb83244f4e772a5365ea1f3422898aaf9e62cf92fd55dfe5244d02128b` | `referee/REPORT.md` | pass, 4 minor defects |
| Exact statement | `STATEMENT.md` | written after review (D1 repair) | not reviewed |

Certifier output as returned: `CERTIFIER-RESULT.md`. (10,17) is not certified: H^(10,17)_2 (N = 7,
3,432 cells, about 4.4e12 leaf minors) was not run, and S1/S2 were not run at r = 10.

## Known minor errata, unrepaired in ADDENDUM.md

ADDENDUM.md is left as reviewed, so the hash above still names the reviewed text.

- **D1** (missing statement file): repaired by `STATEMENT.md`.
- **D2** (§9 "Computer input"): the sentence saying only leafc route P uses floating point is wrong.
  leafc routes P and F both use a long-double filter with an error bound and an exact GMP fallback.
  The conclusion does not change: `verify/census.c --exact` and the referee's `referee/own/hcensus.c` are
  pure GMP and decide every (C) item.
- **D3** (provenance): repaired by committing the directory on branch `ishaan/brenti-2026-12-15`. The
  commit is cited in the order-5 README.
- **D4** (terminology): "admissible" in §3.4 Lemma H means a group-increasing Bernstein index tuple. It is
  unrelated to an admissible minor (b_s ≤ a_s).

Gluing review2 defects D1–D3 are wording only and are also unrepaired in GLUING.md.
