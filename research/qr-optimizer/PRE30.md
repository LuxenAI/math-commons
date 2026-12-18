# Four units of excess before shared Hanzi

Consider a forward [positive interval](NARROW_L.md) with a nonempty
queue q of high bytes (80–FF hex). A declared single-byte page D
is active, the marked middle dot has yet to occur and 52 retained
header bits remain. Suppose four units of base excess d, at most
30 non-ASCII Byte words, no ASCII and no greedy joins remain.

Opening shared Hanzi S on page 30 costs 28 bits. At least one more
assignment must follow the marked dot by [the terminal
catalogue](LAST_GROUP.md). It costs at least 24 bits. Thus the only
remaining labels are zero or more words of D, then S including the
dot, then one final assignment. As in [SPAN35.md](SPAN35.md) that
assignment is a single-byte page C ending in alignment. C alone
spends at least three d below 87 words. Every future emission is
high, so each base spelling must also be high.

## Working back across D

Start at the entry to S. Take the pre-dot prices at three d from
[ENTRY_SPAN.md](ENTRY_SPAN.md) and at four d from
[SPAN35.md](SPAN35.md), retaining high queues with at most 30 C
words. Keep both prices when a queue occurs in both tables. A
cheaper four-d suffix might leave too little d for the preceding
D words. Ignore the join constraints in S and C and at both ends
of the remaining D run.

For a D word with base spelling x, emitted byte y and resulting
queue r, the equation q+y = x+r forces y to be the last byte
of r. Prepend x to the rest of r to recover q. Charge one Byte
word and the d of x. Only words costing zero or one d can occur.
A word's mask lists all base assignments spelling its scalar as x.
With no joins left, the greedy intersection must fail on every
future word and each new mask replaces the previous one. Hence
each pair of consecutive future D masks must be disjoint, which
is also testable in reverse.

Process states in increasing order of total D and C words. Store
the queue, d spent and most recently prepended mask (initially
zero). At the same state, all further prepends available at a later
arrival are available at the earlier one. For each queue keep the
least count over d and masks as a lower bound. Absence excludes
a completion within 30 words. A surviving count need not be
attainable under all original constraints.

| D assignment | Priced queues | Maximum queue length |
|---:|---:|---:|
| 4 | 78,852 | 10 |
| 6 | 236,573 | 10 |
| 7 | 45,053 | 10 |
| 22 | 47,065 | 10 |

## Replay

After [setup](README.md) and the prerequisites of the two suffix
tables, run the following commands.

```sh
python3 entry_span.py
python3 span35.py
python3 pre30.py
```

The [verifier](pre30.py) derives masks from the scalar mappings
and compares all [407,543 prices](out/replay-pre30.txt) with those
of the C++ traversal built from the serialized transition catalogue.
Enable the filter with `-DQR_PRE30` alongside `-DQR_SPAN37` and
`-DQR_SPAN35`. It applies only to the four pages in the table.

On row 130 of the tight 657-L search the retained pattern was
`104 21 15 35 0 4 5 6 0 1`. Adding both the SPAN35 and PRE30
filters to the SPAN37 traversal reduced forward visits from
1,753,570,203 to [337,490,336](out/replay-pre30-L657.txt), an 80.8%
reduction. This includes the retry with exact Byte counts. Both
runs excluded this row, with zero reverse visits. Use
`python3 expanded_prices.py --case L 657 --tight --rows 130 130`
with the indicated flags enabled to check the row. This measurement
covers one pattern only.
