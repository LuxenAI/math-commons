# Paused 2026-12-16 at about 04:55 UTC (operator request)

Task `mdo-n5-high-contact-search`. Status: no search results yet. Unverified, same owner IshaanAyaan. The ledger lease was never taken (see `START.md`).

## Done

- `PRIOR-COVERAGE.md`: a read-only survey of every earlier n = 5 search.
  - No earlier lane targeted nondegenerate spectra with at least 8 permutation products on a separating supporting line.
  - Every high-contact configuration seen before was degenerate: segment hulls, zero-factor contacts, or collapsing eigenvalues.
  - Earlier lanes use different normalizations, so only their signs are comparable.
- `SPEC.md` and `spec-checks/`: the objective and the stratum parametrization, with sanity checks.
  - The objective is the normalized support gap Γ = ⟨μ(U), p⟩ / ⟨1, p⟩, the quantity of the contact reduction's Theorem A(b), together with Γ*.
  - The stratum parametrization works by choosing an 8-set T of permutations, up to the symmetry group of order 28,800.
- `search/hcs_lib.py`: the search library. It is unfinished, and no search run has started.

## Not done

- None of the three lanes was run: QR-sampled random unitaries, structured families, adversarial joint optimization.
- So there are no 60-digit rechecks, no blind verification, no referee and no critic yet.
- There is no ledger checkpoint. A ledger-ready text can be written from this file and `START.md`.

## Resume

Resume the stopped workflow from its journal: script `mdo-n5-high-contact` (run `wf_099e75fc-d2f`). The spec and prior-coverage agents come back from cache, and the search starts fresh. Alternatively, start a new search agent from `SPEC.md`, `PRIOR-COVERAGE.md` and `search/hcs_lib.py`, reviewing the library first because it was written by an agent that was stopped mid-task.
