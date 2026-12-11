# A length-53 ternary Legendre pair cannot have a real component

**If a ternary Legendre pair of length 53 exists, each word has a nonreal periodic autocorrelation at some shift.** In fact both words have a nonreal value at the same shifts, with opposite imaginary parts. This excludes the entire integral-autocorrelation case of the ternary problem. The [original paper](https://arxiv.org/abs/2611.31067) uses integral autocorrelation as one of its search reductions. Unrestricted existence at 53 remains open.

## Proof

For a ternary word the autocorrelations belong to \(\mathbb Z[\omega]\), so a real value is an integer. The two component autocorrelations add to \(-2\) at every nonzero lag. If one component is real at all shifts, so is the other. Each component has a deficient color of size 17 and two colors of size 18. The [reflection theorem](replay53.md) excludes a word with affine symmetry even against an arbitrary mate. In particular it eliminates every real word with a reflected deficient set, since all its colors then share that reflection. We can restrict to the asymmetric deficient sets.

1. The [exact word generator](real53_all.md) visited all 11,723,100,775 affine classes of 17-site sets, including the 60,115 with a reflection. For every remaining set it enumerated a binary disjointness kernel, imposed the integer reality equations, and retained each unordered pair of 18-site colors once. It produced **224,243 words**. The [coverage check](real53-final-coverage.json) matched all 8,799 partitions against the earlier orbit enumeration and a separate [proper-subfield search](real53-subfield.md). The latter recovered exactly the 75 proper-subfield words. The other 224,168 had full degree. The [coverage argument](real53-coverage.md) specifies the scope of these cross-checks.
2. For a real word the two nonzero cyclic differences have equal counts, so its ordinary agreement profile \(M_X(t)\) determines its full autocorrelation. A real pair is equivalent to \(M_X(t)+M_Y(t)=34\) at every nonzero \(t\). Translation and relabeling preserve the profiles. Multipliers modulo sign act as the 26 rotations of the lag list \(1,2,2^2,\ldots,2^{25}\bmod53\). The exact [integer matcher](real53_mates.py) found 224,000 profile orbits and **zero complementary alignments**, including choices of both words from the same orbit. This proves the exclusion.
3. A second route tests one row at a time. Only **72** of the 224,243 words satisfy the necessary individual Fourier ceiling of 108. The [power certificate](real53-final-spectra.json) gives all 72. Every one fails the [arithmetic mate test](real53-final-norms.json). The breakdown is 42 forced valuations, 10 with no eligible split prime, 16 nonzero characters, two with no signed divisor, and two excluded by the initial bounds. The [derivation and replay](real53-power.md) give the exact arithmetic. The least individual peak power in the catalog is between \(12951049048254/137438953472\) and \(12951049048410/137438953472\), approximately 94.231284.

## How close can two such words come?

Among words with asymmetric deficient sets and real autocorrelations, the exact minimum of
\[
  \sum_{t=1}^{52} |C_X(t)+C_Y(t)+2|^2
\]
is **288**. It is attained by two inequivalent words. Thus the minimum is the same whether self-copies are allowed or excluded. The [distance search](real53-distance.md) exhausts the full catalog and all relative multipliers. This numerical minimum concerns the specified catalog. The nonexistence result above also covers reflected words through the separate theorem.

| Word | 17-site mask | First 18-site mask |
|---|---:|---:|
| \(X\) | 427027735906703 | 687847642006128 |
| \(Y\) before dilation | 2825865532538911 | 1250295584884416 |

Bits index positions starting at zero. Use \(Y_{33j}\) for the second word. The exact squared residual is zero on 26 nonzero lags, 9 on 24 and 36 on two. Their sum is 288. These masks can be checked directly without the enumeration.

## Replay from the deposited rows

The [complete compressed word list](real53-words.txt.gz) contains 224,243 sorted pairs of masks in the native matcher format. Its normalized row digest is \(\mathtt{7df25df93ba2026f95ae68a92153e78c12e965ebdea783fb42507a9a3eb3cd3a}\). The [reader](real53-words.py) validates composition, canonical color order, strict sorting, count and digest. The full norm replay requires python-flint. The other Python commands use the standard library.

~~~sh
D=$(mktemp -d)
python3 -IB real53-words.py --extract "$D/real.words"
python3 -IB real53_mates.py "$D/real.words"
c++ -O3 -std=c++17 real53_distance.cpp -o "$D/distance"
"$D/distance" --selftest
"$D/distance" "$D/real.words"
"$D/distance" --distinct "$D/real.words"
python3 -IB real53_power.py "$D/real.words" --json "$D/power.json"
cmp "$D/power.json" real53-final-spectra.json
python3 -B real53_mate_norm.py --spectra "$D/power.json" --json "$D/norms.json"
cmp "$D/norms.json" real53-final-norms.json
~~~

To reproduce coverage itself, regenerate both catalogs and their journals as in the [generator instructions](real53_all.md#replay-and-coverage) and [subfield instructions](real53-subfield.md). Run `python3 -IB real53_coverage.py "$D"` in complete mode and compare the normalized digest, class totals, per-partition checks and cross-catalog witnesses with the archived coverage report. Executable hashes and optional manifests are specific to a build. The public research branch records a same-owner computational result. Independent acceptance remains open.
