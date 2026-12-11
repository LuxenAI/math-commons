# An affine symmetry obstruction at 53 and 59

<!-- digest -->
At both 53 and 59 **every word in a ternary Legendre pair must have a trivial affine stabilizer**. These statements allow simultaneous permutations of the symbols. A [spectral search](conjugate.md) excludes a conjugate reflection on either component at both lengths. At 53 the [single-reflection proof](split53.md) and [complete replay](replay53.md) exclude an ordinary reflection even against an arbitrary mate. At 59, the [complete one-reflection replay](replay59.md) checks all 7,420,209 retained rows and excludes every possible mate. For an [affine copy at 53](real-pair.md#decimations), both autocorrelations must be real and the multiplier must be $\pm23$. Its [odd spectral profile](affine53-odd.md) has maximum absolute coefficient 2, 3 or 4. Both unrestricted existence questions remain open here.
<!-- /digest -->

A symmetry means an affine permutation of the positions $j\mapsto uj+t$ and a permutation of the three symbols carrying a word to itself. Each word is allowed its own symmetry, center and symbol permutation. The finite comparison on this page excludes pairs of reflection-symmetric words. The mixed and conjugate-reflected two-word types are excluded algebraically. At 59 the [exact peak Hamming autocorrelation is 20](affine59-search.md), so no affine copies can form a pair. The [multiplier argument](affine59.md) also applies to individual words. A stronger [one-word bound](conjugate.md) gives the exact minimum peak power for conjugate reflections.

## Why reflections suffice

Write $p=3h-1$ and let $X_j=\omega^{x_j}$ with $\omega$ a primitive cube root of unity. A pair has combined periodic autocorrelation $-2$ off the origin. Summing over all shifts gives
$|\sum X_j|^2+|\sum Y_j|^2=2$. Each term is an integer, and neither vanishes since $3\nmid p$. Each therefore equals one. For symbol frequencies $a,b,c$ the squared magnitude is $((a-b)^2+(b-c)^2+(c-a)^2)/2$. The frequencies are thus $h-1,h,h$ in some order. Rotate each word's alphabet by a cube root so its least frequent symbol is $1$ (digit zero). This leaves autocorrelation unchanged.

Every symmetry now preserves digit zero and either preserves or interchanges the other two digits. At prime length a nonidentity translation cannot be a symmetry even with conjugation, since its square would fix a nonconstant word under a nonidentity translation. The affine stabilizer consequently injects into the unit group by taking its slope. This also uses that all three symbols occur, so only the identity symbol permutation fixes every letter.

At $53$ the unit group has order $4\cdot13$, and at $59$ it has order $2\cdot29$. An element of the odd prime order $r=13$ or $29$ would act trivially on the alphabet, with one fixed position and all other orbits of size $r$. At least two frequencies would be multiples of $r$, impossible for $(17,18,18)$ or $(19,20,20)$. By Cauchy's theorem every nontrivial stabilizer therefore contains an element of order two. Its slope is $-1$. Shift each word separately to put its reflection center at zero. Each then satisfies either $X_{-j}=X_j$ or $X_{-j}=\overline{X_j}$.

## Conjugate reflections at every odd length

In $\mathbb Z[\omega][z]/(z^n-1)$ let $X=\sum_j X_j z^j$, let $X^*$ conjugate coefficients and reverse indices, and put $J=\sum_{j=0}^{n-1} z^j$. The pair equation is
$$XX^*+YY^*=2(n+1)-2J.$$

For a conjugate reflection, $X^*=X$. Modulo two the coefficients lie in $\mathbb F_4$, where the three symbols remain distinct. The coefficient of $z^{2j}$ in $X^2$ is $X_j^2$ because doubling permutes the indices. Two consequences follow.

* If both words have conjugate reflections, then $X^2=Y^2$ modulo two. The symbols agree at every position, hence $X=Y$ integrally. Dividing the original equation by two gives $X^2=(n+1)-J$, which reduces to $J$ modulo two. This forces $X_j=1$ everywhere, impossible for a pair of length $n>1$.
* If the second word has an ordinary reflection, its autocorrelation is real by reversing the summation indices. Thus $X^2$ has real Eisenstein integer coefficients, hence integer coefficients. Modulo two each $X_j^2$ belongs to $\mathbb F_2$ and is nonzero, again forcing the constant word. A constant word alone has squared sum $n^2>2$.

## Exhausting the ordinary reflections

Write $m=(p-1)/2$ and $b=h/2$. The origin is the only singleton and takes digit zero by parity. Of the $m$ pairs of opposite positions, $b-1$ take digit zero, $b$ take digit one and $b$ take digit two.

Choose $g$ generating the units modulo sign and order the opposite pairs by $\{\pm g^i\}$ for $0\le i<m$. Multiplying positions by $g$ rotates this indexing. The search keeps the minimum bit mask in each rotation orbit of the zero set. It counts the actual orbit size to cover shorter periods as well. Interchanging digits one and two leaves a reflection-symmetric word's real autocorrelation unchanged, so one specified nonzero pair may take digit one. Each retained zero set gives $\binom{2b-1}{b-1}$ assignments. **Independent** rotations of the two words are accounted for in the profile comparison below.

### An exact spectral bound

At every nonzero frequency the squared magnitudes of the two unnormalized Fourier transforms sum to $2(p+1)$, by transforming the pair equation. Write $C,D$ for the real Fourier transforms of the digit-zero and digit-one indicators at that frequency. The third transform is $-C-D$. The transform of the word has squared magnitude $3(C^2+CD+D^2)$. Hence
$$3C^2+(C+2D)^2\le 8(p+1)/3.$$

Each opposite pair contributes $2\cos(2\pi j/p)$ for a suitable $j$. The [Python driver](reflect.py) supplies its nearest integer after scaling by $L=256$. To certify this table put $P_0=2$, $P_1=x$, $P_{k+1}=xP_k-P_{k-1}$. The degree-$m$ polynomial $1+\sum_{k=1}^m P_k(x)$ has the $m$ distinct roots $2\cos(2\pi j/p)$ for $1\le j\le m$, by summing the nontrivial $p$th roots of unity. The driver locates all $m$ sign changes on disjoint open intervals $((2r-1)/512,(2r+1)/512)$, using integer arithmetic after clearing denominators. The descending order determines the index $j$.

Let $c,d$ be the resulting approximations to $LC,LD$. The contribution of the origin is exact. Thus $|c-LC|\le (b-1)/2$ and $|d-LD|\le b/2$. Put
$$a=\max(0,|c|-\lfloor b/2\rfloor),\qquad R=8(p+1)L^2/3-3a^2.$$
Necessarily $R\ge0$, and
$$|c+2d|\le \lceil\sqrt R\rceil+\lfloor3b/2\rfloor.$$
The last allowance dominates $(3b-1)/2$. The [C++ search](reflect.cpp) rejects a zero set if any $R<0$, then tests each assignment by adding two tables of partial sums. Integer binary search rounds square roots upward. For $p\le59$, partial sums have absolute value below $17{,}000$ and the squared bounds fit in signed 32-bit integers. All bit masks fit in 64 bits.

### Comparing complete profiles

Let $M_X(s)$ count equal-symbol comparisons at shift $s$. Ordinary reflection exchanges difference classes one and two by $j\mapsto -j-s$. Hence the pair equation is precisely $M_X(s)+M_Y(s)=2(h-1)$ for every nonzero shift. The search counts mismatches by taking the union of the changed bits of the first two symbol indicators. For each survivor it forms the vector
$$v_X(i)=M_X(g^i)-(h-1),\qquad 0\le i<m.$$
This covers all shifts modulo sign. The search stores both the lexicographically least rotation of $v_X$ and the least rotation of $-v_X$, tagged with their respective signs. A common vector of opposite tags is equivalent to a complementary pair after decimating the words independently. Equal vectors form a contiguous block after sorting, so any block containing both signs has two adjacent entries with different signs. This includes a word paired with a decimation of itself. The comparison uses complete vectors without hashing.

## Replay and controls

Run from this directory using Python 3.8+ and a C++17 compiler with GCC or Clang bit-count builtins.

```sh
c++ -O3 -std=c++17 reflect.cpp -o /tmp/ternary-reflect
python3 -IB reflect.py /tmp/ternary-reflect 41 53 59
```

The default arguments run 41 and 53. Length 59 needs more memory for sorting, with up to about 3 GiB of temporary vector storage during reallocation. At 41 the driver requires a positive control and checks the returned words by direct difference counts at every nonzero shift.

| Length | Zero sets | Rotation orbits | Assignments | After zero-set bound | After both bounds | Pair found |
|---:|---:|---:|---:|---:|---:|:---|
| 41 | 38,760 | 1,944 | 3,335,904 | 1,058,772 | 15,227 | Yes |
| 53 | 1,562,275 | 60,115 | 1,461,395,650 | 295,804,080 | 1,254,122 | No |
| 59 | 10,015,005 | 345,345 | 31,902,280,410 | 5,257,971,004 | 11,396,250 | No |

These local finite exclusions concern pairs in which **both** words have a nontrivial affine symmetry. No conclusion about unrestricted nonexistence or priority follows.

The [prime-ideal argument](prime.md) tests a symmetric first word against necessary conditions for **any** mate. At 53 its initial tests reject 424,327 first-word assignments. The [complete factorization and binary search](replay53.md) finish the wider search.

At 59 a [binary calculation](order29.md) rules out every common prime of residue degree 29. A concrete asymmetric word passes the spectral ceiling but its required mate fails a quadratic-form test. For two asymmetric words with real autocorrelations, [each denominator norm exceeds one billion](real-pair59.md). The [bounds on phase denominators and spectral quotients](height.md) apply to both lengths, even without a spectral ceiling. The [coefficient lattice calculation](height-lattice.md) raises the respective phase denominator bounds to 48,001 and 147,001. At 53, a [field-wide minimum](sharp53.md) improves the first bound to **2,965,351** and exhibits a word attaining it. At 59, the [three class coordinates](characters59.md) separate the [field and word minima](sharp59.md), with denominator norms **16,036,673** and **16,049,063** respectively.
