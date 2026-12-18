# A 54.26% smaller grid at level L

The [previous 39-L](out/pulse-exit/exit-34-L-previous.png) and
[new 25-L](out/pulse-exit/exit-34-L-paired.png) encode the same 505
Unicode characters and 1,009 bytes. The grid drops from 173×173 to
117×117 modules before the quiet zone. Both readers recover the text
and correction level. C++ also returns all original bytes. The
[exact plan](out/pulse-exit/exit-34-L-paired.txt) records the input
and segments. This synthetic case uses the same opt-in decoder
contract and previous expanded optimizer as [the original
two-character lead](PULSE.md).

## What changed

Keep the same head and 12-character body. The new tail begins
·⊥·￥·＄·←·∩. JavaScript reads the first eight characters as Hanzi
under assignment 30. On the ninth character, the dot bytes A1 A4
under assignment 15 produce ”¤ in C++. The pending characters are
then ∩”¤. JavaScript reads ∩ as Kanji. Subsequent segments use
this new ordering to reach the final UTF-8 groups. The complete
target differs from earlier examples, so both optimizers were rerun
on this exact input.

## Proof for every repeat count

Apply the [forced declaration calculation](TRANSFER_FLOOR.md) to
[these fixed pieces](pulse_exit.py). The longest matching C++ block
has 22 bytes. Forced declaration cuts before every body give exactly
the following states and costs, with columns in increasing width order.

| C++ and JS offsets | Head | Interior body | Last body and tail |
|---|---|---|---|
| (0,0) | 1238, 1318, 1376 | 486, 516, 540 | 2285, 2402, 2500 |
| (2,0) | 928, 972, 1008 | 212, 216, 220 | 1996, 2074, 2152 |

Each interior body preserves the incoming offsets. Sum head, n−1
interior bodies and final window for n ≥ 1. The second row wins
at one copy and has smaller increments throughout. The previous
declared grammar must use the first row. Separate zero-copy checks
give the same intercepts. Therefore the following are lower bounds.

| Versions | Previous | Paired |
|---|---:|---:|
| 1–9 | 3037 + 486n | 2712 + 212n |
| 10–26 | 3204 + 516n | 2830 + 216n |
| 27–40 | 3336 + 540n | 2940 + 220n |

At 34 copies a whole-input pass with no interior cuts gives the
same (9920, 10174, 10420) lower bounds. The previous 21,696 bits
exceed 38-L by 80. The new 10,174 bits exceed 24-L by 782 and
leave **34 bits** at 25-L. Every smaller version fails its own
band test. Both emitted symbols reach their respective lower bounds.

## Replay

Run `PYTHONPATH=.deps:. python3 -B pulse_exit.py` in the pinned
environment. The [recorded checks](out/replay-pulse-exit.txt)
include a disjoint-window proof of the previous prices, actual
decoded PNGs and a scan over all repeat counts where both fit.

| Copies | Level | Previous minimum | Paired minimum | Grid saved |
|---:|---|---|---|---:|
| 34 | L | [39 at 21,696](out/pulse-exit/exit-34-L-previous.png) | [25 at 10,174](out/pulse-exit/exit-34-L-paired.png) | 54.26% |
| 26 | M | [39 at 17,376](out/pulse-exit/exit-26-M-previous.png) | [26 at 8,446](out/pulse-exit/exit-26-M-paired.png) | 51.08% |
| 13 | Q | [36 at 10,356](out/pulse-exit/exit-13-Q-previous.png) | [25 at 5,638](out/pulse-exit/exit-13-Q-paired.png) | 47.19% |
| 12 | H | [40 at 9,816](out/pulse-exit/exit-12-H-previous.png) | [29 at 5,580](out/pulse-exit/exit-12-H-paired.png) | 43.54% |

These measurements exclude detector and damage effects. Other
scanners and historical priority remain unverified. The separate
[mixed-mode rate bound](MIXED_RATIO.md) covers arbitrary fixed
leads in a specified cyclic model.
