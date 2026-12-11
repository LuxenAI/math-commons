# Reduced energies in proper binary subfields at length 53

<!-- digest -->
Every balanced real word at length 53 has absolute binary energy trace zero. Its energy lies in a proper subfield of the real residue field exactly when the thirteenth Frobenius power fixes it. The two elements of degree two are impossible. The catalog below searches every word with an asymmetric 17-set satisfying this condition, including reduced energies zero and one. An unrestricted real word can still have degree 26. A catalog hit needs its own integer mate test.
<!-- /digest -->

## The trace removes the degree-two case

Write the three position sets as $E,F,G$ of sizes $17,18,18$. For sets $U,V$, let $C_{UV}(s)=|U\cap(V+s)|$. Real periodic autocorrelation is equivalent to $C_{EF}(s)=C_{FE}(s)=C_{EF}(-s)$ at every shift. The three forward-minus-backward color transition counts all agree by conservation at each color. The imaginary part vanishes exactly when their common value is zero. [Common-phase calculation](prime.md#a-common-phase-for-the-three-digit-classes)

The real cyclotomic field has residue field $K=\mathbb F_{2^{26}}$ at 2. Indeed $2^{26}=-1\bmod53$, and $2^4=16\ne1\bmod53$, so the order of 2 is 52. Write $\zeta$ for a primitive 53rd root in characteristic two. A symmetric cyclic lift of the reduced energy has coefficients

$$
 q_s=C_{EE}(s)+C_{EF}(s)+C_{FF}(s)\pmod 2,\qquad Q=q(\zeta).
$$

Each $\zeta^s+\zeta^{-s}$, $1\le s\le26$, has absolute trace one in $K$. Its 26 conjugates sum all 52 nontrivial powers of $\zeta$, whose sum in characteristic two is one. The constant term has trace zero since 26 is even. Integer reality permits halving the *integer* sum of the cross counts. Disjointness gives $C_{EF}(0)=0$, hence

$$
 \operatorname{Tr}_{K/\mathbb F_2}(Q)
 =\binom{17}{2}+\frac{17\cdot18}{2}+\binom{18}{2}
 =442=0\pmod2 .
$$

The proper subfields of $K$ are $\mathbb F_2,\mathbb F_4,\mathbb F_{2^{13}}$. An element of $\mathbb F_4\setminus\mathbb F_2$ has trace one in $\mathbb F_4$, and its trace in $K$ is still one because $[K:\mathbb F_4]=13$. Consequently a balanced real word has reduced energy in a proper subfield exactly when $Q\in\mathbb F_{2^{13}}$. This holds for every $E$ and does not require a mate.

## Word coverage and output

The catalog specializes the [fixed-mask solver](affine53_binary.cpp). At $\zeta$, $E\ne0$ since $\Phi_{53}$ is irreducible over $\mathbb F_2$ and $E$ is neither empty nor full. If the cross-correlation is real, $t=F/E$ is fixed by inversion at $\zeta$. Take its unique symmetric cyclic polynomial lift $R$ of even augmentation. The 26 free bits specify $r_i$ at $\pm i$, $i=1,\ldots,26$, and $r_0=0$. Then $F=ER$ in the entire binary cyclic ring, since both sides agree at $\zeta$ and have augmentation zero. Exchanging $F,G$ adds one to every $r_i$ for $i>0$, so fixing $r_{26}=0$ covers the unordered pair once.

For each $E$, disjointness supplies 17 homogeneous equations on the remaining 25 bits. The energy at $\zeta$ is

$$
 A(1+t+t^2),\qquad A=E\bar E .
$$

In characteristic two its coefficients are affine-linear in the bits of $R$. The thirteenth power of Frobenius acts by $k\mapsto2^{13}k=-23k\bmod53$, equivalent to multiplication by 23 on a symmetric lift. Equating the 13 disjoint pairs of coefficients imposes subfield membership. Equality at $\zeta$ gives equality in the cyclic ring here because subtracting a permutation of the coefficients has even augmentation. The solver enumerates every affine solution and checks weight 18 and all 26 integer cross-correlation equalities. In particular it retains $Q=0$. The unique odd-augmentation lift of zero is the full mask $2^{53}-1$. The lift of field element one is the mask 1.

The redundant control also solves $\sigma_{23} Q+Q=1$ at $\zeta$, a necessary condition for $Q\in\mathbb F_4\setminus\mathbb F_2$. The right side of this equality lifts to $1+J$ in the even-augmentation component, with $J$ the full mask. Each of the two nontrivial $\mathbb F_4$ masks has coefficient one at zero and on exactly the squares or the nonsquares. Multiplication by four modulo sign has these two 13-element orbits of pairs. Checking the two masks enforces all 24 within-orbit equalities for $\sigma_4 Q=Q$. The trace proof justifies omitting the second branch in production.

The [orbit generator](affine53_orbits.cpp) centers $E$ at its centroid and tests each dilation orbit once. Its multiplicative stabilizer is cyclic and contains $-1$ exactly when its order is even, precisely the reflected case for a centered $E$. A real word with a reflected $E$ has $F$ reflected about the same center. After centering, $\bar E=E\ne0$ over the complex numbers, whence $\bar F=F$ and inversion fixes its indicator. The production search skips these $E$. For a retained $E$, it prints a row per balanced real choice modulo exchange of the two 18-sets, keeping separate $F$ masks when a further position symmetry of $E$ permutes them.

Each stdout row has the form `word E F phase LABEL Q MASK`. Both word masks are decimal, with bit $j$ denoting position $j$, and the smaller of $F,G$ as unsigned masks is emitted. LABEL describes the **reduced energy**. It is `zero`, `one`, or `f8192` for exact degree 13. The redundant control recognizes `f4`. MASK is the odd-augmentation cyclic lift of $Q$.

## Replay

From the directory containing this file:

```sh
c++ -std=c++17 -O3 -Wall -Wextra real53_subfield.cpp -o /tmp/real53-subfield
/tmp/real53-subfield --selftest
/tmp/real53-subfield --pilot 100000 53
/tmp/real53-subfield --scan --cut 16 --range 0:20 --slice 0/2
```

The self-test enumerates all reflected balanced partitions on three fixed (E) masks directly over the integers. It agrees with both linear-system modes on 1 zero, 1 one, 0 degree-two, and 269 degree-thirteen outputs. Two synthetic degree-two masks exercise the positive membership test. Two asymmetric binary controls have one linear solution in the first branch apiece, and neither passes integer reality. On the sample shard above both the catalog and the [pinned legacy generator](https://github.com/LuxenAI/math-commons/blob/cb168eb75521b1b75584993ddbaa9e7fae3a7b04/v2/research/targets/ternary-legendre/extension/affine53_orbits.cpp) visited 1,882 suffix joins, 1,698 representatives and 88,296 centered masks, with unsigned sum hash 735001036497203763 and xor hash 3595082877813027119. The unchanged legacy solve mode yielded 98 linear completions, 20 balanced, zero integer-real on this sample.

For a production shard use, for example, `--scan --cut 16 --slice 0/8 --checkpoint shard0.ck --details`. Its `--range` is half open and its `--slice` selects congruence classes of cut IDs. Use all residues for the specified denominator to cover every cut. With a checkpoint path the [shared journal](real53_catalog.hpp) appends one checksummed frame per completed cut, flushes it to disk, and then emits its word rows. After interruption rerun with the same options, redirecting stdout with `>`: the driver replays every committed word in order and resumes at the first unfinished selected cut. It discards an incomplete final frame and rejects corrupt completed frames or a different scan signature. Pin the source or executable hash for a long-running run. A fault-injection control journaled two actual reflected words of reduced energies zero and one, truncated the two-cut journal at all 238 byte boundaries after its header, and resumed from every truncation. It recovered the two original stdout rows and identical journal bytes every time. Corrupting a complete checksum or changing the cut depth caused rejection. The full coverage counters and integer mate checks belong with the production receipt.
