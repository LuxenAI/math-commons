# Every weight in the centered reciprocal difference code at 59

The [short-mask search](two-changes.md#precisely-how-the-obstruction-can-fail-at-59) identifies the first possible nonzero codewords. Here the entire code is small enough to count, and a separate dual enumeration checks every bin. These are counts of algebraically possible differences. To infer anything about actual ternary pairs, the [digit completion test](reciprocal59-completion.md) is a separate step.

## The finite code

Center the conjugate reflection at zero and scale the phase so $D^\dagger=D$. Choose one of the two primitive Frobenius orbits at which $D$ must vanish. The other choice is obtained by a dilation. Write $D_0=c\in\mathbb F_2$ and $D_j=\overline{D_{-j}}\in\mathbb F_4$ for $1\le j\le29$. The $29$ coefficient pairs supply 58 independent binary coordinates. Including the center gives 59 binary coordinates. Evaluation at one primitive root has binary rank 29. The rank remains 29 on deleting the center column. The kernel therefore has $2^{30}$ elements, exactly $2^{29}$ in each center class.

The [direct enumerator](reciprocal59-code.cpp) represents a primitive root by the cyclic binary polynomial ring modulo $\Phi_{59}$ and gets $\omega$ as a quadratic period. Gaussian elimination produces 30 explicit kernel generators. A binary Gray traversal visits each word once. If $a,b$ are the two 29-bit coefficient planes, its full Hamming weight is $c+2\,\mathrm{popcount}(a\mathbin{\mathrm{OR}}b)$. Dilation by four acts with order 29. For short masks the program keeps one representative of each orbit, then recovers every bin by summing the actual orbit sizes. Every listed short orbit has size 29.

| Full weight | 1–13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Centered dilation orbits for one primitive factor | 0 | 1 | 1 | 1 | 2 | 12 | 6 | 93 | 83 | 353 | 367 |

## A second check using characters

The [Python verifier](reciprocal59-code.py) computes primitive-root evaluations by polynomial division over $\mathbb F_4$, independently of the binary period representation. It retains 29 independent binary parity checks. The C++ `--dual` mode enumerates all $2^{29}$ sums of these checks. For a check sum, let $j$ be the number of nonzero two-bit columns on the 29 position pairs and let $b$ be the bit on the center. Record its count $B_{b,j}$.

If a check on one pair is zero, its four possible values contribute the weight polynomial $x+3y$. For a nonzero check the contribution is $x-y$, by cancellation of a nontrivial additive character. Orthogonality of the 29 binary checks gives the exact identity for center $c$,
$$
  2^{29} W_c(x,y)=
  \sum_{j=0}^{29}\bigl(B_{0,j}+(-1)^c B_{1,j}\bigr)
                    (x+3y)^{29-j}(x-y)^j .
$$
The Python verifier evaluates this identity coefficient by coefficient. All 60 coefficients agree with the direct tally. It also rechecks the primitive zero, weight and nonduplication of each of the 199 representatives through weight 21. The [direct counts and masks](reciprocal59-code-data.txt) and [dual counts](reciprocal59-code-dual.txt) are small enough to inspect directly.

```sh
D=$(mktemp -d)
c++ -std=c++17 -O3 -Wall -Wextra reciprocal59-code.cpp -o "$D/code"
"$D/code" 21 > "$D/direct"
python3 -IB reciprocal59-code.py --rows "$D/checks"
"$D/code" --dual "$D/checks" > "$D/dual"
python3 -IB reciprocal59-code.py --verify "$D/direct" "$D/dual"
cmp "$D/direct" reciprocal59-code-data.txt && cmp "$D/dual" reciprocal59-code-dual.txt
```

## Exact completion results

The [per-orbit receipt](reciprocal59-lift-receipt.json) covers all 194 orbits at weights 18 through 21. Each row below gives the number of sign and profile systems checked. None admitted a solution to the relaxed completion equations.

| Weight | Centered orbits | Systems tested |
|---:|---:|---:|
| 18 | 12 | 742,653,952 |
| 19 | 6 | 364,830,720 |
| 20 | 93 | 5,227,274,240 |
| 21 | 83 | 4,452,476,928 |

A [second code catalog](reciprocal59-code23-data.txt) extends the dual-checked short orbits through weight 23. All **353** orbits at weight 22 now have a [complete digit-lift receipt](reciprocal59-weight22.json). They gave 54,245,559 sign choices and 18,287,004,160 systems, all inconsistent. At weight 23, the [separate complete receipt](reciprocal59-weight23.json) covers all 367 orbits, 103,889,294 sign choices and 18,184,904,704 systems. Two systems were soluble. None of their four fillings had nonzero phase symbols everywhere. Together with the [five shortest orbits](reciprocal59-completion.md) and the intermediate weights, all 919 orbits through 23 fail. A conjugate-reciprocal difference between the rows of a period-59 pair must have weight **at least 24**.

For any weight interval through 21, the [batch checker](reciprocal59-sweep.py) verifies that the supplied orbit sizes fill the authenticated bins before invoking the digit completion program. It records each completed orbit separately, with immutable source, executable and input hashes. Each replay independently recomputes the full set of compatible group IDs and sign counts from the input mask, then compares all group subtotals with the exhaustive summary. The [audit and planted controls](reciprocal59-lift-review.md) also check both possible principal-sum cases. Rerunning the same command validates and resumes the earlier receipts. A partial collection does not exclude a complete weight interval.

```sh
c++ -std=c++17 -O3 -Wall -Wextra reciprocal59-completion.cpp -o "$D/complete"
python3 -IB reciprocal59-sweep.py "$D/complete" "$D/direct" "$D/lifts" --from-weight 18 --to-weight 21
python3 -IB reciprocal59-receipt.py --replay "$D/lifts"
"$D/code" 23 > "$D/direct23"
python3 -IB reciprocal59-code.py --verify "$D/direct23" "$D/dual" --cap 23
python3 -IB reciprocal59-sweep.py "$D/complete" "$D/direct23" "$D/lifts22" --from-weight 22 --to-weight 23
python3 -IB reciprocal59-receipt.py --catalog "$D/direct23" --receipt reciprocal59-weight22.json --replay "$D/lifts22"
python3 -IB reciprocal59-receipt.py --catalog "$D/direct23" --receipt reciprocal59-weight23.json --replay "$D/lifts22"
```
