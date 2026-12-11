# One unequal opposed pair against two different color edges

At length **53**, a ternary Legendre pair cannot have one row with exactly one unequal opposed pair about an ordinary reflection center and the other with exactly two about its own ordinary reflection center. The [same-edge case](one-split-pair-two.md) handles a color missing from both unequal pairs in the second row. This search treats the other case, in which each of its three colors participates. The 49 signed stride choices give 69,631,296 double rows compatible with a binary single-row anchor and opposite exact winding. Sixty-four pass the two spectral inequalities below. Neither choice of first-row center color in any of these 64 admits even the binary autocorrelation equation. [Per-stride counts](one-split-pair-mixed53.txt) · [Exact search](one-split-pair-mixed.cpp)

## Recovering the first anchor

Put $p=3h-1$, $m=(p-1)/2$, $n=(h-2)/2$. Translate the two reflection centers independently to zero. In the double row the color shared between the two unequal pairs occurs twice on them, and each of the other colors occurs once. All other positions except zero occur in full opposed pairs. Thus the shared color is a majority color. The deficient color $B$ occurs once on the two splits, and the other nonshared color $C$ contains the center and is a majority color. Use a cyclic relabeling of the double row, and simultaneous conjugation if necessary, to label $B,C$ by 0 and 1. In the single row rotate its unsplit majority $A$ to digit 0 and use common positional decimation to put its unique split digit 1 at $+1$. These operations preserve existence. No independent dilation of either row is used.

Let $j$ be the signed site of $B$ on the split and $k$ the signed site of $C$ on the other split, so $j\notin\{0,k,-k\}$, $k\ne0$. Write $B=B_0+Z^j$, $C=C_0+Z^k$. Here $B_0,C_0$ are symmetric and $C_0$ contains 0. With $P_d=Z^d-Z^{-d}$, the [net color flows](one-split-pair.md) require
$$A P_1=-B_0P_k+C_0P_j-P_{k-j}.$$
Indeed the winding of the double row is $B^*C-BC^*$. Its negative must equal the single-row winding $A P_1$. Differentiating at 1 modulo $p$ gives $h=-(h-1)k+hj$, or $j+2k=1$. This determines $j$ for every $k$. Removing $k=0$, $j=0$, $j=k$ and $j=-k$ leaves $p-4$ distinct signed choices.

For $-m\le d\le m$ put $U_d=P_d/P_1$, the Laurent polynomial $Z^{d-1}+Z^{d-3}+\cdots+Z^{1-d}$ for $d>0$, extended by $U_0=0$, $U_{-d}=-U_d$. Represent $j,k$ and $l=k-j$ independently in $[-m,m]$. Since $P_1$ has no primitive zero,
$$A=-B_0 U_k+C_0 U_j-U_l+\alpha J,\qquad
\alpha p=h+(h-2)k-(h-1)j+l.$$
Thus the entire integer vector $A$ is determined by the second row. There are $m-2=3n$ full opposed pairs outside the two splits; exactly $n$ are assigned to each color. Put a fixed 1 at the center of $C_0$. An assignment contributes additively to the formula for $A$. Accept it precisely when $A(0)=A(1)=0$ in coefficient notation and every remaining coefficient is either zero or one. Symmetry and the prescribed augmentation already guarantee the required size and the missing coefficient at $-1$.

The implementation splits the $3n$ sites into two parts. It generates every three-color assignment on each part with no local count exceeding $n$. Its lookup key fixes the two required remaining color counts and the exact two anchor coordinates 0 and 1. Up to four additional coordinates are included by probing both possible target bits at each. A floating-point calculation only orders these optional coordinates, and each choice has the same coverage. Every provisional match is checked on **all** coordinates using packed integer addition. The two partial sums carry a bias of 64 in every byte. Each assignment changes a coefficient by at most 2 per site. The supported halves have at most 14 sites and $|\alpha|\le h$ from the displayed formula, so the combined field stays strictly between 0 and 256. The byte condition tests precisely for 128 or 129. Each pair of matching halves represents one second row for its signed stride.

## Certified power and binary tests

At a nonprincipal frequency let $b,c$ be the real parts of the transforms of $B,C$. The physical row is $Y=(1-\omega^2)B+(\omega-\omega^2)C$. Its powers at $r$ and $-r$ sum to $6(|B|^2+|C|^2+\operatorname{Re}(B\overline C))$. Both powers in a genuine pair are at most $2(p+1)$. Dropping the nonnegative corresponding form in the imaginary parts yields
$$3[(2b+c)^2+3c^2]\le8(p+1).$$
Let $a$ be the real transform of the single-row zero-color anchor. For any independently selected color in either row, summing the physical Fourier transform at $r$ and its opposite conjugate gives three times the selected class transform after a cyclic alphabet rotation. Squaring and applying the triangle and Cauchy inequalities, then summing over the two rows, gives $9(a^2+b^2)\le8(p+1)$. The two tests use $4096\cos(2\pi d/p)$ rounded to nearest integers; all roundings are certified by interval arithmetic. After scaling, the errors in $b,c,a$ are at most $(h-1)/2,h/2,h/2$. The checker subtracts outward error bounds before squaring. [Grid and control checker](one-split-pair-mixed-check.py)

For a fixed surviving $Y,A$, the single-row secondary color is determined on its split. The center may have either of the two nonanchor colors, and each free opposed pair has a binary choice. As in the [same-edge proof](one-split-pair-two.md), adding a full secondary pair $V=Z^d+Z^{-d}$ changes the reduced physical power by $V^2+(A+Z+Z^{-1})V$. The lagwise right side comes from the baseline total agreement count divided by 2 minus $h-1$, modulo 2. The winds already cancel. Gaussian elimination therefore covers every putative first row. Any soluble system is enumerated over its entire nullspace, followed by composition and full integer directed-correlation checks through the agreements and opposite windings.

At periods 11 and 17 an independent Python control enumerates every double filling and every first anchor, compares their literal windings and tries every remaining binary filling. All stage counts agree with the split search. A separate planted control selects a specific balanced filling for each surviving center choice, uses its exact agreement profile as the target, and requires the solver to recover that filling. The independent literal checker confirms 18 exact recoveries at length 11 and 24 at length 17. For the length-53 production run the checker verifies the full signed stride set and the half-assignment counts. The arbitrary nonreal length-53 pair question remains open.

```sh
c++ -O3 -std=c++17 one-split-pair-mixed.cpp -o /tmp/mixed-splits
/tmp/mixed-splits 11 > /tmp/mixed11
python3 -IB one-split-pair-mixed-check.py --period 11 --receipt /tmp/mixed11 --literal
/tmp/mixed-splits 17 > /tmp/mixed17
python3 -IB one-split-pair-mixed-check.py --period 17 --receipt /tmp/mixed17 --literal
/tmp/mixed-splits 17 --planted > /tmp/mixed17p
python3 -IB one-split-pair-mixed-check.py --period 17 --receipt /tmp/mixed17p --literal --planted
/tmp/mixed-splits 53 > /tmp/mixed53
cmp /tmp/mixed53 one-split-pair-mixed53.txt
python3 -IB one-split-pair-mixed-check.py --period 53 --receipt /tmp/mixed53
python -B one-split-pair-mixed-check.py --grid
```

The final grid command uses python-flint. The executable also accepts inclusive signed $k$ bounds, and `--words` prints each spectral survivor before elimination in addition to the standard stage counts.
