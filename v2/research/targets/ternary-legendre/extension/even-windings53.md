# Testing all even windings at length 53

A possible ternary Legendre partner forces every nonprincipal Fourier power of a word to be at most 108. If the signed winding of the word is even at every lag, its full set of possible partners has the same property. The [enumerator](even-windings53.cpp) imposes both conditions without restricting the number of nonreal lags. **No such pair exists at period 53.** Any pair must have at least two common lags up to sign with odd winding. The existence question with odd windings remains open.

## Full scan

The [audit](even-windings53-result.json) covers every one of the 8,799 cuts, with the reflected case handled by the separate proof below. Of 11,723,040,660 asymmetric deficient sets up to affine equivalence, 7,476,286,930 passed the first screen. The algorithm tested 3,835,474,869,248 disjoint binary assignments, of which 1,011,063,096,333 were balanced. There were 1,227,329,882,351 paired-frequency probes.

The integer filter certified 280,139 passing records and retained 14 boundary cases. Exact interval refinement accepted five more. The 280,144 passing words include 72 real rows, 31 with a single nonreal lag up to sign and 253 with two. The signed join returned zero complementary profiles, including all relative dilations and self-comparisons. No passing asymmetric word had a primitive zero in characteristic two.

A [separate C++ check](even-windings53-join.cpp) keeps even the nine rejected boundary records. It reconstructs the digits, counts differences at all 52 directed lags and orders coordinates by numeric strides, independently of the logarithmic ordering below. It also relaxes the problem to matching $(M,|D|)$ against $(34-M,|D|)$, discarding the sign at each lag independently. A true match must survive this relaxation. All 280,153 relaxed profiles were distinct up to dilation and there were zero complementary endpoints. The period-11 positive control recovers a known pair under every relative dilation. [Replay the full archive](catalog-bundle.md#verify-the-deposited-run) to check cut coverage and both joins.

For representatives $s=1,\ldots,26$, summing the two directions of $E,F$ transitions counts all $17\cdot18$ pairs exactly once. This is even, and modulo two this sum is $\sum_sD(s)$. Hence a nonempty odd support contains at least two lags. Also $M(s)\equiv1-D(s)\pmod 2$, so these are exactly the lags with even agreement count. A mate has the opposite winding and the same odd support.

## Consequences over the four-element field

By the primitive-zero implication below, both phase polynomials of a pair are units modulo $Z^{53}-1$. Their principal values are nonzero by the prescribed color counts. In characteristic two the pair equation becomes $XX^\dagger=YY^\dagger$, so $U=Y/X$ obeys $UU^\dagger=1$. The [weight-13 witness and fifth-power classification](binary-unitary-53-quartic.md) give an explicit family of candidate quotients.

In fact, **no difference $Y-\lambda Z^aX$ can vanish at a primitive root**, for any shift $a$ or nonzero phase $\lambda$ in the four-element field. Otherwise $V=U/(\lambda Z^a)$ is unitary and equals 1 on a primitive factor. The involution exchanges the two primitive factors, so $V^\dagger=1/V$ forces value 1 on the other factor too. The difference must then equal $cJ$ for some scalar $c$. If $c\ne0$, one of the three symbols occurring in $\lambda Z^aX$ becomes zero in $Y$, impossible. If $c=0$, the rows are affine copies, already [excluded](affine53-words.md). Thus this difference has circulant rank 52 or 53 according as its principal value vanishes or not. The proof also applies after any transformation preserving the pair equations. It uses the exchange of primitive factors at 53 and makes no such inference at 59.

## Exact reduction

Normalize the color classes to $|E|=17$, $|F|=|G|=18$. Write $M(s)$ for the number of agreements and $D(s)$ for the number of $E\to F$ transitions less the number of $F\to E$ transitions. Conservation of each color shows that counts of the three possible digit differences are
$M(s),(53-M(s)+3D(s))/2,(53-M(s)-3D(s))/2$. For a pair at each nonzero lag their combined counts must be $(34,36,36)$. Equivalently, the agreements sum to 34 and the signed windings sum to zero. See the [winding identity](skew-lags.md).

Reducing the winding equation modulo two gives $E\bar F=F\bar E$ in the 53-site binary group ring, where the bar inverts the site. The 17-set $E$ is invertible because it has odd augmentation and the nonprincipal factor $\Phi_{53}$ is irreducible over $\mathbb F_2$. Thus $F/E$ is symmetric, of augmentation zero. Exchanging $F,G$ changes this quotient by $J+1$, with $J$ the all-ones polynomial. Fix its coefficient at 26 to zero. The other 25 opposite-pair coefficients form the input of the [binary disjointness kernel](real53_all.md#fixing-the-17-element-class). Its independent output directions give every $F$ disjoint from $E$ in this gauge once. The scan uses its actual dimension and checks $|F|=18$. In particular it includes both parities of the spectral norm and imposes no integer reality condition.

Every translation orbit of $E$ has a unique representative of centroid zero. Dilations act on these representatives. A reflected $E$ forces $F=E(F/E)$ and $G$ to have the same center, since $F/E$ is invariant under inversion. The [ordinary-reflection exclusion with arbitrary mate](replay53.md) addresses every such word. The production scan therefore treats 11,723,040,660 asymmetric $E$ orbits and skips 60,115 reflected orbits. Each asymmetric orbit has trivial stabilizer. These counts and the common 8,799 cuts have a separate [orbit audit](real53-coverage.md).

This also covers words whose ternary phase polynomial has a primitive 53rd root zero over characteristic two. In the ring $\mathbb F_4[Z]/(Z^{53}-1)$ the two primitive factors correspond to the two cosets of $\langle4\rangle$ in the units modulo 53. For $X^\dagger$ apply $Z\mapsto Z^{-1}$ and square the coefficients. At a primitive root $z$, $X^\dagger(z^2)=X(z^{-1})^2$. Inversion preserves each coset because $-1=4^{13}\bmod53$, while multiplication by two exchanges them. A zero of $X$ on one coset therefore gives zeros of $XX^\dagger$ on both. Its principal value is 1, so $XX^\dagger=J$ by squarefreeness. At each lag the coefficient of $\omega$ in the basis $1,\omega$ is the difference between the two unequal-transition counts, which is $3D(s)$ reduced modulo two. Thus all windings are even.

There is an exact converse test on these rows. Put $M(s)=17+2b_s$, $D(s)=2d_s$. The constant component of $XX^\dagger(s)$ modulo two is $M(s)-(53-M(s)-3D(s))/2\equiv1+b_s-d_s$. Its value is 1 at the origin. Consequently $X$ has a primitive zero if and only if $b_s\equiv d_s\pmod2$ at every nonzero undirected lag: $XX^\dagger=J$ forces its product to vanish on both factors, so at least one primitive factor divides $X$. The audit also checks independently the binary convolution of $E$ with the quadratic residues. Their period at a primitive root squares to the nonresidue period and the two sum to 1. Thus their values are $\omega,\omega^2$ in characteristic two. At a primitive root $X=F+\omega E$. Vanishing at either factor is therefore equivalent to the product of $E$ and the quadratic-residue sum being $F$ or $G$ in the binary cyclic ring; the matched sides have the same even augmentation. Both tests must agree on each accepted word, and the audit reports `primitive_zero_PSD_passes`.

## Two disks per frequency

Fix $\zeta=e^{2\pi i/53}$ and $\omega=e^{2\pi i/3}$. At $k\ne0$ write $e,f,g$ for the transforms of the three indicators; $e+f+g=0$. The transform of the ternary word is
$$e+\omega f+\omega^2g=(\omega-\omega^2)(f-\omega e).$$
The two powers of a word and its mate sum to 108 at *each* nonprincipal frequency, since their combined autocorrelation is 106 at zero and $-2$ elsewhere. For a single word the necessary upper bound, at both $k$ and $-k$, becomes
$$|f-\omega e|\le6,\qquad |f-\omega^2e|\le 6.$$
The distance between the two disk centers is $\sqrt3|e|$, so an $E$ with separation above 12 anywhere can be discarded before forming its binary kernel. The remaining 26 frequency pairs are examined in order of decreasing center separation. This order only affects speed.

The integer scale is $S=2^{24}$. Express all terms as signed 159th roots. Round each real and imaginary component after scaling to its nearest integer. The [checker](even-windings53.py) certifies the 160 stored coefficients by rational interval arithmetic using Machin's formula for $\pi$ and alternating Taylor sums on $[0,\pi/2]$. Signed reflection supplies the other roots. A disk norm involves $17+18=35$ unit terms, giving Euclidean error at most $35/\sqrt2<25$. The center-separation screen involves 34 terms and obeys the same bound. A squared integer norm greater than $(6S+25)^2$ therefore certifies rejection. If every squared norm is at most $(6S-25)^2$, the row is certified within the ceiling. The correspondingly outward-rounded $12S+25$ is used for separation. The two unsigned component lanes are summed separately inside one 64-bit integer. Even $35\cdot2S<2^{31}$, so no lane carries or signed component overflow can occur; the two squared norms fit signed 64-bit integers.

Rows between the two thresholds remain in the journal. The independent Python check starts from the original 53 ternary digits and all 52 nonprincipal transforms. It doubles precision as needed with exact rational enclosures. Equality to 108 is impossible. An automorphism fixing $\omega$ can send $\zeta$ to any nonprincipal power and carries the power to its corresponding conjugate. Equality would make all 52 powers equal 108, whereas their sum is $53^2-1=2808$. Thus every boundary row is decidable.

## Signed profile join and coverage

The [auditor](even-windings53.py) recomputes every emitted winding from the actual digits. It verifies the gauge of the 18-set, asymmetric necklace representative, assigned cut, certainty of all claimed passes, and weights. Production rows have the form `word E F h settled` where $h$ counts nonzero undirected windings and `settled` is 1 for a certified pass, 0 for a boundary requiring refinement. Both integer masks suffice to reconstruct all signs. A profile uses the two-byte token $(M(s),D(s)+17)$ at each of the 26 oriented representatives $s=2^j\bmod53$, $0\le j<26$. For canonicalization extend the list by the opposite 26 directions, then take the least 26-token window among the 52 cyclic starts. This implements every common unit dilation. An independent global color exchange only negates every winding, which already occurs under $s\mapsto-s$. Independent changes of sign at individual lags would give a different test.

The candidate dual profile is $(34-M(s),-D(s))$. The auditor compares exact byte keys. It permits a word to match a decimation of itself. Every distinct complementary profile pair returned has a recovered multiplier, two ternary digit strings and a direct check of all three difference counts at every nonzero lag. A separate positive period-11 control exercises global color conjugation and every unit dilation. Changing one independent skew sign in an actual period-53 test word changes its canonical key.

The journal checker verifies the checksum over each committed frame, stdout, ordered cuts, disjoint declared ranges and cumulative counters. It checks the number of reflected and order-four sets against independently generated necklace counts for every cut. The eight historical shard totals and hashes must match exactly in complete mode. An optional directory of historical real or single-skew journals adds a cut-by-cut comparison of all six orbit counters and hashes and the **exact sets** of old words that pass the new PSD bound. A partial result reports only authenticated committed rows. The exhaustive pair conclusion also uses the cited reflection certificate.

## Replay and cost

Build in this directory. The four uniform sampled batches each use 500,000 random 17-sets, with seeds 53002 through 53005; the separate reflected pilot used 256 sets and seed 53003.

```sh
c++ -std=c++17 -O3 -Wall -Wextra even-windings53.cpp -o "$D/even-master"
python3 -IB even-windings53.py --selftest "$D/even-master"
"$D/even-master" --pilot 500000 53002 --show > "$D/pilot.rows"
python3 -IB even-windings53.py --match "$D/pilot.rows"
```

Of 1,999,995 asymmetric inputs, 1,275,583 passed the fixed-class screen, sending 172,498,763 balanced candidates into 209,374,794 paired-frequency probes. There were 53 certified passing words and no boundary rows. The reflected pilot returned 4,557 certified passes, all with real autocorrelation. Each asymmetric $E$ orbit has the same size, so uniform-mask sampling estimates about 311,000 asymmetric rows for the full run. This implies approximately 13 MB of text per catalog copy at the pilot's row size. The four measured half-million batches used 0.87–0.91 seconds of process CPU each, or 2.17–2.28 seconds elapsed per batch on the loaded host. Linear extrapolation gives 5.7–5.9 CPU hours for fixed-class filtering, before orbit generation, checkpointing and final independent verification. These rates and expected counts are estimates. Rare masks can give multiple rows.

For an independent positive arithmetic control, the 35-site literal-coordinate kernel and the full digit Fourier checker recover exactly one passing orientation, up to $F,G$ exchange, at each of four sampled $E$ masks. These examples have 6, 8 or 11 nonreal lags. A consecutive 17-site arc fails the center-separation test. Production cut 7044 contained 2,053,711 representatives, including 9 reflected sets, 1,360,850 fixed-class passes and 56 certified candidate rows. The direct recheck recovered all 56, with no complementary profiles internal to that cut.

For production, run one instance per chosen slice, with $i$ taking each integer 0 through 7 once. Redirect stdout with `>` on resume: the journal replays all committed rows.

```sh
"$D/even-master" --scan --slice "$i/8" --checkpoint "$D/even-$i.journal" --details \
  > "$D/even-$i.words" 2> "$D/even-$i.log"
python3 -IB even-windings53.py --audit "$D" --partial
python3 -IB even-windings53.py --audit "$D" --reference "$PRIOR_CATALOGS"
```

Use the final audit command without `--reference` when the earlier real or skew journals are unavailable. The embedded historical orbit receipt is checked in either case. A new full run can independently reproduce the included production source and the bounded controls.
