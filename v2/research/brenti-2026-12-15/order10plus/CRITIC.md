not ready

# Completeness critique of the a.e. route to T_10–T_14 (`gluing-ae/` and `order10plus/`)

- **Critic.** A completeness-critic session of the same operator. It wrote none of the files reviewed and edited
  nothing except this file. It is not the review by a different GitHub owner that acceptance needs. No Lean. Nothing
  was committed or pushed.
- **Date.** 2026-12-16. Paths are relative to `brenti-2026-12-15/`.
- **Files read, with sha256 at the time of reading:**

| file | sha256 |
|---|---|
| `gluing-ae/GLUING-AE.md` | `fe475b76d66e39a76bb748d4e139fabbb011ab75a0998004df091007d5e11e5a` |
| `gluing-ae/review-r1-1/REPORT.md` | `ea1d9f930150d1d2ff28817aeec1d6f427275d0c34af77728db9e0a6d0699480` |
| `gluing-ae/review-r1-2/REPORT.md` | `f0a6b8d8d623158c32bc40fe4015abdaaadff8de024c29ad2647b0e685955f52` |
| `order10plus/README.md` | `8937fcf5d67a45c31eb934e113b395ab491db3c5fb6ae557cd72108a2a34ea7f` |
| `order10plus/ADDENDUM.md` | `c8f5d9eff81e09f08e6878a75cb97131a77da0bbc9db886d46c43270295f0589` |
| `order10plus/verify/README.md` | `d047fa0bdda558686bcd4df04d5a24f69499acc2ef551bff55b06d821b217c78` |
| `order10plus/referee/REPORT.md` | `bbf58748303e11ad044170bfa40f6f1d677f0055912ecf3fb97cc3b5ba7a1e7f` |

I also read the relevant parts of `gluing/GLUING.md` (§§1, 2.2–2.3, 3.1–3.2, 4.0–4.3, 4.6), the start of
`order10plus/CERTIFIER-RESULT.md`, the declared limits in `order10plus/verify/VERIFIER.md`, and `certs/summary.json`.

## 0. Verdict

**Not ready** to send for external review, for editorial and provenance reasons only. I found no gap in the logic
of the a.e. argument or of the TP_r assembly. No proof input rests on a single program. Nothing in the assembly
silently needs pointwise strictness (§8).

What blocks is the following. The two documents an external referee would be asked to judge, GLUING-AE and
ADDENDUM, were not revised after their referees. They carry known false or stale statements, including a lemma
whose stated hypotheses do not give its conclusion. The review layer of `order10plus/` is neither committed nor
pinned. The bundle also describes the status of T_r and the role of S1 in three different ways. Items B1–B4 below
must be fixed, and §9 gives a short path to "ready". The fixes are a few hours of editing and hashing, with no new
computation.

## 1. Blocking items

**B1. GLUING-AE (`fe475b76…11e5a`) has not been revised after its two referee reports.** This is the core new
mathematics, and every T_r stands or falls with its Theorem 4.1 and Corollary 5.1.
- Its first line still reads "Status: unreviewed draft". §7.5 and §9 still say that T_10 is "not claimed", and
  that "(A_μ) … not covered by the blind verifier". Open issues 1–5 of §9 are listed as open, although r1-1,
  r1-2, `order10plus/verify/` and `order10plus/referee/` have since addressed all five.
- r1-2 D1 is unrepaired. Lemma 4.4 assumes only "(B_ae) and P_ae(N−1)", but it concludes that E_2 is null, and
  that needs Lemma 3.5 and hence (C_ae). **As stated, the lemma is false** whenever H ≡ 0 on some cell. Theorem 4.1
  assumes (C_ae), so it is unaffected, but an external referee will find a false lemma statement.
- r1-1 D1 is unrepaired. §0 item 2 says that GLUING's only non-generic use of (B) is Lemma 4.7 at n0 = 2. That is
  true only after the auxiliary points j are freed: a literal a.e. port with j = a − hτ fails for c ≥ 2.
- Also unrepaired: r1-2 D3 (§0 item 3 says "automatically > 0", which needs the lower stage), r1-1 D5 (the claim
  "(B_ae) holds for (6,7)" rests on certificate items nobody re-verified), and r1-1 D2–D4 and r1-2 D2, D4 (wording,
  notation, and the ballot-number proof that is offered but not adopted).
- **Constraint on the repair.** The GLUING-AE hash is hard-coded in `order10plus/verify/verify.py:35`,
  `addendum/assembly_checks.py:60` and `summarize.py:115`. It is also cited in README §0/§4, ADDENDUM §0.4/§7/§10
  and `addendum/SHA256SUMS`. Editing the file in place would make every pinned verifier and assembly run refer to a
  superseded text. Prefer an errata/status companion keyed to `fe475b76…` (see §9). The alternative is to re-pin the
  file and re-run at least the hash checks H0/I1.

**B2. ADDENDUM (`c8f5d9ef…0589`) has not been revised after its referee (`referee/REPORT.md`, "pass", schema
"minor").**
- Its D1 is unrepaired. The GLUING dependency list in §0.4 and §7 omits the membership table and identity instance
  of GLUING Lemma 4.2, and the proofs of GLUING Lemma 4.3(a)–(c). GLUING-AE Lemmas 4.2 and 4.3 reuse all of these.
  An external referee needs the complete list of what T_r rests on.
- D2–D5 are also unrepaired: the gate attribution "uses only Lemma 3.3(c)", the knot values that the certificates
  record only as flags, the W1/W2 split blurred in §6 step 1, and the truncated Brenti PDF hash "b2057e1d…db10"
  (it should end "…db10b").
- §9 is stale in three places. It says "This addendum itself has not been reviewed". It says that ADDENDUM,
  `addendum/` and `verify/*` are untracked at HEAD `65d6d09b`. And it says that `.gitignore` excludes `*.log`.
  In fact the logs were committed in `03f77074`, the `.gitignore` no longer contains `*.log` (`git check-ignore`
  finds no rule), and ADDENDUM `c8f5d9ef` is committed in `f1e8ff43`. README §8 has the same stale `.gitignore`
  sentence.

**B3. The `order10plus/` review layer is not committed or pinned.**
- `order10plus/referee/REPORT.md` is untracked (`git status`: `??`), and no manifest pins it.
- `referee/logs/ref_gate_r14.log` and `referee/logs/verify_r14.txt` differ from the WIP snapshot committed in
  `f1e8ff43`, whose message says "referee/ is WIP". Their current hashes do match the table in REPORT §6: all
  33 rows recomputed OK.
- `gluing-ae/review-r1-1/` records no hash for its own scripts and logs (`my_gate.py`, `my_s2.py`, `my_g1.py`,
  `cellcount.py`, `my_sanity.py` and their logs). Git tracks them, but neither the report nor any manifest pins
  them. r1-2 does pin its two files.

**B4. Status and input labels are inconsistent across the bundle.**
- The same statement has three status phrasings. README §0 calls T_r a "conditional consequence (candidate; not
  claimed)". ADDENDUM §9 says "What is claimed: T_10 … T_14, as unverified candidates, conditional …". GLUING-AE §7.5
  says "Corollary 7.5 is not claimed".
- On route W1, S1 is a **required** input (ADDENDUM §2.1, §4.1 step 5′). But every certificate labels it a
  cross-check (`kind`: "S2 (input) and S1 (cross-check)", `pass_S1_crosscheck`). In `certs/summary.json` the S1
  block is `S1_crosscheck`, and the per-chain verdict `all_finite_inputs_of_theorem_7_3_certified` does not include
  S1. `verify/README.md` §1 also lists S1 under "cross-checks only". Only the ADDENDUM prose bridges this gap. The
  data are fine: every S1 value is recomputed by four programs (§2). The machine-readable verdict, however, does not
  cover an input of route W1.

## 2. Proof inputs: which programs decided each one

| input (per chain r = 10..14) | programs that decided it, with distinct code | common-mode dependencies |
|---|---|---|
| (A_μ) ECT, μ = 2..r: every Bernstein leaf, split point and knot | `ectc.py`/`chain_ect.py` (certifier); `verify_ect.py` → `order7plus/check_chain.check_ect`; `verify/verify.py` (blind, stdlib only); `referee/ref_ect.py`. Values at knots, midpoints and the split point also by `assembly_checks.py` A2. For r = 10, also the order7plus certificate `chain_m10_a17_leafc.json` (Bernstein and Sturm) | CPython; FLINT in `ectc.py` and `ref_ect.py` only. `check_chain.py` uses numpy only in `wedge_minors`/`check_hermite` (object dtype), not in `check_ect` |
| (C_ae,μ) gate: one exact H ≠ 0 per cell | `cae.py` (flint det); `cae_replay.py` (Cox–de Boor, pure-Python Bareiss); `verify.py` (pure-Python Bareiss); `assembly_checks.py` C2 (flint); `ref_gate.py` (flint). Every `digest_primary` reproduced by the last four. For r = 10, also GLUING-AE `ae_checks.py`/`replay_points.py`, r1-1 `my_gate.py` and r1-2 `ref_checks.py` | all use the same recipe point per cell (needed to reproduce the digests); two pure-Python determinant routes |
| S2 | `s1s2.py` (flint and pure-Python Bareiss); `audit_certs.py` (explicit Eulerian formula, Fraction elimination); `verify.py`; `assembly_checks.py`; `ref_s1s2.py` | CPython |
| S1 (route W1) | `s1s2.py` (fmpq_mat and Cox–de Boor/Fraction, which must agree); `verify.py`; `assembly_checks.py`; `ref_s1s2.py` (for r = 14 also by pure Fraction) | CPython |
| θ ≥ r+1 | trivial | — |

**No proof input rests on one program.** Everything ran on one machine, under one operator, in CPython 3.13.18,
mostly with python-flint 0.9.0. No route in another language or CAS exists, although gcc/GMP is available. This
should be disclosed to the external referee as the common-mode trust base. I do not count it as a gap.

## 3. Items that only one program decided (none is a proof input)

- **r = 14 secondary points** (2,674,426 values, all > 0). Only `verify.py` computed them: the certificate records
  none, and both `cae.py --no-secondary` and the replay skipped them. The referee's re-run used the same program.
  ADDENDUM §3.4 cites the result.
- **Exhaustive census, orders 11–14** (ADDENDUM §8, window {0..r+4}). Only `assembly_checks.py` computed it, through
  Jacobi's complementary-minor identity; the referee re-run used the same program. It is validated by samples (V2)
  and by a direct census at r = 10 (V3). The referee's `ref_misc.py` census covers orders 8–11 on a smaller window,
  {0..ρ+3}. These are sanity checks only.
- **X4** (`sanity_minors.py`), **GLUING-AE G2** (the (8,9) search) and **the B1/H1 small exact checks** of GLUING-AE.
  These are sanity checks.
- **First-session certifier runs that the certifier did not re-run**: the r = 13 and r = 14 gates and replays, and the
  ECT second route at r = 12–14. Their logs identify the script by output format, not by hash (README §6). They are
  covered by `verify.py`, `assembly_checks.py` C2, `ref_gate.py` and `ref_ect.py`.
- **"Byte-for-byte reproduction" of first-session certificates.** Only the certifier itself made this check. Other
  programs re-deciding every value mitigates it.

## 4. Claims not independently checked in this round (disclose to the external referee)

- **Inherited lemmas.** These were not re-proved line by line by r1-1, r1-2 or `order10plus/referee`, which all used
  them as reviewed inputs:
  - GLUING Lemma 3.1 / Corollary 3.2 (Lemma E);
  - GLUING Lemma 3.3 (Plücker);
  - GLUING Lemma 4.4 (confluent expansion);
  - GLUING Lemma 4.5 (S-identity, S(τ) > 0);
  - GLUING Lemma 4.6 (cluster at a);
  - L4-PROOF's proof of L4-TN.

  Their last line-by-line check is `gluing/review2/REPORT.md` ("pass") and `order5/order-kernel/referee3/`
  (rounds 1–2), both same-operator. L4-TN carries the sign of the integrand (G_{p,k} ≥ 0 for every p ≥ 1 and
  m ≤ 14). Here it is only sampled: 260 values in `assembly_checks.py` and 300 in `ref_misc.py`.
- **Prop 7.2 and Theorem 7.3** (GLUING-AE). r1-2 explicitly did not establish them. r1-1 (its table rows 17–18) and
  `order10plus/referee` did. So they have two same-operator checks, not three.
- **Target match.** Only the pinned quotations in `order5/order-kernel/literature/primary-quotes.md`
  (`f6969e72…024b`) were compared. No reviewer in this chain opened the Brenti PDF.
- **Everything is same-operator.** That includes the "blind" verifier (a different session, which read README §1
  and §8) and all referees. No different-owner review has taken place, and there is no Lean.
- **Verifier checklist amended after a failure.** I confirmed `verify/README.md` §4 with `git diff`. Between
  `6127f6ad` (in `189d2ad4`) and `4b038960` (in `65d6d09b`), only C9 changed: the secondary-point check was relaxed
  after r = 14 failed it. Between `4b038960` and the pinned `543d4cf3` (in `f1e8ff43`), only the tamper harness
  changed. No check of a proof input changed. The external referee should be told this.

## 5. Quantifier and genericity flags raised by reviews

| flag | raised by | logically resolved? | text repaired? |
|---|---|---|---|
| Lemma 4.4 hypotheses omit (C_ae), which E_2 null needs | r1-2 D1 (also confirmed by `order10plus/referee` §2.2) | yes: Theorem 4.1 assumes (C_ae) | **no** |
| A literal a.e. port with j = a − hτ fails for c ≥ 2; §0 item 2 overstates | r1-1 §3 item 2, D1 | yes: Lemma 4.3 frees j | **no** (§0 item 2) |
| "Automatically > 0" holds only given the lower stage | r1-2 D3; `order10plus/referee` D2 | yes | **no** (GLUING-AE §0; ADDENDUM §3.3) |
| (B_ae) for (6,7) rests on unverified certificate items | r1-1 D5 | side remark; no theorem uses it | **no** |
| The Schwartz–Zippel bound is heuristic, because the seeds are fixed | r1-2 §1.5 | not a proof step | **no** (Lemma 3.4 remarks) |
| The cell-count formula is "not proved" | GLUING-AE §3; r1-2 D4 gives the ballot proof | not a proof step; enumeration completeness comes from Lemma 3.3(b) and from several independent enumerations | **no** |
| Whether (C_ae) is necessary for G_ae | GLUING-AE §4.7 | open; not needed | n/a |

No review flagged a quantifier or genericity gap that was left logically unresolved. Every open item is textual.

## 6. Hash and provenance gaps

1. `referee/REPORT.md` is untracked and unpinned; two referee logs differ from the committed snapshot (B3).
2. `gluing-ae/review-r1-1/` does not pin its scripts or logs (B3).
3. The certifier's replay and ECT second-route logs do not record the certificate's sha256 or their script's
   sha256. First-session logs are linked to the current scripts by output format alone (README §6). This is
   mitigated by independent digest reproduction (§3).
4. Stale git and `.gitignore` statements in ADDENDUM §9 and README §8 (B2).
5. The Brenti PDF hash is abbreviated wrongly in ADDENDUM §0.1 (referee D5).
6. `order10plus/SHA256SUMS` (105 rows) and `addendum/SHA256SUMS` (141 rows): `sha256sum -c` all OK. The GLUING-AE
   §8 hashes of `checks/` and the r1-2 hashes match the files.
7. **No manifest covers the review layer as a whole.** No file pins GLUING-AE, its reviews and their scripts, the
   verifier, the ADDENDUM, its referee and the certificates as one external-review packet.

## 7. Statement scope

- **Target.** T_r for r = 10..14 is the order-≤ r part of Conjecture 2.12, with E(n,k) = A(n+1,k), descents counted
  from 0 and no shift. ADDENDUM §0.1 states it correctly as a partial result. The strict sign pattern is an extra.
  r ≥ 15 is not claimed (only θ(15) ≥ 26 is known). No mismatch.
- **Hypotheses versus certificates.** I checked these myself, read-only, with exact ints in `python3 -I -B`. For
  every r = 10..14:
  - the ECT item list is {(μ, θ+r−μ) : 2 ≤ μ ≤ r}, with μ Wronskians per item;
  - the gate item list is {(μ, θ+r−μ, n0) : 3 ≤ μ ≤ r, 2 ≤ n0 ≤ μ−1}, which is GLUING-AE Corollary 5.1;
  - the per-item cell counts sum to `total_cells` and to the sum of the ballot numbers (16,786 / 58,775 / 208,000 /
    742,887 / 2,674,426);
  - every `pass` flag is true;
  - S2 covers r·θ(θ−1)/2 values and S1 covers r·θ.
- **Mismatches.** The status wording differs across files, and S1 is labelled a cross-check while route W1 requires
  it (B4). `verify/README.md` §1 "What is verified" follows the W2 reading.
- **Census window.** The ADDENDUM census confirms order exactly r on {0..r+4}. Orders 8..r−1 are not enumerated
  there, which ADDENDUM §8 says. This is not a proof step.

## 8. Strictness audit of the TP_r assembly

Every place where a strict (> 0) value is used, and what supplies it:

| use | where | supplied by | everywhere or generic |
|---|---|---|---|
| K_{m,a} > 0 on Ω^0 (P(0)) | GLUING-AE Theorem 4.1; T3_c when N = 1 | Corollary 3.2 (Lemma E) from ECT(m,a), with ECT certified exactly on the open (0,b): Bernstein leaves, split points and knots | everywhere, and certified everywhere |
| K_1 > 0 at T2_c and T4_c; K > 0 at T3_c (N ≥ 2) | §4.4 step 4 | (B_ae) and P_ae(N−1) through coordinate selections (M2, M3) | generic |
| H(π_x s) > 0 | §4.4 step 1 | Lemma 3.5: (B_ae) for n0 = 1; (C_ae) and M1 for n0 ≥ 2 | generic (E_2 null) |
| κ(h) > 0 at one cluster point | §4.4 step 2 | GLUING Lemma 4.6 at a single s with H(x) > 0; S(τ) > 0 needs only a ≥ n0 | pointwise, at a chosen good s |
| K_1(T6_c) | §4.4 step 4 | only ≥ 0 is needed: Lemma 2.1 | everywhere ≥ 0 |
| H ≥ 0 on {a ≤ x_1 ≤ …} | Lemma 3.2 | K_1 ≥ 0 everywhere (Lemma 2.1), not strictness | everywhere ≥ 0 |
| K_{m,θ} ≥ 0 at every ordered s, m ≤ r | ADDENDUM §4.1 step 2 | Corollary 5.1(b), and GLUING Lemma 2.3 applied r−m times | everywhere ≥ 0 |
| K_{m,θ}(s\*) > 0 at the r·θ staircase points | ADDENDUM §4.1 step 5′ (route W1 only) | S1: exact values, all > 0, four programs | the only pointwise strict use of K at fixed points; certified |
| K > 0 a.e. on a ball | Prop 7.2 (route W2 only) | G_ae(m,θ) via GLUING-AE Lemma 2.3 | generic |
| G_{p,k}(s\*) > 0 | window | MS (3.1), Lemma 3.2(i), Lemma T (statements about G, proved) | at the fixed points, proved |
| D_m(n,k) > 0 for every 0 ≤ k ≤ n, m ≤ r | ADDENDUM §5 (C2, C3) | Proposition B_r: §4.1 integral for n ≥ θ−1, S2 for n ≤ θ−2 | everywhere, proved |
| E(n,k) > 0 for 0 ≤ k ≤ n | C3 setting | L0 | everywhere |

**Conclusion.** Nothing in the assembly silently needs strictness everywhere.
- G\* is used nowhere.
- The only pointwise strict statements about K are P(0), which is supplied everywhere by certified ECT, and, on route
  W1 only, the S1 values, which are certified exactly.
- Note that route W1 still needs the whole a.e. chain: K ≥ 0 at every ordered point comes from G_ae(r,θ) through
  Lemma 2.1. W1 avoids only GLUING-AE Lemma 2.3, Prop 7.2 and M5, as ADDENDUM §7 says.

## 9. Minimal path to "ready"

1. **Add an errata/status companion keyed to GLUING-AE `fe475b76…`**, for example `gluing-ae/REVIEW-STATUS.md`. It
   should do four things:
   - repair r1-2 D1 (the Lemma 4.4 hypotheses) and r1-1 D1, D5, r1-2 D3, and list the remaining wording defects;
   - record that §9 open issues 1–5 are closed, and by which reports;
   - supersede the "unreviewed draft" line and the §7.5 status;
   - say how T_10's status now reads.
   
   Do this, or re-pin GLUING-AE and re-run H0/I1 (B1).
2. **Revise the ADDENDUM**, or add an errata keyed to `c8f5d9ef…`, with referee D1–D5 and a refreshed §9 (review
   status, git state, `.gitignore`). Do the same for README §8 (B2).
3. **Make one status phrase for T_10–T_14 and use it** in README §0, ADDENDUM §0/§9 and the GLUING-AE companion.
   State in one place that on route W1 the certificate field `S1_values` / `S1_all_positive` is a required input,
   whatever the `kind` label says (B4). Regenerating `summary.json` is optional. If it is regenerated, re-pin it.
4. **Commit and pin the review layer**: `referee/REPORT.md` and the final referee logs, and the hashes of r1-1's
   scripts and logs. Then write one external-review manifest that pins the whole packet (§6 items 1, 2 and 7; B3).
5. **Give the external referee a disclosure list**: the inherited lemmas of §4, the common-mode software of §2, and
   the verifier amendment of §4.

No new computation is needed. Optionally, for a stronger trust base, an external party could add a non-Python route,
for example C/GMP, for the gate determinants or the ECT Bernstein coefficients of r = 14.

## 10. What this critique did and did not do

- **Ran** (read-only, exact):
  - `sha256sum -c` on both manifests;
  - the 33-row hash table of `referee/REPORT.md` §6;
  - spot hashes of `gluing-ae/checks/` and r1-2;
  - an inline structural check of the ten certificates of r = 10..14 (§7);
  - `git status`, `git check-ignore` and `git diff` of `verify/verify.py` across `189d2ad4`, `65d6d09b` and
    `f1e8ff43`;
  - greps for the hard-coded GLUING-AE hash and for numpy use in `check_chain.py`.

  The inline script was not saved. Re-running it needs only `json` and `math.comb`.
- **Did not run**: any certifier, verifier, referee or assembly program; any recomputation of H, W_k, S1 or S2
  values.
- **Did not re-derive**: the proofs line by line. I audited the dependency and strictness structure (§8) against the
  statements in GLUING-AE, GLUING and ADDENDUM, and I read the proofs of GLUING-AE §§2–5 and §7 and of GLUING Lemmas
  2.2, 2.3, 3.1, 4.1–4.3 and 4.6.
