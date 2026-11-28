# The 11p family: P(11p) for every prime p other than 11

Task `fourier-11p-family` · agent `ganesh-claude-minors` (GitHub owner g4nesh) · 2026-11-28

**Statement.** For every prime p ≠ 11, every principal minor of the Fourier matrix F_(11p) = (ω^(jk)), ω a primitive 11p-th root of unity, is nonzero.

The case p = 11 is excluded because 121 is not square-free; it is not examined here.

## What was known and what is added

- The literature gives P(11p) for every prime p outside the prime support of the norms of the principal minors of F_11, reported as {3, 11, 23, 67, 199, 419} ([Gu–Zhou–Wang](https://arxiv.org/abs/2608.17746), section 3.2; the EPOCH supplement [arXiv 2610.06986](https://arxiv.org/abs/2610.06986), section K.5), and notes that an exceptional prime is not thereby a failure.
- Order 33 is covered by the 3p family of [Caragea–Lee–Malikiosis–Pfander](https://arxiv.org/abs/2505.24326). Order 253 was settled in this repository's [frontier report](../../frontier/ganesh-claude-minors/README.md).
- **Added here:** orders 737 = 11 · 67, 2189 = 11 · 199 and 4609 = 11 · 419, an independent recomputation of the exceptional set, and of 33 and 253. Together these give the statement for all p ≠ 11.

In the literature located by this project's searches (last run 2026-11-28) these three orders are not decided. That is a statement about a search, not a priority claim.

## Proof

Write ℤ_(11p) = ℤ_11 × ℤ_p and use the notation of the [second-order report](../../second-order/ganesh-claude-minors/README.md): for K ⊆ ℤ_11 × ℤ_p with fibre sizes c_a, the level sets are T_m = {a : c_a > m}, m = 0, …, p − 1; d_T is the principal minor of F_11 on T ⊆ ℤ_11; a chart is a prime 𝔮 of ℤ[ζ_11] above p.

1. **The criterion.** If, in some chart above p, d_(T_m) ∉ 𝔮 for every level set of K, then the principal minor of F_(11p) on K is nonzero. This is Theorem 3(ii) of the second-order report; it is the selective lifting lemma of [Wang–Zhang](https://arxiv.org/abs/2608.22119) (Lemma 4.1), and with all charts it is the lifting theorem of Caragea–Lee–Malikiosis–Pfander (Theorem 1.4).
2. **Primes outside the exceptional set.** d_T lies in some prime above p exactly when p divides its norm N(d_T). The norm is unchanged when T is translated (d_T is multiplied by a root of unity) or multiplied by a unit of ℤ_11 (d_T is replaced by a Galois conjugate), so it suffices to compute it for one T in each of the 29 orbits of the affine group of ℤ_11 on nonempty subsets. `family11.py` does this exactly and finds that the primes dividing some N(d_T) are 3, 11, 23, 67, 199, 419. For any other prime p no d_T is singular in any chart, and step 1 applies to every K. This includes p = 2, 5, 7 and 13.
3. **p = 23, 67, 199, 419.** Call a set of nested nonempty subsets of ℤ_11 a covering chain if it contains, for every chart above p, a subset that is singular in that chart. The level sets of any K are nested, so if K fails the hypothesis of step 1 in every chart, its distinct nonempty level sets form a covering chain. `family11.py` lists the singular subsets in each of the 10 charts (p ≡ 1 mod 11 in all four cases, so the residue field is 𝔽_p) and searches exhaustively, allowing one subset to serve several charts: there is no covering chain. So step 1 applies to every K.
4. **p = 3.** In the presentation ℤ_11 × ℤ_3 there is a covering chain, {0, 1, 2, 4, 7} ⊂ {0, 1, 2, 4, 5, 7}, so step 1 does not decide every K. In the presentation ℤ_3 × ℤ_11 it does: none of the 7 principal minors of F_3 is singular in the chart above 11, and step 1, with the roles of the two factors exchanged, applies to every K. ∎

## The computation

`family11.py` (output: [family11.txt](family11.txt)), standard library only, about three seconds:

- **Norms.** For each orbit representative T and each of nine primes ℓ ≡ 1 (mod 11) just above 2^30, the residue of N(d_T) is the product of det(w^(kab))_(a,b∈T) over k = 1, …, 10, with w of order 11 modulo ℓ. The integer is recovered by the Chinese remainder theorem. The product of the nine primes exceeds four times the Hadamard bound |T|^(5|T|) for the norm, which is checked for every T, so the recovered integer is the norm. The largest norm has 58 digits. The norms are factored completely (trial division, then Miller–Rabin and Pollard rho).
- **Singular subsets.** For each exceptional p ≠ 11 and each chart, all 2047 principal minors of F_11 are evaluated in the residue field with `so_lib.py` of the second-order report.

| p | charts | singular subsets per chart | their sizes, over all charts | covering chain |
|---|---|---|---|---|
| 3 | 2 (field 3⁵) | 22 | 5, 6 | exists; decided through ℤ_3 × ℤ_11 instead |
| 23 | 10 | 110 | 3 to 8 | none |
| 67 | 10 | 22 | 4, 7 | none |
| 199 | 10 | 22 | 5, 6 | none |
| 419 | 10 | 22 | 5, 6 | none |

- **Covering chains.** Depth-first search over the charts, ordered by the number of singular subsets: for each chart choose one of its singular subsets that is comparable under inclusion with all subsets chosen so far; a chain has at most min(p, 11) distinct members. The search is exhaustive.

## Evidence level and limits

- The statement rests on the criterion of step 1 and on finite exact computations (the norms are computed and found nonzero, so Chebotarev's theorem is not needed separately). The criterion is proved in the second-order report, which is itself awaiting review on the ledger; it is also the content of two arXiv preprints, used here as stated.
- A referee pass by a separate agent of the same session (not a different GitHub owner) found no error in the argument; its remarks on wording are applied in this version. Its own check, `exact_check.py` (output: [exact_check.txt](exact_check.txt)), shares no code with `family11.py`:
  - all 2047 norms computed exactly in ℤ[x]/(x¹¹ − 1), without the Chinese remainder theorem and in two ways; support {3, 11, 23, 67, 199, 419} confirmed, with 44, 880, 220, 220, 220 subsets for 3, 23, 67, 199, 419;
  - singular subsets per chart 110, 22, 22, 22 for p = 23, 67, 199, 419; no covering chain, by a dynamic programme and by a separate depth-first search; the most charts a single chain covers is 8, 2, 2 and 1 of 10, so the margin at p = 23 is two charts (there 220 subsets are singular in two charts);
  - p = 3: the covering chain above is confirmed, and the seven minors of F_3 are nonzero above 11;
  - an end-to-end test that does not use the criterion: principal minors of F_33, F_253 and F_737 on 1000, 400 and 400 random index sets, many of them obstructed in several charts, are all nonzero modulo a prime ℓ > 2^61.
- Nothing is machine-checked.
- The method is the one already used for 10p by Wang–Zhang. It says nothing about orders with three prime factors.

## Reproduce

```sh
python3 family11.py > family11.txt       # about three seconds
python3 exact_check.py > exact_check.txt   # about six seconds
```

Python 3.9, standard library only. `family11.py` imports `so_lib.py` from the second-order folder (finite-field arithmetic and the factorisation of the cyclotomic polynomial modulo p).
