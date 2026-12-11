# Checking the two lifts at period 59

The centered conjugate-reciprocal difference exclusion through weight 17 passes this same-owner audit. The five representatives, the normalization of the orientation, the affine relaxation, and the divided product agree with direct letter arithmetic. Each of two planted nonzero right-hand sides at period 59 was recovered by the production solver. The audit supplies an exact sign-group coverage checker and two further necessary conditions for arbitrary centered inputs. It does not repeat the production searches at weights 18 and above. The reviewer also wrote the original solver. [Completion proof](reciprocal59-completion.md) · [Audit program](reciprocal59-lift-review.py)

## Scope and vulnerable cases

The five-orbit conclusion uses the completeness of the short primitive-zero catalog, as well as the reduction of a primitive-unit difference to the constant-agreement problem. The present review concerns the completion implication and the coverage of its orientation and profile loops. The pinned SHA-256 of the [C++ solver](reciprocal59-completion.cpp) is `1f4ef526c46b42a53b3d2d937145ecf57f36b8f3f0a2d2e45d5660674b0cdd6d`. The [proof](reciprocal59-completion.md) has digest `a17052650fa8f0d659f57f4ed70523c67638eb07d1936b36776c26b783a57646`. [Catalog and primitive-unit argument](two-changes.md#precisely-how-the-obstruction-can-fail-at-59)

Write $m=m^\dagger$ for the centered missing-root word, $A$ for its negative orientation sites, $b=A+A^\dagger\pmod2$, and $h=T+T^\dagger\pmod2$ for the trace of the common letters. The integer $m(1)$ can be zero. The two row sums are negative cube roots, so $\delta(1)$ for $\delta=m-2A$ is either zero or a signed cube root. Its reduction agrees with the rational integer $m(1)$. For even $m(1)$ only zero is possible, and row exchange acts freely on the sign of any one supported site. For odd $m(1)$ only $\pm1$ are possible, and row exchange selects $+1$. A nonzero difference supported only at the center still has an available sign. The identically zero difference is outside the statement.

If the center changes, its missing letter is 1. Its orientation affects the principal sum, and a negative center contributes to $c$, the carry from $A+A^\dagger$. Its contribution to $b$ is zero. If the center is unchanged, $h_0=0$ forces the root 1, and $h_0=1$ permits the other two roots. At an unchanged reflected pair, $h_i=0$ permits three actual choices and $h_i\ne0$ permits two. The fourth choice used in the zero-trace binary relaxation is discarded by the final support check.

For every unchanged pair at a fixed trace, the difference $P$ between a filling and its baseline is Hermitian. Its contribution to the divided residual is $P^2+hP+mP_0$, where $P_0$ retains precisely the sites with zero trace. This follows by taking the norm difference in characteristic two and retaining the integer carry from $T+T^\dagger$. On the changed support, two negative signs at a reflected pair put both entries in $c$. These observations also determine all single-site cases. The GF(2) lift tests membership in the span of these columns. A deficient rank creates a kernel for enumeration. It cannot justify discarding a consistent right-hand side. The C++ implementation records the kernel vectors and enumerates their translates in Gray order; each dependent column gives a new relation with a distinct last input variable. The same reasoning applies to the trace solve. Hermitian packing uses 59 independent bits, with the second coefficient at the center zero. No hypothesis of full rank, of a nonzero principal component, or of a primitive zero is required for these two systems.

## Computing the required groups independently

Fix the mask $g$ of reflected pairs carrying opposite signs. At a same-sign pair the contributions to $\delta(1)$ are $\pm2$ for real missing roots and $\pm1$ for nonreal missing roots. At an opposite-sign pair the contributions are zero in both choices for a real root and $\pm(1+2\omega)$ for a nonreal root. The imaginary coordinate therefore forces the opposite-sign nonreal choices to balance. A changed center contributes one more independent $\pm1$.

Let $r,s,u,v$ be respectively the same-sign real, same-sign nonreal, opposite-sign real and opposite-sign nonreal pair counts. Include the changed center in $s$. Set $d=m(1)\bmod2\in\{0,1\}$. For even $v$, the raw sign count is

$$
 2^u {v\choose v/2}\sum_{k=0}^r {r\choose k}
 {s\choose (s+d-2(2k-r))/2}.
$$

For odd $v$ it is zero. A binomial with nonintegral or out-of-range lower index contributes zero. For $d=0$ divide by two for row exchange. Independently form the columns $mp$ for a binary basis of all Hermitian traces on the unchanged sites. Reduce the target $mb$ against this basis. A zero remainder identifies a compatible group, and its exact trace count is $2^{\#\mathrm{unchanged}-\mathrm{rank}}$. The implementation works on full arrays of field coefficients and uses high-bit Gaussian pivots. The production solver instead builds its principal groups by individually enumerating all signs, packs only Hermitian coordinates, and uses low-bit pivots.

The Python interface `expected_groups(center, lo, hi)` returns `(trace_nullity, {compatible_group_id: normalized_sign_count})`. The CLI additionally checks the principal header and the complete contents of a per-group log. It detects omitted groups even when the remaining individual group totals are internally consistent. Recomputing the five published input masks returned, in weight order, 64, 64, 120, 128 and 128 compatible groups with respective trace nullities 16, 16, 15, 13 and 13. For the weight-18 word with masks $(0,101220512,557720)$ the checker accepted the authentic 252-group log and rejected a copy with only its final group removed. Both inputs had identical complete logs for the preceding 251 groups.

## A local trace obstruction before the second lift

Take a primitive factor on which $m$ vanishes modulo 2. At period 59 the field is $L=\mathbf F_{2^{58}}$, and the dagger on it is $t\mapsto t^Q$, $Q=2^{29}$. Indeed $2^{29}\equiv-1\pmod{59}$, and 29 is odd, so this map conjugates the cube roots and inverts the positional root. Let $K=\mathbf F_Q$. Lift the primitive root to an exact order-59 root $\xi$ modulo four, choosing the cube-root embedding consistently. Put $\mu=m(\xi)/2\pmod2\in K$. It is fixed by conjugation because the lifted missing-root word is Hermitian. The integer half-product in the second equation evaluates to $\mu(h+b)$, even though $m$ evaluates to zero after reduction. Dividing after evaluation is legitimate in the free unramified ring modulo four on elements in the ideal $(2)$.

Write $t=T(\xi)\pmod2$, $a=A(\xi)\pmod2$, and use $h,b$ also for their evaluations. At this primitive factor $J$ vanishes, as do all undivided multiples of $m$. Substituting in the second lift gives

$$
 N_{L/K}(t+\mu)=N_{L/K}(a+\mu),\qquad (t+\mu)+(t+\mu)^Q=h .
$$

For $h=0$ there is a unique local $t$, because the norm on $K$ is squaring. For $h\ne0$, the two equations have a solution if and only if

$$
 {\rm Tr}_{K/\mathbf F_2}\left(\frac{\sqrt{N_{L/K}(a+\mu)}}{h}\right)=1.
$$

Indeed the quadratic with sum $h$ and product $N$ has roots interchanged by the $Q$-power map exactly when the scaled Artin–Schreier constant $N/h^2$ has absolute trace one. If it splits in $K$, both roots have relative trace zero. Absolute trace is unchanged by squaring. This is an exact local test after relaxing the coefficients of $T$; further global constraints still apply.

For the replay use the size-29 quadratic-residue period $L_0=\sum_{j\in\mathrm{QR}}\xi^j$ or its nonsquare counterpart. Both obey $L_0^2+L_0+15=0$, which the program checks by integer cyclic multiplication. Thus $L_0+2$ solves $x^2+x+1=0$ modulo four. Try the two embeddings to find the primitive zero, reduce the integer evaluation modulo $\Phi_{59}$ and four, and halve each even coefficient. The two embeddings cannot both give zero for a nonconstant field word vanishing on just one primitive factor. A nonzero constant word would vanish at both primitive factors; the local test applies at either embedding in that case as well.

With $\zeta=\xi\bmod2$, the elements $e_i=\zeta^i+\zeta^{-i}$ for $1\le i\le29$ form a self-dual normal basis for $K$ over $\mathbf F_2$. They are independent because an ordinary polynomial of degree at most 58 that vanishes at $\zeta$ must be a multiple of $\Phi_{59}$, while a linear combination of the displayed sums has zero constant coefficient. Frobenius permutes them transitively, their sum is 1 and each has absolute trace 1. From $e_i e_j=e_{i+j}+e_{i-j}$, with $e_0=0$, their trace pairings are $\delta_{ij}$. The local decision for a fixed nonzero $h$ therefore takes the parity of one bitwise intersection of precomputed 29-bit normal coordinates for $1/h$ and the square root of the orientation norm.

## An exact precheck for unchanged-letter counts

Let $z,a,n$ count free reflected pairs with trace zero, one, and nonscalar respectively. Denote by $c$ an unchanged trace-zero center and by $d$ an unchanged trace-one center, each indicator zero or one. Set $w=|\operatorname{supp}m|$ and let $M_j$ count occurrences of root $j$ in $m$. The target number $t_j$ of unchanged entries of color $j$ obeys $2t_j=40-D_j-(w-M_j)$, where $D_j$ counts the rows deficient in $j$. For odd $m(1)$ the vector $D$ in the order $1,\omega,\omega^2$ is $(0,1,1)$. For even $m(1)$ try the three permutations of $(2,0,0)$. Discard a target with a negative or nonintegral count.

For a prescribed target the necessary and sufficient conditions at this free profile are

$$
 k=(t_1-n-c)/2\in\{0,\ldots,z\},\qquad
 0\le t_\omega-(z-k)\le 2a+n+d .
$$

The latter quantity must also be even if $n+d=0$. Exactly $k$ zero-trace pairs are $(1,1)$; each other zero pair contributes one of each nonreal root. A trace-one pair contributes two identical nonreal roots. A nonscalar pair contributes one real root and independently either nonreal root. A trace-one center permits either nonreal root. The possible remaining counts are $2i+j$, $0\le i\le a$ and $0\le j\le n+d$, which gives the displayed criterion. With normalized orientation fixing the row-sum difference, the composition precheck is safe for every physical completion.

## Controls and measured reduction

An independent period-5 literal enumeration examined all 1,962 physical assignments with nonzero centered $m$. Of these, 282 satisfied the first equation and 32 also satisfied the second. The balanced exact pairs from the modular test and a separate enumeration over all ordered balanced words were the same 30, including 20 with a changed center and 10 with even $m(1)$. The integer half-product contributed a nonzero word in 32 first-lift cases. The zero-trace carry contributed in 162. The closed composition criterion agrees with the complete set of attained compositions for each first-lift physical profile. At period 5 the centered word $(0,1,\omega,\omega^2,1)$ also exercises the rank failure branch. Its two sign groups have multiplicities 1 and 2, but the second has incompatible trace and the first has trace nullity zero. The period-11 comparison exhausts the full field of 1,024 elements and checks the local criterion across every one of 32 possible norms and 32 prescribed traces.

At period 59 the optional C++ control takes a balanced pair of physical words, computes its nonzero divided residual by direct exponent differences, and injects only this target on the two sides of the production solver's acceptance check in a temporary copy. In the full second-lift affine domain at $g=h=0$ the solver returns the particular planted physical filling among all normalized orientations. For weight 14 with unchanged center and odd $m(1)$ the planted residual is `188326091832926208`; for weight 15 with changed center and $m(1)=0$ it is `77860571009877254`. Each had exactly one balanced hit. These are controls for a nonzero right-hand side.

The following bounded sample uses 16 compatible groups and 48 deterministically selected profiles per group for one representative at each weight. Each entry counts orientation/profile systems. The independent program also checks one baseline per sampled group by direct period-59 autocorrelation and by evaluation of the integer half residual. Dropping the $\mu$ term changed the predicted primitive residual in all 128 baseline controls.

| Weight | Tested | Composition passes | Local field passes | Both pass |
|---:|---:|---:|---:|---:|
| 14 | 13,344 | 12,890 | 6,749 | 6,499 |
| 15 | 13,344 | 12,790 | 6,615 | 6,305 |
| 16 | 13,920 | 13,600 | 6,962 | 6,812 |
| 17a | 49,248 | 48,118 | 24,780 | 24,234 |
| 18 | 46,464 | 45,348 | 23,416 | 22,844 |
| 19 | 87,696 | 83,445 | 43,709 | 41,602 |
| 20 | 91,968 | 79,488 | 46,045 | 39,872 |
| 21 | 89,952 | 77,428 | 44,966 | 38,742 |

In a separate bounded C++ timing experiment at weight 14, groups 30 through 85 and at most 16,384 profiles per group yielded 7,864,320 original systems. The composition test admitted 7,748,414, and adding the primitive trace test admitted 3,871,484. User CPU was 0.95 seconds without either test and 0.89 seconds with both in one run. The reduction in the number of lift solves is reproducible from the criteria. There is no established large end-to-end time improvement because constructing one matrix per profile contributes substantial work regardless of the orientation count.

Run from this directory with Python 3 and an optional C++17 compiler.

```sh
python3 -IB reciprocal59-lift-review.py
python3 -IB reciprocal59-lift-review.py --plant-cpp reciprocal59-completion.cpp
python3 -IB reciprocal59-lift-review.py --receipt 0 545 277119008 WEIGHT14.groups
```
