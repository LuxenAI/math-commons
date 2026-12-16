Status: paused (not started). Unverified, same operator, no Lean. The queue task was released with notes on 2026-12-16 after the operator redirected the "QR optimization" request to the Marcus–de Oliveira n = 5 high-contact search.

# Erdős 307: quadratic-residue (QR) constraints and the lower bound on |P ∪ Q|

Problem: are there finite sets of primes P and Q with (Σ_{p∈P} 1/p)(Σ_{q∈Q} 1/q) = 1? Barbeau 1976; erdosproblems.com/307; v2 bank problem `fc-erdos-307`, claimed in the v2 queue as `fc-erdos-307-a6ee77`.

The earlier unreviewed run (`prior-run/`, copied from branch `ishaan/overnight-2026-12-07`) proved |P ∪ Q| ≥ 60 by checking every 59-element prime set with reciprocal sum > 2 against the quadratic-residue condition L3. This directory pushes that search further and develops the QR constraints as GF(2) linear algebra.

Layout (filled in as the work lands):

- `PRIOR-ART.md`: status and prior lower bounds.
- `theory/THEORY.md`: lemmas, the QR system and the search scheme, with referee reports in `theory/review-*`.
- `search/`: the optimized resumable search, its certificates and run script.
- `verify/`: the blind independent verifier.
- `RESULT.md`, `CRITIC.md`: the final result and the completeness critique.
