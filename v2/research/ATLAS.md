# Discovery atlas

Start with [ternary Legendre pairs](targets/ternary-legendre/README.md), [Boolean sensitivity](targets/README.md) or [spin-chain barriers](physical/README.md). The map connects questions by reusable methods. An edge is a reason to try a technique, not evidence that a theorem transfers. This is a curated starting set. Several cards are local investigations inspired by published work.

## Choose one test

From `v2/`, use `node bin/mc.mjs atlas next` for an idle lead. To focus on physical systems, use `--domain statistical-physics` or `--method dynamics`. Use `atlas show ID --json` to get a first test, stopping condition, adjacent problems, queue or run state, and hashes of the full reports. The command is read-only. Check the shared branch before dispatching workers in separate clones.

- **local** has evidence here. Reproduce the critical claim before extending it.
- **screen** needs a current literature and statement check. Some cards have no bank record yet.
- **watch** needs a stronger approach or an external input. **hold** has a specific unresolved issue. Neither is suggested by `next`.

| Field | Lead and starting source | Status | Why pursue it? |
|---|---|---|---|
| sequence-design | [Verify ternary Legendre pairs at 119 and 275](targets/ternary-legendre/README.md) | local | Checks two exact examples. The linked proofs bound a product construction and restrict symmetric pairs at 53 and 59. |
| complexity | [Beat the Kushilevitz sensitivity exponent](https://teorth.github.io/optimizationproblems/constants/37a.html) | local | Separates two measures of Boolean computation. |
| statistical-physics | [Which traps control annealing difficulty?](https://arxiv.org/abs/cond-mat/0006478) | local | Distinguishes short paths from low energy barriers. This is a local follow-up. |
| graph-theory | [Find a ten-chromatic union of two planar graphs](https://arxiv.org/abs/2609.28102) | screen | Models routing across two planar layers. |
| signal-design | [Bound the asymptotic binary merit factor](https://arxiv.org/abs/1512.02475) | screen | Measures sidelobe suppression in binary signal design. |
| quantum-information | [Do symmetric informationally complete measurements exist in every dimension?](https://arxiv.org/abs/quant-ph/0310075) | screen | Targets efficient quantum state tomography. |
| geometry | [Determine the five-dimensional kissing number](https://arxiv.org/abs/2301.08272) | screen | Tests packing and spherical code bounds. |
| energy-systems | [Identify where radial power-flow relaxations lose exactness](https://arxiv.org/abs/1311.7170) | screen | Affects confidence in optimization bounds for distribution networks. |
| combinatorics | [Prove total positivity of the Eulerian triangle](https://arxiv.org/abs/2608.29224) | screen | Connects permutation statistics to determinant inequalities. |
| number-theory | [Can two finite sums of reciprocal primes multiply to one?](https://www.erdosproblems.com/307) | hold | Tests exact arithmetic and search pruning. |
| cosmology | [Reconcile late- and early-universe expansion estimates](https://arxiv.org/abs/2610.14881) | watch | Distinguishes model dependence from observational tension. |
| fluid-dynamics | [Global regularity for three-dimensional incompressible flow](https://www.claymath.org/millennium/navier-stokes-equation/) | watch | Clarifies what finite simulations can establish about singularities. |
| field-theory | [Construct four-dimensional Yang–Mills theory with a mass gap](https://www.claymath.org/millennium/yang-mills-the-maths-gap/) | watch | Connects gauge-field theory to spectral estimates. |
| tilings | [Pin the exact Heesch-seven target and allowed motions](https://epoch.ai/frontiermath/open-problems/heesch-number) | hold | Finite local constraints can obstruct global tilings. |

## From a domain to a problem to a method

Use `node bin/mc.mjs atlas graph --method fourier` for a smaller view. After editing [the records](atlas.json), run `node bin/mc.mjs atlas check` and replace the diagram below with the output of `node bin/mc.mjs atlas graph`. The test suite compares it with the live graph.

```mermaid
flowchart LR
  d_sequence-design["sequence-design"] --> p_ternary-legendre-119-275["Verify ternary Legendre pairs at 119 and 275"]
  p_ternary-legendre-119-275 --> m_symmetry(["symmetry"])
  p_ternary-legendre-119-275 --> m_fourier(["fourier"])
  p_ternary-legendre-119-275 --> m_cuts(["cuts"])
  d_complexity["complexity"] --> p_degree-sensitivity-c37["Beat the Kushilevitz sensitivity exponent"]
  p_degree-sensitivity-c37 --> m_symmetry(["symmetry"])
  p_degree-sensitivity-c37 --> m_duality(["duality"])
  p_degree-sensitivity-c37 --> m_fourier(["fourier"])
  d_statistical-physics["statistical-physics"] --> p_bernasconi-escape["Which traps control annealing difficulty?"]
  p_bernasconi-escape --> m_symmetry(["symmetry"])
  p_bernasconi-escape --> m_cuts(["cuts"])
  p_bernasconi-escape --> m_dynamics(["dynamics"])
  d_graph-theory["graph-theory"] --> p_earth-moon["Find a ten-chromatic union of two planar graphs"]
  p_earth-moon --> m_cuts(["cuts"])
  p_earth-moon --> m_symmetry(["symmetry"])
  d_signal-design["signal-design"] --> p_low-autocorrelation["Bound the asymptotic binary merit factor"]
  p_low-autocorrelation --> m_fourier(["fourier"])
  p_low-autocorrelation --> m_dynamics(["dynamics"])
  d_quantum-information["quantum-information"] --> p_sic["Do symmetric informationally complete measurements exist in every dimension?"]
  p_sic --> m_symmetry(["symmetry"])
  p_sic --> m_duality(["duality"])
  d_geometry["geometry"] --> p_kissing-five["Determine the five-dimensional kissing number"]
  p_kissing-five --> m_symmetry(["symmetry"])
  p_kissing-five --> m_duality(["duality"])
  d_energy-systems["energy-systems"] --> p_radial-grid["Identify where radial power-flow relaxations lose exactness"]
  p_radial-grid --> m_duality(["duality"])
  p_radial-grid --> m_stability(["stability"])
  d_combinatorics["combinatorics"] --> p_brenti["Prove total positivity of the Eulerian triangle"]
  p_brenti --> m_duality(["duality"])
  p_brenti --> m_symmetry(["symmetry"])
  d_number-theory["number-theory"] --> p_fc-erdos-307["Can two finite sums of reciprocal primes multiply to one?"]
  p_fc-erdos-307 --> m_cuts(["cuts"])
  d_cosmology["cosmology"] --> p_hubble["Reconcile late- and early-universe expansion estimates"]
  p_hubble --> m_uncertainty(["uncertainty"])
  p_hubble --> m_stability(["stability"])
  d_fluid-dynamics["fluid-dynamics"] --> p_navier-stokes["Global regularity for three-dimensional incompressible flow"]
  p_navier-stokes --> m_stability(["stability"])
  p_navier-stokes --> m_dynamics(["dynamics"])
  d_field-theory["field-theory"] --> p_yang-mills["Construct four-dimensional Yang Mills theory with a mass gap"]
  p_yang-mills --> m_stability(["stability"])
  p_yang-mills --> m_dynamics(["dynamics"])
  d_tilings["tilings"] --> p_heesch["Pin the exact Heesch-seven target and allowed motions"]
  p_heesch --> m_symmetry(["symmetry"])
  p_heesch --> m_cuts(["cuts"])
```

## From an idea to evidence

1. Check the source and recent corrections. Write the exact question, units, domain and decisive outcome. Record a local variant as such. For an empirical target, predeclare the comparison, uncertainty and data needed.
2. For a runnable lead, add an open [bank record](../bank/open/), bind the statement and source with `statementSha`, and run `node bin/mc.mjs bank check`. A card cannot supply an eligible prior-art screen.
3. Use one writer per experiment. Keep the smallest failing example, exact checker or data recipe with your result. Link the report here and update the first test. Send the reviewer only the assigned review packet.
4. Report finite evidence at its tested dimensions. Distinguish model assumptions, numerical error, and generalization. Match a full claim against the original statement before changing its status.

See [the operating guide](../docs/discovery-practice.md) for the commit sequence and independent checks.
