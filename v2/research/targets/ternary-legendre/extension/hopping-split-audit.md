# Audit of the split-prime constant-agreement census

I found no missing class or invalid exclusion in the census at 11, 23, 47 or 59. An independent inverse Fourier enumeration reproduced every labeled class at 11 and 23. At 47 and 59 I checked the enumeration argument, implementation, generators, reported words and orbit sizes. I did not repeat the large enumerations. This is a same-owner audit. The extension to the other five primes in the [census statement](hopping-split.md) uses a separate calculation.

## Algebra and coverage

Translate the digits of a word by the unique element of F₃ that gives augmentation zero. This works because the period is invertible modulo 3. Write `*` for position reversal and `J` for the sum of all group elements. If all nonzero shifts have λ agreements, then at each such shift s the sum of the squared digit differences equals p−λ modulo 3. Put D=xx*. The same sum is 2(D₀−Dₛ). The nonzero coefficients of D are therefore equal. Its value at every primitive root is D₀−Dₛ=(p−λ)/2. Its value at 1 is zero. These two facts give D=ce, where e=1+J is one at every primitive root and zero at 1.

At each of the four primes the order of 3 is the odd number f=(p−1)/2. Evaluation at a primitive root θ and at θ⁻¹ gives two independent coordinates in F=GF(3ᶠ), since no power of 3 equals −1 modulo p. Reversal swaps the coordinates. Thus the modular condition is just uv=c. For c=1,−1 there are two punctured hyperbolas. For c=0 there are two punctured axes and the origin. Only the origin gives constant words after reversing the normalization. Each of the four nonzero sets has g=3ᶠ−1 elements and the multiplier (t,t⁻¹) acts freely and transitively on each. The character χ obeys χ²=e and χ*=−χ. The two nonzero seeds −(e+χ) and −(e−χ) are complementary idempotents, hence give both punctured axes.

* Translation and digit negation act in the cyclic multiplier group by θ and −1. Their subgroup has order 2p. Powers of a full generator v reduce modulo L=g/(2p) in the quotient. At 11, g=242 and L=11 shares a prime divisor with 2p=22. The reduction by quotient still holds. A lift such as v need not have order L in the full group.
* Since A and T are coprime and L=AT, the exponents Ti+Aj with 0≤i<A and 0≤j<T cover every quotient exponent exactly once before folding. At 59, bringing either index back into range can change the full multiplier by an element of the translation and sign subgroup. This preserves the tested property.
* Decimation by 3 fixes every seed and triples the exponent. Reversal negates the exponent and sends χ to its digit negation. It **interchanges the two axis seeds**. Thus folding by ±3 is justified on their union. Treating a single folded axis as a complete orbit census of that axis would require a different justification.
* For prime T, the order of 3 modulo T is again f. Every nonzero outer orbit under ±3 has size 2f. If a folded representative j lies strictly between T/4 and T/2, the folded triple |3j−T| is smaller. Consequently the inclusive integer range through ⌊T/4⌋ contains every minimum. The code scans all inner exponents for each retained outer minimum, including zero. At 59 the independent checker explicitly forms all outer orbits modulo 28,537 and gets 493.
* The composition identity (p−1)λ=Σk(k−1) counts the ordered pairs of distinct positions having equal digits. Every retained candidate is checked at shifts 1 through f. The agreement at −s equals that at s. The reported orbit sizes use all common affine changes of positions and all six color permutations. Restoring digit translation alone gives three labeled words per normalized word.

## Independent finite-field enumeration

The [Python audit](hopping_split_audit.py) constructs the field in a polynomial basis with b⁵=b+2 at 11 and b¹¹=b²+2 at 23. It verifies that the powers of b visit every nonzero coefficient vector exactly once. This certifies both the field and the generator. Take θ=b^(g/p). The inverse Fourier coefficient at position j is p⁻¹ Tr(uθ⁻ʲ+vθʲ). The two traces account for all nontrivial Fourier frequencies. The trivial Fourier coefficient is zero. Iterating every k modulo g with coordinate pairs (bᵏ, ±b⁻ᵏ), (bᵏ,0) and (0,b⁻ᵏ) checks all 4g candidates directly. There is no exponent folding or bit-mask multiplication in this enumeration.

At 23 the exact survivor counts, from all candidates to the integral composition filter, then shifts 1 through 11, were

```text
708584 70012 39836 22908 12972 6900 3312 1932 1104 736 460 184 184
```

The two axes each contribute 46 normalized words at λ=11. The positive-norm hyperbola contributes 46 at λ=21 and the negative-norm hyperbola contributes 46 at λ=10. At 11 the additional three-color orbit contributes 220 normalized words at λ=3. The supplied direct enumeration of all 177,147 labeled words at 11 also passed.

| Period | Production tests | Production records | λ and number of labeled nonconstant words |
|---:|---:|---:|---|
| 11 | 8 | 5 | 3 → 660, 4 → 66, 5 → 132, 9 → 66 |
| 23 | 704 | 4 | 10 → 138, 11 → 276, 21 → 138 |
| 47 | 87,088,976 | 4 | 22 → 282, 23 → 564, 45 → 282 |
| 59 | 40,191,385,244 | 4 | 28 → 354, 29 → 708, 57 → 354 |

Each λ in a row has one orbit. Three constant words are additional at each period. A fresh single-thread production run at 11 and 23 reproduced every line in its respective receipt.

## Receipt checks and limits

The original output checker pins the stage counts and checks every reported coloring. It accepts a period-23 receipt with the generator masks replaced by `0 0`, and also one with the first mode changed from 0 to 9. Its checks do not bind the coordinates to the words. The new receipt checker rejects both corruptions. It verifies the full multiplicative order by literal convolution and powering in the group ring, checks the outer representatives and key ranges, reconstructs every reported word from its generator and seed, then independently checks all integer shifts and orbit sizes. All four original receipts passed. Stage counts and reconstructed hit lines alone cannot independently reproduce the exclusion of every unreported candidate at 47 and 59. For that step the audit relies on the reviewed production loops and their recorded runs.

```sh
python3 -IB hopping_split_audit.py 11
python3 -IB hopping_split_audit.py 23
python3 -IB hopping_split_audit.py receipts hopping-split-data
```

| Audited source or raw receipt | SHA-256 |
|---|---|
| `hopping_split.cpp` | `1743fedd1c339107f32081f9c827c7c361052d99f551404830d5ef3298530eb2` |
| `hopping_constant.cpp` | `81822780a11b12b23722ab5bbc7963c35012faca01bba6080062c7f8f350dcdd` |
| `hopping_split_check.py` | `654384393a44b547cf9eec7b9f7a6c08a2d04cb05fa7721689ee4441c385ad91` |
| `hcs11` | `410d290c14714ef7fc58095e0c2e3771bff67993b49b94d9722e26fd73114287` |
| `hcs23` | `e25f46b3510ff10eb373badcb783ad80f4efc579d4a74851e6ff619afb5ddc79` |
| `hcs47` | `3a8a01991ee1ffe30a00cb93c027d91cc7846138c10b421f4db3569b5f99f89e` |
| `hcs59` | `0d6e165e0e4cd0ae4d8f90246115f017c2609b5b4dafa701c5150b16a6a4d547` |
