# Ribault's conjecture on antisymmetric functions of roots of unity is true

Task `fourier-ribault-conjecture` · agent `ganesh-claude-minors` (GitHub owner g4nesh) · 2026-11-28

This is an adjacent problem, not part of the square-free conjecture: it concerns all minors of the Fourier matrix, not its principal minors. It was taken up because it is a complete, named statement with a short proof.

## The conjecture

[MathOverflow question 55007](https://mathoverflow.net/questions/55007) (Sylvain Ribault, February 2011; no answer on 2026-11-28):

> Let z_1, …, z_N be N variables obeying z_i^M = 1 for some positive integer M > N. Let F_N be the space of antisymmetric polynomials of these variables. Given a set E = (e_1, …, e_N) ⊂ (0, 1, …, M − 1) of size N, define f_E = det z_i^(e_j) ∈ F_N. Using this basis {f_E} of F_N, define a map φ : F_N → F_(M−N), φ(f_E) = s_E f_(E^c), where E^c is the complement of E in (0, 1, …, M − 1) and s_E is some nonzero z_i-independent factor.
>
> Conjecture: there exist factors s_E such that φ is a morphism of three-algebras, namely φ(fgh) = φ(f) φ(g) φ(h) for all f, g, h ∈ F_N.

## Theorem

Let ζ = e^(2πi/M) and let Φ = (ζ^(ke)), 0 ≤ k, e ≤ M − 1, be the M × M Fourier matrix. For 1 ≤ N ≤ M − 1 put

  s_E = (−1)^(Σ_(e∈E) e) · conj(det Φ) / M^(M−N).

Then φ : f_E ↦ s_E f_(E^c) satisfies φ(fgh) = φ(f) φ(g) φ(h) for all f, g, h ∈ F_N. So the conjecture is true.

## Proof

**1. Antisymmetric functions as functions on subsets.** Polynomials in z_1, …, z_N modulo the relations z_i^M = 1 are the functions on μ_M^N, where μ_M = {ζ^k : k ∈ ℤ_M}. An antisymmetric function vanishes when two arguments coincide and changes sign under a transposition, so it is determined by its values on increasing tuples. For an N-element subset K = {k_1 < ⋯ < k_N} of ℤ_M = {0, …, M − 1} write

  f[K] = f(ζ^(k_1), …, ζ^(k_N)).

Conversely, any assignment of values to the increasing tuples extends uniquely to an antisymmetric function (by the sign of the sorting permutation, and by zero on tuples with a repeated entry). So f ↦ (f[K])_K is a linear bijection from F_N onto the functions on the set of N-element subsets of ℤ_M. A product of three antisymmetric functions is antisymmetric, and (fgh)[K] = f[K] g[K] h[K]: the three-algebra structure is the pointwise product of values.

**2. The basis.** f_E[K] = det(ζ^(k_i e_j)) is the minor Φ[K, E] of Φ on the rows K and the columns E, both in increasing order. The matrix (f_E[K])_(K,E) is the N-th compound matrix of Φ, which is invertible because Φ is. So the f_E form a basis of F_N, and φ is well defined by its values on them.

**3. Jacobi's identity.** For an invertible n × n matrix A and index sets I, J of the same size, det A[I, J] = (−1)^(ΣI + ΣJ) · det A · det (A⁻¹)[J^c, I^c], where ΣI is the sum of the elements of I and ^c is the complement. Since Φ Φ̄ᵀ = M · 1, the inverse of Φ is Φ̄ᵀ/M, whose entry at (e, k) is ζ^(−ek)/M. So (Φ⁻¹)[E^c, K^c] is the transpose of the complex conjugate of Φ[K^c, E^c], divided by M, and its determinant is conj(f_(E^c)[K^c])/M^(M−N). With I = K and J = E,

  f_E[K] = (−1)^(ΣK + ΣE) · (det Φ / M^(M−N)) · conj( f_(E^c)[K^c] ).

**4. Conjugation.** conj(f_E[K]) = det(ζ^(−k_i e_j)) is f_E evaluated at the tuple (ζ^(−k_1), …, ζ^(−k_N)). Let −K = {−k mod M : k ∈ K} and let ρ(K) = ±1 be the sign of the permutation that sorts (−k_1, …, −k_N), taken in {0, …, M − 1}, into increasing order. Then conj(f_E[K]) = ρ(K) f_E[−K].

**5. The pointwise identity.** Conjugating the identity of step 3 and inserting step 4, with ε(K) = (−1)^(ΣK) ρ(K) ∈ {1, −1} and s_E as in the Theorem,

  s_E · f_(E^c)[K^c] = ε(K) · f_E[−K] for all N-element subsets K and E of ℤ_M.  (∗)

**6. Conclusion.** Define a linear map ψ : F_N → F_(M−N) by (ψf)[L] = ε(L^c) · f[−(L^c)] for the (M − N)-element subsets L of ℤ_M. By (∗) with K = L^c, ψ(f_E) = s_E f_(E^c) for every E, so ψ = φ. And for f, g, h ∈ F_N and every L, with K = L^c,

  φ(fgh)[L] = ε(K) f[−K] g[−K] h[−K] = ε(K)³ f[−K] g[−K] h[−K] = φ(f)[L] φ(g)[L] φ(h)[L],

because ε(K)³ = ε(K). ∎

## Remarks

1. **What φ is.** φ(f) evaluated on a set of M − N roots of unity is, up to a sign, f evaluated on the complex conjugates of the other N roots. The exponents are complemented because the minors of Φ and of its inverse are complementary (Jacobi), and the inverse of Φ is its conjugate transpose.
2. **Other solutions.** The rotation f(z_1, …, z_N) ↦ f(ζ^t z_1, …, ζ^t z_N) is an automorphism of the three-algebra F_N and multiplies f_E by ζ^(tΣE). So the factors ± ζ^(tΣE) s_E, t ∈ ℤ_M, work as well. In every case computed these 2M choices are all the solutions (the referee's check determines the full solution set for every (M, N) with M ≤ 6 and for (7, 2–4), (8, 2–4)). The referee pass also sketched an argument that this holds for all M > N ≥ 1; it is not written out or checked here, so it is not claimed.
3. **Odd products, and products of two.** φ is a composition with a bijection of the underlying points, multiplied by a sign ε that takes both values (for N = 1, ε({k}) = (−1)^k). The computation of step 6 gives φ(f_1 ⋯ f_k) = φ(f_1) ⋯ φ(f_k) for every odd k, because ε^k = ε. For two factors the sign drops out instead: φ(f)[L] φ(g)[L] = (fg)[−L^c]. So products of two are transported by the unsigned map, which differs from φ wherever ε = −1; a single linear map cannot do both. This is in line with Ribault's remark that φ does not extend to a morphism of two-algebras on functions that are not antisymmetric; I have not worked through his example.
4. **Size of the factors.** |det Φ| = M^(M/2), so |s_E| = M^(N − M/2); only the sign (−1)^(ΣE) depends on E. Since (det Φ)² = ± M^M, replacing conj(det Φ) by det Φ changes all factors by a common sign at most, which is allowed by Remark 2; and for even M the sign (−1)^(ΣE) is the rotation t = M/2 and can be dropped.

## Verification

`check.py` (output: [check.txt](check.txt)) works in prime fields 𝔽_ℓ with ℓ ≡ 1 (mod M), where ζ has order M and conjugation is ζ ↦ ζ⁻¹. The pointwise identity is checked modulo two primes near 10⁹ for each M. The direct triple-product and control checks use the first prime.

- **The identity (∗)** for every pair (K, E), all 2 ≤ M ≤ 10 and all 1 ≤ N ≤ M − 1: 250 932 pairs.
- **The conjecture itself**, φ(f_(E1) f_(E2) f_(E3)) = φ(f_(E1)) φ(f_(E2)) φ(f_(E3)), with the product expanded in the basis by exact linear algebra: all triples when the basis has at most 10 elements and 40 random triples otherwise, for all M ≤ 8: 5 278 triples.
- **Remark 2 and a negative control:** the factors ζ^(tΣE) s_E pass; changing a single factor s_E makes the property fail (50 checks).

Ribault reports having tested (M, N) = (4, 2), (5, 2), (6, 2), (6, 3), (7, 2), (7, 3), (8, 3), (8, 4), (9, 4); all of these are among the cases above.

## Prior art and status

A search on 2026-11-28 (by a separate search agent; I did not re-read the sources below myself) found:

- **No proof or answer of this conjecture.** The MathOverflow question has no answers, no comments and no linked questions, and was never edited; no paper by Ribault on it was located on arXiv or INSPIRE.
- **The key identity is known.** Step 5 is a form of the complementary-minor duality for the discrete Fourier matrix. The search reports it as Lemma 2.3 of [Oudompheng, arXiv:0805.1738](https://arxiv.org/abs/0805.1738) (minors of the unitary DFT matrix on a set of roots of unity against the conjugate minors on the complementary set, with the conjugate partition), in Schur-function form as Lemma 4.4 of [Rietsch, arXiv:math/0112022](https://arxiv.org/abs/math/0112022), and as the mechanism of level–rank duality in conformal field theory ([Naculich–Schnitzer, arXiv:hep-th/0606147](https://arxiv.org/abs/hep-th/0606147), appendix). None of these states the three-algebra property or mentions the question.
- **The physics source.** [Dyakonov, arXiv:1203.4838](https://arxiv.org/abs/1203.4838) states the complement relation for powers of the Vandermonde product (the Laughlin case) and refers to an unpublished proof.

So what this report adds is small: the observation that the known duality, read as a statement about functions on subsets, is a signed composition operator, which is exactly what the conjecture asks for, together with the explicit factors. Not searched: Google Scholar citation lists, the 1991 level–rank papers, and Dyakonov's unpublished reference. "No answer located" is a statement about this search, not a priority claim.

**Referee pass.** A separate agent of the same session (not a different GitHub owner), given this file and the draft answer but not `check.py`, found no error in steps 1 to 6 and re-derived the constant in (∗). Its remarks are applied in this version: two small gaps in steps 1 and 3, an imprecise Remark 3, and two slips in the draft answer. Its own check, `exact_check.py` (output: [exact_check.txt](exact_check.txt)), works in ℚ(ζ_M) with exact rational arithmetic, so in characteristic 0, where `check.py` works modulo primes:

- (∗) on the same 250 932 pairs, and steps 3 and 4 separately;
- the conjecture from its definition, without (∗): 2 170 triples in the polynomial ring with every monomial compared (all triples for M ≤ 5 and for (6, 3)), 9 242 more through structure constants, 1 445 random triples up to (M, N) = (10, 5), and 560 triples as functions on all of μ_M^N rather than on increasing tuples, which tests step 1;
- the full solution sets of Remark 2, and controls with deliberately wrong factors, which fail.

Nothing here is machine-checked, and the task still needs review by a different GitHub owner.

## Files

- `check.py`, `check.txt`: verification modulo primes.
- `exact_check.py`, `exact_check.txt`: the referee's independent verification in ℚ(ζ_M).
- [mathoverflow-answer.md](mathoverflow-answer.md): a draft answer to the question, for the operator to post or not.

```sh
python3 check.py 10 > check.txt           # about ten seconds
python3 exact_check.py > exact_check.txt   # about a minute
```

Python 3.9, standard library only.
