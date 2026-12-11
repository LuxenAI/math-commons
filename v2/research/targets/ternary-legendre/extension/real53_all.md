# Enumerating all asymmetric balanced words with real autocorrelation at 53

<!-- digest -->
The [enumerator](real53_all.cpp) lists every length-53 ternary word of counts $(17,18,18)$ that has real periodic autocorrelation and lacks a reflection center, up to an affine change of positions and a permutation of colors. A checked cut produced 20 words from 538,041 orbits of the 17-element color class. A ten-million-mask pilot projects roughly 223,000 records and about seven single-worker hours for the fixed-class tests. The pilot leaves the total and the existence of a real complementary pair undecided.
<!-- /digest -->

## Fixing the 17-element class

Write $E,F,G$ for the three indicator polynomials and put $J=1+Z+\cdots+Z^{52}$. The classes have sizes 17, 18 and 18, respectively. The exact reality condition is
$$
E(Z)F(Z^{-1})=E(Z^{-1})F(Z)\pmod{Z^{53}-1}
$$
over the integers. At each shift the directed transition counts between colors have equal incoming and outgoing totals at every color. The three cyclically oriented edge imbalances are therefore identical. The difference between the two nonzero ternary difference counts is three times any one of these imbalances. Testing the displayed equation checks reality at all shifts.

Over $\mathbb F_2$, the cyclic ring is $\mathbb F_2\times\mathbb F_{2^{52}}$, since 2 has order 52 modulo 53. The 17-set $E$ has odd augmentation and its proper nonempty indicator cannot be a multiple of $\Phi_{53}$. Thus it is invertible. Dividing the reality identity shows that $T=F/E$ is fixed by inversion. Its augmentation is zero because $|F|$ is even. These two conditions give
$$
T=\sum_{j=1}^{26}t_j(Z^j+Z^{-j}).
$$
Replacing $F$ by $G=J+E+F$ adds $1+J$ to $T$ and toggles all 26 coefficients. Set $t_{26}=0$ to take exactly one representative of each exchange. This parametrization [also appears in the affine-copy filter](affine53-words.md#the-binary-system-for-one-17-set). The present enumeration imposes only disjointness, balance and exact reality for the individual word.

For $j=1,\ldots,25$ form the 53-bit column $v_j=E(Z)(Z^j+Z^{-j})$. These columns are independent because $E$ is invertible. Reduce them by XOR, pivoting on coordinates in $E$ while retaining the **entire column**. Each independent reduction to zero on $E$ supplies one complete digit mask for the kernel. The resulting directions are independent and span all $F$ disjoint from $E$. On the 17 restricted coordinates each column has even weight: $|E\cap(E+j)|=|E\cap(E-j)|$. Hence the restricted rank is at most 16 and the kernel dimension is at least 9. The enumerator uses its actual dimension, including exceptional masks with more than 512 possible $F$.

The kernel traversal splits off six low Gray-code bits. For each block of 64 masks it retains weight 18, then filters on the first five exact lag comparisons. Each comparison is
$$
 |F\cap((E+s)\setminus(E-s))|=|F\cap((E-s)\setminus(E+s))|.
$$
Disjointness allows either test mask to exclude $E$. The survivors are checked at the other 21 lags up to sign. Only fully verified masks are emitted.

If $E$ has a reflection center, the binary formula $F=ET$ shows that every possible $F$ and its complement $G$ have the same center. Conversely a reflection of the word must preserve $E$. The test for the reflection $x\mapsto c-x$ uses $17c=2\sum_{x\in E}x\bmod53$ and compares the reflected mask directly. During an orbit scan the result must also agree with the parity of the position stabilizer order. Every accepted $E$ has trivial affine stabilizer by the [orbit classification](affine53-words.md#counting-and-generating-every-size-17-class). There is consequently no residual multiplier duplication of the two 18-element classes.

## Matching two catalogs of words

The [integer matcher](real53_mates.py) accepts masks for $E,F$ and derives the third class by complementation. At every nonzero lag up to sign it recomputes all three directed difference counts. For a real word the two nonzero difference counts agree, so equality counts $M_X,M_Y$ determine the full Legendre condition. Exactly $M_X(s)+M_Y(s)=34$ is required. Translation and relabeling do not change $M$. Multiplication by 2 generates all relative positional multipliers modulo sign. In the lag order $1,2,2^2,\ldots,2^{25}$ these are all 26 cyclic rotations. The matcher indexes complete agreement profiles by their least rotation and looks for the complement $34-M_X$. Every alignment it reports is rechecked on the two digit lists at all 52 nonzero lags. If either component of an exact pair is real, the other is real because their sum at each lag is the real number $-2$.

Run `python3 -IB real53_mates.py --selftest` for positive and corrupted controls, or supply word files to compare their contents. Results on a partial catalog apply only to its supplied words. The [spectral checker](real53-power.md) ranks individual words and the [integer distance search](real53-distance.md) measures how close two profiles can come. For an exhaustive negative the [joint coverage checker](real53-coverage.md) must also pass in complete mode. Reflection-symmetric words are covered by a [separate exclusion against arbitrary mates](replay53.md).

## Replay and coverage

Compile in this directory with a POSIX C++17 compiler. The [orbit generator](affine53_orbits.cpp) and [catalog journal](real53_catalog.hpp) are shared with other length-53 enumerators. The journal stores all emitted records and the cumulative counters in checksummed per-cut frames. Resumption replays the saved records to standard output. Redirect with `>` on every invocation, including a restart, to produce one complete file per shard.

~~~sh
D=$(mktemp -d)
c++ -O3 -std=c++17 -Wall -Wextra real53_all.cpp -o "$D/real53_all"
"$D/real53_all" --selftest
"$D/real53_all" --mask 379338089137430 --show
"$D/real53_all" --scan --range 4782:4783 --checkpoint "$D/control.journal" > "$D/control.words"
~~~

For a new complete run, keep the same binary, cut depth and shard count on resumption. Each output line is `word E F` with unsigned decimal masks and position 0 in the least significant bit. The third color mask is the complement of their union on 53 bits.

~~~sh
pids=""
for j in 0 1 2 3 4 5 6 7; do
  "$D/real53_all" --scan --slice "$j/8" --checkpoint "$D/real-$j.journal" --details \
    > "$D/real-$j.words" 2> "$D/real-$j.log" &
  pids="$pids $!"
done
failed=0
for pid in $pids; do wait "$pid" || failed=1; done
test "$failed" -eq 0
~~~

Check the exit status of every worker and require a final `complete` line in every log. The 8,799 default-depth cut IDs must be covered once by the eight residue slices. Across the shards require 11,723,100,775 representatives and inputs, 609,599,676,595 centered sets, and 60,115 skipped reflection orbits. This leaves 11,723,040,660 asymmetric input orbits. The [earlier complete orbit receipt](affine53-word-receipt.json) fixes three further coverage controls: 29,932,832,487 centered suffix joins, mask hash sum 14105119095177563986 modulo $2^{64}$, and XOR hash 1428830030558771446. The sum of the final `real` counters must equal the total number of output records. A complementary-pair test using this catalog must still account for relative dilations of the two words.

## Controls and cost

The deterministic self-test independently fixes one available site outside $E$ to zero to account for exchanging $F,G$. Its variables are the other 35 actual site values. It builds the 26 parity equations directly from position indices, adds even augmentation, reduces them to echelon form and enumerates every free binary assignment. Each balanced assignment is then checked by counting ternary differences directly over all 52 nonzero shifts. The test compares the full list of resulting masks, up to exchanging $F,G$, along with the kernel and balanced counts.

* The [known asymmetric example](sharp53.md) has 1,024 binary states, 206 balanced partitions and 12 exact real completions for its 17-set. Both solvers recovered every completion and the original word. A translated dilation and a translated reversal gave the same results.
* Nine unselected asymmetric 17-sets each gave 512 binary states. Their balanced counts ranged from 120 to 147 and neither solver found a real completion. Two reflected sets exercised the reflection shortcut.
* At cut 4782 the full traversal gave 538,041 representatives, 276,039,680 binary states, 72,761,336 balanced partitions and 20 output words. Direct evaluation of the ternary differences independently confirmed all 20 words. The output SHA-256 is `9f60d93b6532f913a6f99ead9568c7ba240a7b00fccf19f8f018d8a36ca2b6d8`. Resumption from a completed cut and recovery after truncating the final eight journal bytes both produced byte-identical output. The first 96 cuts supply an additional zero-output control with 933,216 representatives.

Single-worker pilots sampled independent uniform 17-sets using the indicated `--pilot COUNT SEED` flags. All asymmetric orbits have the same size, so this sampling gives equal weight to their representatives. Throughput includes mask generation and depends on concurrent work.

| Masks | Seed | Symmetric skipped | Binary states | Balanced | Asymmetric real | Seconds |
|---:|---:|---:|---:|---:|---:|---:|
| 2,000,000 | 53101 | 5 | 1,026,100,736 | 270,477,418 | 28 | 3.94 |
| 4,000,000 | 53202 | 18 | 2,052,220,416 | 540,969,009 | 75 | 7.98 |
| 4,000,000 | 53303 | 11 | 2,052,158,464 | 540,955,091 | 87 | 8.13 |

The observed rate of about 0.5 million inputs per second implies about 6.5 single-worker hours for fixed-class testing over the full population; orbit generation, durable writes and scheduling affect wall time. The 190 observed rows came from 147 distinct sampled inputs, with up to 13 rows from one input. Linear extrapolation suggests about 223,000 rows or 8.5 MB of word records. This estimate has sampling uncertainty and is unsuitable as a completion check.
