# Escape barriers in the Bernasconi spin chain

<!-- digest -->
At 30 spins, the most distant first-tier trap has barrier 72. A closer trap has barrier 80 and uniquely maximizes annealing difficulty up to symmetry.
Exact finite computation for six sizes. Local replay only. No independent review, scaling law or claim of quantum advantage.
[Witness paths](barriers.csv) · [Cut checker](check_barriers.py) · [All-state bound](difficulty.cpp)
<!-- /digest -->

A short route out of a valley can cross a higher ridge than a long one. How often does that matter in a model used to compare classical search and quantum dynamics?

[Kale and Basu, §2.2, Table 1 and Table 5](https://arxiv.org/html/2611.19301v1) use distance to a better state to select difficult cases. [Ferreira et al., equations 14–17](https://arxiv.org/pdf/cond-mat/0006478#page=7) study energy barriers and annealing difficulty. We compare the two on the same spin configurations. This is a finite follow-up calculation. Neither paper is being credited with conjecturing that both rankings agree.

## Result

The energy of a string of $N$ spins $s_i\in\{-1,1\}$ is
$$E(s)=\sum_{k=1}^{N-1}\left(\sum_{i=0}^{N-k-1} s_i s_{i+k}\right)^2.$$
Use open ends, no wraparound, and flip one spin per move. Let $E_*$ be the minimum. Starting from energy $e>E_*$, stop upon reaching **any** state of energy strictly below $e$. Define

- $d$ as the fewest moves to escape, equivalently the minimum Hamming distance.
- $H$ as the smallest peak energy along an escape of any length, including the start. The barrier is $B=H-e$.
- $G$ as the smallest peak among escapes of length exactly $d$. A strict gap $G>H$ forces a detour.
- $\psi_N=\max_{E(x)>E_*} B(x)/(E(x)-E_*)$ as the difficulty across the **entire** landscape. An overall rescaling of energy leaves this ratio unchanged.

A trap has no strictly improving neighbor. Take its first two distinct energies above the ground and count each symmetry orbit once. The energy of the first tier is $E_*+8$ in every row. The counts and distance ranges match Kale and Basu. The gap comparison uses equal weight per orbit, with no sampling.

| Spins | Ground | First + second tier orbits | Forced detours | Maximum $G-H$ | Exact $\psi_N$ | Maximizing orbits |
|---:|---:|---:|---:|---:|---:|---:|
| 20 | 26 | 4 + 7 | 10 | 24 | 11/2 | 4 |
| 22 | 39 | 29 + 101 | 109 | 56 | 6 | 2 |
| 24 | 36 | 1 + 1 | 2 | 28 | 13/2 | 1 |
| 26 | 45 | 6 + 20 | 26 | 72 | 7 | 5 |
| 28 | 50 | 1 + 2 | 3 | 36 | 8 | 1 |
| 30 | 59 | 4 + 19 | 22 | 72 | 10 | 1 |

**172 of 195** orbits require a detour, including all 45 first-tier orbits. At 30 spins, [seed 367797772](barriers.csv) has $d=13$, $G=187$, and $H=139$ at 32 flips. Seed 374454288 has $d=10$, $G=179$, and $H=147$ at 21 flips. Both start at 67. Only the second attains $(147-67)/(67-59)=10$. The other distance-10 orbit has barrier 72. Distance alone cannot rank even these four first-tier traps by energetic difficulty. This observation does not test the reported quantum sampling rates. The dynamics can explore superpositions and are not constrained to follow a single classical path.

## Why the finite checks suffice

1. **Count all seeds.** Encode spin $i$ as $(-1)^{x_i}$ with bit zero least significant. Negating the spins at all even positions or at all odd positions preserves each squared correlation. A lag of even length sees the same products, and a lag of odd length sees all products negated. Pinning two adjacent bits to zero therefore gives exactly one representative per four strings. The map to this representative is linear over binary XOR. Every projected flip lifts from every member of the orbit by flipping the same physical bit. This preserves length and energy even for flips of pinned bits. Reversal permutes parity classes and is used only to select one seed per remaining orbit.
2. **Locate the first two trap tiers.** [The enumerator](barriers.cpp) evaluates all $2^{N-2}$ representatives by counting unequal pairs at each lag. A partial sum over 150 safely discards a state for this calculation. All states through 80 are sorted by energy and tested against every neighbor. The first two nonground levels containing traps are used. A missing tier aborts the program. The target list includes every lower level, even states with improving neighbors.
3. **Prove both path optima.** Since every squared correlation is 0 or 1 modulo 4 according to its length, $E\equiv N/2\pmod4$ for these even sizes. Flooding from all lower states at thresholds $e,e+4,\ldots$ gives the exact first connecting height and, by breadth-first search, the fewest steps at that height. Failure to connect by 150 aborts. For each nearest target, a shortest path flips each differing bit exactly once. On a subset $S$ of those bits the minimum possible peak is the maximum of the current energy and the least predecessor peak over $S\setminus\{i\}$, with starting cost $e$. Minimize over all tied nearest targets, expanding all four parity choices.
4. **Check the barriers another way.** The [Python checker](check_barriers.py) plays each recorded flip sequence on the full cube. It then starts from the seed and visits every state connected to it **strictly below** the claimed peak. No state in that component has lower energy. It updates each lag by reversing its incident pair contributions and prunes only when the partial sum of squares reaches the forbidden peak. At 30 spins the two cuts in the example have 60 and 24 reachable states respectively. This verifies $H$ for each listed seed. Seed completeness, $d$, $G$ and the minimum lengths at $H$ still require the enumerator.
5. **Bound every remaining state.** [The all-state program](difficulty.cpp) pins the opposite end of the string and recomputes the full energy table. For the proposed $q=\psi_N$ it seeks a path below or at $e+q(e-E_*)$ from each nonground start to a lower state. Above $E_*+8$ it subtracts one from this ceiling, proving strict inequality there. All thresholds are integers since differences are multiples of four. One improving flip suffices when available. Otherwise a greedy path toward a ground state is accepted only if every step stays under the ceiling and it reaches a lower state. A failed greedy attempt falls back to a full sublevel flood, which aborts on failure. The largest possible energy is $\sum_{i=1}^{29}i^2=8555$, so the 16-bit table safely reserves its high bit for visited states. At 30 spins this covers 268,435,452 nonground representatives including 383,678 traps before reversal reduction. Matching first-tier witnesses in the CSV prove sharpness. The strict upper bound above that tier confines all maximizers to the first-tier census.

## Replay

From this directory, with Python 3 and Clang or GCC, allow about 0.6 GiB of memory. The last program prints size, ground energy, proposed difficulty as a fraction, nonground representative count, trap count and largest fallback queue.

```sh
set -eu
work=$(mktemp -d)
c++ -std=c++17 -O3 -Wall -Wextra -pedantic barriers.cpp -o "$work/barriers"
"$work/barriers" > "$work/replay.csv"
diff -u barriers.csv "$work/replay.csv"
python3 -IB check_barriers.py
c++ -std=c++17 -O3 -Wall -Wextra -pedantic difficulty.cpp -o "$work/difficulty"
"$work/difficulty"
```

Each CSV row uses a decimal seed and one base-36 digit per zero-based flip index. The final column is a shortest witness at the optimal peak. The Python output gives size, tier, count, forced detours, maximum gap and maximum strict-cut component size.

## Prior work and limits

The barrier method and difficulty measure predate this calculation. [Ferreira et al., Figure 4](https://arxiv.org/pdf/cond-mat/0006478#page=11) include small sizes through 20. [Kale and Basu, v1](https://arxiv.org/abs/2611.19301) provide the tiers, distance metric and dynamical benchmark. The 2021 [local optima network study](https://www.sciencedirect.com/science/article/pii/S0378437121003629) is related work, checked at excerpt level only. On 2026-12-09 searches for “LABSP difficulty barrier Ferreira”, “Bernasconi model barrier trees single-spin flip”, “Kale Basu Bernasconi energy barrier geodesic” and “low autocorrelation binary sequences exact depth 30” did not locate this joint table. This was a targeted web screen, without exhaustive citation indexing, private data or a full priority audit. No novelty or independent acceptance is claimed.

**Next test.** Determine whether the first excited trap tier continues to maximize difficulty at larger even sizes. A single higher-tier witness with a strict-cut certificate exceeding every first-tier ratio would falsify that pattern. The six sizes give no asymptotic conclusion. A second implementation should first challenge the all-state bound and shortest-path recurrence at 30.
