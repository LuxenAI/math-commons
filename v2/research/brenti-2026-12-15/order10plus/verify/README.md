Status: blind certificate verification, finished 2026-12-16 02:37:47 UTC. **Verdict: VERIFIED** for all five chains.
No Lean. Nothing was committed or pushed.

# Blind verification of the order10plus certificates

Directory `order10plus/verify/`. Paths are relative to `brenti-2026-12-15/`.

## 1. Verdict

| r | θ | (A_μ): ECT items / Wronskians / pieces | (C_ae,μ): items / cells, exact H > 0 at every recorded point | S2 values > 0 | S1 (cross-check) | checks | log | wall |
|---|---|---|---|---|---|---|---|---|
| 10 | 17 | 9 / 54 / 1,074 | 36 / 16,786 | 1,360 | 170 | 32/32 | `logs/verify_r10.txt` | 21 s |
| 11 | 19 | 10 / 65 / 1,445 | 45 / 58,775 | 1,881 | 209 | 32/32 | `logs/verify_r11.txt` | 52 s |
| 12 | 22 | 11 / 77 / 1,969 | 55 / 208,000 | 2,772 | 264 | 32/32 | `logs/verify_r12.txt` | 201 s |
| 13 | 24 | 12 / 90 / 2,512 | 66 / 742,887 | 3,588 | 312 | 32/32 | `logs/verify_r13.txt` | 836 s |
| 14 | 26 | 13 / 104 / 3,146 | 78 / 2,674,426 | 4,550 | 364 | 32/32 | `logs/verify_r14.txt` | 4,000 s |

All five logs come from the same `verify.py`, sha256 `543d4cf3011e74031009378bf9e2858e3e4d6bf1b8957277c9d519fe901ef129`.
Each ends with `checks: 32, failed: 0`, `VERIFIED` and `exit=0`.

**What is verified.** For each chain (r,θ), the finite inputs of GLUING-AE Theorem 7.3 hold, as listed in its
Corollary 5.1:
- (A_μ): ECT(μ, θ+r−μ) holds for μ = 2..r. Every W_k, k ≤ μ, is > 0 on (0,b). This rests on exact Bernstein
  coefficients on every piece, and on exact, equal, positive one-sided values at every interior knot.
- (C_ae,μ): for μ = 3..r and n0 = 2..μ−1, every cell of D^{(μ,b)}_{n0} contains a point at which H^{(μ,b)}_{n0−1} has
  an exact value > 0. By Lemma 3.4 this gives H ≢ 0 on the cell.
- S2(r,θ): D_m(n,k) > 0 for m ≤ r and 0 ≤ k ≤ n ≤ θ−2.

Also, as cross-checks only:
- S1 (K_{m,θ}(s^σ) > 0, σ ∈ Σ_θ) holds;
- the window check holds;
- the threshold witnesses (W_k < 0 for every θ′ < θ) are exact and negative.

**What is not verified.** The general lemmas are not checked by any program:
- GLUING-AE Theorem 4.1, Corollary 5.1, Lemma 2.3, Proposition 7.2 and Theorem 7.3;
- GLUING, ADDENDUM §2 and §5, MS and L4-PROOF.

GLUING-AE marks itself as an unreviewed draft (its §9). This verdict therefore does **not** by itself establish TP_r
for r = 10..14. It establishes that the computational hypotheses of Theorem 7.3 hold for these five chains. TP_r with the
exact sign pattern then follows *if* those proofs are correct.

## 2. How the checks were made

Arithmetic and code:
- Python 3.13.18 standard library only.
- Exact `int` and `fractions.Fraction` arithmetic only. No floats, `math` or `numpy`; every sign is decided on an exact
  value.
- The checklist (`VERIFIER.md`) was written from GLUING-AE, ADDENDUM §§1, 4.1–4.2 and GLUING §1 before any code.
- No certifier code was read or imported.

The checks:
- **B-splines (P1–P4).** Pieces of M_q, q ≤ 40, by repeated integration (own derivation). They equal the
  truncated-power expansion and the Cox–de Boor recursion. They are C^{q−2} at every knot, which justifies the two-sided
  derivatives at b and continuity across knots.
- **Wronskians (A3–A6).** On each piece, W_k is computed exactly. The method:
  - the integer pieces are homogenised with u = t/(1−t);
  - leading principal minors are taken by Bareiss at the nodes u = 0..k(b−1);
  - integer Newton interpolation gives the scaled Bernstein coefficients.

  Each polynomial is validated three ways: n! divisibility, an extra node, and an independent Fraction value from
  truncated-power derivatives at a random interior point. Then:
  - every leaf of the certificate's subdivision code has Bernstein coefficients ≥ 0, not all 0, and every split point
    is > 0 (one piece at r=11 has a nontrivial code; all others are single leaves);
  - every interior knot has equal one-sided values > 0;
  - every count, degree and flag of the certificate matches.
- **Gate (C1–C9, C3).** Own enumeration of 𝒞:
  - strictly lexicographic;
  - each tuple satisfies the constraints;
  - the count equals an independent DP count, the certificate's `cells` and `cells_formula`, and
    C(2N+n0−1,N) − C(2N+n0−1,N−1).

  Then:
  - The certificate's points are rebuilt from its recipe, t_k = (k+1)⌊64/(g+1)⌋/64 per group. Each is checked to be
    strictly inside its cell and in D.
  - H is computed exactly at each point. The method is incremental integer Bareiss with column pivoting and positive
    row scaling, with two-sided derivatives at b checked.
  - Every value is > 0: no zero and no negative value, over 3,700,874 cells in all.
  - `digest_primary`, a sha256 over the lines `c|u|W|H`, is reproduced for all 280 items from my values. This binds
    the certificate's points and values to mine.
  - A Fraction route with truncated powers and no scaling gives the same H on 2,537 sampled cells.
  - The cover of D by the cells, re-derived from Lemma 3.3(b), was tested in two ways: by a widened-box exhaustion on
    small items, and by random points of D.
- **S2/S1.** Eulerian numbers come from the recurrence. They equal the explicit sum and a brute-force descent count.
  - D_m(n,k) is computed by integer Bareiss, with a Fraction cross-check on a subset. Every value is > 0 and equals the
    certificate string.
  - The S2 margin up to n ≤ θ+8 is positive.
  - The S1 values equal the certificate. At σ = θ−1/2 each equals ∏_l 2^{1−θ−l}/(θ+l−1)!.
- **Negative controls (N), in every per-chain run.**
  - Chain (6,7): the lower ECT items pass, but W_6(57/32) < 0 exactly, by two routes and equal to `controls.json`. The
    piece has a negative Bernstein coefficient. K_{6,7} < 0 at my own clustered point x + l/2^7. My ECT checker
    rejects a doctored "pass" certificate. The (6,7) gate passes on its 126 cells, so the failure is through (A) alone.
  - Chain (7,10): the same pattern, with W_7(9/4) < 0 and K_{7,10} < 0 at x + l/2^8.
  - Recorded witnesses ECT(8,12) and ECT(5,6) are recomputed negative.
  - Synthetic gate controls are rejected: a zero or duplicated derivative column gives H = 0 on every cell, and a
    negated column gives H < 0 on every cell.
- **Tamper tests (T), in every per-chain run, on that chain's own certificates.** The unaltered certificates pass
  (T0). 18 doctored copies are all rejected:
  - ECT: a piece deleted, a duplicate j, the degree changed, the knot sign flipped, a Wronskian deleted, b changed, a
    stale leaf count;
  - gate: one digest hex digit changed, an item removed, a cell count changed, the recipe changed, a fallback injected,
    the negative count changed, a half secondary record, a wrong secondary count;
  - S2: one value changed by +1, one value deleted;
  - S1: one value changed.

  In addition, a scratch run against a copy of `cae_r10_t17.json` with its secondary fields stripped was rejected by I1
  (hash mismatch against `SHA256SUMS`).

## 3. Findings about the certificates

1. **The r=14 gate certificate records no secondary-point data.** `cae_r14_t26.json` has neither `secondary` nor
   `digest_secondary` in any of its 78 items, though its `points` block names the secondary recipe. The r=10..13
   certificates have both fields in every item. My recomputation of the r=14 secondary points gives 2,674,426 values, all
   > 0. This is not a gap in the inputs: Lemma 3.4 needs one exact nonzero value per cell, and the primary points supply
   it. It is an inconsistency in the bundle, and the certifier may want to fix or document it. In the first full run it
   failed C9/C-cert r=14 (see §4).
2. **The certificates do not list the points explicitly.** Each gives a recipe and a digest. The points were rebuilt
   from the recipe and bound to the certifier's computation through `digest_primary`. The named `fallback` recipe is
   never used: `fallback_exceptions` is empty everywhere.
3. No discrepancy was found in any value, count, flag, item list or hash.

## 4. History of this verification (nothing hidden)

| run | verify.py | result | kept as |
|---|---|---|---|
| first full run, all chains, 2 jobs | `6127f6ad…7592` | 94/96. C9 and C-cert r=14 failed: the r=14 secondary fields are absent (finding 1) | `verify_run_first.txt` |
| amendment | `4b038960…6aab9` | C9 made a sanity check: recomputed secondary values ≥ 0; recorded fields must match; absent fields are reported; half records fail (VERIFIER.md §2a) | committed by the operator in `65d6d09b` |
| second full run | `4b038960…` | killed by the container restart at about 01:20 UTC, during the gate; every line printed was PASS; not a verdict | `verify_run.txt` |
| per-chain lanes | `4b038960…` | r=10..12 VERIFIED. The code was found, by reading, to crash in T at r=14 (KeyError on the absent secondary fields); the lanes were stopped before reaching it | `logs/superseded_4b038960/` |
| **pinned** | **`543d4cf3…f129`** | tamper harness fixed (VERIFIER.md §2b); all five chains VERIFIED | `logs/verify_r{10..14}.txt` |

Between `4b038960` and `543d4cf3`, only the tamper section changed. No check of the certificates changed.

A line diff against `verify_run_first.txt` shows these lines identical: every A1, A2–A6, C1, C2, C4–C8, S2, S1, W, X1 and
N line. The only differences are:
- the r=14 C9/C-cert lines (finding 1, amendment) and the C9 wording;
- the splitting of I1, A3, C-run and T per chain;
- the C3 random-sample counts, because one RNG is shared across chains and is consumed differently in per-chain runs.
  Every C3 line has 0 bad in both.

## 5. Reproduction

From this directory, with at most two processes at once (the machine is shared):

    bash run_resumable.sh 14                 # lane A (about 67 min on one core under load)
    bash run_resumable.sh 10 11 12 13        # lane B (about 18 min)

Each chain runs `nice -n 10 python3 -I -B verify.py --chains R --jobs 1 --secondary` in its own process and writes
`logs/verify_r{R}.txt`. Finished chains with the same `verify.py` hash are skipped, so the driver resumes after a
restart. A single-process equivalent is `python3 -I -B verify.py --chains 10,11,12,13,14 --jobs 1 --secondary` (the
`manifest.json` command).

## 6. Evidence boundary

- **Read:**
  - `gluing-ae/GLUING-AE.md`, with its sha256 checked;
  - `order7plus/ADDENDUM.md` §1 and §§4.1–4.3;
  - `gluing/GLUING.md` §1;
  - from `order10plus/`: the certificate JSON files, `SHA256SUMS`, and README §1 (statements) and §8 (files and
    provenance).
- **Not opened:**
  - any `*.py` or `*.sh` file in `order10plus/` or `order7plus/`;
  - anything in `order10plus/logs/`;
  - `order10plus/CERTIFIER-RESULT.md`;
  - `gluing-ae/checks/`.
- **Independence.** The verifier was written from the definitions by a different session from the certifier, blind to
  its code. It runs on the same machine and under the same operator. Acceptance on the shared ledger still needs
  independent review by a different GitHub owner (`docs/verification.md`).

## 7. Hashes

| file | sha256 |
|---|---|
| `verify.py` | `543d4cf3011e74031009378bf9e2858e3e4d6bf1b8957277c9d519fe901ef129` |
| `run_resumable.sh` | `71dfee49c516e62285e9181f793abac820faf92da15a5860190bc6ba3af967e0` |
| `VERIFIER.md` | `81c9c09183202a26a922781a96111467e38673a3f9245c9f1cf8dd43188830cf` |
| `logs/verify_r10.txt` | `8fb9e6354d5a7f31dd4b083d6b8360290eec69b71462f1853977903edc553995` |
| `logs/verify_r11.txt` | `8d9da433ed6cf844c8a51828bdf98659d5792f21b702dd96c68f1fa8f1b7ce2e` |
| `logs/verify_r12.txt` | `2b9d1172c41af1d636512dab65c2fbcb2f9e430597a041c3fc64ad614c584934` |
| `logs/verify_r13.txt` | `d72070fca920dddb7752113cd85b76dccb84dfbb8a6506a5f3377aa2e335f1ba` |
| `logs/verify_r14.txt` | `877ba24442fafcd06fb62697b0ce4918c0f712554779de8556d9bf4679438f27` |
| `verify_run_first.txt` | `f4b13f8efe033fb07c3d80fbfef8cb317669426272c1f7f03b3f7baeb2947cef` |
| `verify_run.txt` (interrupted) | `300e5657a90a7c7a57dfe50af9cfaeccd445d21fce482a97a440ffb77d763360` |
| `../SHA256SUMS` | `492971a140a4a6da5f0d41358c11bf22cf51cf8a530839fb1d242bcf056b77e8` |
| `../../gluing-ae/GLUING-AE.md` | `fe475b76d66e39a76bb748d4e139fabbb011ab75a0998004df091007d5e11e5a` |

The 21 certificate files (ect/cae/s1s2/threshold for r = 10..14, and `controls.json`) match `../SHA256SUMS`. This was
checked by I1 in every run and again with `sha256sum -c` after the runs. Their individual hashes are printed at the top
of each log. Repository HEAD during the run: `65d6d09b1eb72f85f2204a7af449a8671975fe37`.
