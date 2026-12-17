# Entering and closing the optimal fixed-lead periods

Every [fixed-lead ratio](NATIVE_PARITY.md) can occur inside a finite
declared reading that starts and ends with an empty queue. The lead
stays constant throughout the repeating part. It may grow during
the exit. The construction keeps the two-byte words and the JS
characters fixed between the aligned and competing plans.

## A complete 40-L to 32-L example

The [657-cell input](out/native-odd/input.txt) uses an 18-cell
turn at lead three. Each of the six groups in the turn spells ·xx.
The two copies of x advance together through the ring
←, ∩, ℃, ⊥, ￥, ＄. The two adjacent copies of ℃ share one
ECI 28 segment. All other cells in the turn use 30. The cyclic
wide prices are 618 aligned bits and 298 shifted bits, giving
the optimal ratio 149/309 at constant lead three.

The [cell list](native_odd.txt) uses a 68-cell entry, 23 turns
and a 175-cell exit, with a peak of four on the way out.
The [solver](native_odd.py) separately checks all three width
bands and solves the competing problem without a lead cap.

| Reading | Wide bits | Version | Grid |
|---|---:|---:|---:|
| [Aligned](out/native-odd/aligned.png) | 22,545 | 40-L | 177 × 177 |
| [Shifted](out/native-odd/best.png) | 15,553 | 32-L | 145 × 145 |

That saves 6,992 bits and **32.89% of grid area**, excluding the
quiet zone. Both images recover the prescribed text in the pinned
readers and the exact C++ bytes. Both Java builds change · to ・.
See the [image replay](out/replay-native-odd.txt) and the
[independent price checks](out/replay-native-peak-verify.txt).

## A general construction

The [generator](native_close.py) uses explicit [substitutions](native_parity.txt).
One substitution replaces a specified queued character by one or two
characters. To edit position i, first rotate the preceding i entries
through the queue by consuming and reproducing them on their aligned
pages. Apply the specified word. Rotate the untouched tail. This
puts the output at the original position. The checker verifies every
substitution with no passive neighbors. Every operation in these
substitutions ends at a complete UTF-8 boundary. The same steps work
with any passive prefix or suffix by the rotation argument.

| Script | Starting character | Result |
|---|---|---|
| split | ± | ±± |
| pair | ± | ·← |
| arrow | ± | ← |
| head | · | ±怫怫 |
| dot | · | 怫怫 |
| left | ← | 怫怫 |
| first | ± | 怫 |

Start with ” on 15, leaving ±. At lead one take the first script
named `first` and use the [ten-cell cycle](NATIVE_EVEN.md) starting
on 怫. The explicit finish script closes from 怫. Its peak is four.
Each row is verified in sequence, including the UTF-8 continuations.

For q ≥ 2 put k = floor(q/2) and d = q mod 2. Apply split until
there are k + d copies of ±. If d is one, replace the last copy
by ←. Apply pair to the first k copies. The resulting queue is
k copies of ·← followed by d extra arrows. Its length is q and
the entry never exceeds q. Apply the [optimal period](NATIVE_PARITY.md)
any positive number of times.

To leave, use head on the first dot and replace every remaining
original symbol by two copies of 怫 using dot or left. The result
is ± followed by 2q copies of 怫. The [strict substitution scheme](NATIVE_LIFT.md)
can now enter its exit sequence with peak 2q + 4. Apply enter,
rotate twice, then apply first, second and third from that scheme.
Use repeat until only 枸菀怫 remains, and close with exit6.

For each fixed q the ends have bounded cost independent of the
number of turns. The whole-stream ratio of the exhibited plans
therefore approaches the [periodic optimum](NATIVE_PARITY.md) as
the number of turns grows in the formal pricing model. The generic
tails can exceed QR capacity. The 657-cell example uses a separate,
shorter route to fit a physical symbol. These fixed-lead rates do
not determine the global optimum with variable lead.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and run

    PYTHONPATH=.deps:. python3 -B native_parity.py
    PYTHONPATH=.deps:. python3 -B native_close.py
    PYTHONPATH=.deps:. python3 -B native_odd.py

The [closure log](out/replay-native-close.txt) checks two turns at
each lead from one through twelve and at 21 and 32.
