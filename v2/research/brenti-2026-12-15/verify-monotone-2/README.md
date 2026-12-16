# Adversarial verification of `brenti-monotone-2`

This note covers run [`runs/brenti-monotone-2/20261215-070105-0a82`](../../../runs/brenti-monotone-2/20261215-070105-0a82/RESULT.md), which has the harness label `verified`. Four independent checker sessions and a completeness critic checked it after the harness had finished. Each session saw only the files of the run, never the attack transcript. All of them are Claude sessions: none of this replaces review by a different GitHub owner.

## Claim

`MC.E n k` is the Eulerian number for permutations of `n + 1` letters with `k` descents, defined by the descent recurrence. For every `n, c ≥ 0`:

- `E(n,c) ≤ E(n+1,c)`;
- `E(n,c)E(n+1,c+1) − E(n,c+1)E(n+1,c) ≤ E(n+1,c)E(n+2,c+1) − E(n+1,c+1)E(n+2,c)`.

These are the size-one and size-two cases of Brenti's Conjecture 2.13: a solid minor does not decrease when it is shifted down one row. They hold for every starting row and column. The hashes are:

- Statement.lean: sha256 `7f173991…`;
- fingerprint: `sha256:a3eba49d…`;
- Proof.lean: sha256 `26ee4c0d…`;
- PROOF.md: sha256 `38ad2b16…`.

## What was checked

| Lens | Verdict | Checks |
|---|---|---|
| Lean rebuild | pass | 1. A fresh core-Lean v4.24.0 project was built from the pinned `Statement.lean` (byte-identical to the run's copy) and the run's `Proof.lean`. Its own `Check.lean` states `theorem recheck : MC.Claim := MCProof.main`. `#print axioms` reports `[propext, Classical.choice, Quot.sound]`. 2. All 137 Statement and Proof constants were replayed through the kernel onto an Init-only environment ([`lean-rebuild/Replay.lean`](lean-rebuild/Replay.lean)). 3. A line-by-line audit of `Proof.lean` found no `set_option`, instance, macro, notation, attribute, `sorry`, native or opaque constructs. 4. The statement was committed in `f9bd623` before the run started. |
| Statement fidelity | pass | `MC.E` matches brute-force descent counts for n ≤ 8 ([`statement/check_E.py`](statement/check_E.py), [`statement/Brute.lean`](statement/Brute.lean)). The natural-number subtraction never changes a value ([`statement/Trunc.lean`](statement/Trunc.lean)). `solid2` has the right sign. The quantifiers cover every `n, c`, and the direction is "never decreases". Brenti's own indexing differs by a shift of one row and one column. |
| Proof referee | pass | The identities (★) and (★★) and both chain identities were re-derived with an independent sympy expansion ([`math/sym.py`](math/sym.py)). An exact sweep for n, c ≤ 60 found no failure, and a grid argument also confirms the identities ([`math/exact.py`](math/exact.py)). The induction is not circular, and every boundary case holds. Three minor defects remain in the exposition (see below). |
| Prior art | does not support "open" | See [Priority](#priority). |
| Critic | submit with caveats | It confirmed the two alternative routes arithmetically ([`math/routes.py`](math/routes.py)) and listed the remaining gaps below. |

Run the scripts with `python3 -I -B <script>`. `math/sym.py` needs sympy. The Lean files go with the run's `Statement.lean` and `Proof.lean` in one core-Lean project.

## Priority

**This is not a new theorem.** The problem was filed on the open track without checking the repository's own research. [`research/brenti-eulerian/monotone.md`](../../../../research/brenti-eulerian/monotone.md) (commit `5cc9716`, unreviewed) already claims a stronger statement:

- sizes one and two for arbitrary column pairs;
- arbitrary row gaps;
- every order of forward difference.

That proof goes through `E = P d` and Gu and Wang (2016). Size two also follows in a few lines from Mao's order-three theorem (arXiv 2608.29224, Theorem 1.1, an unrefereed preprint), via the Desnanot–Jacobi identity on columns `(0, c, c+1)`. Size one follows in one line from the recurrence.

What this run adds:

- a self-contained proof that cites nothing;
- the identity (★), which writes `2(D(n+1,c) − D(n,c))` as a nonnegative combination of 2×2 minors of rows `n, n+1`;
- a machine-checked core-Lean proof of the two cases, giving independent evidence for part of an unreviewed claim.

Whether (★) is new has not been settled: Mao's Proposition 3.2 expands the same minors and was not read in full. Several sources could not be reached from this machine: Brenti's PDF, Mao's full text, Zhang's thesis and Gu–Wang.

## Remaining gaps

- **Not yet accepted.** The statement audit, proof, harness review and these checks all ran in Claude sessions under one operator. Acceptance needs review by a different GitHub owner.
- **Exposition defects** in PROOF.md:
  - §C2 says `b_{k+2}` where it should say `b_{k+1}`.
  - §C1 omits the case `c > n+2`, where the second term is zero.
  - The sympy check it cites is not included in the run (`math/sym.py` here replaces it).
- **Harness gaps.** The harness rewrites `pin.json` itself, so a statement fixed in advance is shown by git history, not by the pin. The scanner does not reject `set_option` in general; this proof uses none.
