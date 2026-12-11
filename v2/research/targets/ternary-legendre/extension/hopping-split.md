# Cyclic ternary partitions with constant Hamming autocorrelation at 11, 23, 47 and 59

<!-- digest -->
At 23, 47 and 59 every partition of the positions into three nonempty colors with the same agreement count at every nonzero shift is equivalent to the singleton, quadratic residues and nonresidues. At 11 there is exactly one more class. Its sizes are $(3,4,4)$ and every shift has three agreements. Together with the [other five primes](hopping-constant.md) this classifies the three-color partitions at every odd prime $p\equiv2\bmod3$ through 59.
<!-- /digest -->

## What the census counts

An agreement is a position $i$ such that $w_i=w_{i+s}$. Its number $M(s)$ is the multiplicity of $s$ in the ordered differences within all color classes. Constant agreement $\lambda$ is thus the cyclic partitioned difference family condition. We allow a common affine change of positions $i\mapsto ai+b$ and all six permutations of the three colors. Each row below is one orbit. The last column counts distinct words with labeled positions and digits.

| Period | Three nonempty color sizes | $\lambda$ | Labeled words |
|---:|---|---:|---:|
| 11 | $(3,4,4)$ | 3 | 660 |
| 11 | $(1,5,5)$ | 4 | 66 |
| 23 | $(1,11,11)$ | 10 | 138 |
| 47 | $(1,23,23)$ | 22 | 282 |
| 59 | $(1,29,29)$ | 28 | 354 |

At each prime there are also exactly two orbits using two colors. Their sizes are $(1,p-1)$ and $((p-1)/2,(p+1)/2)$, their agreement counts are $p-2$ and $(p-1)/2$, and their labeled orbit sizes are $6p$ and $12p$. Three constant words account for the remaining one-color orbit. In particular there is no word with constant 7 at length 23, 15 at 47, or 19 at 59. These exclusions apply to every possible composition.

## Covering the modular identity, including zero products

Normalize the digits by the unique constant addition making their sum zero modulo three. Put $J=\sum_{i=0}^{p-1}Z^i$, $e=1+J$ and $f=\sum_iw_i Z^i$ in $\mathbb F_3[Z]/(Z^p-1)$. The involution $*$ sends $Z$ to $Z^{-1}$. Squaring the digit differences shows that constant agreement implies $ff^*=ce$ for $c=(p-\lambda)/2\bmod3$ [by the coefficient identity](hopping-constant.md#reduction-over-three-symbols).

For these four primes the order of 3 modulo $p$ is $f_0=(p-1)/2$, an odd number. The nonzero exponents split into a Frobenius orbit and its negative. Evaluation at reciprocal primitive roots identifies the augmentation-zero algebra with $F\times F$ for $F=\mathbb F_{3^{f_0}}$. In these coordinates the involution interchanges factors and $e=(1,1)$. The multipliers $(t,t^{-1})$, $t\in F^\times$, are cyclic of order $g=3^{f_0}-1$. They act transitively on each set of pairs $(x,y)$ with $xy=c\ne0$ and on each punctured coordinate axis when $c=0$.

Let $\chi(i)$ be the quadratic character with $\chi(0)=0$, viewed as a polynomial with these coefficients. Its periodic correlation at nonzero shifts is $-1$, hence $\chi\chi^*=-e$ at these primes. Also $\chi^*=-\chi$ since $p\equiv3\bmod4$, so $\chi^2=e$. Both $-(e+\chi)$ and $-(e-\chi)$ are nonzero. They are orthogonal idempotents summing to $e$ and are interchanged by $*$. The four seeds are $e,\chi,-(e+\chi),-(e-\chi)$. The last two cover both nonzero axes separately. A zero in both coordinates is exactly the zero normalized word.

## Which exponents can be omitted

In the full cyclic ring give the multipliers augmentation one. The code constructs $v=h/h^*$ from an invertible $h$ and checks $v^g=1$ and $v^{g/q}\ne1$ at every prime divisor $q$ of $g$. Translation and simultaneous digit negation act on the two primitive coordinates through the unique subgroup of order $2p$. Thus words from a seed need only exponents modulo $L=g/(2p)$. The generator $v$ itself represents the quotient. No coprime complement to the subgroup is assumed.

Factor $L=AT$ as below. For $A>1$ the factors are coprime. A full set of quotient representatives is $v^{Ti+Aj}$ for $i\bmod A$ and $j\bmod T$. Decimation by 3 fixes all four seeds and triples the exponents. Position reversal negates the exponents. It fixes $e$, carries $\chi$ to its allowable digit negation, and interchanges the two axis seeds. Retaining both axis seeds is essential when using reversal.

Keep the smallest nonnegative folded representative of each $\{\pm3^k j\}$ orbit and **every** inner $i$, including at $j=0$. The least representative is at most $T/4$ because for $T/4<j<T/2$ the folded residue $|3j-T|$ is smaller. Since $T$ is prime and 3 has odd order $f_0$ there, every nonzero outer orbit has $2f_0$ elements. The exact number of tests is $4A(1+(T-1)/(2f_0))$.

| $p$ | $A$ | $T$ | Outer representatives | Candidate words | Surviving records |
|---:|---:|---:|---:|---:|---:|
| 11 | 1 | 11 | 2 | 8 | 5 |
| 23 | 1 | 3,851 | 176 | 704 | 4 |
| 47 | 1 | 1,001,523,179 | 21,772,244 | 87,088,976 | 4 |
| 59 | 20,381,027 | 28,537 | 493 | 40,191,385,244 | 4 |

For every candidate the symbol counts determine the only possible $\lambda$ by $(p-1)\lambda=\sum_j k_j(k_j-1)$. We require integrality, the seed residue and exact integer agreement at every lag through $(p-1)/2$. Reversal supplies the other half. The [output checker](hopping_split_check.py) independently computes all $p-1$ lags for each hit and expands its full affine and symbol orbit. At 11 an additional direct enumeration of all $3^{11}=177{,}147$ labeled words reproduces the table without the modular reduction.

## Replay

The [audit](hopping-split-audit.md) reconstructs each hit from its supplied generator and exponents. An independent finite-field enumeration at 23 tested 708,584 nonzero normalized candidates without exponent folding and recovered all 184 normalized words.

The [four deposited outputs](hopping-split-data) contain every hit, the generator masks and the survivor count at each integer lag. For a fast check run `python3 -IB hopping_split_check.py 59 hopping-split-data/59.txt` and likewise for each other period.

From this directory, compile the [split-factor enumerator](hopping_split.cpp) and replay the integer checks. The final period is the expensive case. Four threads are an example.

~~~sh
D=$(mktemp -d)
c++ -O3 -std=c++17 -pthread hopping_split.cpp -o "$D/split"
for p in 11 23 47 59; do
  "$D/split" "$p" 4 > "$D/$p" || exit 1
  python3 -IB hopping_split_check.py "$p" "$D/$p" || exit 1
done
python3 -IB hopping_split_check.py 11 "$D/11" --brute
~~~

This is a finite classification under the stated equivalence. The singleton and quadratic-residue constructions are classical. The extra balanced class at 11 is a [published resolvable design](hopping-designs.md#the-published-example-at-11). The calculation establishes neither publication priority for the census nor existence of a pair of complementary ternary words.
