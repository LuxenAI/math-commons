pass

# referee3 round 1: review of MANUSCRIPT.md sha256 5529a684d804ba7cff3f1d8ffa1cd1e16b0ac48fec7fa0d34ab7a810a07e7cec

All paths are relative to `order-kernel/`. The verdict applies to the text with that sha256. The same
text is in git commit 67b1651. The hash was recomputed before and after the review, and it did not
change. Appendix verdict for `supplement/L4-PROOF.md` (sha256 `ed188437…`): **accepted**.

Reviewer position: this referee did not write the manuscript or the supplement, and did not open
`attempts/`, ledgers or the author's chat. The task named `referee2/REPORT.md` and `referee2/CRITIC.md`,
so those files were read to check the errata. This referee ran under the same operator, so this is
**not** the review by a different GitHub owner that the project requires.

## Target match

- The target is `../../../../bank/open/brenti-order5.json` together with the Lean `MC.Claim` in
  `../../../../lean/brenti-order5/Statement.lean`. It reads: for all naturals $a_0<\dots<a_4$ and
  $b_0<\dots<b_4$, $\det(E(a_i,b_j))_{0\le i,j\le4}\ge0$.
- Manuscript Theorem 1 states the same thing word for word, with the same quantifiers, domain (naturals,
  strictly increasing indices), order and conclusion. It then proves more: TP$_5$ with the exact sign
  pattern.
- The Lean `E` with `Nat` subtraction is the Eulerian recurrence. Truncation happens only when it
  multiplies `E n k = 0`. The Lean `det` is Laplace expansion along the first row.
- §1.2 follows `literature/primary-quotes.md` verbatim: Brenti's TP definition, the setup, Conjecture
  2.12, the 0..44 check sentence and reference [25]. The §1.3 Mao Thm 1.1, the §6.3 Thm 2.5 and the
  §6.5 Remark 1.2 quotations also match that file verbatim. The PDF hash in §1.2 matches
  `primary-quotes.md`.
- The index reading is correct: $n\in\mathbb N$, $k\in\mathbb N$, and $0\le n$ in the 0..44 check, so
  $A(n+1,k)=E(n,k)$ with no shift. The PDFs themselves are not committed, so no comparison beyond
  `primary-quotes.md` was possible.

## Claims checked

Each claim below was re-derived in dependency order.

- **L0, F1–F4, L1, L2, (2.1), L3, R1.**
  - Pascal induction for F1. The coefficient algebra $x\binom{q-1}i-(q-x)\binom{q-1}{i-1}=(x-i)\binom qi$.
  - The a.e. symmetry argument for F3.
  - The L1 recurrence after multiplying by $N!$.
  - Chamber signs in L3.
  - Orientation of R1: rows of $K$ are orders and columns are points; rows of $G$ are points.
- **§3.1, Lemma 3.1 and Lemma 3.2.**
  - The memberships $\sigma=k+\frac12$ and $\sigma=k-n+\theta-\frac12$ in $\Sigma_\theta$.
  - $h=0$ and $h=p-1$.
  - The interior values $h=k-\theta+1\in[1,p-1]$.
- **Lemma T, parts (a)–(d).**
  - Part (a): the $V_q$ recurrence from F4 at $h+\frac12$.
  - Part (b): the $P_q$ recurrence.
  - Part (c): the leading coefficient $(2q-3-2d)c=c$, the signs $g(r_i)$ and the root count $d+1$.
  - Part (d): $T_uT_w=T_{u*w}$, the bidiagonal factors, nonnegativity of bidiagonal minors, and the
    positive Cauchy–Binet path $S_t=R+\min(t,h)$, which needs $h\le p-1$.
- **Theorem A machinery.**
  - The domain reduction.
  - The zero block, an $(l+1)\times(m-l)$ block, closed by Frobenius–König.
  - The cover lemma.
  - Expansion (4.1) with antisymmetrisation inside groups.
  - Bernstein minors through $x=t/(1-t)$.
  - Lemma V: Rolle, connectedness, and the case $x_1=0$.
  - The leaf lemma, and the positive rescaling of the leaf vectors.
- **§5.** The window is nonempty for $n\ge\theta-1$. Half-integer points keep $K$ and $G$ locally
  polynomial. Case (iii) is lower triangular with diagonal $\prod M_{\theta+l}(\frac12)$. The S2 range
  is $n\le\theta-2$.
- **§6.**
  - C1: $s$ rows supported on $s-1$ columns.
  - C2: the signs $(-1)^{\nu(x)+\nu(y)}$ and $(-1)^{m+\pi+\nu(x)}$, and $\Phi$ as an alternating
    3-form on a 2-dimensional quotient.
  - C3: every admissibility claim and every dispersion decrease in Steps 1 and 2.
  - Theorem 1 from Theorem B, C3 and C1.
- **The diff against 24d0e7c** (`git diff 24d0e7c`, 1089 lines). Every changed line was read.
  - The renaming $a_0\to\theta$ in §§0.2, 2–3 and 5 is consistent.
  - The new and changed factual statements agree with the files they cite:
    - the K$_{4,4}$ exact value;
    - referee2's 13/14 R1 cases, including (3,3,4,2);
    - the 5,175 Lemma T determinants;
    - 20,000 L4 minors;
    - 1,947/1,917 C3 instances and 2,255,643 minors;
    - the negative-control counts 5/177/1724/11 and top 286;
    - the 12:10–12:14 UTC run times (to the minute; the last run ended 12:14:23);
    - 13 R1 cases in `my_r1_out.txt`.
  - The regenerated manifests contain the six corrected entries and the `note` field. Every entry of
    the certifier, checker and checker-c manifests matches `sha256sum`.
  - The superseded prefixes in §7.2(4) match 24d0e7c.
  - The commit claims hold: the four review records are in 24d0e7c; `primary-quotes.md` is in d1e110e;
    23387bc holds `MANUSCRIPT.md` at `73a03404…` and the three supplement files at the §8 hashes.
- **Earlier defects.** Each was checked against this text.
  - ref2-D1: the citation remains, disclosed as a secondary pin. It is now backed by Appendix L4, which
    this review accepts (see below).
  - ref2-D2: repaired, with the attributions added and "new" dropped.
  - ref2-D3: repaired for $a_0$. A residue remains in §4 (D1 below).
  - ref2-D4: repaired, as verified above.
  - ref2-D5: repaired, with the wording changed and checker 4 cited.
  - The referee2/CRITIC.md `missing` items are each repaired or disclosed (§0.4). The commit-status row
    is now stale (D2 below).
- **Appendix L4 / `supplement/L4-PROOF.md`.** Re-derived adversarially in full:
  - (P0)–(P2).
  - (P3) at every real point:
    - the base case holds pointwise for $\mathbf 1_{[0,1)}$;
    - the inductive step uses the pointwise hypothesis at $x-s$ and $s$, with term-by-term
      integration;
    - the substitution $v=2s-b$ gives $\frac12M_{p+1}(2x-a-b)$;
    - Pascal's rule finishes it.
  - Lemma 2.1: only the identity term survives, and touching supports are allowed.
  - Lemma 2.2(b): Cauchy–Binet on the finite window $W$.
  - Lemma 2.3: $T^{(q)}U=T^{(q+1)}$.
  - Lemma 3.1: rows $2R$ of $T^{(p)}$, scaled by $2^{(1-p)k}$.
  - Lemma 3.2:
    - the base case $A^{(0)}=I$ needs $j\in\mathbb Z$, which is where integrality enters;
    - the step is (P3) at $2^ry-i$ with $i\in\mathbb Z$;
    - the double sum is finite.
  - Lemma 4: the supports lie in $(2^ry_l-p,2^ry_l]$; strict separation uses $2^r\delta\ge p$; then
    Lemma 2.1 applies.
  - §5: $C=PQ$ with $Q[S,\cdot]=A^{(r)}[J,S]^T$, and every Cauchy–Binet term is $\ge0$.
  - Remark 6.4: reversing both rows and columns gives sign $+1$, $y'$ and $j'$ are increasing, and
    $y'_l-j'_r=k+1+(m-1-r)-s_{m-1-l}$.
  - Remark 6.3, the $\frac12\mathbb Z$ extension: the proof is correct. A $\frac14\mathbb Z$ iteration
    fails because the coefficient matrix on $\frac12\mathbb Z\times\frac12\mathbb Z$ is not TN, which
    is consistent with the negative controls.
  - No limits are taken and no continuity at knots is used. Points on knots are covered for every
    $p\ge1$.
  - The orientation is consistent: rows are coarse indices $j$ and columns are fine indices $i$.

  The proof is complete and correct for its stated Theorem: every $p\ge1$, real increasing $y$, and
  integer increasing $j$.

No blocking or major gap was found in the manuscript or in the appendix.

## Defects

- **D1 (minor), §0.4 ref2-D3 row, §1.4, §4.1–4.4 and §7.1.** The errata table says the kernel offset is
  $\theta$ "throughout §§0.2–7". However, Theorem A in §4.1 is stated for $(m,a)$, §0.2 item 3 states
  it for $(m,\theta)$, and §§4.2–4.4 ($D=a+m-2$, $s_l\ge a+l$, "$a\ge2$") and §7.1 ($K_{6,a}$, $a\le7$)
  keep the bare $a$. Meanwhile §6 uses $a$ for row indices, as in $L(a,b)$ and $a_s$. Nothing clashes
  with $a_0$ any more, so the mathematics is unaffected, but the stated repair is inaccurate.
  *Repair:* write $\theta$ in §4.1–4.4 and §7.1, or say in §0.4 that §4 keeps a generic offset $a$.
- **D2 (minor), §0.4 "no immutable commit" row, §7.2(6) and the Appendix L4 status lines.** These say
  that the version with Appendix L4 is not committed. This exact text, sha256 5529a684…, is in commit
  67b1651. The statement was true when written and is now stale.
  *Repair:* record 67b1651 as the immutable artifact outside the file (ledger or `../README.md`), and
  update §7.2(6) in the next revision.
- **D3 (minor), Appendix L4 "What it does not prove" and `supplement/L4-PROOF.md` Remarks 6.3 and
  6.5(iii).** "Anything for non-integer shifts. There the statement is false" and "Integer shifts
  cannot be replaced by a finer lattice" contradict the supplement's own correct extension: shifts in
  $\frac12\mathbb Z$ remain TN, which my check confirms on 18,000 minors. The statement is false for
  general real shifts and for $\frac13\mathbb Z$ and $\frac14\mathbb Z$. Remark 6.3 also says "the
  counterexample in the task", which is process wording. The Theorem and its proof are unaffected.
  *Repair:* write "false for general real shifts (for example in $\frac13\mathbb Z$ or
  $\frac14\mathbb Z$); shifts in $\frac12\mathbb Z$ remain TN (Remark 6.3)", and drop "in the task".
- **D4 (minor), §0.2 item 5 and the §0.2 table versus §6.3.** The overview identifies C3 with Mao's
  Theorem 2.5 unconditionally. §6.3 makes the identification depend on Mao's definition of
  "admissible", which was not quoted. This affects attribution only.
  *Repair:* add "(under the reading $b_s\le a_s$ of 'admissible', §6.3)" in §0.2.

## Independent checks

Outputs are in `referee3/round1/`. Every command ran under `nice` and `ulimit -v 4000000`, with at most
2 processes at once. Repository files outside `referee3/` were not modified (`git status`).

- **Hashes** (`hash_check_out.txt`, `section8_hashes.sha256`):
  - all 93 rows of §8 match `sha256sum`;
  - the 4 certificate hashes of §4.5 match;
  - the in-text hashes match: the PDF hash in §1.2 against `primary-quotes.md`, Appendix L4, and
    `73a03404…` at 23387bc;
  - the §8 table differs from 24d0e7c's 55 rows exactly in the 3 changed and 38 new rows that §8
    states;
  - every pinned file is tracked in git.
- **`supplement/l4_proof_checks.py`** (`l4_proof_checks_rerun.txt`): `TOTAL 1074888 checks, 0
  failures`, `ALL PASS`, 17 s. The output is identical to `supplement/l4_proof_checks_out.txt` apart
  from timings and the recorded header and trailer lines.
- **`checker/verify.py`** (`verify_rerun.txt`): `VERIFIED`, 54 s. C8 (5,7) reports 3068 leaves,
  200,121,493 minors and 455 all-zero leaves, and C9a–e pass.
- **`certifier/check.py`** (`check_small_out.txt`, `check_m5_p0_out.txt`, `check_m5_p1_out.txt`): the
  small certificates are OK. The two (5,7) halves give leaves 1539 + 1529 and minors 100171918 +
  99949575, max level 1, in 154 s wall.
- **`checker-c/run_all.sh`**, run in a scratch copy with the certificates read in place
  (`checkerc_run_all_out.txt`):
  - all four certificates `VERIFIED`, with zero minors 3/4302/387642/113713348;
  - NEGCTL (a)–(e) rejected;
  - the sweep rejects 4/4, 17/17 and 18/18;
  - 71 s.
- **`certifier/strict_check.py`** (`strict_check_rerun.txt`): all strict checks pass, 5 s.
- **`manuscript-aux/aux_checks.py`** (`aux_checks_rerun.txt`): all aux checks pass, 65 s.
- **Own exact check `my_checks.py`** (`my_checks_out.txt`): Fraction and integer arithmetic only,
  written without reading the authors' scripts. 282,707 checks, 0 failures, 52 s.
  - *Manuscript:*
    - L1 for $N<20$;
    - all 17 S1 values, with minimum $=\prod M_{\theta+l}(\frac12)$;
    - all 37 S2 values;
    - the §4.1 sharpness values, including the new exact $K_{4,4}=-667041940325/2202187113462984893005824$;
    - top and zero-block counts 3/56/330/3003 and 1/8/55/455;
    - case (iii) triangularity;
    - 1,625 Lemma T determinants ($p\le25$);
    - Theorem B for $n+m-1\le40$;
    - the Theorem 1 sign pattern on all 40,185 minors of order $\le5$ with indices $\le8$.
  - *Appendix L4:*
    - (P3) on $\frac1{16}\mathbb Z$, knots included, for $p\le10$;
    - $A^{(r)}$ rows from the generating function $2^{r(1-p)}(1+\dots+z^{2^r-1})^p$, equal to the
      matrix-product rows;
    - the Lemma 3.2 identity at 6,012 dyadic points, knots included;
    - 13,710 TN minors of $A^{(r)}$;
    - the reduced Cauchy–Binet expansion of §5 equal to $\det C$ in 751 cases on knot, unit-spaced,
      clustered ($\frac1{64}$), dyadic and generic points, with all 181,534 terms $\ge0$;
    - the Remark 6.4 reorientation;
    - an exhaustive $p=1$ grid (13,000 minors);
    - the $\frac12\mathbb Z$ extension (18,000 minors);
    - a $\frac14\mathbb Z$ negative control for $p=1$ ($\det=-1$).
- **Not re-run here:**
  - `checker-c/full_xcheck_m5.sh`;
  - `critic/l4_check.py`;
  - C4;
  - `referee2/round1/my_kcheck.py`;
  - `referee/ref_identity*.py`;
  - generator regeneration.

  None of them is needed for the reviewed claims beyond what is listed above.

## Status boundary

- **Proved, subject to the trust base below.** This is the target, for all naturals
  $a_0<\dots<a_4$ and $b_0<\dots<b_4$: $\det(E(a_i,b_j))\ge0$. More generally, every minor of $E$ of
  order $\le5$ is $\ge0$, and it is $>0$ iff $b_s\le a_s$.
- **What it rests on:**
  - **L4-TN.** The manuscript cites it with a secondary-only pin. `supplement/L4-PROOF.md` gives a
    self-contained proof that this review accepts, so L4-TN no longer needs the citation. The
    manuscript text at this hash still labels the appendix "pending referee review". A later revision
    can promote it.
  - **Exact computations.** The four Theorem A certificates were re-verified today by
    `certifier/check.py`, `checker/verify.py` and `checker-c/kcheck`. S1 and S2 were recomputed by my
    own code.
  - **Self-contained arguments.** All were re-derived.
- **Trust base:** CPython, gcc, GMP and the hardware.
- **Not covered:**
  - no Lean proof of `MC.Claim`;
  - orders $\ge6$ and Brenti's full conjecture;
  - C4 and Theorem G (not used);
  - the primary texts of the L4 sources and of Brenti 1995 (attribution only).
- **Review status.** This referee ran under the same operator as the authors and earlier referees. The
  verdict does not meet the project's requirement of independent review by a different GitHub owner.
