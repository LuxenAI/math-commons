# Best symbol at minimum pulse length

At the [91-scalar minimum](PULSE_REACH.md), one fixed input
attains the best possible area reduction at every correction
level. A complete pulse permits at most **380 saved bits** at
middle widths. The same input attains all 380, from 3,047 to
2,667 bits, with all 182 raw bytes preserved.

| Level | Expanded → paired | Module grids | Area saved |
|---|---|---|---:|
| L | [13](out/pulse-compact/saving-L-previous.png) → [12](out/pulse-compact/saving-L-paired.png) | 69² → 65² | 11.26% |
| M | [15](out/pulse-compact/saving-M-previous.png) → [13](out/pulse-compact/saving-M-paired.png) | 77² → 69² | 19.70% |
| Q | [18](out/pulse-compact/saving-Q-previous.png) → [17](out/pulse-compact/saving-Q-paired.png) | 89² → 85² | 8.79% |
| H | [20](out/pulse-compact/saving-H-previous.png) → [19](out/pulse-compact/saving-H-paired.png) | 97² → 93² | 8.08% |

These are Model 2 grids without quiet zones. The
[paired plan](out/pulse-compact/saving-M-paired.txt) and the
[expanded plan](out/pulse-compact/saving-M-previous.txt) include
the text and bytes. Both pinned readers verify every pair at the
same correction level. Historical priority remains unverified.

## Scope and other sharp limits

Use the clean [declared paired model](PULSE_REACH.md), allowing
any of the twelve phases, any completed lead and any unfinished
C++ character on the flanks. Every competing paired route here
must include a full prescribed pulse. This leaves open routes
using different cycles or no pulse. Take X to be the minimum
[expanded](optimize.py) price and Y the actual paired route
price, measured in unpadded bits at version 10–26 count widths.

| Bound | Bytes | X | Y | Example |
|---|---:|---:|---:|---|
| Y ≥ 2,635 | 182 | 2,947 | 2,635 | [15-M](out/pulse-compact/minimum-M-previous.png) → [13-M](out/pulse-compact/minimum-M-paired.png) |
| X ≤ 3,143 | 189 | 3,143 | 3,075 | [21-H](out/pulse-compact/maximum-H-previous.png) → [20-H](out/pulse-compact/maximum-H-paired.png) |
| Y ≤ 2,728 implies X ≤ 3,079 | 186 | 3,079 | 2,723 | [20-H](out/pulse-compact/threshold-H-previous.png) → [19-H](out/pulse-compact/threshold-H-paired.png) |

The examples in this second table use separate inputs. The H
threshold is especially close. A 21-H to 19-H reduction would
need X ≥ 3,081 and Y ≤ 2,728. The exact frontier misses it by
**two bits**, even though the maximum saving exceeds the 353
bits this would require.

## Proof

At 91 scalars, a pulse starting in phase j requires exactly
26+j scalars of entry and 53−j of exit. This follows from the
[all-phase count proof](PULSE_REACH.md), and leaves no exterior
data. Prepend the first j pulse steps to the exit, choosing B7
for each dot. This gives a 53-scalar exit from ·←.

Rerun the [two-sided search](pulse_reach.cpp) at scale 24 with
limit 53. Forward budget 437 explores 9,012,819 keys and reverse
budget 834 explores 9,505,313. There are 18 contacts on the
crossing edge, all at exactly 53. Tracing all shortest routes
back leaves 227 keys. Their largest completed lead is three.
Restore all 1,007 labeled moves, including the terminal triple,
and keep all options even where the key ignores adjacent modes.
The only first move from ·← consumes the dot as Hanzi on 15,
using A1 A4. The prepended B7 is impossible, so j = 0.

The 26-scalar entry must have complete C++ boundaries throughout.
Otherwise advancing to ·⊥ in six more steps would contradict
the [37-scalar bound](PULSE_HEAD.md) for interrupted characters.
Use the same circular descendant labels as the entry proof,
now ending at ·←. There are 103 reachable labeled queues and
918 moves before length filtering.

On both halves compute reverse distances to the destination,
counting one per JS scalar. The starting distances are 26 and
53. Keep only edges decreasing distance by one. On the entry
side append the fixed twelve pulse steps. On each side the
dynamic program stores the current queue, paired assignment and
mode, raw length and [normalized copy prices](PULSE_HEAD.md). Price every
possible paired word with its actual headers. Copy the same word
in the expanded grammar at all available declared labels. This
gives an upper bound on X, since expansion may independently
choose other word boundaries. The replay checks copyability
of every retained exit label and every traversed entry label.

At a shared state, discard a prefix whenever another prefix
has at most its paired cost and at least its aligned copy
cost. Both admit the same continuations with the same pair of
increments. Thus every achievable price pair has an equally
good or better representative for area saving. The pulse always
ends on Hanzi assignment 30 with normalized aligned vector
(Byte 29 +5, Hanzi 29 +0). Hence any surviving prefix and suffix
prices can be added at this fixed join.

Ignoring byte counts after the join leaves nine prefix pairs
and fourteen suffix pairs. For example
the 380-bit saving combines (X,Y) = (1,541,1,021) and
(1,506,1,646). The [verifier](pulse_compact.py) tests all 126
sums, proving the four bit bounds and minimizing the ratio of
paired to expanded module area at each level. Every paired route
costs at least 2,635 − 8·91 = 1,907 at narrow widths, since
no count field shrinks by more than eight and there is at most
one data header per scalar. This exceeds even 9-L. Every
expanded copy fits by version 21. A still earlier expanded
version only decreases the possible saving.

## Sharp thresholds at 91 scalars

Keeping the raw byte count through the join gives an additional
test. For byte counts 172 through 182 inclusive the respective
lower bounds on Y are

    2972  2915  2858  2801  2774  2747  2720  2693  2666  2650  2635.

The corresponding upper bound on X is 3,007 + 8·(bytes − 172).
Through 177 bytes, X fits 20-H and Y exceeds 19-H. Through 179,
Y exceeds 13-M. The [earlier witnesses](PULSE_REACH.md) thus
achieve the shortest possible H reduction at 178 and the shortest
two-version M reduction at 180, both at 91 scalars.

To achieve the four area maxima with one input, its paired
price must fit 13-M (at most 2,672) and its expanded price
must exceed 12-L (at least 2,961). For at most 180 bytes and
Y ≤ 2,672 the frontier gives X ≤ 2,936. At **181 bytes** the
[first simultaneous witness](out/pulse-compact/first-M-paired.txt)
has X = 2,979 and Y = 2,659. All four reductions are verified
on [L](out/pulse-compact/first-L-paired.png),
[M](out/pulse-compact/first-M-paired.png),
[Q](out/pulse-compact/first-Q-paired.png) and
[H](out/pulse-compact/first-H-paired.png). Through 181 bytes
the saving is at most 362 bits. The 182-byte input at the top
is the first length attaining the 380-bit maximum.

Finally the verifier checks each witness at every width with
the independent [cut test](cuts.py) and [two-position
test](TRANSFER_FLOOR.md). It confirms that a least-price paired
plan uses the required pulse and re-reads all twenty-two PNGs.
Run `PYTHONPATH=.deps:. python3 -B -u pulse_compact.py` with
the pinned dependencies and a little-endian C++20 compiler.
See the [recorded replay](out/replay-pulse-compact.txt).
