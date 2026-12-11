# Additional norm tests for three changed positions

The [distance-three reduction](three-changes53.md) leaves 11 balanced templates at 53 and 22 at 59. The [supplemental certificates](three-norm-supplement.json) exclude another **five at 53 and seven at 59**. This leaves at most **six and fifteen** respectively after these norm tests. The [full digit check](three-mixed.md) excludes the residual templates at both lengths. These norm bounds concern alignments differing in exactly three positions. It does not assume that all possible pairs admit such an alignment.

## Recompute the integers before checking their divisors

For a template $(t,a,b)$ put $\kappa=-\omega$ and
$$
 D=1+\kappa^a Z+\kappa^b Z^t,\qquad
 h=\frac{4(p+1)}{3}-D\bar D .
$$
Use a primitive $p$th root for $Z$. A true completion forces $h=V\bar V$ in $K=\mathbb Q(\zeta_{3p})$ by the identity in the reduction. All real conjugates are positive at these lengths, since $|D|\le3$. Let $n=N_{K^+/\mathbb Q}(h)$. For the ten unitary-divisor certificates a short [standard-library calculation](three-norm-supplement.py) recovers $n$ by Chinese remaindering. Each auxiliary prime is proved by trial division, and the order of its chosen root is checked. The product of moduli exceeds twice $(4(p+1)/3)^{p-1}$.

If a pair exists, $n=N_{K/\mathbb Q}(V)$. For any $q\nmid3p$, the order of $q$ modulo $3p$ divides $v_q(n)$, by the residue degree in the cyclotomic field. Thus when $\gcd(n,3p)=1$, any divisor $u$ with $\gcd(u,n/u)=1$ must satisfy $u\equiv1\bmod 3p$. The certificate stores just a divisor that violates the condition. Verifying it requires no claim about the primality of a large cofactor.

For two additional cases the [projected norm conditions](three-changes53.md) use complete, independently verified split-prime factorizations. At 53 the key $(3,2,3)$ has no principal representation in the imaginary quadratic subfield of discriminant $-159$. At 59 the key $(6,3,2)$ has no Eisenstein representation meeting the required local residues. The checker reconstructs the prime norms from their Eisenstein generators, proves each prime with FLINT and confirms their product. It then checks every possible projected class or representation. The original projection checker also exercises its tests on genuine length-five pairs.

```sh
python3 -IB three-norm-supplement.py
# Python with python-flint installed
python3 -IB three-norm-supplement.py --projected
```

The first command checks the ten coprime divisors and reports its own remaining set. The second includes the two projected cases. A failure to find further divisors is not evidence that a remaining template has a completion.
