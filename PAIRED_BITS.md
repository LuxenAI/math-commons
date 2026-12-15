# The larger paired grammar preserves every price extremum

Fix a starting version b in 1–40 and a correction level. Consider
all inputs with that minimum **base** version, retaining the exact
text and raw payload on each input. Under the [paired assumptions](OFFSET_COST.md),
the least attainable bit price over these inputs is the same for
the [expanded](optimize.py) and [paired](paired.py) optimizers.
The version is already [known exactly](PAIRED_VERSIONS.md) in all
160 cases. The statement about prices also applies where their
shared minimum is still unknown.

For an individual input the two prices can differ substantially.
For example [the 505-scalar test](PULSE_EXIT.md) drops from 21,696
to 10,174 bits. The theorem minimizes over a whole starting-version
class, where an entirely different input may win.

## Proof

Every expanded example is available to the paired grammar.
A declared plan with matching scalar boundaries can be copied
at no increase by the [aligned grammar](OFFSET_COST.md).
Suppose a plan of price Y uses different boundaries. For b > 1
let P be the capacity immediately below b and X the minimum
base price at that preceding width. Thus X > P. For b = 1
use P = 0 and narrow X, which is positive for nonempty input.

Put s = 4 for b ≤ 10, otherwise 5. The two searches in
[the cost proof](QUEUE_MEET.md) give sY − X ≥ 2,028, so

    Y ≥ floor((P + 2028) / s) + 1.

The [comparison script](paired_bits.py) checks this against the
price of a **realized** expanded example in every cell, including
the two unsettled prices. The divergent floor exceeds the example
in every case. No divergent plan can therefore attain or improve
the extremum. This remains true if a better expanded example is
found later. The least separation from the examples is 256 bits
at 26-H, where the divergent bound is 1,267 and the attained
price is 1,011.

The [full table](out/paired-bits.csv) and [replay](out/replay-paired-bits.txt)
transfer 158 attained prices and two intervals. In particular, the
open questions about version 10 are common to the two grammars.

| Base | Current price interval | Minimum for divergent plans from this inequality |
|---|---:|---:|
| 10-L | 664–681 | 972 |
| 10-M | [551](551_M.md) | 872 |
| 10-Q | 451–460 | 772 |

Run `PYTHONPATH=.deps:. python3 -B paired_bits.py` after the
cost and [original price checks](VERSIONS.md). Historical priority
has not been established.
