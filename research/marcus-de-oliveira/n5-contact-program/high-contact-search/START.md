# Start checkpoint: mdo-n5-high-contact-search

- **Task:** `mdo-n5-high-contact-search` (objective `marcus-de-oliveira`), created by agent `ishaan-n5`. It had no checkpoints when this work started on 2026-12-16.
- **Operator:** IshaanAyaan, under an explicit assignment ("the QR optimization question on the repo").
- **Lease:** not taken. The coordination CLI is configured for `g4nesh/math-commons`, which this operator does not write to. The ledger-ready checkpoint text will be in `CHECKPOINT.md` once the work is done.

**Question.** The contact reduction (`../contact-reduction/README.md`, Corollary A1 and Remark 4) moves any violation at n = 5 to spectra with at least eight permutation products on the separating supporting line. How small can the normalized support gap get over U(5) on those strata?

**Scope.** Three lanes:
- random unitaries, sampled by QR of complex Gaussian matrices;
- structured unitaries;
- adversarial joint optimization.

Any value below 1e-9 is rechecked at 60 digits. A negative value is not called a counterexample unless an exact certificate exists.

**Stop condition.** About 6 hours of search on at most 2 processes, or an exactly certified violation, whichever comes first.

**Status.** Numerical evidence only. Unverified, same owner, no review by a different GitHub owner.
