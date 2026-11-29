# Referee pass on the seven- and eight-root derivation

A second agent refereed [`../README.md`](../README.md) adversarially on 2026-11-29. It was a fresh Claude subagent started from the author's session, so it has the same GitHub owner (g4nesh) and does not count as independent review for the ledger.

* **Reviewed text.** `../README.md` at commit `4c5c49b` plus the script and its output. The background lemmas and helpers of `../../claude/` were re-derived as needed.
* **Brief.** Find errors in Lemmas P, Q, C and σ, in Theorems 7 and 8 and in the witness claims; check that the script computes what the proof uses; then try to break the theorems by computation.
* **Disclosure by the referee.** It was told not to read the candidates or section 7 of the note. Its first read returned the whole file, so section 7 was visible to it. It did not open `seven-root/`, `eight-root/`, `nine-root/` or `compare.py`.

## Verdict

**No blocking defect and no major defect.** Every lemma, both theorems, Lemma 9.1 and the witness claims survived re-derivation. Every computational attack came back empty. The referee listed eight minor defects. None changes a number or a conclusion, and all are repaired in the current text.

| # | Where | Defect | Repair made |
| --- | --- | --- | --- |
| 1 | Lemma Q | The proof needs 4 ∤ M, but the statement allowed any M with squarefree odd part | Stated for squarefree M, which is every use |
| 2 | Lemma σ, case ρ₀ ≠ 1 | "n = 5s or 10s" assumed equal sizes across the two orbits | "n is a multiple of 5" |
| 3 | Lemma C | Equal sizes within an orbit of columns, and nonempty to nonempty, were not derived | One sentence added |
| 4 | Theorems 7 and 8 | "D ⊂ μ₆₆" and similar need x₀ chosen in the block | Convention stated in section 1 |
| 5 | Theorem 8, case 2 | "11 divides M" was asserted | Reason added (ρ_τ ∈ ℚ_M) |
| 6 | Lemma P | The rotation step needs a squarefree ratio conductor | Mann's theorem cited in the statement |
| 7 | Lemma 8.2 | PG(X) fixes both classes: not said; "or the columns of Lemma C" unused | Said; unused clause removed |
| 8 | Evidence level | The trust base omitted the inherited extremal configurations, MC(5) and the relation weights actually used | Listed in full |

## What the referee checked

* **By hand, completely:** Lemmas P, Q, C, σ; Lemmas 8.1 and 8.2; Theorems 7 and 8, including that the case split is exhaustive and that every use of Lemma C has 2r < q and every use of Corollary Q has n < φ(M); Lemma 9.1.
* **With its own arithmetic** (`ref.py`, polynomials modulo Φ_N, nothing imported from the repository): both witnesses (conductors 1540 and 1820, indices 24 and 36); parts 1, 3 and 4 of the script, including the split 40 / 8 / 4 of the 52 exceptional multisets; a re-implementation of part 7 with an identical table.
* **Rerun:** the full script, with output identical to `seven_eight_output.txt`.
* **Not verified by the referee:** Mann's theorem; completeness of the relation list; B(1..6) and the extremal configurations in full generality.

It named the weakest steps in this order: the inherited classification behind Lemma 8.2; B(6) = 12; Lemma C's appeal to items 2 to 4 of Lemma 5; Lemma σ with the 4960-case enumeration; Mann at weights 13 to 16.

## Computational attacks

The referee wrote an exhaustive scanner, [`scan.c`](scan.c) with the driver [`drive.py`](drive.py). It runs over all multisets "core plus k arbitrary roots of μ_N", reduced by the symmetry group of the core. A modular filter keeps everything whose projective stabilizer could exceed the bound; each hit is then classified, and it counts as harmless only if an explicit shortening is found. All attacks found no shortest multiset above the bounds.

| Family | N | Configurations | Outcome | Output file |
| --- | --- | ---: | --- | --- |
| All seven-term multisets | 210 | 57 091 272 672 | 1 903 192 above 24, none shortest | `out_7_all210.txt` |
| All seven-term multisets | 140 | 5 772 102 336 | 442 494 above 24, none shortest | `out_groupA.txt` |
| y plus two roots | 60060, 27720 | 6 726 720; 3 160 080 | none shortest above 24 | `out_groupA.txt`, `out_groupD.txt` |
| y plus three roots (the 5+3 split) | 1820, 2520, 3640, 4620, 5460, 9240 | 4.6·10⁷ to 3.2·10⁹ | none shortest above 36 | `out_8a_1820.txt`, `out_8a_5460.txt`, `out_groupA.txt`, `out_groupC_partial.txt` |
| A half of (R₁₁:R₃) plus two roots of μ₂₃₁₀ | 2310 | 4 034 091 600 | 494 868 above 36, none shortest | `out_attackB_ii.txt` |
| Seven-term halves of the weight-14 relations with 11, plus one root | 2310 | 70 672 140 | largest value 20 | `out_attackB_iii.txt` |
| A half of (R₁₃:R₃) plus one root of μ₃₀₀₃₀ | 30030 | 83 243 160 | largest value 12 | `out_attackB_iv.txt` |

Smaller runs are in `out_battery_small.txt`, `out_battery_5.txt`, `out_attackB_i.txt` and the rest of `out_groupA.txt`. The two five-term scans in `out_battery_5.txt` use the bound 8 on purpose: the eight "candidates" they print are the known five-term maximizers with |PG| = 12. The third and fourth rows from the bottom exhaust case 2 of both theorems inside μ₂₃₁₀ without using Lemmas C, σ or Q.

**Limits stated by the referee.** For a single class of seven or eight terms it could refute shortness but not certify it; no configuration needed that. The scans built on y use one Galois class of five-term maximizers. Its scanner has had no second reader.

## What the author checked of this

* `python3 -B t_selftest.py` runs here: the driver's exact arithmetic agrees with `ref.py` on 1800 random multisets, and the positive control finds the seven-term witnesses.
* `python3 -B attack8a.py 1820` reproduces the counts of `out_8a_1820.txt` (46 399 080 configurations, 3 516 hits above 36, no candidate).
* I read `scan.c` and `drive.py` only in outline. The other output files were not rerun by me.

## Reproduce

```bash
cc -O2 -o scan scan.c && mkdir -p tmp
python3 -B t_selftest.py
python3 -B attack8a.py 1820          # a few seconds to a few minutes
python3 -B attackB.py ii             # about fifteen minutes on 11 cores
```

`battery.py`, `attackB.py`, `attackB13.py`, `check_inputs.py`, `check_three.py`, `check_Q4.py` and `check_w16.py` are the other drivers and input checks. The scanner writes its work files to `tmp/` and `sym_*.txt`, which are not committed.
