# One unequal opposed pair against two at period 59

At period 59, a ternary Legendre pair cannot have one row with exactly one unequal opposed pair about an ordinary reflection center and its mate with exactly two about its own center. The [same-color-edge enumeration](one-split-pair-two.md) settles the case in which both unequal pairs of the second row use the same two colors. The different-edge case has 55 signed stride choices. It gives 650,661,221 winding-compatible full anchors and 72 survivors of two necessary spectral inequalities. The second row alone exceeds its spectral ceiling in 70 of them. In the remaining two, the first row’s anchor exceeds the Fourier amplitude its mate permits. A separate literal check also excludes all 7,001,280 balanced fillings. [Full receipt with survivor masks](one-split-pair-mixed59.txt)

Together with the [arbitrary-mate reflection exclusion](replay59.md) and the [one-plus-one argument](one-split-pair.md), this proves that the total number of unequal opposed pairs about any two ordinary reflection centers is at least four. Equivalently, the sum of the two Hamming distances to those reflections is at least eight. The [period-53 search](one-split-pair-mixed.md) gives the same bound there. These are restrictions on two rows of an actual pair. Unrestricted existence remains open.

## The 54 general strides

The [winding identity and spectral inequalities](one-split-pair-mixed.md) apply without change at 59. In its normalization the first split has digit 1 at $+1$. In the second row the deficient color $B$ has a singleton at signed $j$ and the nonshared majority color $C$ has a singleton at signed $k$ and contains the center. The relation $j+2k=1\pmod{59}$ leaves all $k=1,\ldots,58$ except $1,20,30$. Outside the two splits, $B,C$ and the shared color each occupy nine of 27 opposed pairs. Write $A$ for the first row's unsplit majority block. The winding identity determines every coefficient of $A$ as an affine integer function of the double-row filling. We impose $A_0=A_1=0$ and binary coefficients at every other site.

For $k\ne-1$, split the 27 sites into parts of size 13 and 14. Each partial assignment with every color count at most nine appears once. These part sizes give 1,586,442 and 4,725,006 assignments. On a coordinate let $L,R$ be the two integer contributions, each biased by 64, with the constant included in $L$. The right value must equal $T=128-L$ at coordinates 0 and 1. Elsewhere $R\in\{T,T+1\}$. The [indexed search](one-split-pair-mixed59.inc) enforces both exact counts and the two fixed coordinates. At four more coordinates it groups left records by $e=T\bmod2$ and includes $\lfloor(R-32-e)/2\rfloor$ in each corresponding key. This takes the same value for $T$ and $T+1$, with no other right values in their bucket. At three additional coordinates, all eight combinations of optional target increments are looked up individually. Each actual right byte lies in $[38,90]$ because it sums at most 13 terms of magnitude at most 2. A left target outside $[32,94]$ admits neither allowed value. All fields fit their allotted bit widths without carry. The coordinate order affects only an intermediate bucket count.

For a bucket containing at least 96 records, up to eight further coordinates are tested using bitsets. A right value $v$ contributes its bit to the lists for permitted targets $v$ and $v-1$. Intersecting the lists implements the same two-value test independently at every chosen coordinate. The remaining records are each checked on every coordinate. Each accepted anchor enters the [original spectral and binary solver](one-split-pair-mixed.cpp). For the first signed stride $k=2$ the original index and the new index respectively retrieve 16,937,343,852 and 5,012,726,976 provisional records. Both count exactly 21,750,518 physical anchors and one spectral survivor. Both center choices fail. At period 17 all 13 signed strides agree with the direct Python enumeration.

## A direct construction for the last stride

For $k=-1$, one has $j=3$ and $k-j=-4$. Write $B_0,C_0,R_0$ for the full portions of the deficient, nonshared-majority and shared colors. Here $C_0$ includes zero, and the four omitted split positions are $H=\{\pm1,\pm3\}$. With $S_d=Z^d+Z^{-d}$, the winding identity reduces to
$$ A=S_2 C_0-R_0.$$
In fact $U_{-1}=-1$, $U_3=1+S_2$, $U_{-4}=-S_1-S_3$ and the augmentation shift is $-J$. The count constraint and disjointness of $B_0,C_0,R_0$ fix $B_0=J-C_0-R_0-S_1-S_3$.

The [direct enumerator](one-split-pair-mixed59-last.inc) picks nine opposed pairs for $C_0$ outside $\{\pm1,\pm2,\pm3\}$ and adds zero. The exclusion of $\pm2$ follows from $A_0=0$ and $0\notin R_0$. This gives $\binom{26}{9}=3,124,550$ choices. For every $C_0$, sites covered twice by its two translates through $\pm2$ must lie in $R_0$, sites covered zero times must lie outside $R_0$, and sites covered once are optional. Reject intersections of the compulsory sites with $C_0\cup H$, and any coverage of $0,\pm1$ where neither $R_0$ nor $A$ can occur. Choose the remaining opposed pairs in $R_0$ from the optional sites outside $C_0\cup H$ up to a total of nine. This produces every possible $R_0$ exactly once. Each placement uniquely determines $A$ and $B_0$.

For the rounded Fourier values $a,b,c$ of $A,B,C$, the common spectral tests imply $9\max(0,|c|-10)^2\le K$ and $9\max(0,|a-b|-20)^2\le2K$, where $K=8(59+1)4096^2$. The second follows by Cauchy from the second common inequality. The integral vector $A-B=S_2C_0+C_0+S_1+S_3-Z^3-J$ is independent of $R_0$. Summing its rounded cosine values retains the contribution of $J$ explicitly. When a frequency violates either inequality, all possible $R_0$ for that $C_0$ fail. Their number is counted exactly by a binomial coefficient. For the remaining choices, compute the original two tests and binary equations unaltered. The last stride gives 333,250,591 physical anchors, 44 spectral survivors and zero soluble centers. At 53 and 17 this construction independently reproduces the ordinary-index counts for the same stride, including 29,994,231 anchors and 31 spectral survivors at 53.

## Spectral exclusion of all 72 candidates

Use $X_r=\sum_i\omega^{x_i}\zeta^{ri}$ and define $Y_r$ analogously. At every nonprincipal frequency a genuine pair satisfies $|X_r|^2+|Y_r|^2=120$. Also $X_r+\overline{X_{-r}}=3A_r$ because the physical digit contribution plus its conjugate is $3\mathbf1_A-1$. Consequently every candidate must satisfy both $|Y_r|^2\le120$ and
$$
3|A_r|\le \sqrt{120-|Y_r|^2}+\sqrt{120-|Y_{-r}|^2}.
$$
The [rational checker](one-split-pair-mixed59.py) certifies a violation of the first inequality at a signed frequency for 70 candidates. For the remaining two, it certifies a violation of the second inequality at $r=5$ for $k=16$ (anchor mask 22579871337267360) and at $r=2$ for $k=57$ (anchor mask 198202548572733492).

To bound the Fourier coefficients, write each contribution to $Y_r$ as the $(3p)$-th root with exponent $3ri+p y_i$. The checker encloses $\pi$ by the alternating arctangent series in Machin’s identity and computes sine and cosine up to Taylor degree 24 on $[-\pi,\pi]$. The remainder is at most $4^{25}/25!$, and both derivatives have magnitude at most one so the error in the argument adds directly. The resulting integer grid at scale $2^{20}$ is certified within one unit per component. Subtracting $p$ units from each Cartesian component magnitude before squaring yields a lower bound on each scaled $|Y_r|^2$. Subtracting $h=20$ units from the magnitude of the real anchor sum gives a lower bound on the scaled $|A_r|$. Each square root on the right is bounded above by an integer square root plus one. The checker also verifies that a genuine period-11 pair, confirmed by direct differences, passes both Fourier tests.

## Literal check of the final candidates

The [Python verifier](one-split-pair-mixed59.py) binds each surviving triple of masks $(A,B,C)$ to its signed stride, composition, literal winding and spectral inequalities. For either center color it builds an explicit digit word on the first row. Each free opposed pair toggles between digits 1 and 2. The verifier evaluates the actual lag agreement counts for the baseline, every individual toggle, and every pair of toggles. An agreement compares two sites, so it is a polynomial of degree at most two in the independent zero-one toggle variables. All mixed second differences are verified to vanish modulo 4. The first differences and the required deviations from baseline are even. Dividing by two now gives a Boolean syndrome for every lag. A complete Gray traversal of the toggles checks every first-row assignment against this literal syndrome. Independently of the mod-4 test, each of the $72\cdot2\binom{18}{9}=7{,}001{,}280$ balanced physical fillings is checked against the exact lag agreements, stopping at its first mismatch. A full agreement match would also be checked by directed digit counts. In the period-17 positive control, the two center choices are given exact agreement targets from physical balanced fillings. The verifier recovers both planted fillings.

From this directory the full replay and controls are

```sh
python3 -IB one-split-pair-mixed59.py --build /tmp/mixed59
/tmp/mixed59 59 1 57 --words > /tmp/mixed59-raw
/tmp/mixed59 59 --last-direct --words >> /tmp/mixed59-raw
python3 -IB one-split-pair-mixed59.py --receipt /tmp/mixed59-raw --fourier --words
/tmp/mixed59 17 1 16 --words > /tmp/mixed17-raw
python3 -IB one-split-pair-mixed59.py --period 17 --receipt /tmp/mixed17-raw --words --positive-control
/tmp/mixed59 53 --last-direct > /tmp/mixed53-last
python3 -IB one-split-pair-mixed59.py --period 53 --range 52 52 --receipt /tmp/mixed53-last --control one-split-pair-mixed53.txt
```

A numeric receipt row gives $p,k$, the two part sizes, provisional bucket hits, physical anchors, spectral survivors, soluble centers, binary assignments, balanced assignments and exact completions. The `last` row gives $p$, the number of $C_0$ choices and the same six physical-stage counts. Each `candidate` line precedes its geometry's totals and gives $p,k,A,B,C$ with position $i$ in bit $i$. The verifier requires every signed stride exactly once and checks the complete survivor count per stride. Coordinate ordering or candidate iteration order can vary across builds.
