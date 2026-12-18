# A forward weight bound with omitted exterior openings

Consider the positive interval around the shared Hanzi dot in
[the paired Model 2 comparison](NARROW_L.md). In physical order
suppose that the retained groups are UTF-8 Byte F, shared Hanzi S
and Byte on one declared single-byte page C. Each is nonempty.
Other groups may occur outside this interval.

Let b count non-ASCII Byte scalars in the interval and d be total
non-native excess over **all** retained strict words, defined as in
[the reverse bound](RETAINED76.md). Then

    b + 2d ≥ 43.

No limit on joins, queue sizes or shared cells is assumed.
Sharpness and historical priority are open. At 76 retained opening
bits, a forward UTF-8 start and d below 20 force this order by the
[label tests](SHORT_LABELS.md). For example, 26 Byte scalars and
eight units of non-native excess give weight 42, which is impossible.

## Crossing into UTF-8

Use the [forward three-segment argument](FORWARD_76.md) inside the
interval. Once the lead starts all pending bytes are high. No first
ASCII rotation is possible. A [crossing exit on C](LAST_GROUP.md)
cannot work. The two marks leave only C pages 7, 21, 22 and 23.
Their minimum d charge from the dot is at least two.

The beginning needs a modification. The active F segment can start
from alignment or cross from a negative to a positive lead. In the
latter case the first strict word is a singleton x matching the
middle byte of a UTF-8 triple y. Its four possibilities in hex are
listed in [the reverse proof](RETAINED76.md). The first byte of y
has already been matched. When tracing backward from F's pending
suffix, allow an additional final overlap using the last two bytes
of y. Those bytes are both continuations, so this added word cannot
match any complete UTF-8 word. It terminates from y's final byte.

Write the expanded F string as a matching prefix, the active strict
F bytes, and the pending suffix. The prefix is either empty or that
one byte already matched on entry. As in the original forward proof,
every four-byte lead is already accounted for by a compulsory
four-byte identity. Such a scalar cannot occur inside the active
part. Hence every F step contributes at most two pending bytes.

## Weight tests

Let f and m count the F and C scalars, h the S cells, and e the
pending byte count on entry to C. Suppose f + m + 2d ≤ 42. Since
f ≥ 1, m ≤ 37. The original unweighted pass check through 54 C
words thus excludes the following cases.

* When e ≤ 2h the pending bytes are contained in S. Only 22 remains.
* When e > 2h the pending bytes are a nonempty UTF-8 suffix p and
  all the S cells. Pages 21 and 23 each require at least 40 C words.
  Only 7 and 22 remain.

Write W = m + 2d_C. The [forward pass graph](FORWARD_76.md) charges
P = 2W − e on C, so P ≤ 2·41 − e in the contained case. In the
other case let t be the strict S byte length less h. Just before S
the pending suffix consists of the strict S bytes followed by p,
giving length e − h + t. Therefore

    f ≥ ceil((e − h + t)/2)
    W + 2d_S + 2d_F ≤ 42 − ceil((e − h + t)/2).

Use these ceilings for every h with 2h < e and every t from
floor((h−1)/2) through 2h. The first limit on t follows from
counting continuations in the UTF-8 suffix. Each strict S word
contains at least one, with at most two initially and two for
each new UTF-8 lead. The last limit holds because strict S words
have at most three bytes. The ceiling on P in this case never
exceeds 79, since e ≥ 3 and f ≥ 1.

| C page | Pending bytes | Nodes | Roots | Maximum e |
|---:|---|---:|---:|---:|
| 7 | Overflow | 1,006 | 29 | 11 |
| 22 | Contained | 7,039 | 371 | 13 |
| 22 | Overflow | 22,524 | 507 | 17 |

The graph is generated before imposing any queue size cap.
The [reverse checker](retained76.py) maximizes the leaf count at
each exact weight, so the 31 positions reserved by the forward
enumerator suffice. The 3,314 contained queues all fail even
ignoring the S price and granting 128 d to F. The two overflow
graphs permit no exit under the stated ceilings.

After setup run `PYTHONPATH=.deps:. python3 -B retained_forward.py`.
The [checker](retained_forward.py) compiles the
[forward enumerator](forward_76.cpp) with the contained queue count
for this graph and retains its positive controls.
See the [replay](out/replay-retained-forward.txt).
