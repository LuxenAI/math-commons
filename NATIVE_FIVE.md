# A complete five-character shift saves eleven QR versions

The same [566 characters and 1,132 bytes](out/native-five/input.txt)
fit [29-L](out/native-five/best.png) when the C++ reader can get
ahead of JavaScript. Forcing the readers to complete every character
at the same word boundary requires [40-L](out/native-five/aligned.png).
The grid shrinks from 177 × 177 to 133 × 133, saving **43.54%**
of the module area before the quiet zone.

Use the [native declared contract](NATIVE_EXACT.md). Both plans
declare character sets. Both pinned readers recover the text and
the C++ reader also recovers the exact bytes. The input uses ·,
which the two Java builds read as ・ in this family.

| Reading | Narrow bits | Middle bits | Wide bits | Peak completed lead |
|---|---:|---:|---:|---:|
| Aligned | 20,376 | 21,556 | 22,514 | 0 |
| Best declared | 12,263 | 12,636 | 13,006 | 5 |

The wide prices differ by **9,508 bits**. The aligned price exceeds
39-L capacity by 18 bits. The competing price has 42 bits to spare
at 29-L. Each price is the unpadded minimum for that width, with
capacity tested using the actual version's count widths.

## Scheduling the exit

The [cell list](native_five.txt) reuses the 27-cell entry and
[twelve-cell period](NATIVE_DOT.md) at a completed lead of two.
After 31 turns the pending characters are ·←. The 167-cell exit
allows the lead to grow three more times. A queued character can
produce two successors on a single-byte page. The construction
advances independent successors as they come to the front, using
identity spellings when a required UTF-8 operation is waiting for
its other inputs.

| After cell | Completed C++ characters awaiting JS |
|---:|---|
| 399 | ·← |
| 400 | ←”¤ |
| 402 | ¤∩”± |
| 408 | §÷∥Ёц |
| 467 | や著∞酆 |
| 500 | √∞陟 |
| 530 | 大ぇ |
| 557 | 梧 |
| 564 | Empty, with an incomplete UTF-8 character |
| 566 | Empty, with no bytes pending |

The readers leave alignment at the first cell and return only at
the last. The [checker](native_five.py) tests this throughout the
trace, including cells with no completed lead but a pending prefix.
It also verifies that the [unrestricted solver](native_exact.py)
returns the supplied segments. The peak of five is attained by
that optimal reading. The [37-L to 26-L example](NATIVE_FIVE_MIDDLE.md)
also reaches five. This does not show that every tie must reach
five or that the example is extremal among other inputs.

With the [pinned setup](CORE_ORDER.md#replay) run from the lab root.

    PYTHONPATH=.deps:. python3 -B native_five.py

The [replay](out/replay-native-five.txt) lists all changes in
completed lead, the six minimum prices and the pinned image checks.
