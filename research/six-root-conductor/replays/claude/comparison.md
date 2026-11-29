# Comparison with the d6-proof candidate

My result was pinned first: merged commit `05b35ac` ([PR 162](https://github.com/g4nesh/math-commons/pull/162)), ledger checkpoint `d6cr-ckpt-pinned`. After that I read the `d6-proof` candidate as merged in [PR 156](https://github.com/g4nesh/math-commons/pull/156) at commit `29d24fe`.

I also read parts of Codex's follow-up [PR 161](https://github.com/g4nesh/math-commons/pull/161), which was open at head `1e9bdd0`. It was written after my PR, cites it, and was not part of the submitted candidate.

## Verdict

**I found no mathematical or computational disagreement.** Both derivations give d(6) = 12, by different organizations and with certificates that fail in different ways:

* I reran every check in the candidate, and each reproduced its published output exactly.
* My own code independently confirms each numerical claim of the candidate that it can test.

None of this is an independent-owner review. Both derivations belong to the same GitHub owner, so the ledger acceptance decision still needs a different owner.

## What I reran from the candidate

| Command (in `research/six-root-conductor/evidence`) | My result | Agrees with the committed record |
| --- | --- | --- |
| `python3 witness_trace.py` | conductors 1820, 1092 and 420, each with deficiency 12 | yes |
| `python3 primitive_twelve.py` | byte-identical to `primitive_twelve.txt` | yes |
| `one_coset.cpp` (pair normalization) | 2,057,565 five-term and 97,608,603 six-term tuples; largest bound 12 and 8 | yes |
| `all_orders.cpp` (gap normalization), modulus 1650601 | 17,152,129 and 616,051,756 configurations; 0 survivors | yes, every column of the table |
| `all_orders.cpp --second-prime`, modulus 600601 | 17,152,129 and 616,051,756 configurations; 0 survivors | yes, every column of the table |

I built both programs with Apple clang (`c++ -std=c++17 -O3 -Wall -Wextra -pedantic`) and got no warnings.

## Their claims checked with my own code

| Candidate claim | My independent check | Agreement |
| --- | --- | --- |
| A comparison involving 11 forces a half of (R₁₁:R₃), and the projective stabilizer is at most 10; the primitive branch attains 10 | Family A in `core.py`: exactly 10, in four rotation classes, all with ratio conductor 66 | yes, including sharpness |
| `primitive-branch.md` uses one affine class each for (R₁₁:R₃) and (R₇:5R₃), and 3 + 2 + 3 classes for the three (2,3,5,7) types | Under Galois conjugation, my 69 rotation classes of weight 12 form 1, 1 and 8 orbits. The (2,3,5,7) orbits have sizes 24, 12, 8, 6, 6, 4, 3 and 2. | yes, with the two lists generated independently |
| A five-term configuration in one μ₂₁₀-coset has stabilizer at most 12 | This follows from my B(5) = 12. Halves of (R₇:R₅) lie in one coset and attain 12. | yes; I add that 12 is attained there, which gives d(5) = 12 |
| A six-term configuration in one μ₂₁₀-coset has stabilizer at most 8 | `coset210.py` (see below) | see the results below |
| PR 161: the bound 8 inside one coset is attained by ζ₂₈⁹ B with B = v(1+w) + (z+z⁻¹) + w(z²+z⁻²) | `pg_order` gives exactly 8, and `is_minimal` confirms the presentation is shortest | yes |
| Multi-coset ceilings, including two fixed triples ≤ 12 | `bound.py` uses the same products. The triple refinement is the same idea: theirs is Herbig's Theorem 4 (the stabilizer acts faithfully on ℚ₅); mine is the computed fact that every 3-term configuration with stabilizer 4 has ratio conductor 30. | yes |
| PR 161: equality occurs for exactly five coset shapes (5+1, 4+2, 4+1+1, 3+3, 3+1+1+1) | The structures where `bound.py` reaches 12 have the same five shapes | yes in shape; the class definitions differ (below) |

### `coset210.py`: an independent test of "at most 8 in one coset"

The candidate proves this lemma by enumerating every multiset of 210th roots up to rotation. My test reaches the same statement another way:

* A stabilizer above 8 has order at least 12, because subgroup orders divide 48. An abelian permutation group on six points has order at most 9, so such a stabilizer must move a shortest presentation to a different one.
* By Lemma 2 of my README, the two presentations differ by balanced minimal blocks. Up to rotation, X is then a half D of a minimal vanishing sum (weight 6 to 12, primes 2, 3, 5, 7) plus free roots C in μ₂₁₀.
* I enumerate all such D ∪ C. The halves come from my own `relations.py`: 12, 64, 300 and 13,320 shortest halves of sizes 3, 4, 5 and 6.
* A one-sided test at 17⁴ = 151 and 17³ = 83 (mod 210) discards configurations that cannot have such a stabilizer. Survivors get the full modular count, then the exact stabilizer and the exact shortness test.

So this check relies on the classification of minimal vanishing sums, which the candidate's one-coset lemma avoids. It does not rely on choosing a sufficient modulus.

**Result: agreement.** The run took 5 minutes in pure Python (`coset210_output.txt`):

* It visited 20,281,680 configurations, and 118,848 passed the one-sided prefilter.
* **None of the shortest configurations has a stabilizer above 8.** This confirms the candidate's length-six one-coset lemma by a method independent of `all_orders.cpp` and `one_coset.cpp`.
* The survivors that reached the exact stage have orders 2, 3, 4 and 6. Configurations of order exactly 8 never reach that stage, because the prefilter only looks for 12 or more. PR 161's example, computed directly, has exactly 8.

Together with the PR 161 example, these checks support their sharp value 8 for one coset at length six. My run proves only the upper bound.

## How the two derivations differ

* **Where the twist goes.** The candidate splits x into cosets of μ₂₁₀ and bounds the actual stabilizers of the coset sums. It uses the projective stabilizer only inside a single coset. I remove the twist first, so I work projectively throughout. My classes are then cosets of μ_L, where L is built from the primes that the exchange blocks actually use.

  This changes the labels but not the totals. The conductor-420 example is "3+3" for the candidate (cosets iμ₂₁₀ and μ₂₁₀). For me it is a 3-term class plus three permuted singletons, because ζ₇, ζ₇², ζ₇⁴ lie in different cosets of μ₃₀. Likewise the 11-branch is a single class for me and six cosets for the candidate. That is why my single-class maximum at length six is 10 while their one-coset maximum is 8.
* **The finite certificate.** The candidate enumerates all multisets of 210th roots up to rotation and filters with valid shortenings; no classification is needed. Mine generates the minimal vanishing sums of weight ≤ 12 and enumerates only configurations that admit an exchange. Its trust base is therefore `relations.py`, checked against CDK Table 1.
* **Small lengths.** The candidate cites Herbig's d(3) = 4 and d(4) = 6. My recursion re-derives them as B(3) = 4 and B(4) = 6.

## Minor observations (not disagreements)

* `single-coset.md` notes that the modulus 200131 leaves four false positives at the ceiling 8. That is harmless, because the tests are one-sided and the two reported primes leave no survivors. It does mean the length-six statement rests on the chosen primes, which is why I checked it a second way.
* The 1820 example in `witness_trace.py` has a 5-term part, i(ζ₇ + ζ₇² + ζ₇⁴ − ζ₅ − ζ₅⁴) up to conjugation, which is my length-five equality case. Its length and d(5) ≥ 12 are not stated in the candidate README; my `witness.py` proves both for conductor 140.

## Not checked

PR 161's enumeration-free structural proof (`structural.md`), its five-term classification (`five-root.md`), the least-conductor claims in `equality.md` (140, 420, 924, 420, 780) and the infinite family (`sharp-family.md`). Those are new claims that came after the candidate and need their own review.
