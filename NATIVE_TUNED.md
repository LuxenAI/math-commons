# A closed peak-four shift saves five QR versions

The two [fixed-input cases](native_tuned.txt) use the strict native
alphabet. Both plans declare an ECI assignment. They preserve text,
raw bytes and error correction L. The aligned minimum requires
a common reader boundary at every word. The competing minimum allows
any lead under the [declared model](native_exact.py).

| Input | Cells | Turns | Aligned bits | Best bits | Versions | Grid area saved |
|---|---:|---:|---:|---:|---|---:|
| [Long](out/native-tuned/input.txt) | 570 | 10 | 22,502 | 18,262 | [40-L](out/native-tuned/aligned.png) → [35-L](out/native-tuned/best.png) | 21.32% |
| [Short](out/native-tuned-short/input.txt) | 350 | 4 | 13,282 | 10,830 | [30-L](out/native-tuned-short/aligned.png) → [26-L](out/native-tuned-short/best.png) | 21.99% |

Area uses the QR grid without a quiet zone. The long input misses
39-L by just six bits. The shorter input crosses the count-width
boundary at version 27. Its competing price is 11,434 bits at wide
widths and 10,830 at the middle widths used in 26-L.

## A period that is cheaper to enter and leave

At each step consume a native JS cell and append the corresponding
C++ output to the queue. Remove the JS character from the front,
checking that it matches. Track any incomplete UTF-8 character
separately from the completed lead. The common 117-cell start leaves
the four completed characters 圉嗲怫圊 and no partial character.

The period uses the [even schedule](NATIVE_EVEN.md) with one
three-character chain on each strand of the queue.

| Strand | Start | Intermediate | Other end |
|---:|---|---|---|
| 1 | 圉 | 璋 | 隹 |
| 2 | 嗲 | 猊 | 筵 |
| 3 | 怫 | 鬻 | 褶 |
| 4 | 圊 | 瑾 | 隱 |

On ECI 20 each strand advances twice on Hanzi and stays put on
Kanji. On ECI 29 each steps back twice on Kanji and stays put on
Hanzi. Only the modes used on that strand need to exist at each
position. This allows more choices of chains than requiring both
modes on every character. The 36-cell turn restores the exact
queue and maintains a completed lead of four at every cell.
The 93-cell or 89-cell exit empties it. Neither end exceeds four.

Every period cell forces its aligned assignment. Across the cyclic
edges there are 34 mode changes and two changes of assignment in
the competing route. Both assignment changes occur at mode changes.
At common wide widths a turn therefore costs 1,488 aligned bits
and 1,104 competing bits. The saving is 384 bits per turn, attaining
the sharp fixed-lead-four bound. For the long case the other parts
together account for another 400 bits saved.

The search varied chain choices, then optimized single-output
transitions between fixed queues with a bounded search. The objective
31 times competing cost minus 23 times aligned cost gives a full
turn zero weight at wide widths. The search does not establish
optimal entry or exit costs over other inputs. On these two inputs
the exact unrestricted solver returns the exhibited segments.
The replay checks their completed peaks directly.

## Replay

With the [pinned dependencies](CORE_ORDER.md#replay) run from the lab root.

    PYTHONPATH=.deps:. python3 -B native_tuned.py

The [checker](native_tuned.py) verifies strict words, closure, cyclic
charges, prices at all three count widths, optimal traces and both
pinned PNG readers. See the [replay](out/replay-native-tuned.txt).
The [six additional reader checks](out/replay-hanzi-readers.txt)
use the cached builds through `hanzi_readers.py`.

## Prior implementation check

The [Segno 1.6.6 comparison](native_tuned_prior.py) exercises three
interfaces on these exact inputs. With text alone the C++ reader
gets different bytes. With bytes alone it gets different text.
Passing the native segments and the independently calculated versions
**33-L and 24-L** preserves both in the pinned readers. These are
the automatic versions. Segno's ECI switch produces identical matrices
on these native-only sequences. The [released encoder](https://pypi.org/project/segno/1.6.6/)
writes an ECI in `write_segment` only for eligible Byte segments.
It cannot demonstrate the declared comparison through that interface.

In this release `Segments.bit_length_with_overhead` omits the
four-bit subset indicator on each Hanzi segment. On 570 cells its
15,458-bit estimate would select 32-L. The 252 indicators bring the
price to 16,466, exceeding 15,640 available bits. On 350 cells the
estimate of 8,624 becomes 9,208 when the 146 indicators are included,
exceeding the 8,752 bits in 23-L. The checker verifies the accounting
and decodes both corrected symbols. This is evidence about one
implementation. Historical priority of the bounds is unverified.
See the [broader comparison](PRIOR.md).

To reproduce the [comparison log](out/replay-native-tuned-prior.txt),
install the optional dependency locally and run

    python3 -m pip install --no-deps --target .tmp/prior/site segno==1.6.6
    PYTHONPATH=.deps:.tmp/prior/site:. python3 -B native_tuned_prior.py
