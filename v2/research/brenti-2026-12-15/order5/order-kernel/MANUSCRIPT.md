Status: unverified candidate, computer-assisted, no Lean formalisation, not reviewed by a different GitHub owner.

# Brenti's total-positivity conjecture for the Eulerian triangle at order five: a computer-assisted proof through a B-spline order kernel

Date: 2026-12-15. Every path in this file is relative to `order-kernel/`, that is to
`v2/research/brenti-2026-12-15/order5/order-kernel/`. This is the single manuscript for the argument
(round-1 defect D1). It restates, re-derives and cross-references the evidence that is spread over
`../../../../runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md` (the "run PROOF.md"),
`theory/PROOF-DRAFT.md`, `certifier/`, `checker/`, `checker-c/`, `referee/`, `referee2/`, `referee3/`,
`critic/`, `supplement/`, `literature/` and `CITATIONS.md`. The auxiliary checks in `manuscript-aux/`
were written for it.
Lemma T (§3.4) keeps the strictness step free of any citation. Appendix L4 does the same for the
collocation factor.

**This revision.** This is the second errata revision. It revises the manuscript with sha256
`5529a684d804ba7cff3f1d8ffa1cd1e16b0ac48fec7fa0d34ab7a810a07e7cec`, committed in 67b1651. The
review record of that version is `referee3/round1/REPORT.md`. It was written by a fresh referee under
the same operator, and its verdict is pass with four minor defects, cited below as ref3-D1 … ref3-D4.
Its verdict on Appendix L4 (`supplement/L4-PROOF.md` at sha256 `ed188437…`) is **accepted**. This
revision repairs the four defects (§0.5) and records that acceptance. L4-TN is now proved in the
supplement, and the classical citations of §3.2 are kept for attribution. The mathematics of §§2–6 is
unchanged. referee3's verdicts bind the old hashes only, so the diffs need a fresh check (§7.2(5)).

The version with sha256 5529a684… was itself the errata revision of the manuscript with sha256
`1c03926209b3b0b9cbb657f2461e3a9389cbf927570dcaad6e76b4b7258ec630`, committed in 24d0e7c. The
review record of that older version is `referee2/REPORT.md` (a fresh referee under the same operator;
pass with five minor defects, cited below as ref2-D1 … ref2-D5), and its completeness critic is
`referee2/CRITIC.md`. Those repairs are listed in §0.4. They quote Brenti's conjecture from the primary
text (`literature/primary-quotes.md`), rename the kernel offset $\theta$ (§1.4) and correct attributions
and wording.

## 0. Overview

### 0.1 Result

Let $E(n,k)$ be the number of permutations of $[n+1]$ with exactly $k$ descents ($n,k\in\mathbb N$),
so $E(n,k)=0$ for $k>n$.

> **Theorem 1.** For all naturals $a_0<a_1<\dots<a_4$ and $b_0<b_1<\dots<b_4$,
> $$\det\big(E(a_i,b_j)\big)_{0\le i,j\le 4}\ \ge\ 0 .$$
> More precisely, for every $r\le5$, every $r\times r$ minor $\det(E(a_i,b_j))_{i,j<r}$ is $\ge0$, and it
> is $>0$ if and only if $b_s\le a_s$ for every $s$.

### 0.2 Structure of the proof

For $1\le m\le 5$ put $D_m(n,k)=\det(E(n+i,k+j))_{0\le i,j<m}$ (contiguous minors), and fix
the kernel offset $\theta(m)=1,4,5,7$ for $m=2,3,4,5$ (§1.4).

1. **Integral representation (L1–L3, proved in §2).** For $n\ge \theta-1$ and $p=n+2-\theta$,
   $D_m(n,k)=\prod_{i<m}(n+i+1)!\int_{s_0<\dots<s_{m-1}}K_{m,\theta}(s)\,G_{p,k}(s)\,ds$, with the order
   kernel $K_{m,\theta}(s)=\det[M_{\theta+i}(s_l)]$ and the collocation factor
   $G_{p,k}(s)=\det[M_p(k+1+j-s_l)]$. Here $M_q$ is the cardinal B-spline of order $q$.
2. **Collocation factor (L4, §3).** $G_{p,k}\ge0$ on ordered points. This is the classical total
   nonnegativity of B-spline collocation matrices (L4-TN). §3.2 cites it with a secondary-only pin.
   For integer knots and every $p\ge1$ it is proved in `supplement/L4-PROOF.md` (Appendix L4).
   referee3 re-derived that proof and accepted it (same operator). So the proof no longer rests on an
   external theorem, and the citations are kept for attribution. Strict
   positivity of $G$ at the points the proof uses is proved here, by Lemma 3.2 and Lemma T (whose
   content is classical, §3.4). It does not need the Schoenberg–Whitney criterion.
3. **Theorem A (computer-assisted, §4).** $K_{m,\theta}\ge0$ on ordered points for
   $(m,\theta)\in\{(2,1),(3,4),(4,5),(5,7)\}$. The proof is a Bernstein-subdivision certificate. Three
   checkers with separate code bases verify it exactly, and so does a fourth, written by referee2 (§4.6).
   All four ran under one operator.
4. **Theorem B (strictness, §5).** $D_m(n,k)>0$ for all $1\le m\le5$ and $0\le k\le n$. This follows
   from items 1–3, the exact values S1 of $K$ at half-integer staircases, and the exact values S2 for the
   finite range $n\le \theta-2$.
5. **Fekete-type reduction (C1–C3, proved in §6).** Strict positivity of the contiguous minors of
   order $\le r$ is **sufficient** for: every minor of order $\le r$ is $\ge0$, and $>0$ iff admissible.
   With $r=5$ this gives Theorem 1. C3 is the same statement as Mao's Theorem 2.5 (under the reading
   $b_s\le a_s$ of "admissible", §6.3). The proof given here is self-contained.

| id | statement | status | section | evidence |
|---|---|---|---|---|
| L0 | Eulerian recurrence; $E(n,k)>0$ iff $0\le k\le n$ | proved | 2.1 | `manuscript-aux/aux_checks_out.txt` P0 |
| L1 | $E(N,k)=(N+1)!\,M_{N+2}(k+1)$ | proved | 2.2 | `aux_checks` L1, `certifier/strict_check.py` T1, `checker/verify.py` C0b, `checker-c` selftest |
| L2 | $M_a*M_b=M_{a+b}$ | proved | 2.3 | |
| L3, R1 | basic composition formula; integral representation | proved | 2.4 | exact checks `referee/ref_identity.py`, `referee/ref_identity5.py` (round-1 D5), `referee2/round1/my_r1.py` |
| L4-TN | $\det[M_p(y_l-j_r)]\ge0$ | proved in `supplement/L4-PROOF.md` (Appendix L4), accepted by referee3 (same operator); classical, cited for attribution with a secondary pin | 3.2, App. L4 | referee3's re-derivation `referee3/round1/REPORT.md`; bounded exact checks `critic/l4_check.py`, `referee2/round1/my_l4.py`; for the Appendix L4 proof, `supplement/l4_proof_checks.py` and `referee3/round1/my_checks.py` |
| Lemma 3.2 | $G$ triangular with positive diagonal on the two strips | proved | 3.3 | `critic/l4_check.py` part T, `aux_checks` W |
| Lemma T | $G>0$ at every half-integer staircase in the window | proved; content classical (Aissen–Schoenberg–Whitney 1952, Edrei 1953; Brenti 1994); re-derived by referee2 | 3.4 | `aux_checks` T1–T3, `critic/l4_check.py` part C, `referee2/round1/my_strict.py` part T |
| A | $K_{m,\theta}\ge0$ | computer-assisted | 4 | 4 certificates, 4 checkers |
| S1 | $K_{m,\theta}(\sigma+l)_{l<m}>0$, $\sigma\in\{\frac12,\dots,\theta-\frac12\}$ | exact computation | 5.2 | `strict_check.py`, `verify.py`, `aux_checks`, `referee2/round1/my_strict.py` |
| S2 | $D_m(n,k)>0$ for $n\le \theta-2$ | exact computation | 5.3 | same |
| B | $D_m(n,k)>0$ for all $m\le5$, $0\le k\le n$ | proved from the above | 5.4 | |
| C1–C3 | zero block, three-term identity, reduction (C3 is Mao's Thm 2.5, under the reading $b_s\le a_s$ of "admissible", §6.3) | proved | 6 | `referee/ref_misc_out.txt` (random checks of C2), `referee2/round1/my_c3.py` (C2, the C3 steps, and all minors of order $\le5$ with indices $\le12$) |

### 0.3 Repair of the round-1 referee's defects

The labels D1–D6 in this subsection are those of the round-1 referee (`referee/REPORT.md`), who reviewed
the pre-manuscript documents; the round-1 critic is `critic/REPORT.md`. These repairs were first made in
the revision with sha256 1c03….

| defect | what was wrong | repair in this file |
|---|---|---|
| D1 | no single manuscript | this file states and proves every link, and points to the evidence for every computation |
| D2 | L4 citation not pinned to theorem numbers | §3.2 states L4-TN with exact hypotheses and pins it to Karlin 1968, Ch. 10, Thm 4.1, de Boor 1976, de Boor–DeVore 1985, Thm 2, and Floater 2022, Thm 2. **The pin is secondary only:** no primary text was read and no page numbers were obtained (`CITATIONS.md` §2a). Strictness no longer depends on a citation (§3.3–3.4). Since this revision, L4-TN itself is proved in Appendix L4, which referee3 accepted, so the pin is needed for attribution only. The Schoenberg–Whitney 1953 paper is no longer cited for strictness: its main theorem concerns Pólya frequency functions, and $M_p$ is not one. It is mentioned only as the historical origin of the criterion (§3.5) |
| D3 | "equivalent" where only "sufficient" holds | §6.3 states C3 as a sufficient condition and gives the counterexample to the converse for general triangular matrices |
| D4 | `stats.minors` disagrees with the leaf counts; `stats.time` makes hashes vary | §4.7: `stats.minors` also counts the minors evaluated at split nodes (recomputed exactly). `stats.time` is wall time; regenerated files are byte-identical apart from that value (checked today). No certificate file was edited |
| D5 | midpoint rule cited for R1 | §2.5 cites the exact rational checks `referee/ref_identity.py` (17 cases) and `referee/ref_identity5.py` (5 cases, including $m=5$, $\theta=7$), re-run today |
| D6 | gluing Theorem G in the main proof | Theorem G is not used anywhere here. `theory/PROOF-DRAFT.md` §5 is unreviewed supplementary material only (§7.1) |

### 0.4 Errata for referee2, repaired in the previous revision

The defects ref2-D1 … ref2-D5 are from `referee2/REPORT.md`. The critic items are from the `missing` list
of `referee2/CRITIC.md`. Both refer to sha256 1c03…. The repairs were made in the revision with sha256
5529a684… and are carried over. referee3 checked them (`referee3/round1/REPORT.md`). Rows that this
revision updates say so.

| source | item | repair in this file |
|---|---|---|
| ref2-D1 | L4-TN pinned only through secondary sources | The citation is unchanged. Appendix L4 records a self-contained proof of L4-TN for integer knots and every $p\ge1$ (`supplement/L4-PROOF.md`), written separately. *Updated in this revision:* referee3 re-derived that proof and accepted it, so ref2-D1 is closed at the level of a same-operator review. L4-TN now rests on the supplement, and the citation is attribution (§3.2, §7.2(1)). §3.7 and §7.2(1) agree on where L4-TN is used |
| ref2-D2 | Lemma T called "new"; Brenti 1994 cited "from memory" | "New" is dropped. The content is attributed to Aissen–Schoenberg–Whitney 1952 and Edrei 1953 (total nonnegativity of Toeplitz matrices of real-rooted sequences) and to Brenti 1994 (real-rootedness of the type-B Eulerian polynomials). The self-contained proof is kept, and the file now records that referee2 re-derived it (§3.4). The bibliographic data are still from memory |
| ref2-D3 | $a_0$ was both a row index and the kernel offset | The kernel offset is now $\theta=\theta(m)$ throughout §§0.2–7. $a_0$ is only a row index of Theorem 1 (§1.4). *Updated in this revision (ref3-D1):* the definition of $K$ in §1.4, Theorem A and §§4.1–4.4, and §7.1 had kept a bare $a$; they now write $\theta$ as well |
| ref2-D4 | stale `checker/manifest.json` (5 entries) and `certifier/manifest.json` (1 entry) | Both regenerated today with current sha256 values and a `note` field (§7.2(4)) |
| ref2-D5 | "separately written" cannot be checked from the files | Reworded to "separate code bases"; statements about authorship are marked as the authors' own. `referee2/round1/my_kcheck.py` is cited as a fourth implementation (§4.5–4.6) |
| critic | primary statement not read | Conjecture 2.12 is quoted verbatim. The index convention (no shift) and the origin (JCTA 1995, Conj. 6.10) are settled (§1.2–1.3). Mao's Theorem 1.1 and Remark 1.2 are quoted verbatim (§1.3, §6.5) |
| critic | missing attributions | Mao Thm 2.5 is cited for C3, with Fekete, Gasca–Peña and Zhang as context (§6.3). Curry–Schoenberg is cited for L2 (§2.3). Schoenberg–Whitney 1953 is kept as historical origin (§3.5). The internal precedent `../../monotone-3/README.md` and the 48-column result of `strip.md` are disclosed (§6.6) |
| critic | wrong command for the C4 log | §7.3 row 12 names the harness checker that produced `referee/rerun_C4_N600.txt`, and its sha256 is pinned in §8 |
| critic | §4.5 credited all-zero leaves to every checker | §4.5 now says which checker reports which count. `certifier/check.py` does not report all-zero leaves |
| critic | §7.2(1) contradicted §3.7 | Within the proof, L4-TN is used for every $n\ge\theta(m)$, i.e. every $p\ge2$. The bound $n+m-1>600$ rests on C4, which the proof does not use (§3.7, §7.2(1)) |
| critic | Lemma T still called "unreviewed" | It now says Lemma T was re-derived by referee2 (same operator) |
| critic | unverifiable process claim | The 144 s / 67 s timings from an overwritten log are no longer cited (§4.6) |
| critic | review record not persisted | `referee2/REPORT.md` and `referee2/CRITIC.md` are the record for sha256 1c03…; `referee/REPORT.md` and `critic/REPORT.md` are the round-1 record. All four are committed (24d0e7c) and pinned in §8 |
| critic | no immutable commit | The revision with sha256 1c03… and its evidence are committed in 24d0e7c, and `literature/primary-quotes.md` in d1e110e. An intermediate state is in 23387bc. *Updated in this revision (ref3-D2):* the revision with Appendix L4, sha256 5529a684…, is in 67b1651. This revision is not yet committed (§7.2(6)) |
| critic | `../README.md` stale | The operator updated it in d1e110e. It is outside this file and not edited here. It does not yet record 67b1651, and it will need this revision's hash and commit once this revision is committed (§7.2(6)) |
| critic | hash decision | The revision 5529a684… had a new hash, so referee2's verdict did not carry over automatically. referee3 then reviewed that revision (§7.2(5)) |

### 0.5 Errata for referee3, repaired in this revision

The defects ref3-D1 … ref3-D4 and the appendix verdict are from `referee3/round1/REPORT.md`, which
reviewed sha256 5529a684… (commit 67b1651). referee3 ran under the same operator. All four defects are
minor, and none affects the mathematics.

| source | item | repair in this file |
|---|---|---|
| ref3-D1 | §0.4 said the kernel offset is $\theta$ "throughout §§0.2–7", but §1.4 defined $K_{m,a}$, Theorem A (§4.1) was stated for $(m,a)$, and §§4.2–4.4 and §7.1 kept a bare $a$ | $\theta$ is now written in the definition of $K_{m,\theta}$ (§1.4), in Theorem A and its sharpness statement (§4.1), in §§4.2–4.4 and in §7.1. In formulas, $a$ now denotes only row indices (Theorem 1, §§1.4, 6) and the generic orders of L2 (§2.3). The code, certificate fields and file names still say `a` (§1.4, §4.5) |
| ref3-D2 | §0.4, §7.2(6) and Appendix L4 said the version with Appendix L4 is not committed, but sha256 5529a684… is in 67b1651 | §0.4, §7.2(6) and Appendix L4 now record 67b1651 as the immutable artifact of the reviewed version. This revision and the revised supplement are not yet committed. Recording 67b1651 in `../README.md` is left to the operator, since that file is outside this one (§7.2(6)) |
| ref3-D3 | Appendix L4 and `supplement/L4-PROOF.md` Remarks 6.3 and 6.5(iii) called the statement false for "anything for non-integer shifts" and said integer shifts "cannot be replaced by a finer lattice", which contradicts the supplement's own $\frac12\mathbb Z$ extension. Remark 6.3 also had process wording ("in the task") | Appendix L4 now says that the statement is false for general real shifts (for example in $\frac13\mathbb Z$ or $\frac14\mathbb Z$) and that shifts in $\frac12\mathbb Z$ remain TN (Remark 6.3). The supplement's Remarks 6.3 and 6.5(iii) are corrected in the same way, and "in the task" is dropped. The supplement is therefore marked as revised after review (Appendix L4, §7.2(5)). §3.5 uses the same wording |
| ref3-D4 | §0.2 identified C3 with Mao's Theorem 2.5 without qualification, while §6.3 makes this depend on Mao's definition of "admissible", which is not among the quoted passages | §0.2 item 5 and the §0.2 table now add "under the reading $b_s\le a_s$ of 'admissible', §6.3" |
| ref3, appendix verdict | `supplement/L4-PROOF.md` at sha256 `ed188437…` accepted | The acceptance is recorded in §0.2 (item 2 and table), §3.2, §3.7, §5.4, §7.2(1), §8 and Appendix L4. L4-TN is now proved in the supplement, and the classical citations are attribution. referee3 ran under the same operator, so review by a different GitHub owner is still needed (§7.2(7)) |

## 1. Statement

### 1.1 The Eulerian triangle

$E(n,k)$ counts permutations of $\{1,\dots,n+1\}$ with exactly $k$ descents. The first rows are
$(1)$, $(1,1)$, $(1,4,1)$, $(1,11,11,1)$. Set $E(n,k)=0$ for $k<0$ or $k>n$.

### 1.2 Brenti's conjecture: source and verbatim statement

The source is F. Brenti, *Some open problems on Coxeter groups and unimodality*, arXiv:2410.09897v1, §2,
printed page 10; it was published in Proc. Sympos. Pure Math. 110 (2024). The quotations below are
verbatim from `literature/primary-quotes.md`. That file extracted them with `pdftotext` from the arXiv
PDF (sha256 `b2057e1d98f5d0c0c89816bf9d63276e23f99c05fabb21f069f77583861db10b`), retrieved on 2026-12-15
from arXiv's public bulk-data mirror. The PDF is not committed.

Brenti's definition (p. 9 of the PDF text):

> "A real (finite or infinite) matrix A := (A_{i,j})_{i,j∈N} is said to be totally positive (or, TP, for
> short, sometimes more appropriately called totally nonnegative, [62]) if all the minors of A have
> nonnegative determinant."

The setup and the conjecture:

> "For n ∈ P and k ∈ N let A(n, k) be the corresponding Eulerian number (so, A(n, k) is the number of
> permutations in S_n that have k descents). The following conjecture was first put forward in [25, Conj.
> 6.10].
>
> Conjecture 2.12. The matrix A := (A(n + 1, k))_{n,k∈N} is totally positive.
>
> It has been checked that (A(n + 1, k))_{0≤n,k≤44} is TP."

Brenti's reference [25] reads: "F. Brenti, Combinatorics and total positivity, J. Combin. Theory Ser. A,
71 (1995), 175–218."

**Index convention (settled).** Descents are counted from 0: $k\in\mathbb N$, and the finite check
includes $n=k=0$. So $A(n+1,k)$ is the number of permutations of $[n+1]$ with exactly $k$ descents, and
Brenti's matrix is exactly $E$, with $E(n,k)=0$ for $k>n$. There is no index shift and no extra zero row
or column. The alternative readings that the revision with sha256 1c03… had to allow for (a 1-based
descent count, or rows starting at $n=1$) do not arise.

**Origin (settled).** By Brenti's own statement, the conjecture first appeared as Conjecture 6.10 of his
paper in J. Combin. Theory Ser. A 71 (1995). Some secondary sources date it "1996", which had suggested
the 1996 Kluwer chapter (`CITATIONS.md` §1.2). The primary text does not support that dating. The 1995
paper itself was not opened, so its Conjecture 6.10 is cited through Brenti 2024.

**Terminology.** "Totally positive" in Brenti's sense means that every minor is $\ge0$, i.e. totally
nonnegative. TP$_r$ means that every minor of order $\le r$ is $\ge0$. This is Mao's usage, seen at
snippet level only (`CITATIONS.md` §1.1).

### 1.3 How the order-five claim sits inside the conjecture

- Brenti's matrix $(A(n+1,k))_{n,k\in\mathbb N}$ is exactly $E$ (§1.2). So TP$_r$ of $E$ is precisely the
  order-$\le r$ case of Conjecture 2.12.
- The campaign target (`../../../../bank/open/brenti-order5.json`, Lean `Claim` in
  `../../../../lean/brenti-order5/Statement.lean`) is the statement of Theorem 1 for minors of order
  exactly 5. Theorem 1 proves TP$_5$: all minors of order $\le5$ are $\ge0$, with the exact sign pattern.
- Brenti's conjecture is TP$_r$ for every $r$. Theorem 1 is its $r\le5$ case. Published progress stops
  at $r=3$. Mao, arXiv:2608.29224v1, Theorem 1.1 (verbatim, `literature/primary-quotes.md`): "The
  Eulerian triangle is totally positive of order 3. Moreover, every admissible minor of order at most 3
  is strictly positive." For $r=4$ see §6.5.

### 1.4 Notation

- For finite increasing index tuples $\alpha=(a_1<\dots<a_m)$ and $\beta=(b_1<\dots<b_m)$,
  $[\alpha\mid\beta]=\det(L(a_i,b_j))_{i,j}$ for the matrix $L$ under discussion, with rows and columns
  always in increasing order. The minor is **admissible** if $b_s\le a_s$ for all $s$. The
  **dispersion** of $\alpha$ is $d(\alpha)=a_m-a_1-(m-1)\ge0$; $d(\alpha)=0$ means consecutive indices.
- $D_m(n,k)=\det(E(n+i,k+j))_{0\le i,j<m}$. It is admissible iff $k\le n$.
- $M_1=\mathbf 1_{[0,1)}$ and $M_{q+1}=M_q*M_1$, i.e. $M_{q+1}(x)=\int_0^1M_q(x-u)\,du=\int_{x-1}^xM_q$.
  This is the cardinal B-spline of order $q$ (degree $q-1$) with knots $0,1,\dots,q$.
- For integers $m,\theta\ge1$, $K_{m,\theta}(s)=\det[M_{\theta+i}(s_l)]_{i,l=0}^{m-1}$ (rows are orders,
  columns are points) and
  $G_{p,k}(s)=\det[M_p(k+1+j-s_l)]_{l,j=0}^{m-1}$ (rows are points). Points are always ordered,
  $s_0<s_1<\dots<s_{m-1}$.
- $\Sigma_\theta=\{\tfrac12,\tfrac32,\dots,\theta-\tfrac12\}$, and $s^\sigma=(\sigma,\sigma+1,\dots,\sigma+m-1)$.
- In Theorem 1 the letters $a_i,b_j$ are row and column indices, as in the target statement. From here
  on, minors are indexed by $\alpha=(a_1<\dots<a_m)$ and $\beta=(b_1<\dots<b_m)$.
- The **kernel offset** is written $\theta$. The values chosen in the proof are $\theta(m)=1,4,5,7$ for
  $m=2,3,4,5$ (§0.2). Other values of $\theta$ occur only in the sharpness statements (§4.1, §7.1). The
  offset has nothing to do with the row indices $a_i$. The revision with sha256 1c03… called it $a_0$
  (ref2-D3), and the revision with sha256 5529a684… still wrote a bare $a$ in §§1.4, 4.1–4.4 and 7.1
  (ref3-D1). The code, logs, certificate fields and file names still call it `a0` or `a`; for example,
  `cert_m5_a7.json` is the certificate for $\theta=7$.

## 2. The integral representation (L1–L3)

### 2.1 L0: the Eulerian recurrence

**L0.** $E(0,0)=1$, and for $n\ge1$ and all integers $k$,
$E(n,k)=(k+1)E(n-1,k)+(n-k+1)E(n-1,k-1)$. Moreover $E(n,k)>0$ iff $0\le k\le n$.

*Proof.* Delete the letter $n+1$ from a permutation of $[n+1]$. This gives a permutation $w$ of $[n]$,
and $w$ has $n+1$ slots where $n+1$ can be reinserted. If $w$ has $j$ descents, inserting $n+1$ at the end
or inside a descent keeps $j$ descents ($j+1$ slots). Inserting it at the front or inside an ascent gives
$j+1$ descents ($n-j$ slots). Hence $E(n,k)=(k+1)E(n-1,k)+(n-(k-1))E(n-1,k-1)$. For $0\le k\le n$ the
identity permutation (for $k=0$), or induction on $n$ using the first term (for $k\le n-1$) or the
second term (for $k=n$), gives $E(n,k)>0$. ∎

`manuscript-aux/aux_checks.py` part P0 compares the recurrence with a brute-force descent count for
$n\le7$.

### 2.2 Cardinal B-splines and L1

**(F1) Truncated powers.** With $(y)_+^0=\mathbf 1[y\ge0]$,
$$M_q(x)=\frac1{(q-1)!}\sum_{i=0}^{q}(-1)^i\binom qi(x-i)_+^{q-1}.$$
*Proof.* For $q=1$ the right side is $\mathbf 1[x\ge0]-\mathbf 1[x\ge1]=M_1(x)$. If it holds for $q$, then
$\int_{x-1}^x(y-i)_+^{q-1}dy=[(x-i)_+^q-(x-i-1)_+^q]/q$, also for $q-1=0$. So
$M_{q+1}(x)=\frac1{q!}\sum_i(-1)^i\big[\binom qi+\binom q{i-1}\big](x-i)_+^q$, and Pascal's rule finishes
the induction. ∎

**(F2) Elementary properties.**
- $M_q(x)=0$ for $x<0$ and for $x\ge q$. By induction, $\int_{x-1}^xM_q=0$ when $x\le0$ or $x-1\ge q$.
- On each cell $[c,c+1)$, $M_q$ is a polynomial of degree $\le q-1$, by (F1).
- $M_q(x)=x^{q-1}/(q-1)!$ on $[0,1)$, from the $i=0$ term of (F1). In particular
  $M_q(\tfrac12)=2^{1-q}/(q-1)!>0$.
- $M_q$ is continuous for $q\ge2$, as an integral of a bounded function.

**(F3) Symmetry.** For $q\ge2$, $M_q(x)=M_q(q-x)$ for all $x$. *Proof.* $M_1(x)=M_1(1-x)$ except at
$x\in\{0,1\}$. If $M_q(y)=M_q(q-y)$ for almost every $y$, then
$M_{q+1}(q+1-x)=\int_0^1M_q(q+1-x-u)\,du=\int_0^1M_q(x-1+u)\,du=\int_0^1M_q(x-v)\,dv=M_{q+1}(x)$
for every $x$. ∎

**(F4) Cox–de Boor.** For $q\ge2$ and every real $x$,
$(q-1)M_q(x)=x\,M_{q-1}(x)+(q-x)\,M_{q-1}(x-1)$.
*Proof.* Insert (F1) for $q-1$ into the right side and shift the summation index in the second sum. The
coefficient of $(-1)^i(x-i)_+^{q-2}/(q-2)!$ is
$x\binom{q-1}i-(q-x)\binom{q-1}{i-1}=x\binom qi-q\binom{q-1}{i-1}=(x-i)\binom qi$,
because $q\binom{q-1}{i-1}=i\binom qi$. Finally $(x-i)(x-i)_+^{q-2}=(x-i)_+^{q-1}$, including $q=2$. The
sum is $(q-1)M_q(x)$ by (F1). ∎

**L1.** For all $N\ge0$ and all integers $k$, $E(N,k)=(N+1)!\,M_{N+2}(k+1)$.
*Proof.* Put $F(N,k)=(N+1)!M_{N+2}(k+1)$. Apply (F4) with $q=N+2$ and $x=k+1$, and multiply by $N!$:
$F(N,k)=(k+1)F(N-1,k)+(N+1-k)F(N-1,k-1)$ for $N\ge1$. This is the recurrence L0. The initial row is
$F(0,k)=M_2(k+1)=\delta_{k0}$ ($M_2$ is the hat function with $M_2(1)=1$ and $M_2(0)=M_2(2)=0$), which
is $E(0,k)$. Both sides vanish for $k<0$ and $k>N$ by (F2) and L0. Induction on $N$ gives $F=E$. ∎

Exact checks: `aux_checks.py` L1 ($N<30$, $-2\le k\le N+2$), `certifier/strict_check.py` T1 ($N\le25$),
`checker/verify.py` C0b ($N\le12$), `checker-c` selftest.eulerian ($N\le12$, from both adjacent pieces).
The identity is classical in other forms (Laplace/Stanley slab volumes; Wang–Xu–Xu, arXiv:0808.2349,
Thm 1.1; GKP (6.38)). Those citations are attribution only.

### 2.3 L2: convolution

**L2.** For integers $a,b\ge1$, $M_a*M_b=M_{a+b}$ at every point.
*Proof.* Convolution of bounded, compactly supported measurable functions is defined at every point, and
it is associative there by Fubini. Induct on $b$: $b=1$ is the definition, and
$M_a*M_{b+1}=M_a*(M_b*M_1)=(M_a*M_b)*M_1=M_{a+b}*M_1=M_{a+b+1}$. ∎

The identity is classical: H. B. Curry and I. J. Schoenberg, J. Analyse Math. 17 (1966) 71–107. The
citation is attribution only, and its bibliographic data are from `CITATIONS.md` §2(g).

Fix $\theta\ge1$ and $n\ge \theta-1$, and put $p=n+2-\theta\ge1$. Since $(\theta+i)+p=n+i+2$, L1 and L2 give
$$E(n+i,k+j)=(n+i+1)!\int_{\mathbb R}M_{\theta+i}(s)\,M_p(k+1+j-s)\,ds .\tag{2.1}$$

### 2.4 L3: basic composition formula, and the representation R1

**L3 (Andréief 1886; Karlin 1968, Ch. 1, Eq. (2.5); attribution only).** Let $f_i,g_j$ ($0\le i,j<m$) be
bounded, measurable and compactly supported on $\mathbb R$. Then
$$\det\Big[\int f_i\,g_j\Big]_{i,j}=\int_{s_0<\dots<s_{m-1}}\det[f_i(s_l)]_{i,l}\;\det[g_j(s_l)]_{l,j}\,ds .$$
*Proof.* Expand the left side over permutations $\pi$ and use Fubini (the integrands are bounded with
compact support):
$$\det\Big[\int f_ig_j\Big]=\sum_\pi\operatorname{sgn}\pi\prod_i\int f_i\,g_{\pi(i)}=\int_{\mathbb R^m}\prod_if_i(s_i)\,\det[g_j(s_i)]_{i,j}\,ds.$$
Split $\mathbb R^m$ into the $m!$ open chambers $\{s_{\tau(0)}<\dots<s_{\tau(m-1)}\}$. The diagonals have
measure zero. On the chamber of $\tau$, substitute $u_l=s_{\tau(l)}$. The matrix $[g_j(s_i)]_{i,j}$ is
$[g_j(u_l)]_{l,j}$ with its rows permuted by $\tau^{-1}$, so its determinant is
$\operatorname{sgn}\tau\cdot\det[g_j(u_l)]$. Summing over $\tau$ gives
$\sum_\tau\operatorname{sgn}\tau\prod_lf_{\tau(l)}(u_l)=\det[f_i(u_l)]_{i,l}$. ∎

No continuity is needed, so $p=1$ and $\theta=1$ (indicator functions) are allowed. Apply L3 to
$f_i=M_{\theta+i}$ and $g_j(s)=M_p(k+1+j-s)$, and pull the row factors $(n+i+1)!$ out of (2.1):

> **R1.** For $\theta\ge1$, $m\ge1$, $n\ge \theta-1$, $p=n+2-\theta$ and every integer $k$,
> $$D_m(n,k)=\prod_{i<m}(n+i+1)!\;\int_{s_0<\dots<s_{m-1}}K_{m,\theta}(s)\,G_{p,k}(s)\,ds .$$

### 2.5 Exact check of R1 (round-1 D5)

The run PROOF.md and the theory draft checked R1 with a midpoint rule (`theory/identity_check.py`). That
check is superseded. The exact checks are:

- `referee/ref_identity.py`: exact rational integration of the piecewise-polynomial integrand over all
  ordered cell patterns, compared with Bareiss determinants of Eulerian numbers. 17 cases with
  $m=2,3,4$ and $\theta\in\{1,2,3,4,5\}$. They include $p=1$, $k=0$ and $k=n$; for example
  $(m,n,k,\theta)=(4,7,3,5)$ gives $D=923997656073147734232$ on both sides.
- `referee/ref_identity5.py`: the same by symmetrisation inside equal cells. 5 cases, including
  $(m,n,k,\theta)=(5,6,0,7)$, $(5,6,6,7)$ ($p=1$) and $(5,8,3,7)$. The last gives
  $D=964113981417189254044351580831352$ on both sides.

Every case prints `EQUAL` (`referee/ref_identity_out.txt`, `referee/ref_identity5_out.txt`). Both were
re-run on 2026-12-15 in 47 s and 27 s (`manuscript-aux/rerun_out.txt`). Separately, referee2 integrated
R1 exactly with sympy in 13 cases (`referee2/round1/my_r1.py`, `my_r1_out.txt`). They include $p=1$ and
offsets at which $K_{m,\theta}$ takes negative values, such as $(m,\theta,n,k)=(3,3,4,2)$. All 13 print
`EQUAL`; a 14th case was stopped for time. R1 is proved in general above.
These checks guard against convention errors: row versus column orientation, index shifts, the half-open
convention, and $p=1$.

## 3. The collocation factor (L4)

### 3.1 $G$ as a B-spline collocation determinant

For $p\ge2$, (F3) gives $M_p(k+1+j-s_l)=M_p(y_l-j)$ with $y_l=s_l+p-k-1$. So
$G_{p,k}(s)=\det[N_j(y_l)]_{l,j<m}$, where $N_j=M_p(\cdot-j)$ is the B-spline of order $p$ with the simple
knots $j,j+1,\dots,j+p$, and $y_0<\dots<y_{m-1}$. On unit knots the cardinal normalisation (integral 1)
and the partition-of-unity normalisation coincide. So $G$ is a square minor of the B-spline collocation
matrix $(N_j(y_l))_{l,j}$, with increasing points and increasing B-spline indices.

### 3.2 L4-TN (classical; proved in Appendix L4)

> **L4-TN.** Let $p\ge1$, let $y_0<\dots<y_{m-1}$ be real and let $j_0<\dots<j_{m-1}$ be integers. Then
> $\det[M_p(y_l-j_r)]_{l,r<m}\ge0$.

**Hypotheses in the sources.** A nondecreasing knot sequence, here $\mathbb Z$ with simple knots. B-splines
of order $p$ normalised to a partition of unity, here $M_p(\cdot-j)$. Strictly increasing points and
indices. The right-continuous convention at knots, which matches $M_1=\mathbf 1_{[0,1)}$. For $p\ge2$
knots play no role, since $M_p$ is continuous, and R1 needs $G\ge0$ only almost everywhere.

**Citations.** Access codes, from `CITATIONS.md` §2a: S = statement seen in a secondary source or
snippet; B = bibliographic data only.
- S. Karlin, *Total Positivity*, Vol. I, Stanford Univ. Press, 1968, **Ch. 10, Theorem 4.1** (S, through
  arXiv:1212.2777 and Floater, Calcolo 61 (2024)): "the kernel $N_{i,k}(x)$, depending on the variables
  $i$ and $x$, is totally positive". **Page not found.**
- C. de Boor, *Total positivity of the spline collocation matrix*, Indiana Univ. Math. J. **25** (1976)
  541–551 (B + S). **Theorem number not confirmed.**
- C. de Boor and R. DeVore, *A geometric proof of total positivity for spline interpolation*,
  Math. Comp. **45** (1985) 497–504, **Theorem 2** (S).
- M. S. Floater, *The Schoenberg–Whitney theorem and total positivity*, lecture notes, Univ. Oslo, 2022,
  **Theorem 2** (S; snippet fragment: for increasing points and increasing indices the collocation
  matrix "has non-negative determinant").

**Pinning status.** The theorem numbers come from secondary citations. No primary text was read and no
page number was confirmed (`CITATIONS.md`: `l4_pinned = false`). The round-1 defect D2 is therefore
repaired only up to this level, and referee2 raised the same point as ref2-D1.

**Proof used here.** A self-contained proof of L4-TN for integer knots and every $p\ge1$ is in
`supplement/L4-PROOF.md` (Appendix L4). referee3 re-derived it in full and accepted it
(`referee3/round1/REPORT.md`, at sha256 `ed188437…`). So the proof of Theorem 1 uses that proof, and the
citations above are attribution only; their incomplete pin no longer affects the argument. referee3 ran
under the same operator, and the supplement was revised after review in two remarks that the proof does
not use (Appendix L4).

**Lemma 3.1 ($p=1$, proved).** $G_{1,k}(s)\in\{0,1\}$ for ordered $s$. *Proof.*
$M_1(k+1+j-s_l)=\mathbf 1[k+j<s_l\le k+j+1]$. So row $l$ has at most one nonzero entry, a $1$ in column
$j(l)=\lceil s_l\rceil-k-1$, and $j(l)$ is nondecreasing in $l$. If the determinant is nonzero, then
$l\mapsto j(l)$ is a nondecreasing bijection of $\{0,\dots,m-1\}$, hence the identity, and the matrix is
$I$. ∎

**Consequence.** $G_{p,k}(s)\ge0$ for all ordered $s$, all $p\ge1$ and all $k$. For $p\ge2$ use L4-TN
with $j_r=r$ and $y_l=s_l+p-k-1$ (§3.1); for $p=1$ use Lemma 3.1.

### 3.3 Where strict positivity of $G$ is needed; the triangular strips

Strictness is needed at one staircase $s^\sigma=(\sigma,\sigma+1,\dots,\sigma+m-1)$ with
$\sigma\in\Sigma_\theta$ (§5.1). Put $\mu_i=M_p(i+\tfrac12)$ for $i\in\mathbb Z$. By (F2) and (F3),
$\mu_i=0$ unless $0\le i\le p-1$, and $\mu_0=\mu_{p-1}=M_p(\tfrac12)>0$ (for $p=1$, $\mu_0=1$). With
$h:=k+\tfrac12-\sigma\in\mathbb Z$,
$$G_{p,k}(s^\sigma)=\det\big[M_p(k+1+j-\sigma-l)\big]_{l,j<m}=\det\big[\mu_{h+j-l}\big]_{l,j<m}.\tag{3.1}$$

**Lemma 3.2 (triangular strips; observation of `critic/l4_check.py`).**
- (i) If $k\le \theta-1$, take $\sigma=k+\tfrac12\in\Sigma_\theta$, so $h=0$. Entries with $j<l$ vanish, the
  matrix is upper triangular, and $G=\mu_0^m>0$.
- (ii) If $n-k\le \theta-1$, take $\sigma=k-n+\theta-\tfrac12\in\Sigma_\theta$, so $h=p-1$. Entries with $j>l$
  vanish, the matrix is lower triangular, and $G=\mu_{p-1}^m>0$.

*Proof.* (i) $h+j-l<0$ for $j<l$. (ii) $h+j-l\ge p$ for $j>l$. Membership in $\Sigma_\theta$ is the
stated inequality together with $0\le k\le n$. ∎

So strictness of $G$ is an issue only in the interior $k\ge \theta$, $n-k\ge \theta$ (hence $n\ge2\theta$). There
the proof takes $\sigma=\theta-\tfrac12$, so $h=k-\theta+1\in[1,p-1]$. Two independent arguments cover the
interior: Lemma T below (proved here; its content is classical) and the positivity criterion for
collocation minors (§3.5, cited). Either one suffices.

### 3.4 Lemma T: strictness at half-integer staircases without Schoenberg–Whitney

> **Lemma T.** For every $p\ge1$, $m\ge1$ and integer $0\le h\le p-1$,
> $\det[\mu_{h+j-l}]_{l,j<m}>0$, where $\mu_i=M_p(i+\frac12)$.

*Proof.*

(a) *The sequence.* Put $V_q(h)=2^{q-1}(q-1)!\,M_q(h+\tfrac12)$. Then $V_1(0)=1$, and (F4) at
$x=h+\tfrac12$, multiplied by $2^{q-1}(q-2)!$, gives
$$V_q(h)=(2h+1)V_{q-1}(h)+(2q-2h-1)V_{q-1}(h-1)\qquad(q\ge2).$$
So the $V_q(h)$ are positive integers for $0\le h\le q-1$ and vanish otherwise. They are the type-B
Eulerian numbers $B(q-1,h)$: for example $V_4=(1,23,23,1)$.

(b) *The generating polynomial.* $P_q(z)=\sum_hV_q(h)z^h$ satisfies
$P_q=(1+(2q-3)z)P_{q-1}+2z(1-z)P'_{q-1}$, read off from (a):
$\sum_h(2h+1)V_{q-1}(h)z^h=P_{q-1}+2zP'_{q-1}$ and
$\sum_h(2q-2h-1)V_{q-1}(h-1)z^h=z[(2q-3)P_{q-1}-2zP'_{q-1}]$.

(c) *Real roots.* Claim: $P_q$ has degree $q-1$ and $q-1$ distinct negative roots. For $q=1,2$,
$P_1=1$ and $P_2=1+z$. For the step, let $f=P_{q-1}$ have degree $d=q-2\ge1$, leading coefficient
$c>0$, $f(0)>0$, and simple roots $r_1>\dots>r_d$, all negative. Put $g=P_q$.
- The leading coefficient of $g$ is $(2q-3)c-2dc=c>0$, so $\deg g=d+1$.
- $g(r_i)=2r_i(1-r_i)f'(r_i)$ and $2r_i(1-r_i)<0$. Since $f>0$ on $(r_1,\infty)$ and the roots are
  simple, $\operatorname{sgn}f'(r_i)=(-1)^{i-1}$, so $\operatorname{sgn}g(r_i)=(-1)^i$.
- $g(0)=f(0)>0$ and $g(r_1)<0$ give a root in $(r_1,0)$. Sign changes give one root in each
  $(r_{i+1},r_i)$. $\operatorname{sgn}g(r_d)=(-1)^d$ while $g(z)\sim cz^{d+1}$ as $z\to-\infty$, which
  gives a root in $(-\infty,r_d)$.
- That is $d+1=\deg g$ distinct negative roots.

Hence $P_p(z)=\lambda\prod_{r=1}^{p-1}(z+\rho_r)$ with $\rho_r>0$ and $\lambda=V_p(p-1)>0$. Since
$\mu_i=V_p(i)/(2^{p-1}(p-1)!)$, the polynomial $\sum_i\mu_iz^i$ is a positive multiple of $P_p$.

(d) *Toeplitz factorisation.* For a finitely supported sequence $u$ on $\mathbb Z$, let $T_u$ be the
$\mathbb Z\times\mathbb Z$ matrix $(T_u)_{x,y}=u_{y-x}$. Then $T_uT_w=T_{u*w}$, and $u*w$ corresponds to
the product of generating polynomials. So $T_{\mu}=c'\,T_{\beta_1}\cdots T_{\beta_{p-1}}$ with $c'>0$,
where $T_{\beta_r}$ is upper bidiagonal with $\rho_r$ on the diagonal and $1$ on the superdiagonal. For
$p=1$ there are no factors and $T_\mu=\mu_0I$. The matrix in the lemma is the submatrix of $T_\mu$ with
rows $R=\{0,\dots,m-1\}$ and columns $C=\{h,\dots,h+m-1\}$.
- Because every factor is upper bidiagonal, all intermediate indices lie in a finite window. So the
  Cauchy–Binet formula applies with finite sums:
  $\det T[R,C]=c'^m\sum_{S_1,\dots,S_{p-2}}\prod_{t=1}^{p-1}\det T_{\beta_t}[S_{t-1},S_t]$, with
  $S_0=R$ and $S_{p-1}=C$.
- *Every minor of a nonnegative upper bidiagonal matrix $B$ is $\ge0$.* Take rows $r_1<\dots$ and
  columns $c_1<\dots$. If $c_1<r_1$, column $c_1$ vanishes on the chosen rows. If $c_1>r_1+1$, row $r_1$
  vanishes on the chosen columns. If $c_1=r_1$, the first column of the submatrix is
  $(B_{r_1r_1},0,\dots)^T$. If $c_1=r_1+1$, the first row is $(B_{r_1,r_1+1},0,\dots)$. Induction shows
  that the minor is $0$ or a product of entries.
- Hence every term of the Cauchy–Binet sum is $\ge0$. The term with $S_t=R+\min(t,h)$ uses the minor
  $\det T_\beta[S,S+1]=1$ (lower triangular with unit diagonal) in the first $h\le p-1$ factors and
  $\det T_\beta[S,S]=\rho^m>0$ in the others. It is $>0$, so the sum is $>0$. ∎

**Remarks (attribution and review status).**
- The content of Lemma T is classical, and it is not claimed as new. Two classical facts give it:
  - A finite nonnegative sequence whose generating polynomial has only real, nonpositive zeros has a
    totally nonnegative Toeplitz matrix. This follows from the theory of Aissen, Schoenberg and Whitney
    (1952) and Edrei (1953), which characterises totally positive (Pólya frequency) sequences by their
    generating functions.
  - The type-B Eulerian polynomials $P_q$ are real-rooted (Brenti 1994).

  Parts (a)–(c) reprove the real-rootedness, and part (d) reproves the Toeplitz total nonnegativity, in
  the form needed here. Strictness comes from one positive term of the Cauchy–Binet sum.
- Bibliographic data, from memory and not checked against the primary texts (`CITATIONS.md`, update
  section):
  - M. Aissen, I. J. Schoenberg and A. M. Whitney, *On the generating functions of totally positive
    sequences I*, J. Analyse Math. 2 (1952) 93–103;
  - A. Edrei, *On the generating functions of totally positive sequences II*, J. Analyse Math. 2 (1953)
    104–109;
  - F. Brenti, *q-Eulerian polynomials arising from Coxeter groups*, European J. Combin. 15 (1994)
    417–441.

  No theorem numbers are given, because none was checked.
- Review status: referee2 re-derived parts (a)–(d) and found them correct (`referee2/REPORT.md`,
  ref2-D2). referee2 ran under the same operator, so this is not the review by a different GitHub owner
  that the project requires. `CITATIONS.md` §9 item 1 had proposed this route.

**Sanity checks** (`manuscript-aux/aux_checks_out.txt`):
- T1: the recurrence of (a) agrees with the truncated powers for $p\le40$.
- T2: $P_p$ is squarefree with exactly $p-1$ negative real roots for $2\le p\le50$ (exact sympy Sturm count).
- T3: the $4100$ determinants of the lemma for $p\le40$, $m\le5$ and all $h$ are positive.
- `critic/l4_check.py` part C computed the same determinants for $m\le5$, every $h$, all $p\le700$ and
  $p\in\{1000,1500,2000\}$ (125,100 Toeplitz eliminations, all positive).
- referee2 recomputed the 5,175 determinants with $p\le45$, $m\le5$ and all $h$, and all are positive
  (`referee2/round1/my_strict.py`, part T).

### 3.5 The Schoenberg–Whitney alternative (cited, not needed)

For $p\ge2$, increasing points $y_0<\dots<y_{m-1}$ and increasing integers $j_0<\dots<j_{m-1}$, the
minor $\det[M_p(y_l-j_r)]_{l,r}$ is $>0$ iff every diagonal entry $M_p(y_l-j_l)$ is $>0$, i.e. iff
$j_l<y_l<j_l+p$ for all $l$.
Sources: de Boor 1976 (positivity characterisation, theorem number unconfirmed); de Boor–DeVore 1985,
Thm 2; Floater 2022, Thm 2. The Floater snippet reads: "The determinant is positive if and only if
$B_{j_i}(x_i)>0$ for all $i$". All access is secondary, as in §3.2. Through §3.1, the diagonal entries
of (3.1) are all equal to $\mu_h$, which is positive exactly when $0\le h\le p-1$. So this criterion
gives the same conclusion as Lemma T. It is the route that `certifier/README.md` §4 used.

The draft cited Schoenberg–Whitney, *On Pólya frequency functions. III. The positivity of translation
determinants with an application to the interpolation problem by spline curves*, Trans. AMS 74 (1953)
246–259, for this step. That citation is withdrawn. The paper's main theorem treats translation
determinants of Pólya frequency functions, and $M_p$ is not one. The paper is the historical origin of
the Schoenberg–Whitney condition for spline interpolation, and it is mentioned here in that sense only
(`CITATIONS.md` §2(b)). With general
real shifts, $M_p(x-t)$ has negative $3\times3$ minors: `critic/negctl_p23_out.txt` for $p=2,3$ and
`critic/l4_check_out.txt` part N for $p=1$. The supplement's check C11 finds such minors for shifts in
$\frac13\mathbb Z$ and $\frac14\mathbb Z$ as well. So the integrality hypothesis of L4-TN cannot simply
be dropped. Shifts in $\frac12\mathbb Z$ are an exception: they remain TN (`supplement/L4-PROOF.md`,
Remark 6.3). Nothing here uses that.

### 3.6 Bounded computational evidence for L4

`critic/l4_check.py` (log `critic/l4_check_out.txt`, 446 s; not re-run by `rerun.sh`, see below):
- **Part A.** Literal matrices $[M_p(k+1+j-s_l)]$ at 1464 random, clustered, on-knot and near-knot rational
  configurations, for $p=1..60$ and $p\in\{595,600,1000\}$. All 4,962,792 minors of orders $\le7$
  ($\le6$ for the large $p$) are $\ge0$, and each square minor is $>0$ exactly when its diagonal is
  positive (0 mismatches).
- **Part C.** As above, for (3.1).
- **Part T.** 2074 strip cases of Lemma 3.2 on the literal matrices.
- **Part V.** Two independent B-spline evaluators agree.

The referee2 completeness critic re-ran `critic/l4_check.py` today from a scratch copy. It took 450 s and
printed `OVERALL PASS`, with output identical apart from timestamps (`referee2/CRITIC.md`). That log is in
an operator scratch copy, not in the repository. Separately, `referee2/round1/my_l4.py` tested 20,000
random integer-knot collocation minors with $p\le9$ and $m\le6$. All are $\ge0$, and each is $>0$ exactly
when its diagonal is positive (`my_l4_out.txt`).

`aux_checks.py` part W checks the case split of §5.1 for $\theta-1\le n\le \theta+300$, and the literal
triangular structure for $n\le \theta+40$.

### 3.7 Where L4-TN is used; nothing remains cited

**L4-TN** was the only cited theorem, and only for $p\ge2$; for $p=1$ the proof uses Lemma 3.1.
**Within the proof as written, L4-TN is used for every $n\ge\theta(m)$**, $m=2,\dots,5$, that is, for
every $p=n+2-\theta\ge2$. There it supplies "$G\ge0$ almost everywhere" in R1, hence $D_m(n,k)\ge0$,
which §5.1 needs. Strictness does not use it (§3.3–3.4). Appendix L4 gives a self-contained proof of
L4-TN for every $p\ge1$, and referee3 re-derived and accepted it (same operator). That proof now replaces
the citation. The classical sources of §3.2 remain as attribution, and they give an independent route
for a reader who accepts them.

*Outside the proof.* The run's computation C4 (§7.3 row 12) shows $D_m(n,k)>0$ for all $n+m-1\le600$ by
direct exact evaluation. Its harness checker was re-run twice. The round-1 referee's re-run found
898,505 minors, all $>0$, with every data line matching (`referee/rerun_C4_N600.txt`, 6 min 51 s). The
referee2 completeness critic also re-ran it (`referee2/CRITIC.md`). A reader who accepts C4 as well needs
L4-TN only for $n+m-1>600$. For $(m,\theta)=(5,7)$ that is $n\ge597$, i.e. $p\ge592$. The proof here does
not use C4, and neither referee2 nor referee3 reviewed C4. So this restriction is an observation about
where the citation could be avoided. It is not part of the argument, and since Appendix L4 was accepted
it is no longer needed for that purpose.

## 4. Theorem A: the order kernel is nonnegative

### 4.1 Statement and sharpness

> **Theorem A (computer-assisted, exact arithmetic).** For
> $(m,\theta)\in\{(2,1),(3,4),(4,5),(5,7)\}$ and all real $s_0<s_1<\dots<s_{m-1}$,
> $K_{m,\theta}(s)=\det[M_{\theta+i}(s_l)]_{i,l<m}\ge0$.

For $m=3,4,5$ the value of $\theta$ cannot be lowered by one:
- $K_{3,3}(\tfrac{15}{16},1,\tfrac98)=-75/1073741824$ (`checker/verify.py` C9e, re-run today), and
  $K_{3,3}(\tfrac{31}{32},\tfrac{33}{32},\tfrac98)=-112868489/105553116266496$ (`checker-c` selftest).
- $K_{4,4}(2,\tfrac{57}{28},\tfrac{29}{14},\tfrac{59}{28})=-667041940325/2202187113462984893005824$ and
  $K_{5,6}(\tfrac{83}{58},\tfrac{85}{58},\tfrac32,\tfrac{89}{58},\tfrac{91}{58})<0$. Both were evaluated
  exactly. `referee/ref_misc_out.txt` prints them as floats, and `referee2/round1/my_strict_out.txt`
  (part N) prints them as exact rationals.

The unreviewed theory draft also reports exact negatives for smaller $\theta$ (`theory/PROOF-DRAFT.md`
§4.1). These negatives are why the proof uses a different $\theta$ for each $m$.

### 4.2 Domain reduction

In §§4.2–4.4, $(m,\theta)$ is one of the four pairs of Theorem A. Let $D=\theta+m-2$. Every
$M_{\theta+i}$ with $i<m$ has order $\le \theta+m-1=D+1$, so it vanishes outside
$[0,D+1)$ by (F2). If some $s_l\notin[0,D+1)$, column $l$ is zero and $K=0$. Otherwise each $s_l$ lies in
exactly one cell $[c_l,c_l+1)$ with $c_l\in\{0,\dots,D\}$, and ordering makes $c_0\le\dots\le c_{m-1}$.
The **top patterns** are all $\binom{D+m}m$ nondecreasing cell tuples: 3, 56, 330 and 3003 for the four
cases.

*Zero block.* If $s_l\ge \theta+l$ for some $l$, then $M_{\theta+i}(s_{l'})=0$ for $i\le l\le l'$. This
is an $(l+1)\times(m-l)$ zero block, and $K=0$ (Frobenius–König). Among the top tuples, those with some
$c_l\ge \theta+l$ number 1, 8, 55 and 455 (`aux_checks` part Z). On such a top cell the Bernstein vectors
inherit the same zero block, so every leaf minor vanishes there. These counts equal the numbers of
all-zero leaves reported by `checker/verify.py`, `checker-c/kcheck` and `referee2/round1/my_kcheck.py`,
so the all-zero leaves are exactly these cells.

### 4.3 Patterns and subdivision

- A **pattern** is a tuple $I_0\le I_1\le\dots\le I_{m-1}$ of half-open dyadic intervals
  $(c,\mathit{num},L)=[c+\mathit{num}/2^L,\,c+(\mathit{num}+1)/2^L)$, each inside one unit cell.
  $I\le J$ means $I=J$ or $I$ lies entirely to the left of $J$.
- Its **region** is $\{s\text{ ordered}: s_l\in I_l\}$. Maximal runs of equal intervals are **groups**.
- **Splitting** a group of size $r$ whose interval is $I=I_L\cup I_R$ (left and right halves) gives the
  $r+1$ children $k=r,r-1,\dots,0$. Child $k$ has the first $k$ group positions in $I_L$ and the rest in
  $I_R$.

*Cover lemma.* The children's regions partition the parent region. *Proof.* For $s$ in the parent region,
let $k$ be the number of group points in $I_L$. Since $s$ is increasing and $I_L$ lies left of $I_R$,
these are the first $k$ group points. So $s$ lies in child $k$ and in no other child, and every child
region lies in the parent region. ∎

By induction, the leaves of a subdivision tree partition the region of its top pattern. The top regions
partition the ordered part of $[0,D+1)^m$.

### 4.4 The leaf lemma

On a leaf interval $I$ with local variable $t\in[0,1)$, each $M_{\theta+i}$ is one polynomial piece of
degree $\le \theta+i-1\le D$ (F2). So $f=(M_\theta,\dots,M_{\theta+m-1})^T=\sum_{j=0}^Db^I_j\,B^D_j(t)$, where
$B^D_j(t)=\binom Djt^j(1-t)^{D-j}$ and $b^I_j\in\mathbb Q^m$ are the Bernstein coefficient vectors.

**Expansion.** For $s$ in the region of a pattern with groups $g$, multilinearity of the determinant in
its columns gives
$$K(s)=\sum_{j_0,\dots,j_{m-1}}\det\big[b^{I_0}_{j_0},\dots,b^{I_{m-1}}_{j_{m-1}}\big]\prod_lB^D_{j_l}(t_l).$$
Inside a group the vectors $b^I_\cdot$ are the same, so the determinant is alternating in the indices of
that group. Terms with a repeated index inside a group vanish. Collecting the remaining terms by the
increasing index set $J_g$ of each group gives
$$K(s)=\sum_J\det[b_J]\prod_g\det\big[B^D_{\iota_k}(t_{l_q})\big]_{k,q},\tag{4.1}$$
where $J$ runs over index tuples that are strictly increasing within each group, $b_J$ places the sorted
indices $\iota_1<\dots<\iota_r$ of group $g$ at its positions $l_1<\dots<l_r$, and the group factor comes
from $\sum_\pi\operatorname{sgn}\pi\prod_qB_{\iota_{\pi(q)}}(t_{l_q})$.

**Lemma V (generalised Vandermonde).** For integers $0\le j_1<\dots<j_r$ and reals
$0\le x_1<\dots<x_r$, $\det[x_l^{j_k}]_{k,l}\ge0$, and it is $>0$ if $x_1>0$.

*Proof.* Let $x_1>0$. A nonzero $\phi(x)=\sum_{k=1}^rc_kx^{j_k}$ with distinct real exponents has at most
$r-1$ zeros in $(0,\infty)$. Induct on $r$: divide by $x^{j_1}$ and differentiate, and Rolle's theorem
gives a function with $r-1$ terms and at least one fewer zero. If that derivative is identically zero,
then $\phi=c_1x^{j_1}$ has no positive zeros. So the determinant does not vanish on the convex set
$\{0<x_1<\dots<x_r,\ 0\le j_1<\dots<j_r\text{ real}\}$. Its sign is therefore constant there, and at
$j=(0,1,\dots,r-1)$ it is the Vandermonde $\prod_{l<l'}(x_{l'}-x_l)>0$. If $x_1=0$, column 1 is the unit
vector $e_1$ when $j_1=0$ (expand along it to reduce to $r-1$) and zero otherwise. ∎

**Bernstein minors.** For $0\le t_1<\dots<t_r<1$, put $x=t/(1-t)$; it is increasing and lies in
$[0,\infty)$. Then $B^D_j(t)=\binom Dj(1-t)^Dx^j$, so
$\det[B^D_{\iota_k}(t_q)]=\prod_k\binom D{\iota_k}\prod_q(1-t_q)^D\det[x_q^{\iota_k}]\ge0$ by Lemma V.

> **Leaf lemma.** If $\det[b_J]\ge0$ for every $J$ in (4.1), then $K\ge0$ on the whole region of the
> pattern.

Replacing each $b^I_j$ by a positive multiple multiplies $\det[b_J]$ by a positive number. So the leaf
test may be run on primitive integer vectors, and then all minors are integer determinants. A leaf has
$\prod_g\binom{D+1}{r_g}$ minors. At a boundary point of a cell or dyadic interval the half-open
convention selects the right-hand piece. This matches $M_1=\mathbf 1_{[0,1)}$ and is immaterial for
$\theta\ge2$, where every $M_{\theta+i}$ is continuous.

**Proof of Theorem A from a certificate.** The certificate gives, for each top pattern, a subdivision tree
all of whose leaves pass the leaf test. By §4.2–4.3 the leaves cover every ordered $s$ with $K$ possibly
nonzero, and by the leaf lemma $K\ge0$ on each leaf. ∎

### 4.5 The certificates

Format (`certifier/README.md` §3):
- `m`, `a`, `D = a+m-2`. The field `a` is the offset $\theta$, so `D` is the $D=\theta+m-2$ of §4.2.
- `tops`: all nondecreasing cell tuples, in `itertools.combinations_with_replacement` order.
- `tree[t]`: a preorder code list. `-1` is a leaf. `l >= 0` splits the group containing position $l$,
  and its children are visited in the order $k=r,\dots,0$.
- `stats`: informational, read by no checker (§4.7).

| file | $(m,\theta)$ | $D$ | tops | split nodes | leaves | max dyadic level | leaf minors | zero leaf minors | all-zero leaves | sha256 |
|---|---|---|---|---|---|---|---|---|---|---|
| `certifier/cert_m2_a1.json` | (2,1) | 1 | 3 | 0 | 3 | 0 | 6 | 3 | 1 | `e39534b1e6c3ca302e214669451014b0fff5312ec14b63bcf7a56263998bcf0a` |
| `certifier/cert_m3_a4.json` | (3,4) | 5 | 56 | 4 | 65 | 2 | 7,936 | 4,302 | 8 | `121cdf13ba50c884ff62f0fca7a1616643fb99383a0faf60b4c52b6ffdd8cbde` |
| `certifier/cert_m4_a5.json` | (4,5) | 7 | 330 | 17 | 375 | 2 | 686,610 | 387,642 | 55 | `d013a5aff071fb8fc1700b5200fcbde583b7fcee8397bae09121e6b121add2cf` |
| `certifier/cert_m5_a7.json` | (5,7) | 10 | 3003 | 18 | 3068 | 1 | 200,121,493 | 113,713,348 | 455 | `b884546eb8e1798c6376ba8236d8f1effef1c0746008fbba2991ac226b09e9ac` |

All counts were computed by the checkers from `tops` and `tree`. The checkers report different columns:
- **Leaves, leaf minors and maximum level:** all four checkers report these, and they agree:
  `certifier/check.py`, `checker/verify.py`, `checker-c/kcheck` and `referee2/round1/my_kcheck.py`.
- **All-zero leaves:** reported by `checker/verify.py`, `checker-c/kcheck` and `my_kcheck.py`.
  `certifier/check.py` does not report them.
- **Zero leaf minors and split nodes:** reported by `checker-c/kcheck` and `my_kcheck.py`. Split nodes
  are also recomputed by `aux_checks` part D4.

The certificate hashes were recomputed today with `sha256sum`. They match `certifier/manifest.json`,
`checker/manifest.json` (both regenerated today, §7.2(4)) and `checker-c/manifest.json`. No leaf minor is
negative.

### 4.6 The checkers

All commands run from `order-kernel/`. For checkers 1–3, the times are from today's re-run
(`manuscript-aux/rerun.sh`, log `manuscript-aux/rerun_out.txt`) on a shared 4-CPU machine, under `nice`
and `ulimit -v 4000000`. Wall times depend on the machine's load. Only logged runs are cited.

Checkers 1–3 have separate code bases. What follows about how each was written, for example which files
its author did or did not read, is the author's own statement. These statements are recorded in
`certifier/README.md`, `checker/manifest.json` and `checker-c/RESULT.md`, and they cannot be checked from
the files (ref2-D5). Checker 4 was written by referee2, who states that it shares no code with the
other three. Its docstring lists its design choices.

1. **`certifier/check.py`** (Python standard library; written by the certifier's author; imports nothing
   from the generator).
   - Commands: `python3 -B certifier/check.py certifier/cert_m2_a1.json`, the same for `m3_a4` and
     `m4_a5`, and for $(5,7)$ the two halves
     `python3 -B certifier/check.py certifier/cert_m5_a7.json --part 0/2` and `--part 1/2`.
   - What it checks: B-spline pieces from Cox–de Boor, Bernstein data by de Casteljau halving, all leaf
     minors by Laplace expansion, the minor count $\prod_g\binom{D+1}{r_g}$ per leaf, and 3 random minors
     per leaf re-evaluated by Fraction elimination. It also self-tests L1.
   - Output for $(5,7)$: `OK m=5 a=7 part 0/2: leaves=1539 minors=100171918 max_level=1` and
     `OK m=5 a=7 part 1/2: leaves=1529 minors=99949575 max_level=1`, i.e. 3068 leaves and 200,121,493
     leaf minors in total.
   - Time: 124 s wall for $(5,7)$ (two processes), under 1 s for the others.
2. **`checker/verify.py`** (Python). According to its author, it was written from the definitions and the
   format section only, without reading the generator or `check.py`.
   - Command: `python3 -I -B checker/verify.py` (two worker processes).
   - What it checks: truncated-power pieces; the checklist C0–C9 of `checker/VERIFIER.md`, including the
     leaf identity (4.1) exactly at random points; an enumerator cross-check E0/E1; and negative
     controls C9a–e (every top-level split replaced by a leaf is rejected; dropped tops, a changed header
     and corrupted code lists are rejected; the all-leaf $(3,3)$ certificate is rejected).
   - Output: `VERIFIED`. Time: 52 s.
3. **`checker-c/kcheck`** (C + GMP). Its author states that the generator, `check.py`, `verify.py`
   and the referee scripts were never opened (`checker-c/RESULT.md`).
   - Command: `checker-c/build.sh && checker-c/kcheck certifier/cert_m5_a7.json`. The full reproduction
     with negative controls is `checker-c/run_all.sh`, run today in a temporary copy by `rerun.sh`.
   - What it checks:
     - pieces from the convolution recursion;
     - top coverage, tree parse and the children rule;
     - Bernstein data against direct evaluation and de Casteljau halving;
     - all minors in $\mathbb Z/2^{256}$, which is exact because the Hadamard bound is $\le2^{149}$;
     - a GMP Bareiss cross-check of every minor for $m\le4$ and of every 997th for $m=5$;
     - the leaf identity (4.1) exactly at two points of every leaf for $m\le4$ and of every 31st leaf for
       $m=5$.
   - The optional `checker-c/full_xcheck_m5.sh` recomputed all 200,121,493 minors of $(5,7)$ with GMP and
     checked (4.1) at every leaf (log `checker-c/full_xcheck_m5_out.txt`, 417 s). It was not re-run by
     `rerun.sh`. The referee2 completeness critic re-ran it today from a scratch copy: 430 s, `VERIFIED`;
     that log is not in the repository.
   - Negative controls, each rejected by the intended check:
     - the all-leaf $(3,3)$ certificate (5 negative minors);
     - a split node of $(5,7)$ made a leaf (11 negative minors);
     - corrupted trees and tops;
     - every split node of every certificate turned into a leaf, one at a time: 4/4, 17/17 and 18/18
       rejected.
   - Output: `VERIFIED` for all four certificates. Time: 59 s for `run_all.sh`, including 12 s for
     $(5,7)$.
4. **`referee2/round1/my_kcheck.py`** (Python with numpy object arrays of Python integers). referee2
   wrote it from the definitions in §§1.4 and 4.2–4.5 of the revision with sha256 1c03… and the JSON
   format.
   - Commands: `python3 -I -B referee2/round1/my_kcheck.py certifier/cert_m2_a1.json`, the same for
     `m3_a4` and `m4_a5`, and for $(5,7)$ the two halves `... certifier/cert_m5_a7.json --part 0/2` and
     `--part 1/2`.
   - What it checks:
     - B-spline pieces from the truncated powers (F1);
     - Bernstein coefficients by direct substitution, each vector checked against direct evaluation at
       random rational points;
     - a recursive parse of the tree;
     - all leaf minors, by a wedge-product recursion on exact integers;
     - about 4 Fraction spot checks per leaf.
   - Output for $(5,7)$ (`referee2/round1/my_kcheck_m5_a7_total.txt`): 3068 leaves, 200,121,493 minors
     (113,713,348 of them zero), 455 all-zero leaves, 18 split nodes, maximum level 1 and no negative
     minor. For the other three certificates it reproduces every count in the §4.5 table
     (`my_kcheck_m2_a1_out.txt`, `my_kcheck_m3_a4_out.txt`, `my_kcheck_m4_a5_out.txt`).
   - Negative controls, all rejected:
     - the all-leaf $(3,3)$, $(4,4)$ and $(5,6)$ certificates, with 5, 177 and 1724 negative minors;
     - $(5,7)$ with the subdivision tree of top pattern 286, the first top that is split, replaced by a
       single leaf, with 11 negative minors.

     The outputs are `my_kcheck_negctl_*_out.txt`, from inputs `negctl_*.json`.
   - Time: about 62 s per $(5,7)$ half and under 1 s for the others. referee2 ran it today between 12:10
     and 12:14 UTC; it has not been re-run since.

**Caveats.** All four checkers ran under the same operator. None of them is a review by a different
GitHub owner. Their correctness, and that of CPython, numpy, gcc, GMP and the hardware, is assumed. Further
controls are in `certifier/negctl_out.txt` (the generator never closes for $(3,3)$, $(4,4)$, $(5,5)$ and
$(5,6)$) and `certifier/tamper_out.txt`.

### 4.7 The `stats` block (round-1 D4)

`certifier/gen.py` adds `len(mins)` to `stats['minors']` at **every node it visits**: leaves, and also the
split nodes whose leaf test failed and which were then subdivided. So `stats.minors` counts leaf minors
plus split-node minors. `manuscript-aux/aux_checks.py` part D4 recomputes both numbers exactly from `tops`
and `tree` alone (a node with groups of sizes $r_g$ has $\prod_g\binom{D+1}{r_g}$ minors):

| file | `stats.nodes` | leaves + split nodes | `stats.minors` | leaf minors + split-node minors |
|---|---|---|---|---|
| `cert_m2_a1.json` | 3 | 3 + 0 | 6 | 6 + 0 |
| `cert_m3_a4.json` | 69 | 65 + 4 | 8,156 | 7,936 + 220 |
| `cert_m4_a5.json` | 392 | 375 + 17 | 696,452 | 686,610 + 9,842 |
| `cert_m5_a7.json` | 3086 | 3068 + 18 | 200,234,947 | 200,121,493 + 113,454 |

The leaf-minor counts are the ones the proof uses, and all four checkers report them. `stats.leaves`,
`stats.maxL` and `stats.zero_leaves` agree with the checkers.

`stats.time` is the generator's wall time in seconds (93.73 s stored for $(5,7)$; 78.46 s in today's
regeneration). Today `rerun.sh`
regenerated all four certificates from copies of `gen.py` and `bbcore.py` in a temporary directory. Each
regenerated file is **byte-identical to the stored one except for the value of `stats.time`**. So file
hashes vary between regenerations only through that field, and `tops` and `tree` are deterministic. The
certificate files were not edited.

## 5. Strictness: Theorem B

> **Theorem B.** $D_m(n,k)>0$ for all $1\le m\le5$ and $0\le k\le n$.

For $m=1$, $D_1=E(n,k)>0$ by L0. Let $m\in\{2,3,4,5\}$ with $\theta=\theta(m)\in\{1,4,5,7\}$.

### 5.1 The range $n\ge \theta-1$: the window argument

By R1, Theorem A and §3.2, the integrand $K_{m,\theta}G_{p,k}$ is $\ge0$ at every ordered point, so
$D_m(n,k)\ge0$. To get $>0$ it suffices to find one ordered point $s^*$ near which $K$ and $G$ are
continuous and both are positive: then the integrand is positive on an open set, and the integral is
positive.

Take $s^*=s^\sigma$ with $\sigma\in\Sigma_\theta$. All coordinates of $s^\sigma$, and all arguments
$k+1+j-s^\sigma_l$, are half-integers. They lie in the interiors of unit cells, where $K$ and $G$ are
polynomials, hence continuous. By (3.1), the **window** of admissible $\sigma$ is
$$W(n,k)=\Big\{\sigma\in\Sigma_\theta:\ 0\le k+\tfrac12-\sigma\le p-1\Big\}=\Sigma_\theta\cap\big[\,k-n+\theta-\tfrac12,\ k+\tfrac12\,\big].$$
Since $0\le k\le n$ and $n\ge \theta-1$, the interval has half-integer endpoints and meets
$[\tfrac12,\theta-\tfrac12]$. So $W(n,k)\neq\emptyset$. For every $\sigma\in W(n,k)$:

- $G(s^\sigma)>0$ by Lemma T (or by §3.5);
- $K(s^\sigma)>0$ by S1 (§5.2).

So $D_m(n,k)>0$. The proof can also be arranged so that each case uses the most elementary ingredient
(`aux_checks` part W checks this case split exactly for $\theta-1\le n\le \theta+300$):

| case | $\sigma$ | $K(s^\sigma)>0$ by | $G(s^\sigma)>0$ by |
|---|---|---|---|
| (i) $k\le \theta-1$ | $k+\tfrac12$ | S1 (exact values) | Lemma 3.2(i): upper triangular |
| (ii) $n-k\le \theta-1$ | $k-n+\theta-\tfrac12$ | S1 (exact values) | Lemma 3.2(ii): lower triangular |
| (iii) $k\ge \theta$ and $n-k\ge \theta$ | $\theta-\tfrac12$ | $K$ lower triangular, $=\prod_lM_{\theta+l}(\tfrac12)$ | Lemma T, or Schoenberg–Whitney (cited) |

In case (iii), $M_{\theta+i}(\theta-\tfrac12+l)=0$ for $l>i$ by (F2). So $K(s^\sigma)$ is the product of its
diagonal, $\prod_lM_{\theta+l}(\theta+l-\tfrac12)=\prod_lM_{\theta+l}(\tfrac12)>0$ by (F2) and (F3).

### 5.2 S1: exact values of $K$ at the staircases

$K_{m,\theta}(\sigma,\sigma+1,\dots,\sigma+m-1)$ for every $\sigma\in\Sigma_\theta$
(`manuscript-aux/aux_checks_out.txt` part S1; minima also in `certifier/strict_check_out.txt`,
`checker/verify_out.txt` and `referee/ref_misc_out.txt`; all 17 values were also recomputed by referee2,
`referee2/round1/my_strict_out.txt`):

| $(m,\theta)$ | $\sigma$ | $K_{m,\theta}(s^\sigma)$ |
|---|---|---|
| (2,1) | 1/2 | 1/2 |
| (3,4) | 1/2 | 14543/23592960 |
| | 3/2 | 1752553/35389440 |
| | 5/2 | 161381/35389440 |
| | 7/2 | 1/70778880 |
| (4,5) | 1/2 | 58749419713/43834436222976000 |
| | 3/2 | 15244945642823/8766887244595200 |
| | 5/2 | 12374651903669/8766887244595200 |
| | 7/2 | 921011003/1753377448919040 |
| | 9/2 | 1/43834436222976000 |
| (5,7) | 1/2 | 120743461893573464308577/211840722338223087420130197504000000 |
| | 3/2 | 2135369492838766704688373083/7565740083507967407861792768000000 |
| | 5/2 | 992388441266802367362877639/24018222487326880659878707200000 |
| | 7/2 | 19615882712588356459376219/1667932117175477823602688000000 |
| | 9/2 | 1377611512928025322390921/360273337309903209898180608000000 |
| | 11/2 | 130851027253892489/2521913361169322469287264256000000 |
| | 13/2 | 1/211840722338223087420130197504000000 |

All values are positive. In each case the minimum is attained at $\sigma=\theta-\tfrac12$. There it equals
$\prod_lM_{\theta+l}(\tfrac12)$, as computed in §5.1 (asserted exactly by `aux_checks`).

### 5.3 S2: the finite range $n\le \theta-2$

R1 needs $n\ge \theta-1$. The remaining ranges are $n\le2,3,5$ for $m=3,4,5$. There is nothing to check
for $m=2$ ($\theta=1$). Exact values of $D_m(n,k)$, $k=0,\dots,n$ (`aux_checks` part S2):

| $m$ | $n$ | $D_m(n,0),\dots,D_m(n,n)$ |
|---|---|---|
| 3 | 0 | 1 |
| 3 | 1 | 23, 1 |
| 3 | 2 | 235, 620, 1 |
| 4 | 0 | 1 |
| 4 | 1 | 425, 1 |
| 4 | 2 | 33145, 26525, 1 |
| 4 | 3 | 1472345, 38215345, 905765, 1 |
| 5 | 0 | 1 |
| 5 | 1 | 18129, 1 |
| 5 | 2 | 18349681, 2519664, 1 |
| 5 | 3 | 6950657889, 80290157311, 186123259, 1 |
| 5 | 4 | 1664634164641, 513156784110964, 122246093136916, 10119247684, 1 |
| 5 | 5 | 310564487722209, 1478973953220342138, 9213581459091026136, 106152847629819480, 461102826618, 1 |

All 37 values are positive integers. They are recomputed independently by:
- `certifier/strict_check.py` S2, all $n\le60$;
- `checker/verify.py` S2, $n\le30$;
- `referee/ref_misc_out.txt`, $n\le15$;
- `referee2/round1/my_strict.py`, all 37 values, together with $D_m(n,k)>0$ for $n+m-1\le90$;
- C4 of the run PROOF.md, $n+m-1\le600$ (outside the proof).

### 5.4 Proof of Theorem B

For $m=1$ use L0. For $2\le m\le5$ and $n\ge \theta-1$ use §5.1, which relies on R1, Theorem A, L4-TN
(proved in Appendix L4; or Lemma 3.1 when $p=1$), S1, and Lemma 3.2 or Lemma T. For $n\le \theta-2$ use
S2. ∎

## 6. From contiguous minors to all minors (C1–C3), and the conclusion

In this section $L=(L(n,k))_{n,k\ge0}$ is any real matrix with $L(n,k)=0$ for $k>n$ and $L(n,k)>0$ for
$0\le k\le n$; by L0, $E$ is one. The minors $D^L_m(n,k)=\det(L(n+i,k+j))_{i,j<m}$ with $0\le k\le n$
are exactly the admissible minors with consecutive rows and consecutive columns.

### 6.1 C1: inadmissible minors vanish

**C1.** If $b_s>a_s$ for some $s$, then $[\alpha\mid\beta]=0$.
*Proof.* For $p\le s\le q$ we have $a_p\le a_s<b_s\le b_q$, so $L(a_p,b_q)=0$. Rows $1,\dots,s$ of the
minor are therefore supported on the $s-1$ columns $1,\dots,s-1$. They are linearly dependent, and the
determinant is $0$. ∎

### 6.2 C2: the three-term identity

**C2.** Let $A$ be any matrix and $\beta$ a set of $m$ columns, and let $\beta'=\beta\setminus\{t\}$ for
any one $t\in\beta$. Let $\omega$ be a set of $m-2$ rows, and let $i<j<l$ be rows not in $\omega$. Then
$$[\omega il\mid\beta]\,[\omega j\mid\beta']=[\omega ij\mid\beta]\,[\omega l\mid\beta']+[\omega jl\mid\beta]\,[\omega i\mid\beta'],$$
where $\omega xy$ is the row set $\omega\cup\{x,y\}$ in increasing order. The transposed identity, with
a row deleted from the row set and columns $i<j<l$ added to a column set $\omega$, follows by applying
C2 to $A^T$.

*Proof.*
1. Let $x_r\in\mathbb R^m$ be row $r$ of $A$ restricted to $\beta$, let $W$ be the rows $x_w$
   ($w\in\omega$) in increasing order, and let $e$ be the unit vector at the position $\pi$ of $t$ in
   $\beta$. Put $F(u,v)=\det(W;u;v)$, with $u$ and $v$ as the last two rows. $F$ is an alternating
   bilinear form.
2. Let $\nu(x)=\#\{w\in\omega:w>x\}$. Sorting gives $[\omega xy\mid\beta]=(-1)^{\nu(x)+\nu(y)}F(x_x,x_y)$
   for $x<y$.
3. Laplace expansion along an appended last row $e$ gives
   $[\omega x\mid\beta']=(-1)^{m+\pi+\nu(x)}F(x_x,e)$.
4. Every term of the identity therefore carries the factor $(-1)^{m+\pi+\nu(i)+\nu(j)+\nu(l)}$. After
   cancelling it, the identity reads $\Phi(u,v,w)=0$, where
   $$\Phi(u,v,w)=F(u,v)F(w,e)-F(u,w)F(v,e)+F(v,w)F(u,e)$$
   with $(u,v,w)=(x_i,x_j,x_l)$.
5. $\Phi$ is trilinear and alternating: swapping two arguments changes its sign, by direct inspection.
   It vanishes whenever an argument lies in $\operatorname{span}W$, because then the corresponding $F$
   factors vanish. If $W$ is dependent, $F\equiv0$. Otherwise $\Phi$ is a well-defined alternating
   3-form on the 2-dimensional space $\mathbb R^m/\operatorname{span}W$, hence zero. ∎

`referee/ref_misc_out.txt` checks C2 in 1212 exact random instances, deleting the first, last or an
interior column. The run PROOF.md also checks it, with `scripts/ident.py`.

### 6.3 C3: the reduction (a sufficient condition)

> **C3.** Let $r\ge1$. If $D^L_m(n,k)>0$ for all $1\le m\le r$ and all $0\le k\le n$, then every
> admissible minor of $L$ of order $\le r$ is $>0$. With C1, every minor of order $\le r$ is then $\ge0$,
> and it is $>0$ iff it is admissible.

**Attribution.** C3 is the same statement as Mao's consecutive-minor criterion. Mao, arXiv:2608.29224v1,
Theorem 2.5, verbatim from `literature/primary-quotes.md`:

> "Let M = [M(n, k)]_{0≤k≤n≤N} be a finite lower triangular matrix, and let r ≥ 1 be fixed. Suppose that
> every admissible minor with consecutive s rows and consecutive s columns is strictly positive for
> 1 ≤ s ≤ r. Then every admissible minor of M of order at most r is strictly positive. In particular, M
> is TP_r."

Mao notes after the proof that it applies to infinite lower triangular matrices through finite
truncations. His definition of "admissible" is not among the quoted passages. If it is $b_s\le a_s$, as
here, then his hypothesis for $s=1$ is $L(n,k)>0$ for $0\le k\le n$, and Theorem 2.5 together with C1 is
exactly C3. The proof below is kept so that the manuscript does not depend on that reading.

*Context, not used.*
- C3 is a lower-triangular analogue of Fekete's classical criterion: a matrix whose minors with
  consecutive rows and consecutive columns are all positive is strictly totally positive (M. Fekete and
  G. Pólya, Rend. Circ. Mat. Palermo 34 (1912) 89–120).
- Gasca and Peña reduced total-positivity tests to special families of minors, namely initial minors, and
  to Neville elimination (e.g. M. Gasca and J. M. Peña, *Total positivity and Neville elimination*, Linear
  Algebra Appl. 165 (1992) 25–44).
- For the Eulerian triangle, positivity of initial minors on a fixed number of leading columns is studied
  in Zhang's thesis (Univ. of Notre Dame, DOI 10.7274/28786115, cited by Mao).

The Fekete, Gasca–Peña and Zhang data are from memory or from secondary sources (`CITATIONS.md`, update
section).

*Proof.* Induction on the order $m\le r$. For $m=1$, $L(a,b)>0$ when $b\le a$. Let $m\ge2$ and assume
that every admissible minor of order $m-1$ is $>0$. By C1, every minor of order $m-1$ is then $\ge0$.

*Step 1 (consecutive columns $\beta$, any rows).* Fix $\beta=(b_1,b_1+1,\dots,b_1+m-1)$ and induct on
$d(\alpha)$ over admissible $\alpha$. If $d(\alpha)=0$, then $[\alpha\mid\beta]=D^L_m(a_1,b_1)>0$ by
hypothesis. If $d(\alpha)>0$, pick $j\notin\alpha$ with $a_1<j<a_m$. Put $i=a_1$, $l=a_m$,
$\omega=\{a_2,\dots,a_{m-1}\}$ and $\beta'=\beta\setminus\{b_m\}$, and apply C2. Its terms behave as
follows:
- $[\omega j\mid\beta']$: the sorted rows of $\omega\cup\{j\}$ come from $\{a_1,\dots,a_{m-1}\}$ by
  replacing $a_1$ with $j>a_1$, so they are elementwise $\ge a_s\ge b_s$. It is admissible of order
  $m-1$, hence $>0$.
- $[\omega l\mid\beta']$ (rows $a_2..a_m$, columns $b_1..b_{m-1}$) and $[\omega i\mid\beta']$ (rows
  $a_1..a_{m-1}$) are admissible of order $m-1$, hence $>0$.
- $[\omega jl\mid\beta]$: its rows come from $\alpha$ by replacing $a_1$ with $j$, so they are
  elementwise $\ge\alpha$ and it is admissible. Its dispersion is smaller, so it is $>0$ by the inner
  induction.
- $[\omega ij\mid\beta]$ has smaller dispersion. It is $>0$ by the inner induction if admissible, and $0$
  by C1 otherwise. So it is $\ge0$.

So the right side of C2 is $>0$ and $[\alpha\mid\beta]>0$.

*Step 2 (any $\beta$).* Induct on $d(\beta)$, with Step 1 as the base. If $d(\beta)>0$, pick
$j\notin\beta$ with $b_1<j<b_m$. Put $i=b_1$, $l=b_m$, $\omega=\{b_2,\dots,b_{m-1}\}$ and
$\alpha'=\alpha\setminus\{a_1\}$, and apply the transposed C2:
$$[\alpha\mid\omega il][\alpha'\mid\omega j]=[\alpha\mid\omega ij][\alpha'\mid\omega l]+[\alpha\mid\omega jl][\alpha'\mid\omega i].$$
- $[\alpha'\mid\omega j]$: its columns come from $\{b_2,\dots,b_m\}$ by replacing $b_m$ with $j<b_m$,
  so they are elementwise $\le b_{s+1}\le a_{s+1}$. It is admissible, hence $>0$.
- $[\alpha'\mid\omega l]$ (columns $b_2..b_m$) is admissible, hence $>0$. $[\alpha'\mid\omega i]$
  (columns $b_1..b_{m-1}$, with $b_s\le a_s<a_{s+1}$) is admissible, hence $>0$.
- $[\alpha\mid\omega ij]$: its columns are elementwise $\le\beta$, so it is admissible, and its
  dispersion is smaller. It is $>0$.
- $[\alpha\mid\omega jl]$ is $\ge0$, by the induction on $d(\beta)$ together with C1.

Hence $[\alpha\mid\beta]>0$. ∎

All auxiliary indices lie between existing ones, so the same proof works for a finite truncation
$0..N$. Here the hypothesis holds for all $n$, so it is applied to the infinite matrix. referee2 checked
the C3 induction on $E$ in 1,947 Step-1 and 1,917 Step-2 instances, and checked Theorem 1 directly on all
2,255,643 minors of order $\le5$ with indices $\le12$ (`referee2/round1/my_c3_out.txt`).

**"Sufficient", not "equivalent" (round-1 D3).** The run PROOF.md (summary and C9) calls the order-five claim
"equivalent" to strict positivity of the $D_m(n,k)$. C1 and C3 give only sufficiency. For a general
lower-triangular-supported $L$ with positive lower triangle, the converse fails:
$L=\begin{pmatrix}1&0&0\\1&1&0\\1&1&1\end{pmatrix}$ is totally nonnegative, but its admissible
contiguous minor $D^L_2(1,0)$ (rows $\{1,2\}$, columns $\{0,1\}$) equals $0$. This counterexample is from
`theory/PROOF-DRAFT.md` §3. For $E$ itself both statements hold, as a consequence of Theorem 1. That is
a result, not an equivalence supplied by C1 and C3.

### 6.4 Proof of Theorem 1

$E$ satisfies the hypotheses on $L$ by L0. Theorem B gives $D_m(n,k)>0$ for all $1\le m\le5$ and
$0\le k\le n$. C3 with $r=5$ gives that every admissible minor of order $\le5$ is $>0$, and C1 gives that
every inadmissible one is $0$. In particular every $5\times5$ minor $\det(E(a_i,b_j))_{i,j\le4}$ is
$\ge0$. ∎

### 6.5 By-products: orders 3 and 4

The same argument with $r=3$ uses only $m\le3$, i.e. Theorem A for $(2,1)$ and $(3,4)$, S1 and S2 for
$m=3$. It gives TP$_3$ with the exact sign pattern. With $r=4$ it adds $(4,5)$ and gives TP$_4$.

- **Order 3** is Mao's theorem (arXiv:2608.29224v1, Theorem 1.1, quoted in §1.3). The argument here is
  an independent proof.
- **Order 4** is also claimed in `../../../../../research/brenti-eulerian/order-four.md`. That note uses
  a different method: Mao's real-root seed expansion, local polynomials, Muirhead balancing and a
  bidiagonal Toeplitz factorisation, with no splines. It is unreviewed. Mao's Remark 1.2 reports an
  AI-assisted argument for TP$_4$ and ends (verbatim, `literature/primary-quotes.md`): "However, because
  the AI-generated argument has not been independently verified by hand, we do not regard it as a proof
  of TP4."
- `../../../../../research/brenti-eulerian/order-five.md` records an exact obstruction to that seed
  method at order five. It does not concern the method here.
- Order 4 is of course also implied by Theorem 1.

### 6.6 Related results in this repository

- **The same skeleton, at size three (internal precedent).** The project's v2 proof of size-three
  monotonicity, the size-3 case of Brenti's Conjecture 2.13 (`../../monotone-3/README.md`), uses the same
  skeleton: $E(N,k)=(N+1)!M_{N+2}(k+1)$, the basic composition formula, total nonnegativity of
  integer-knot collocation matrices, and a Bernstein certificate on the 56 ordered unit cells. Its
  certified kernel is $V=K_{3,4}-\frac16\det[\dots]$. That kernel is built from the same order kernel
  $K_{3,4}$ but is not equal to it (`CITATIONS.md` §5).
  - It comes from an earlier harness run on the same day, under the same operator.
  - It has not been reviewed by a different GitHub owner.
  - It does not contain the kernels $K_{4,5}$ and $K_{5,7}$, the strictness argument of §5, or the
    reduction of §6.

  The revision with sha256 1c03… disclosed this precedent only in `theory/PROOF-DRAFT.md` §8 and
  `CITATIONS.md` §5.
- **Every order, first 48 columns.** `../../../../../research/brenti-eulerian/strip.md` (unreviewed)
  claims strict positivity of every admissible minor whose columns all lie in $\{0,\dots,47\}$. The
  claim covers every order, gapped minors included.
  - Method: an analytic tail bound plus a finite interval certificate (`check_strip.py 48`). It reaches
    gapped minors through Mao's Theorem 2.5.
  - Overlap with Theorem 1: the two results overlap on minors of order $\le5$ whose columns are all
    $\le47$, and neither contains the other. Theorem 1 covers every column at order $\le5$. `strip.md`
    covers every order inside 48 columns.

## 7. What is not covered, open items, and computations

### 7.1 Not covered

- **Orders $\ge6$.** Not proved. The route needs $K_{6,\theta}\ge0$ for some $\theta$. The unreviewed theory
  draft reports that $K_{6,\theta}$ takes negative values for every $\theta\le7$, through closure from
  $m=5$ and a Wronskian sign condition (`theory/PROOF-DRAFT.md` §4.1–4.2). The certifier
  estimates $2.96\cdot10^{10}$ top-level minors at $\theta=8$ (`certifier/README.md` §7). An order-6 claim
  would also need C3 with $r=6$, which holds as stated. A sibling attempt, `../../order6-kernel/`, exists
  and was not read. According to the same unreviewed draft (§4.2), a Wronskian necessary condition forces
  $\theta(m)\ge w(m)$ with $w(m)=4,5,7,8,11,13,15,17$ for $m=3,\dots,10$, roughly $2m-3$. So no fixed $\theta$
  works for all orders, and this route does not by itself give Brenti's full conjecture.
- **No Lean formalisation.** The statement file `../../../../lean/brenti-order5/Statement.lean` exists.
  No proof of it is formalised; the argument uses real integrals and B-splines.
- **The gluing Theorem G is not part of this proof (round-1 D6).** `theory/PROOF-DRAFT.md` §5 contains Lemma E,
  the Plücker identity §5.2, Theorem G and its ECT/Hermite certificates. These give a second,
  structurally different argument for $K_{5,7}\ge0$, $K_{4,5}\ge0$ and $K_{3,4}\ge0$. That material is
  **unreviewed supplementary material**: its own §9 lists its index bookkeeping and Laplace signs as
  unchecked. Nothing in this manuscript depends on it. Theorem A rests only on the Bernstein certificates
  of §4.
- **Independent review.** None of this has been reviewed by a different GitHub owner. The checkers and
  the referee/critic passes in this directory were all run under the same operator.

### 7.2 Gaps and open items

1. **L4-TN: closed by Appendix L4, at the level of a same-operator review (ref2-D1).** Within the proof
   as written L4-TN is used for every $n\ge\theta(m)$, i.e. every $p\ge2$ (§3.7). referee3 re-derived the
   self-contained proof for integer knots and every $p\ge1$ in `supplement/L4-PROOF.md` and accepted it
   at sha256 `ed188437…` (`referee3/round1/REPORT.md`). So the proof no longer depends on the classical
   citation. What remains:
   - the acceptance is by a referee under the same operator (item 7);
   - the supplement was revised after that review, in Remarks 6.3 and 6.5(iii) only (ref3-D3, item 5);
   - the citation itself is still pinned only through secondary sources: theorem numbers but no pages,
     and the de Boor 1976 theorem number is unconfirmed. This now affects attribution only. Reading de
     Boor 1976 or Floater's notes (hosts `iumj.indiana.edu`, `uio.no`) would settle it;
   - the L4 snippet texts quoted in `CITATIONS.md` §2(a) are not archived in
     `literature/sources/snippets.md`.
2. **Lemma T: content classical, attribution from memory.** The bibliographic data for
   Aissen–Schoenberg–Whitney, Edrei and Brenti 1994 were not checked against primary texts (§3.4). The
   proof here was re-derived by referee2, under the same operator. Alternatively, the interior
   strictness can rest on the cited positivity criterion for collocation minors (§3.5). The proof needs
   only one of the two.
3. **Statement and origin: settled from the primary text (§1.2).** What remains affects attribution only:
   - the 1995 JCTA paper itself was not opened; its Conjecture 6.10 is cited through Brenti 2024;
   - Mao's definitions of "admissible" and of TP$_r$ are not among the quoted passages (§6.3);
   - the Fekete, Gasca–Peña, Curry–Schoenberg and Zhang data are from memory or secondary sources.
4. **Manifests regenerated (ref2-D4).** `checker/manifest.json` had 5 stale entries: `verify.py`,
   `VERIFIER.md`, `verify_out.txt`, `explore33.py` and `mutate_c7.py`. `certifier/manifest.json` had 1:
   `README.md`. Today both files were regenerated with the current sha256 values. Each gained the field
   `"note": "regenerated 2026-12-15 by the operator; earlier values superseded"`.
   - The superseded values remain in the versions committed at 24d0e7c. Their prefixes were
     `f03cd457…`, `b69dd242…`, `2d5811d8…`, `f2ae5c8b…` and `cb8c1183…` for the checker, and
     `83cd5583…` for the certifier.
   - The other 21 certifier entries and every certificate hash were already correct and are unchanged.
   - Regeneration records the files as they are; it does not re-verify them. `manuscript-aux/rerun.sh`
     ran exactly these files today and printed `VERIFIED` (§4.6).
   - The `result` block of `checker/manifest.json` (exit code and verdicts) is the checker author's
     record and was not changed.
5. **Hash and review binding.**
   - referee3's pass (`referee3/round1/REPORT.md`) binds the previous sha256 `5529a684d804…`, which is in
     git at 67b1651. This revision has a different hash. Before referee3's verdict can carry over, the
     diff (`git diff 67b1651 -- MANUSCRIPT.md`) needs a fresh check. It touches:
     - the notation in §§1.4, 4.1–4.5 and 7.1;
     - the L4 status: the opening paragraphs, §0.2, §§3.2, 3.5, 3.7, 5.4, 7.2 and Appendix L4;
     - §§0.3–0.5, §7.3 and §8;
     - the wording "previous revision", now replaced by explicit hashes in §§0.3, 1.2, 4.6 and 6.6.
   - referee3's appendix verdict binds `supplement/L4-PROOF.md` at sha256 `ed188437…`, which is in git at
     23387bc and unchanged at 67b1651. The supplement was revised after review (ref3-D3). A status
     paragraph was added and Remarks 6.3 and 6.5(iii) were reworded. The Statement, §§0–5 (the proof),
     Remarks 6.1, 6.2, 6.4 and 6.6, and §§7–8 are byte-identical to the accepted text, checked with
     `diff` against the copy in 23387bc. So the proof that this manuscript relies on is the accepted one.
     The two reworded remarks are not used, but they have not been reviewed.
   - referee2's pass (`referee2/REPORT.md`) binds the older sha256 `1c03926209b3…` (24d0e7c).
6. **Commit status.**
   - Commit 67b1651 contains this manuscript at sha256 `5529a684d804…`, the version with Appendix L4
     that referee3 reviewed, together with an update of the research index. It is the immutable artifact
     of that version.
   - Commit 23387bc (2026-12-15, with an order6-kernel commit message) contains the update to
     `CITATIONS.md`, the two regenerated manifests and the three `supplement/` files at the accepted
     hashes. It also contains `MANUSCRIPT.md` at sha256 `73a0340411b1…`, which is the state before
     Appendix L4 replaced the placeholder.
   - This revision, the revised `supplement/L4-PROOF.md` and `referee3/` are not committed.
   - `../README.md` does not yet record 67b1651. It is outside this file and is not edited here.

   The operator should commit this revision and record its commit SHA, as well as 67b1651 for the
   reviewed version, as immutable artifacts (for example in `../README.md`).
7. **Review by a different GitHub owner has not happened** (§7.1).
8. **Not re-run.** The run's `scripts/ident.py`, which checks C2, was not re-run. C2 is covered by
   `referee/ref_misc.py` and `referee2/round1/my_c3.py`.
9. **Operational note (revision 1c03…).** In the session that wrote the revision with sha256 1c03…,
   three of its processes ran at once for about six minutes, one more than the shared-machine limit of
   two. An early aux-check run overlapped the first re-run driver. The logged results are unaffected.

### 7.3 Computations

Run from `order-kernel/` unless stated. Every command was run under `nice` and `ulimit -v 4000000`.
"Today" means 2026-12-15. A run marked "today" went through `manuscript-aux/rerun.sh` unless the last
column names who ran it (the referee2 referee or critic, referee3, or for row 16 the Appendix L4 author
and the editor).

| # | command | role | runtime | last run |
|---|---|---|---|---|
| 1 | `python3 -B certifier/check.py certifier/cert_m{2_a1,3_a4,4_a5}.json` | Theorem A, checker 1 | 0.03 s, 0.06 s, 0.6 s | today |
| 2 | `python3 -B certifier/check.py certifier/cert_m5_a7.json --part 0/2` and `--part 1/2` (parallel) | Theorem A, checker 1 | 124 s wall | today |
| 3 | `python3 -I -B checker/verify.py` | Theorem A, checker 2; S1, S2 ($n\le30$) | 52 s | today |
| 4 | `checker-c/build.sh && checker-c/kcheck certifier/cert_m5_a7.json`; full: `checker-c/run_all.sh` | Theorem A, checker 3, with controls | 12 s; 59 s | today (temporary copy) |
| 5 | `checker-c/build.sh && checker-c/full_xcheck_m5.sh` | all $(5,7)$ minors by GMP; (4.1) at every leaf | 417 s (430 s in the re-run) | earlier (`checker-c/full_xcheck_m5_out.txt`); re-run today by the referee2 critic in a scratch copy |
| 6 | `python3 -B certifier/strict_check.py` | S1, S2 ($n\le60$), T1, T2 | 4 s | today |
| 7 | `python3 -B referee/ref_identity.py` / `python3 -B referee/ref_identity5.py` | exact R1 (round-1 D5) | 47 s / 27 s | today |
| 8 | `python3 -B manuscript-aux/aux_checks.py` | P0, L1, D4, Z, S1, S2, W, T1–T3 | 53 s (62 s for the run logged in `manuscript-aux/aux_checks_out.txt`) | today |
| 9 | `python3 critic/l4_check.py` (default 700) | L4 bounded checks, parts V, N, T, C, A | 446 s (450 s in the re-run) | earlier (`critic/l4_check_out.txt`); re-run today by the referee2 critic in a scratch copy |
| 10 | `python3 critic/negctl_p23.py` | general real shifts are not TN | seconds | earlier; re-run today by the referee2 critic, identical output |
| 11 | `python3 -B gen.py m a` in a **copy** of `certifier/` | regeneration; determinism (round-1 D4) | 79 s for $(5,7)$ | today (temporary copy) |
| 12 | Check: `python3 ../../../../runs/brenti-order5/20261215-073521-c4e1/checkers/contiguous-minors-N600/checker.py ../../../../runs/brenti-order5/20261215-073521-c4e1/work/cert/contiguous_minors_N600.txt`. The data file was generated by `scripts/verify_cert.py` (usage `verify_cert.py N m outfile`) in the run directory `../../../../runs/brenti-order5/20261215-073521-c4e1/work/`; that script is the generator, not the checker | C4 cross-check, $n+m-1\le600$; outside the proof | 6 min 51 s (round-1 referee); 421 s (referee2 critic) | earlier. `referee/rerun_C4_N600.txt` is this checker's JSON output. The harness ran the same checker on `checkers/contiguous-minors-N600/data.txt`, a byte-identical copy of the data (receipt `receipts/cert-contiguous-minors-N600.json` in the run directory) |
| 13 | `manuscript-aux/rerun.sh > manuscript-aux/rerun_out.txt 2>&1` | re-runs 1–4, 6–8 and 11; ends with `RERUN: ALL PASSED` | 7 min 25 s (11:53:06–12:00:31 UTC) | today |
| 14 | `python3 -I -B referee2/round1/my_kcheck.py certifier/cert_m{2_a1,3_a4,4_a5}.json`; for $(5,7)$, `... certifier/cert_m5_a7.json --part 0/2` and `--part 1/2` | Theorem A, checker 4, with negative controls | under 1 s each; about 62 s per $(5,7)$ half | today, by referee2 (`referee2/round1/my_kcheck_*_out.txt`) |
| 15 | `python3 -I -B referee2/round1/my_strict.py`; `my_c3.py 12`; `my_l4.py`; `my_r1.py` | referee2's own exact checks: (F3), (F4), L1, S1, S2, Lemma T, the window, zero blocks and sharpness; C2 and C3; bounded L4; R1 | 3 s; 17 s; 6 s; `my_r1.py` completed 13 of 14 cases | today, by referee2 (`referee2/round1/my_*_out.txt`) |
| 16 | `python3 supplement/l4_proof_checks.py` | sanity checks C1–C11 of the steps of the Appendix L4 proof; not part of the proof | 23 s | today, by the author of `supplement/L4-PROOF.md` (`supplement/l4_proof_checks_out.txt`); re-run today with `-I -B` by the editor of the previous revision, output identical apart from timings; re-run by referee3 (row 17) |
| 17 | referee3's re-runs: `checker/verify.py`, `certifier/check.py` (all four certificates, $(5,7)$ in two halves), `checker-c/run_all.sh` (scratch copy, certificates read in place), `certifier/strict_check.py`, `manuscript-aux/aux_checks.py` and `supplement/l4_proof_checks.py`; and referee3's own exact check `nice python3 -I -B referee3/round1/my_checks.py`, written without reading the authors' scripts (manuscript claims and the Appendix L4 steps, including the $\frac12\mathbb Z$ extension and a $\frac14\mathbb Z$ negative control) | review of sha256 5529a684… and of Appendix L4 | 54 s; 154 s wall for $(5,7)$; 71 s; 5 s; 65 s; 17 s; `my_checks.py` 52 s (282,707 checks, 0 failures) | today, by referee3 (`referee3/round1/*_rerun.txt`, `check_*_out.txt`, `checkerc_run_all_out.txt`, `my_checks_out.txt`) |

Do **not** run `certifier/run_all.sh` or `certifier/gen.py` inside `certifier/`. They regenerate the
certificates in place and change the stored `stats.time`, hence the hashes.

## 8. Hashes of the files the proof depends on

sha256 values were recomputed for this revision on 2026-12-15 with `sha256sum`, relative to
`order-kernel/`, and every row matched. History of the table:
- The revision with sha256 1c03… (24d0e7c) had 55 rows. The revision with sha256 5529a684… (67b1651)
  changed 3 of them (`CITATIONS.md`, `certifier/manifest.json` and `checker/manifest.json`) and added
  38, the last three for `supplement/`. referee3 checked all 93 rows against `sha256sum`
  (`referee3/round1/hash_check_out.txt`).
- In this revision only `supplement/L4-PROOF.md` changed (revised after review, ref3-D3; the accepted
  hash is given in its row and in Appendix L4). The last 12 rows, for `referee3/round1/`, are new.

Groups: (P) carries the proof; (C) certificate or checker; (L) log of a cited run; (X) cross-check or
context only.

| file | role | sha256 |
|---|---|---|
| `certifier/cert_m2_a1.json` | C | `e39534b1e6c3ca302e214669451014b0fff5312ec14b63bcf7a56263998bcf0a` |
| `certifier/cert_m3_a4.json` | C | `121cdf13ba50c884ff62f0fca7a1616643fb99383a0faf60b4c52b6ffdd8cbde` |
| `certifier/cert_m4_a5.json` | C | `d013a5aff071fb8fc1700b5200fcbde583b7fcee8397bae09121e6b121add2cf` |
| `certifier/cert_m5_a7.json` | C | `b884546eb8e1798c6376ba8236d8f1effef1c0746008fbba2991ac226b09e9ac` |
| `certifier/check.py` | C | `820cbf4362b0d0b19902b50bc56d83d77a7db6e368f43c1cdf134fe9d2dbddd1` |
| `certifier/strict_check.py` | C | `4a6110819a49cea6b553f8fecab65ad1e89a4f0c8088904c6d58dfd385fde364` |
| `certifier/gen.py` | C (generator) | `a45177dcd43ed8b429906e3747183610973b609becf9cf1182720b57378d277b` |
| `certifier/bbcore.py` | C (generator) | `4f175717ddff235c8291816412c061ecd447c8f3a7681e5fa83a43351cc9713b` |
| `certifier/README.md` | P (method) | `9007d74c61691806ba8d47d5a511d9961ae8abdde56862523cf3f418dd07506a` |
| `certifier/run_all_out.txt` | L | `93fb9717dde712f4cf97e72400f1c58bcc72ea97786a422726a3351fe594cda8` |
| `certifier/strict_check_out.txt` | L | `9fed36928323cb1cd7cbbc4a759e8a3ed765829455c85aa714e40d378805a4c1` |
| `certifier/negctl.py` | C (control) | `d1391fd8493a5b74f259e28a7ce77d8097a18245c439a0963d5204a5cd8eb857` |
| `certifier/negctl_out.txt` | L | `2ffa1c0c5502ffb73f2dbc28a8f752bc5e4893249fa2983ead4e991b161c286b` |
| `certifier/tamper.py` | C (control) | `52e2f576aa763bced46d7cc82b9c814cbc9bac2821aee596d3520bc557252fa0` |
| `certifier/tamper_out.txt` | L | `5c45e1940d29de636b581098b19978956c6aae7519db8a48fb06a0636159017e` |
| `certifier/manifest.json` | X (regenerated 2026-12-15, §7.2(4)) | `16be36fe738bff35b2a2c0705884cf3be546e01e3853b19f15c272ab868484a9` |
| `checker/verify.py` | C | `0b71713dc43b828276f4b1831c3e261af679cf77131e96894a3b27cbea7c85af` |
| `checker/VERIFIER.md` | C (checklist) | `1ab2e94ea5eccc4847b0004c8d2f9b98b72e4df59d092ef511fa1a2bee0a75e7` |
| `checker/verify_out.txt` | L | `d0ec5f4614481b86f023298c41c69453b1bc544816ce8dfbf99b5fe1de67ba35` |
| `checker/manifest.json` | X (regenerated 2026-12-15, §7.2(4)) | `70c14ffbe27da8ddbda9f17ae6b9b0a4509ca94f4f8697386c1f297dc91915cf` |
| `checker-c/kcheck.c` | C | `a19d32a9fed3e3fce58d9c7e177aeca37c92e823745a249d5311bae88f155b7b` |
| `checker-c/build.sh` | C | `eb2caa58edc719f13464276962c2925af1e67a7cbfd96bfe7d7a941a57dd0aac` |
| `checker-c/run_all.sh` | C | `d86d4b47503ebac1648e1f7d2afa459d1c6500f938e5aa33998fe65e85f0f104` |
| `checker-c/run_all_out.txt` | L | `e1f869d492e5761f3dee08a8885ce5417f2ec4e33037c94577170e7f28a21b3c` |
| `checker-c/full_xcheck_m5.sh` | C | `4619e4724026f32dfdc682fadab42dd8d95d00d370060497208d933ee3066b11` |
| `checker-c/full_xcheck_m5_out.txt` | L | `3a46ccc63a2778272bde3a0326cc152cfd05b0b7b8c06c19a1bef9603bc86ce9` |
| `checker-c/README.md` | C (checklist) | `d938e6f97e80a8a098e46c1aac25ecdc0803188d9ec31171f8124998295911a3` |
| `checker-c/manifest.json` | X | `3df56b8d0b88c5b3a49307ae2ab2be2309055a5ed5f96ec587563a89b7e27145` |
| `checker-c/RESULT.md` | X (checker author's statement) | `d57ab305400c20259f1866ed670b29c39b7426907215a058f9af6732a6e7fcfa` |
| `referee/ref_identity.py` | C (R1 check) | `c62962ca285ed8b1ae8bb62330f55d92e9dd1ee504d7a93a6106c45a815616ff` |
| `referee/ref_identity_out.txt` | L | `0b3842889270439a7086839edee93d410937c400a1942fac4662547d05f14ea4` |
| `referee/ref_identity5.py` | C (R1 check) | `9b3247a168d8b59faca26a2d8d3bbb34fd5684f83963b66d0dd8a7ab6c96f05e` |
| `referee/ref_identity5_out.txt` | L | `6c5b7aa2a1334d1d11044c2e78529c77fae07ce4e419fd27b58561af4a6ec84f` |
| `referee/refcore.py` | C (imported by the two above) | `28c62fff36457314686d5e6fbca1b7e8812e50f0145881a4b33ab20e266e4925` |
| `referee/ref_misc.py` | X | `1809504bcf71f28250b35b2565b4c3df31d18d2e2240c30c8d1bb01cc5753cbd` |
| `referee/ref_misc_out.txt` | X | `8905c421a84033004439347a250cf7f1699df165e7fefcadddbfc62f67b6e584` |
| `referee/rerun_C4_N600.txt` | X | `4c9e5ce90d9c0c7d5f1f5c5fb12cb3311a406ab5be2fce93f24f64f8a4b275b0` |
| `referee/REPORT.md` | X (round-1 review record) | `2f2c9b7c1eeb495d278cfcd1a39eb8cc5178379ffe8ce88110fdf7eb5e734463` |
| `critic/l4_check.py` | X (bounded L4) | `23c7584819faefa82feaf747acac0e1059315779e3e5d0173d7e9a39695ca702` |
| `critic/l4_check_out.txt` | X | `2c2b8426e85193da86e80247e79bc9f33b87fa38c7a6ef4b740a4b1887e47e52` |
| `critic/negctl_p23.py` | X | `cd4693c316ddf1f691821aa564a7947b816d10b97503adc02a8d24c61f6a6b21` |
| `critic/negctl_p23_out.txt` | X | `cf9160fd3e506ce91cf20107de81a396187b80e4e265d9064886d9a39456ca3e` |
| `critic/REPORT.md` | X (round-1 critic) | `9505650ef32d4a7e8ca052d1323333e0d7d0798d5e704c66dfa702767d9c0a7e` |
| `referee2/REPORT.md` | X (review record of sha256 1c03…) | `dc9c4404202c81349122b33c827246eb2669a686cdc4ec854b11013cbcfaaae3` |
| `referee2/CRITIC.md` | X (completeness critic of sha256 1c03…) | `1880543fbd0ab41906aa5198a345e174a2ad563bd0f50ecdeb7ff3cc779fc0c9` |
| `referee2/round1/my_kcheck.py` | C (checker 4) | `da70eff392bcd5de507c80ac4db1e9c1c82e785aaa7dd7177ead5b972a3a540d` |
| `referee2/round1/my_kcheck_m2_a1_out.txt` | L | `a30d51de402b82bbd84be9eedec6254e9b614a478cbceb0c90418f4d5d41fbca` |
| `referee2/round1/my_kcheck_m3_a4_out.txt` | L | `5932e65e9778d8849e2527f668a4a75ad8730ba60e687f91f125864d14aedfb6` |
| `referee2/round1/my_kcheck_m4_a5_out.txt` | L | `068705ef905a57d31dfc38ea7db0a557511be75f053c6565be9af7e8930cc3ba` |
| `referee2/round1/my_kcheck_m5_a7_p0_out.txt` | L | `6fc9234bd39be6905e92884c09ac08174b11706561efcc7065fb69c0fd8ccf64` |
| `referee2/round1/my_kcheck_m5_a7_p1_out.txt` | L | `934dd4525002ec5880b80100bac4d4335d638665cebd528a4697e5dff28bd981` |
| `referee2/round1/my_kcheck_m5_a7_total.txt` | L | `a5e351a853df78b3df086e5c7dd0f0a23b6ff08548950758a0389de8521f9531` |
| `referee2/round1/negctl_allleaf_m3_a3.json` | C (control input) | `4f4ad6cf2f81968eff842bff20845c8f11e141d67d727c66505eb746d34d65f6` |
| `referee2/round1/my_kcheck_negctl_allleaf_m3_a3_out.txt` | L (control) | `53283068a46ef7316f48df311d1ca4feba4188c3d2c20f1e834e65c072b11244` |
| `referee2/round1/negctl_allleaf_m4_a4.json` | C (control input) | `b1332bfbcecf2e8696488a49572ab0d49ec122752885beca1051c819f0addec8` |
| `referee2/round1/my_kcheck_negctl_allleaf_m4_a4_out.txt` | L (control) | `4cecce49c47747731625ec51c09867f920c4c98d2f48e42c0b27a228d626b8dc` |
| `referee2/round1/negctl_allleaf_m5_a6.json` | C (control input) | `b407c6998d4ffcf8e7102ccea435b979acb31c37d19d168bce1df44f9003b2e4` |
| `referee2/round1/my_kcheck_negctl_allleaf_m5_a6_out.txt` | L (control) | `80d9ecc487320101c3e7fce93a8837265a69e6dcdeae59ad73b551ea30b372ab` |
| `referee2/round1/negctl_m5_a7_leafify.json` | C (control input) | `ff6bbc55c1a5720b805faacb1acb2811986e62ef4e3d95d20d61d7f8c8129d45` |
| `referee2/round1/my_kcheck_negctl_m5_a7_leafify_out.txt` | L (control) | `b6808a7a991f5e5c9c79f2fe26d77b2f286aa27a1bd2a58649b32c702245b0f8` |
| `referee2/round1/my_strict.py` | X (referee2 check) | `4e2883dedc4b093b6f14ac2243c64c73769bd80e66bee96e5db53d17dc16a65c` |
| `referee2/round1/my_strict_out.txt` | X | `6234f85113aadce05a6b9277c2cbfb4cbcd31e58159dbdbfbaa9aa2401b5c361` |
| `referee2/round1/my_c3.py` | X (referee2 check) | `472b9ab29413a03f7e67e741970e4dca3fbae2c6a3ef5212a307e33b652b0814` |
| `referee2/round1/my_c3_out.txt` | X | `910bfde0dad9ac9a54d3294c71e86f47e92479c1f0b53d7edae446abf855fa56` |
| `referee2/round1/my_l4.py` | X (referee2 check) | `1e93d1ea4189486d293f3ed701ffd73c5cdd06e0bab159f46a94011651740dae` |
| `referee2/round1/my_l4_out.txt` | X | `690f79e05c08806abfe07835af3140a196b9a37ce3805a4018349b191ab3931b` |
| `referee2/round1/my_r1.py` | X (referee2 check) | `ba909f3975416ec79bf5105c1d5cafb411fcec2cde86a99ec7c4ad2e008bbfa1` |
| `referee2/round1/my_r1_out.txt` | X | `0f10a0ce4d9aefcb57cc9a1406008a9eb92da4efa455392c9037284ec449ce36` |
| `manuscript-aux/aux_checks.py` | C (S1, S2, D4, Lemma T sanity) | `41d946cd0539c63dbf4d8d47dd1ad916227f3a8932a9c4185ab61b6f03c109b9` |
| `manuscript-aux/aux_checks_out.txt` | L | `45b8eca1815bb2562216651896872ac4901880c7ea7e1710798d44c77f217db3` |
| `manuscript-aux/rerun.sh` | C (re-run driver) | `9c7971937db95b69e031011c326659c6f072455beafdc2de7e80491c21ab7589` |
| `manuscript-aux/rerun_out.txt` | L | `82307f6e56318fa818230c4df957feecf540c95a3873dfd6b36d4bfb14213a3b` |
| `theory/PROOF-DRAFT.md` | P (source of L1–L4); §5 is supplementary (round-1 D6) | `de768012a54f6827887ed4c1d551a5cf02a6be65e950963bdbc58cd2aa93f85f` |
| `CITATIONS.md` | P (citations, statement status; updated in this revision) | `708992e6b2779a5cbee6e692b037e3acf0fa07dfa36bf8cfb44769bbe5fca8aa` |
| `CITATIONS-pass.md` | X (citation agent's return) | `eb7655538982c02f47a8eb0bbf0fb17a1c88448c3f4c0822c5add8ffd3f123f8` |
| `literature/primary-quotes.md` | P (verbatim Conj. 2.12 and Mao Thm 2.5) | `f6969e72ca093d1f2431fb5ce3b5d742fa9e613e1a25e1ebe4cf10b115bd024b` |
| `literature/STATEMENT.md` | X | `e89d65ef6c216fe750993387794595289fa6990540ff27be0634083063bba18f` |
| `literature/SCREEN.md` | X | `fdecde040483f1f85c76ddfb683b70af4df01077e0abab0c4a41f83077c18be4` |
| `../../../../runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md` | P (source of C1–C3) | `08398ca271663e4a5b487ffa9a2d1167efcacd60d74df8d5dd12e4e150066145` |
| `../../../../runs/brenti-order5/20261215-073521-c4e1/work/cert/contiguous_minors_N600.txt` | X (C4 data) | `7134e17695be32620587c7ac133a336c94e41626a6d4031717a5bc70e5c1e56b` |
| `../../../../runs/brenti-order5/20261215-073521-c4e1/work/scripts/verify_cert.py` | X (C4 data generator) | `ae7b5020c278566537eaeccd42fe9acf6cb3daeb59d73c03898f98b3619dc230` |
| `../../../../runs/brenti-order5/20261215-073521-c4e1/checkers/contiguous-minors-N600/checker.py` | X (C4 checker; produced `referee/rerun_C4_N600.txt`) | `8a3941c7b54b389ce58dd6e6787c293a506b30b9d0f6bd21c20fc55ee214c629` |
| `../../../../runs/brenti-order5/20261215-073521-c4e1/checkers/contiguous-minors-N600/data.txt` | X (C4 data as checked by the harness) | `7134e17695be32620587c7ac133a336c94e41626a6d4031717a5bc70e5c1e56b` |
| `../../../../runs/brenti-order5/20261215-073521-c4e1/receipts/cert-contiguous-minors-N600.json` | X (harness receipt for C4) | `e47602bc4e3dfe8657d8ab6f8ce0c72bc4f33af115e250981b7daf154e2fe2a0` |
| `../../../../lean/brenti-order5/Statement.lean` | X (target statement) | `67c92363ccd1b180ba982bd046efec7e5b8403de3dc07f1391d5bea0e30b227a` |
| `../../../../bank/open/brenti-order5.json` | X (target statement) | `dbfc9111d74d19ad025934602327d01e60ed3f699ae0335ad90330466110f9ae` |
| `../../../../../research/brenti-eulerian/order-four.md` | X (order 4, other method) | `5aabbe6998849c679abcfc1fdc113b3978e56d028a2fe29971a27463431cd895` |
| `../../../../../research/brenti-eulerian/order-five.md` | X (obstruction to the other method) | `88108000feb7a8ee5f9375d5050e692224461d0682be77d7a6436a425b7468fa` |
| `../../monotone-3/README.md` | X (internal precedent, §6.6) | `8691cbf24c26ca4868078b4f341347fd4992153c0c7f4f54511f97e68ad2cc66` |
| `../../../../../research/brenti-eulerian/strip.md` | X (48-column result, §6.6) | `be8d970501343c6de079a0d9892f846159ff262d4d9251c34d14bd1953530d9a` |
| `supplement/L4-PROOF.md` | P (self-contained proof of L4-TN, Appendix L4). Accepted by referee3 at sha256 `ed18843728c27aa9e56d6c074f3d1848c44800e9d0fefe85df3908b24759b645` (git 23387bc); revised after review in Remarks 6.3 and 6.5(iii) and a status paragraph only (ref3-D3). The hash shown is the revised file | `1b01e161d911935d7399b53fb4d211041190b7704dee9d144950fe62bc8f2b86` |
| `supplement/l4_proof_checks.py` | X (sanity script for Appendix L4; not part of the proof) | `b62b01a33e7824a9d87e688b931b78e7a0d513075087869d8c4b279734299aba` |
| `supplement/l4_proof_checks_out.txt` | X (its recorded output) | `495d6eed57b915ac5343c0bef7248e6a3ccc39968acc1abee16b6444f596842e` |
| `referee3/round1/REPORT.md` | X (review record of sha256 5529a684… and verdict on Appendix L4) | `aa0beea692098e86ced680e96bb9e5626cbd31180bfdfb84379b938908256805` |
| `referee3/round1/my_checks.py` | X (referee3's own exact check) | `547ab736f67b4ba10015101a5cbcc8555209730002e584b69d644bd07e4f90d8` |
| `referee3/round1/my_checks_out.txt` | L | `797bc9cba9f6633ff11f5f1918c13c71e951ff961bb6e554705d16d549c727cd` |
| `referee3/round1/l4_proof_checks_rerun.txt` | L (re-run of `supplement/l4_proof_checks.py`) | `cf8644422dfb49d1e3f4acbdc51e3ebac3f93d1f46c62582e5bdb20748c08062` |
| `referee3/round1/verify_rerun.txt` | L (re-run of `checker/verify.py`) | `751b70a036721395ab69e5c923ec4cfa6be77f2b4605b74fd6a1fb9508348036` |
| `referee3/round1/check_small_out.txt` | L (re-run of `certifier/check.py`, small certificates) | `050dff289aa309f3f3fa69e6c37ebf13dfd3a50657d6ac55ec1b324ff799c5db` |
| `referee3/round1/check_m5_p0_out.txt` | L (re-run of `certifier/check.py`, $(5,7)$ part 0/2) | `22857aba12c226597406a01210a0bcdd96822bdb4fa74b0a2741dc721a76ee7c` |
| `referee3/round1/check_m5_p1_out.txt` | L (re-run of `certifier/check.py`, $(5,7)$ part 1/2) | `ab2a0eadfd5f881e6d3c2b49134a0b36651c6548242e3cf7935705218413dc12` |
| `referee3/round1/checkerc_run_all_out.txt` | L (re-run of `checker-c/run_all.sh`) | `4dc81ac6ce26012f21443746329c6138e42aadb1364ae1cab5affe6a2e3b44a5` |
| `referee3/round1/strict_check_rerun.txt` | L (re-run of `certifier/strict_check.py`) | `6386ed418e8ebbbd23cf46142610143bb072db78a4dbddb7c772fd9d00c2a2c8` |
| `referee3/round1/aux_checks_rerun.txt` | L (re-run of `manuscript-aux/aux_checks.py`) | `cd08d4dcf92764713888a1d13e31f4f3222a13a831351de1f26d7b3fdefe12bc` |
| `referee3/round1/hash_check_out.txt` | X (referee3's check of the 93 rows of the previous §8) | `7437c35e26304cf730bf67b6db551fc31ea66b20724a7928352c3f1b8fcd00f0` |

The sha256 of this manuscript itself is reported alongside it, since a file cannot contain its own hash.

## Appendix L4. Self-contained proof of L4-TN for integer knots (accepted by referee3; revised after review)

**Status.**
- `supplement/L4-PROOF.md` was written separately from this manuscript. Its author reports the outcome
  as *proved*.
- **referee3 re-derived it in full and accepted it** at sha256
  `ed18843728c27aa9e56d6c074f3d1848c44800e9d0fefe85df3908b24759b645` (`referee3/round1/REPORT.md`):
  "The proof is complete and correct for its stated Theorem: every $p\ge1$, real increasing $y$, and
  integer increasing $j$." The accepted supplement is in git at 23387bc, unchanged at 67b1651.
- referee3 ran under the same operator, so this is not the review by a different GitHub owner that the
  project requires (§7.2(7)).
- **Revised after review.** The supplement was then edited for ref3-D3 only. A status paragraph was
  added, and Remarks 6.3 and 6.5(iii) were reworded (below). Its Statement, the proof (§§0–5) and its
  other remarks are byte-identical to the accepted text (§7.2(5)). The rewording has not been reviewed.

So L4-TN, and with it the Consequence of §3.2, now rests on this proof. The classical citations of
§3.2 (Karlin 1968, Ch. 10, Thm 4.1; de Boor 1976; de Boor–DeVore 1985, Thm 2; Floater 2022, Thm 2) are
kept as attribution, with the secondary pin described there. This closes ref2-D1 at the level of a
same-operator review (§7.2(1)).

**What `supplement/L4-PROOF.md` proves.** The definitions are those of §1.4, including
$M_1=\mathbf 1_{[0,1)}$.

> **Theorem (L4-TN).** Let $p\ge1$ and $m\ge1$ be integers, let $y_0<\dots<y_{m-1}$ be real and let
> $j_0<\dots<j_{m-1}$ be integers. Then $\det[M_p(y_l-j_r)]_{l,r<m}\ge0$. Equivalently, the kernel
> $(y,j)\mapsto M_p(y-j)$ on $\mathbb R\times\mathbb Z$ is totally nonnegative.

This is the statement of §3.2. It holds for every $p\ge1$, including $p=1$ under the half-open
convention. The points may lie on knots, and no continuity or perturbation argument is used. Its
Remark 6.4 reverses the rows and columns of $G_{p,k}(s)$, giving
$G_{p,k}(s)=\det[M_p(y'_l-j'_r)]$ with $y'_l=-s_{m-1-l}$ and $j'_r=-(k+m-r)$. So it also gives the
Consequence of §3.2 for every $p\ge1$ and every integer $k$, without (F3).

**What it does not prove** (its Remark 6.5):
- the strict-positivity criterion of §3.5. The proof above does not need it, because strictness comes
  from Lemma 3.2 and Lemma T (§3.3–3.4);
- total nonnegativity for non-uniform or multiple knots;
- the statement for general real shifts. It is false there, for example for shifts in $\frac13\mathbb Z$
  or $\frac14\mathbb Z$ (§3.5, and the supplement's check C11). Shifts in $\frac12\mathbb Z$ remain TN
  (its Remark 6.3, which referee3 checked on 18,000 minors). Nothing here uses that extension.

**Route.** The proof uses only the definition of $M_p$, the Leibniz expansion, Cauchy–Binet and
elementary integration. It takes uniform dyadic (midpoint) refinement, so every knot stays simple, in
five steps:
1. It proves the two-scale relation $M_p(x)=2^{1-p}\sum_k\binom pkM_p(2x-k)$ at every real $x$ from the
   definition.
2. It writes $M_p(y-j)=\sum_iA^{(r)}_{j,i}M_p(2^ry-i)$, where $A^{(r)}$ is an $r$-fold product of the
   refinement matrix $A_{j,i}=2^{1-p}\binom p{i-2j}$.
3. Each factor is a positive multiple of the even rows of $U^p$, where $U$ is the $0/1$ upper-bidiagonal
   matrix. So $A^{(r)}$ is totally nonnegative. Integrality of the shifts $j$ enters only in steps 2
   and 3.
4. Once $2^r\min_l(y_{l+1}-y_l)\ge p$, the fine collocation matrix $[M_p(2^ry_l-i)]$ has strictly ordered
   row supports. Each of its minors is then the product of its diagonal entries, hence $\ge0$.
5. Cauchy–Binet expresses the determinant as a sum of nonnegative terms.

Its §7 tabulates each step against possible gaps.

**Computational sanity check (not part of the proof).** The script is `supplement/l4_proof_checks.py`
(sha256 `b62b01a33e7824a9d87e688b931b78e7a0d513075087869d8c4b279734299aba`), which uses exact
`Fraction` and integer arithmetic. It checks the intermediate identities C1–C9 as well as the end
result C10 and the negative controls C11. Its recorded output is `supplement/l4_proof_checks_out.txt`
(sha256 `495d6eed57b915ac5343c0bef7248e6a3ccc39968acc1abee16b6444f596842e`). That output reads
`TOTAL 1074888 checks, 0 failures`, `ALL PASS`, exit status 0, in about 23 s. The proof file
`supplement/L4-PROOF.md` had sha256 `ed18843728c27aa9e56d6c074f3d1848c44800e9d0fefe85df3908b24759b645`
when referee3 accepted it. After the revision it has sha256
`1b01e161d911935d7399b53fb4d211041190b7704dee9d144950fe62bc8f2b86`. All three files are pinned in §8.

When this appendix was first written, the hashes were recomputed and the script was re-run once (§7.3
row 16). The output was identical apart from timings. referee3 re-ran it as well (17 s, identical apart
from timings, `referee3/round1/l4_proof_checks_rerun.txt`). These are reproduction checks, not reviews.

**Review record.** referee3's report re-derives each step:
- the two-scale relation (P3) at every real point, including the base case for $\mathbf 1_{[0,1)}$;
- Lemmas 2.1–2.3;
- Lemma 3.1 (the refinement matrix is totally nonnegative) and Lemma 3.2, where integrality enters;
- Lemma 4 (ordered fine supports);
- the Cauchy–Binet assembly of §5 and the reorientation of Remark 6.4.

Its own exact script `referee3/round1/my_checks.py` checks these steps independently. Its output is
`referee3/round1/my_checks_out.txt`: 282,707 checks in total, including the manuscript checks, with 0
failures. Review by a different GitHub owner is still needed for acceptance on the shared record
(§7.1, §7.2(7)).
