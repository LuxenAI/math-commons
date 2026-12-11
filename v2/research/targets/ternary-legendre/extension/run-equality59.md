# Checkpointed equality search at 59

For two size-20 classes at period 59, the combined run count can attain 14 only with the splits $6+8$ or $7+7$. The [proof and completed smaller splits](run-equality.md) give the orientation, mass and winding equations used here. Each run below accepts arbitrary words and an independent translation in either row. This page gives the producer and coverage protocol for the two outstanding computations. A partial receipt establishes only its recorded cuts.

## Assigning the anchor geometries

Use the ordered, reflection-folded anchor lists from the [period-53 and period-59 driver](run-equality-index.cpp). At a nonprincipal frequency $k$ the two lower power estimates must sum to at most the integer ceiling $H=\lfloor8(p+1)4096/9\rfloor$. For each first anchor $A$, let its permissible second-anchor power be $u_k=H-P_A(k)$. Use the first threshold at least $u_k$ from
$$
\lfloor H/64\rfloor,\ \lfloor H/32\rfloor,\ \lfloor H/16\rfloor,\ \lfloor H/8\rfloor,\ \lfloor H/4\rfloor,\ \lfloor H/2\rfloor,\ H,\ H+4096 .
$$
Choose the frequency and threshold admitting the fewest second masks. Ties are resolved by increasing frequency. The resulting group is further split by the first anchor's original ordinal modulo four. At 59 there are exactly $29\cdot8\cdot4=928$ possible cuts, including any empty ones. This is a partition of first anchors. Independently reflected second anchors were already covered when the folded lists were defined.

Within each group, keep the original second-mask ordinals that pass its common threshold. Build the finer 32-bin index on this reduced list, then test the exact integer power comparisons at all frequencies. Equal run counts use the upper triangle of the original order, including the diagonal. Each eligible ordered geometry therefore reaches its fixed-anchor mass systems once.

## Enumerating the physical bits

Both secondary-mass assignments share a coefficient matrix. Reduce the two right-hand sides together. For each cut, split the free binary variables as in the [single-mass solver](run-equality.cpp). Its two pivot coordinates leave four possible left-half residue pairs for each right-half assignment. The joint solver additionally stores occupied left residues in a $512$ by $512$ bit grid indexed modulo 512. It tests the four true finite-field targets after subtracting each pivot bit modulo 32,749, including subtraction at zero. A missing grid cell rules out the corresponding full residues. Every occupied candidate is tested against the complete finite-field keys, after which the original physical checks apply. This grid is a necessary filter. Hash collisions and grid aliases admit extra comparisons.

The executable also provides a `pass` setting that runs the original separate-mass solver on exactly the same groups. The new search reproduces both exact period-5 pairs, the 2,054 complete folded $4+8$ systems at 53 and their two local fillings. The fixed-stride sample of $5+9$ at 59 used every eighth group-cut ID starting at zero. Its 10,882 joint geometries gave 21,764 mass systems. Both engines produced byte-identical cut output with zero binary solutions. The [independent fixed-anchor control](run-equality59-check.py) also enumerates physical ternary fillings directly at 191 geometries across periods 5, 11 and 17. Both C++ solvers agreed with the physical enumeration on 6,400 binary winding solutions, 3,520 locally valid fillings, and two exact pairs. Run `python3 -IB run-equality59-check.py` to repeat it.

## Production and recovery

From this directory, start the two runs sequentially or use separate destinations for independent workers.

~~~sh
D=/path/to/writable/equality59
mkdir -p "$D"
c++ -O3 -std=c++17 -Wall -Wextra -pedantic run-equality59.cpp -o "$D/producer"
python3 -IB run-equality59.py scan 59 20 6 8 --binary "$D/producer" --dir "$D/6-8"
python3 -IB run-equality59.py scan 59 20 7 7 --binary "$D/producer" --dir "$D/7-7"
python3 -IB run-equality59.py audit 59 20 6 8 --dir "$D/6-8"
python3 -IB run-equality59.py audit 59 20 7 7 --dir "$D/7-7"
~~~

Repeating `scan` validates existing checksums and resumes the missing cuts. Workers sharing a destination may select disjoint subsets with `--slice I/N` or `--cuts 2,3,4`. A completed cut is written to a temporary file, flushed, then atomically linked and its directory synced. Interruption can discard the current unfinished cut. An interrupted worker can leave an unreferenced temporary file; the next invocation ignores it. Keep the source and solver setting fixed within a destination.

The coverage file pins the producer-source hashes, task options, total and per-cut input counts, and two order-sensitive 64-bit hashes of the folded masks. Each cut has its own SHA-256 checksum, an executable hash, an input-count and ordered mask hash, exact solver counters, up to eight local solutions, and every true pair. The audit checks the partition, compares input counts, validates the per-cut digests and re-evaluates displayed words in physical digits. Use `--partial` for an incomplete audit. Authenticating supplied outputs checks their internal consistency. Rebuilding independently and regenerating the cut results also tests the enumeration and its completeness. A complete count-only run omits the mass systems and carries its own distinct manifest.

The full initial inventory for the $6+8$ job at 59 contains 1,083,299 first masks and 4,087,409 second masks. Of its 928 cuts, 346 have at least one first mask. Their sizes sum to the full first-list size. The ordered first and second mask hashes are 13189805838145713674 and 11438470706119313382.
