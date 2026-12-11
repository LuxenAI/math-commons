# A ternary Legendre pair of length 35

**9 December 2026 · finite construction · local verification**

Ilias S. Kotsireas, Huaning Liu and Arne Winterhof, [*k*-ary Legendre pairs, v1](https://arxiv.org/abs/2611.31067v1), ask in [Conjecture 10, p. 13](https://arxiv.org/pdf/2611.31067v1#page=13) whether ternary Legendre pairs exist at every length congruent to 2 modulo 3. They list 35 and 38 as the next cases. This certificate reproduces the length-35 result. See the priority correction below.

## Construction

Let $\omega$ be a primitive cube root of unity. Read each digit $r$ as $\omega^r$. Indices start at zero and wrap modulo 35. Use the two exponent words

```text
a = 00001200222202011102101112110222112
b = 02111220202012011210100212100120221
```

Only the first word is needed. Set $b_j=a_{8j\bmod 35}$. Both words contain eleven zeros, twelve ones and twelve twos. Their complex sums are each $11+12(\omega+\omega^2)=-1$.

## Proof

For each shift $s$, let $D_r(s)$ count the indices $j$ with $a_j-a_{j+s}\equiv r\pmod3$. Then the periodic autocorrelation in [equation (1)](https://arxiv.org/pdf/2611.31067v1#page=1) is $C_a(s)=D_0(s)+D_1(s)\omega+D_2(s)\omega^2$. Direct counting in the first word gives the entire table.

| Nonzero shifts $s$ | $D_0$ | $D_1$ | $D_2$ | $C_a(s)$ |
|---|---:|---:|---:|---:|
| 1, 6, 29, 34 | 15 | 10 | 10 | 5 |
| 8, 13, 22, 27 | 7 | 14 | 14 | −7 |
| All other 26 shifts | 11 | 12 | 12 | −1 |

Multiplication by 8 is a permutation modulo 35. Reindexing the sum therefore gives $C_b(s)=C_a(8s)$. Multiplication by 8 takes the first row's shifts to the second row's shifts and vice versa. It preserves the remaining set. Consequently, at every nonzero shift,

$$ C_a(s)+C_b(s)=5-7=-2 \quad\text{or}\quad (-1)+(-1)=-2. $$

This proves the claim. Equivalently, the two words together give exactly 22, 24 and 24 occurrences of the three respective differences at each shift. The proof only requires the two short words and integer counting.

## Verification

Run `python3 -IB verify.py` with Python 3.8 or later. The [checker](verify.py) checks both literal words at every nonzero shift, the reindexing, the composition and the table above. A negative control changes one symbol. The certificate uses only integer operations. The two words suffice for existence.

## How the restricted search works

Identify the indices with $\mathbb Z_5\times\mathbb Z_7$. Multiplication by 6 fixes the first coordinate and negates the second. Impose $a_{6j}=a_j$ and assign zero to the five fixed indices $0,7,14,21,28$. The other 30 positions form 15 pairs. The composition requires three pairs of zeros, six of ones and six of twos. There are $\binom{15}{3}\binom{12}{6}=420{,}420$ possible labeled words. The partner rule $b_j=a_{8j}$ is motivated by $8^2\equiv-6\pmod{35}$, so applying the rule twice gives reversal on these words.

Run `python3 -IB search.py` in this directory for a [restricted replay](search.py). It uses bit masks and checks every hit by direct counting. It finds 120 successful first words. The search compares their set explicitly with the transforms $a'_j=\epsilon a_{uj+t}\pmod3$, with $\epsilon=\pm1$, $u$ a unit modulo 35, and $t$ a multiple of 7. These give exactly the same 120 words, so there is one orbit **within this search**. The original exploration tried multiple multipliers and matched correlation profiles. This replay isolates the successful construction. The imposed symmetry, fixed symbols and partner rule are extra restrictions.

## Priority correction

Existence at 35 was publicly recorded in November. Our first web search missed these records. The fixed-line replay above is a restricted replication. The orbit comparison below uses exponent notation with indices modulo 35.

- [Ken Wu's search](https://github.com/KenWuqianghao/kenwu-lab/tree/c690e3290f746a693a30c88286844905558d5432/results/ternary-legendre-pair-35) includes the multiplier 6 and a larger class of 42,042,000 words. His pair is $(-a_{17j+7}, b_{17j+7})$.
- [The Omega Institute's certificate](https://github.com/the-omega-institute/trureturing/issues/34543) is $(a_{2j}, -b_{2j+7})$. Independent conjugation preserves this example because each component's autocorrelations are real.
- The [November 25 archive](https://zenodo.org/records/24526883) already includes $(a_j,b_{14-j})$ in its first length-35 row. See the [subsequent priority correction](https://zenodo.org/records/24630538).

The partner construction motivates a separate question. At which lengths can a reindexing of the first word supply the second? Length 38 admits a pair with distinct components, and the accompanying modular argument rules out all affine reindexings there.
