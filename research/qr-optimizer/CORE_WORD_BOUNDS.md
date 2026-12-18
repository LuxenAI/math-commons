# Which disagreements can fit 20-H?

In a [declared clean BMP core](CORE.md) require that C++ is at most
two completed scalars ahead at every JS word boundary. A core spans
one interval between simultaneous alignments. Its price includes
the initial declaration, every data header and all payload bits
before termination and padding. A *mark* is a JS scalar and its
bytes for which [offers](optimize.py) has no positive assignment
giving an aligned copy in any supported mode.

**Exactly ten different marks can occur within 3,080 bits at the
middle count widths. Only the first three fit 19-H** (2,728 bits).
Each row minimizes separately over every core length, byte count
and allowed spelling containing that mark. Multiple marks are allowed.

| Scalar | Hex | Versions 1–9 | 10–26 | 27–40 | First H |
|---|---|---:|---:|---:|---:|
| ∥ | 8161 | 1,517 | 1,617 | 1,685 | 15 |
| 魲 | EEE3 | 2,331 | 2,487 | 2,586 | 18 |
| € | A2E3 | 2,553 | 2,720 | 2,830 | 19 |
| 埈 | FA99 | 2,621 | 2,784 | 2,898 | 20 |
| 鄧 | EE9D | 2,654 | 2,847 | 2,959 | 20 |
| 髙 | EEE0 | 2,723 | 2,868 | 2,980 | 20 |
| ㎝ | 8770 | 2,700 | 2,897 | 3,013 | 20 |
| 薰 | EE82 | 2,827 | 3,005 | 3,131 | 20 |
| 蕓 | FB9A | 2,863 | 3,023 | 3,135 | 20 |
| 嶸 | ED98 | 2,842 | 3,075 | 3,187 | 20 |

A price in a count band can exceed the capacity of that entire band.
The [version table](out/core-word-examples/bounds.csv) checks actual
capacities. The no-declaration branch has a [different bound](CORE_IMPLICIT.md).

## How to prove ten minima in one search per band

Use the [ordered queue](CORE_ORDER.md) and [endpoint argument](CORE.md).
The opening ” on 15 leaves ±. The last three words on 26 start with
a pending 豈 or 姣. None of these words can be marked. At a cut keep
the ordered queue, any unfinished C++ prefix and its assignment,
the adjacent assignment and mode, and a tag. The queue has at most
two completed entries. Apply the same inactive-character invariant
and inverse transitions as in the [bit proof](CORE_BITS.md). Replay
every inverse label forwards. An aligned copy rotates a nonconstant
pair. A rotation that leaves the state unchanged is removable since
it cannot be marked and bypassing it cannot cost more.

Each path may ignore every mark. On traversing a marked word with
the tag still empty, also create a copy bearing that mark forever.
The two searches meet on equal queues and unfinished prefixes,
including the prefix assignment. Require exactly one nonempty tag.
For any chosen occurrence one side can tag it while the other side
ignores all marks, even additional occurrences of the same one.
Conversely every reported meeting carries the stated occurrence.
The [search](core_word_bounds.cpp) receives no target list.
[The generator](core_word_bounds.py) assigns numbers on encounter
and checks the complete result against the table only at the end.

Relax Numeric and Alphanumeric to three bits per character with
the cheaper packed header. Price Byte octets at eight and native
cells at thirteen. When labels change, pay the destination header
and twelve more for an assignment change. This fee obeys the triangle
inequality. For the same state and tag, a route that can pay the
fee to another label within the other's cost dominates it. The
reverse search charges each run at its other end, giving the same
standalone price. Add the half prices, deduct twelve for matching
assignments and also one header for equal labels.

| Band | Ceiling S | Left L | Right R | Largest single word W |
|---|---:|---:|---:|---:|
| 1–9 | 2,863 | 1,410 | 1,500 | 48 |
| 10–26 | 3,080 | 1,515 | 1,620 | 56 |
| 27–40 | 3,187 | 1,570 | 1,672 | 56 |

Choose the last prefix through the interior costing at most L.
If the interior ends there, the remaining terminal triple fits R.
Otherwise the next word costs d extra and the rebate at this cut
is r. Then d + r ≤ W, its standalone price bound, since a word
uses at most three Byte octets. The prefix costs at least L + 1 − d.
Any full path of cost at most S has remaining standalone price at most
S − L − 1 + d + r ≤ R. Thus the finite searches cover all relevant
lengths. Every omitted mark costs at least **3,081** middle bits.

## Attainment and fixed-input checks

[18 plans](core_word_plans.txt) attain all 30 prices. The
[checker](core_word_examples.py) verifies the queue and actual
decoded assignment runs and JS segments. It renders each input at
level H and separately uses the [reverse parser](core_double.py)
to check each claimed band with those bytes fixed, allowing other
segment boundaries and leads. On these witnesses a no-ECI plan fails
either the JS test or a relaxed C++ scalar test. This last argument
is specific to those inputs.

* In the [€ input](out/core-word-examples/a2e3.txt), forcing 憊 to
  Byte takes 2,729 bits, one over 19-H. Kanji takes 2,720.
  Compare [20-H](out/core-word-examples/a2e3-before.png) and
  [19-H](out/core-word-examples/a2e3.png).
* In the [嶸 input](out/core-word-examples/ed98.txt), forcing 鉉 to
  Kanji takes 3,086 bits. Byte takes 3,075.
  Compare [21-H](out/core-word-examples/ed98-before.png) and
  [20-H](out/core-word-examples/ed98.png).

With the [pinned tools](CORE_ORDER.md#replay) and a C++17 compiler, run

    PYTHONPATH=.deps:. python3 -Bu core_word_bounds.py
    PYTHONPATH=.deps:. python3 -B core_word_examples.py

See the [search log](out/replay-core-word-bounds.txt) and
[attainment log](out/replay-core-word-examples.txt). These bounds are
specific to the stated core model. Earlier encoders already use
mixed modes and automatic detection. [Prior work](PRIOR.md) leaves
historical priority open.
