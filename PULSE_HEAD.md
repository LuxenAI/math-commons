# How cheaply can an encoding enter the two-character pulse?

An entry leaves the C++ reader exactly **·⊥** ahead at a complete
character boundary. The following minima permit arbitrary changes
of lead and C++ characters spanning multiple JS words.

| Entry quantity | Minimum | Lower bound with an unfinished C++ character at any JS word end |
|---|---:|---:|
| JS scalars | 32 | 37 |
| Raw bytes | 52 | 67 |
| Bits with version 1–9 counts | 871 | 1,067 |
| Bits with version 10–26 counts | 912 | 1,122 |
| Bits with version 27–40 counts | 944 | 1,124 |

The shortest text is unique. It admits 4¹² different byte strings,
of which just one has 52 bytes. Using that 52-byte entry, 33
[pulses](PULSE.md) and the first [tuned exit](TUNED.md) gives a
484-scalar, 957-byte test. At level L the [expanded grid](out/pulse-head/previous.png)
uses version 38 at 20,868 bits and the [paired grid](out/pulse-head/paired.png)
uses version 25 at 10,104 bits, **52.07% less area**. Both pinned
readers recover the identical text and correction level, and C++
recovers all raw bytes. The [plan](out/pulse-head/paired.txt)
contains the full input. The [cut test](cuts.py) and [two-reader
test](TRANSFER_FLOOR.md) independently certify the fixed-input
prices at every width. JS excludes every implicit plan, the first
character excludes a Latin-1 prefix and the paired test uses a
single window without prescribing any interior cut.

## Entry model

Use the [declared paired grammar](paired.py), [pinned readers](JOINT_FLOOR.md)
and clean text without U+FFFD or U+FEFF. Consider the portion from
the first difference of raw scalar boundaries up to the desired
lead within a single [excursion](QUEUE_FLOOR.md). At every interior
JS word end either a C++ prefix is unfinished or the completed
lead is strictly positive. At the end C++ has produced the entry
text followed by ·⊥. Charge the opening declaration, headers and
data in unpadded bits, at fixed count widths with overflow relaxed.
The start is ” on 15, leaving ± by the queue proof. A separate
optional euro on byte 80 before this entry costs 32, 40 or 40
additional bits. No aligned-copy assumption is needed for the
minima in the first table.

## Separating paths that use partial characters

Use the [two-way queue search](MULTI_LEAD.md) on the audited
1,203,932 transitions. Remember the ordered completed queue,
the unfinished prefix with its assignment, and the adjacent
assignment and mode. Set a flag whenever a prefix is nonempty.
The forward search includes the first ”. The reverse search starts
at ·⊥ with no prefix, cost zero and a dummy label (0,0). It charges
the final declaration and mode opening when first traversing a
retained word. A trailing sequence of Byte or packed copies can
start in reverse for the cheaper of the two openings. This may
leave the dummy assignment with mode Byte. The verifier extends the
[dominance tests](multi_lead.py) to both dummy labels. A flagged path
may replace an unflagged one at sufficient cost advantage. The
converse is forbidden.

| Metric | Forward F | Reverse B | Isolated upper charge M | Common keys before flag test |
|---|---:|---:|---:|---:|
| Narrow | 546 | 560 | 41 | 11 |
| Middle | 580 | 588 | 48 | 11 |
| Wide | 575 | 595 | 48 | 9 |
| Scalars | 14 | 22 | 1 | 5 |
| Bytes | 27 | 40 | 2 | 10 |

Cap Byte body charges at 16 bits, or two bytes in the byte test.
Use one per word for scalars. These lower charges admit the
[cut argument](QUEUE_MEET.md). At total cost ≤ F + B + 1 − M,
cut before the first word taking the forward cost over F.
The suffix including that word fits B even after restarting it.
If no word crosses F, use the empty suffix. One side must retain
the flag, but none of the common keys has it on either side.
This gives the last column of the first table.

## Entries with every C++ boundary complete

Here each word emits one or two C++ scalars. Use the audited native
edges with empty prefixes at both ends, adding all declared Byte
copies for native characters. A character with no native option
could only be copied forever. Packed changes on 25 would require
an unfinished prefix. Both target characters have native options.
Consequently every successful path is covered.

Apply [circular interval refinement](LEAD_SETUP.md) to these 77,006
labels. Descendants of each queued character occupy a nonempty
cyclic interval of the target. Try both rotations when labelling ±,
pass an interval unchanged to a single child and split it in order
for two. Prune only impossible ancestors by backward closure.
The resulting graph has 103 reachable queues before adding price
information. Weighted shortest paths give the first table, with
actual grouped conversions checked on the winning entries.

Tracing all minimizing predecessors by scalar count gives one text

    ”±腽鋺琥剡每藩·×·≠·☆·∵·◆·↑·∥·♂·■·←·∩·℃

Each dot independently copies itself as B7, A1A4, A150 or C2B7.
One choice of assignment and mode for each is respectively Byte 3,
Hanzi 30, Byte 28 and Byte 26. Each ends aligned and leaves the same
queue. The other twenty characters have forced bytes. The independent
byte search permits only B7 at the dots at its minimum.

## A sharp area limit with a fixed pulse and either tuned exit

Compare the [expanded price](optimize.py) X at wide counts with
the price Y of a paired plan at middle or wide counts. Require

* An entry as above, possibly preceded by the single euro.
  Each entry word must admit a [declared aligned copy](COUNT_FLOOR.md).
  Every C++ boundary at a JS word end must be complete. This last
  condition follows automatically for an entry costing at most
  1,121 bits at middle counts.
* At least one [canonical pulse](pulse.py), each using eleven
  Hanzi cells on 30 then one on 28, followed by either of the
  two [tuned exits](tuned.py). The first pulse may share an
  opening with the entry. The exit can use any declared parsing
  from the required lead.

Then **5Y − 2X ≥ 6,672** for middle counts and **≥ 7,092** for
wide counts. The restriction is on the paired plan making the
saving. An alternative parsing of the same input outside this
family need not satisfy the inequality.

For the proof, upper-bound X by copying each JS word with the same
text and bytes. For each possible final aligned label (assignment
and mode), keep the minimum cost of such a copy. On a new word
try all declared aligned labels, adding its body cost, 12 per
assignment change and the new header on any label change. Subtract
the new minimum from all finite values, retaining the normalized
vector as state. The amount subtracted is the increment dx.
The sum of increments is exactly this copy optimum.

Combine these vectors with the labelled queue and paired label.
Each edge also has its paired increment dy from the same pricing
rule on its actual label. Use weight 5dy − 2dx. The verifier finds
3,037 states and 26,008 edges. Weights may be negative. It checks
every difference inequality d(v) ≤ d(u) + weight(u,v) from a
zero-valued source, giving lower bounds by telescoping along every
path. For each terminal state append the first pulse by the same
recurrence. The normalized vector and both last labels make the
extra cost independent of earlier history.

| Portion | Middle minimum (Y, copy bits) | Wide minimum (Y, copy bits) |
|---|---:|---:|
| Entry | 1,856 (912, 1,352) | 2,016 (944, 1,352) |
| Through first pulse | 1,856 (1,128, 1,892) | 2,036 (1,164, 1,892) |

The optional euro contributes at least 5·40 − 2·40 = 120 extra.
Each further pulse costs 216 or 220 and has a 540-bit aligned
copy alternating assignments 30 and 29. Its contribution is at
least zero or 20 respectively. After the final 28 assignment
only 15 can supply the next C++ scalar. A declaration is forced.
The [independent window search](transfer_floor.py) begins with C++
two scalars ahead and JS at the start of the exit.

| Exit bytes | Wide declared aligned copy | Paired floor, narrow / middle / wide |
|---:|---:|---:|
| 113 | 1,772 | 1,536 / 1,672 / 1,720 |
| 114 | 1,812 | 1,568 / 1,712 / 1,760 |

Adding the smaller exit contribution proves the bounds. The H
entry, one pulse and the 113-byte exit attain both on the same
101 scalars and 203 bytes. At fixed widths X = 3,664 and Y = 2,800
or 2,884. The verifier renders both comparisons at level H and
checks both readers. These are fixed-width tests. Narrow Y alone
requires at least 871 + 212 − 28 + 1,536 = 2,591 bits, exceeding
9-L even after allowing the largest possible opening discount at
the first pulse.

## Version check

For a reduction from minimum expanded version a to b at level e,
X must exceed capacity(a − 1, e). Smaller count widths can only
decrease the aligned copy cost, and a fitting plan cannot reach
count overflow. Y must fit capacity(b, e). Thus the corresponding
affine bound cannot exceed

    5 capacity(b, e) − 2 (capacity(a − 1, e) + 1).

Compare all version pairs by the exact area ratio
(4b + 17)² / (4a + 17)², excluding quiet zones. Each row gives
the largest right side for a strictly better saving at that width.
Every value falls below the corresponding bound.

| Level | [Attained](TUNED.md) | Saving | Better pairs tested | Middle maximum | Wide maximum |
|---|---|---:|---:|---:|---:|
| L | 39 → 25 | 54.26% | 481 | 6,046 | — |
| M | 40 → 26 | 53.27% | 488 | 6,366 | — |
| Q | 37 → 25 | 49.72% | 513 | 6,126 | 7,006 |
| H | 37 → 26 | 46.22% | 536 | 6,302 | 6,886 |

Run `PYTHONPATH=.deps:. python3 -B -u pulse_head.py` on a
little-endian system with C++20 in the pinned environment.
The [script](pulse_head.py) rebuilds the [queue checker](multi_lead.cpp)
with QR_PULSE_HEAD enabled. See the [replay](out/replay-pulse-head.txt)
and [tuned replay](out/replay-tuned.txt). The area limit concerns
the specified family. Historical priority remains unverified.
