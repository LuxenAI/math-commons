# Testing cheap prefixes before expanding a suffix

This is a pruning lemma for the [periodic search](PERIOD.md).
Use score F = 3Y − 32t, with t equal to Byte bytes beyond one
per Byte scalar. The main search works backward from the exit
of a positive interval in either orientation. At a suffix with
no marked dot so far, the **prefix still has to supply a mark**.
Can any prefix get to its exact queue for the price remaining?

## A small forward calculation

In [the optional filter](period_early.inc) store the minimum body
score for each positive queue and a bit saying whether the prefix
has used a mark. Ignore headers, labels and t residue. Start with
all legal growing steps, including boundary crossings. For every
positive queue q try every matching pair of words x, y where x
is a strict word and y an expanded one. The next queue r satisfies

    q y = x r.

The first bytes of x either lie entirely in q or begin with all
of q. Indexing by full x and its proper prefixes covers both cases.
Allow free ASCII rotations and the same extra UTF-8 identities as
in the inverse search. Four-byte identities cost zero and preserve
length. All increases in queue length cost positive score.

Use a ceiling of 97 points and keep a reserve of 39 while a mark
is still needed. Every path within the ceiling appears in this
relaxation at a price no greater than its true body price. At
a common queue and mark bit a cheaper prefix admits all the
same continuations. This gives the following table sizes.

| Orientation | Before mark | After mark |
|---|---:|---:|
| Forward | 108,709 | 10,926 |
| Reverse | 100,051 | 2,177 |

## What a suffix must reserve

The first declared label in the retained interval cannot share
the first marked run. This is the initial AE or B1 check in
[the original proof](PERIOD.md). Thus the prefix with a Byte start through that
mark owes at least a declared Byte opening, 72 or 96 points.
For a native start at middle widths see the [six-point check](PERIOD_PHASE.md).
The mark itself additionally requires the declared shared Hanzi
opening of 84, 90 or 96 points.

The inverse suffix has already paid for opening its own first
label. If that label uses assignment 30, allow the **entire**
marked opening to be shared. In every other case the two
prefix openings are owed in full. A further prefix run sharing
the suffix label could have zero marginal opening cost. Dropping
its opening altogether still preserves these two earlier charges.

Subtract the required opening points from the allowance left
after the suffix. Above 97, skip the test. Otherwise require a
marked prefix at exactly that queue within this body allowance.
This is valid even on a path with extra declarations, count
splits, ASCII or multiple marks.

## Measured effect

Compile with QR_PERIOD_EARLY. Each comparison rebuilds the
catalogue, compares both directions' minimum scores and checks
the complete ordered contact lists and call counts for equality.
The filtered column includes all 221,863 forward table entries.
Counts describe states, not wall time.

| Band and ceiling | Contact paths | Original | With filter | Reduction |
|---|---:|---:|---:|---:|
| Narrow 575 | 163 | 20,762,169 | 1,939,442 | 90.66% |
| Middle 653 | 70 | 35,349,994 | 3,430,044 | 90.30% |
| Wide 659 | 70 | 35,225,982 | 3,416,794 | 90.30% |
| Narrow 576, residue zero | 27 | 20,762,306 | 1,939,475 | 90.66% |

Run `python3 period_early.py` after [setup](README.md).
See the [recorded comparisons](out/replay-period-early.txt).
Historical priority is unverified.

## The first ASCII rotation

The inverse distances allow free rotations of ASCII bytes. When
reconstructing paths, check the first possible real rotation
before taking another non-ASCII step. It would require a low byte
at the front of the queue. Its payload costs at least eight bits
for a single Byte scalar. A standalone Numeric or Alphanumeric
segment together with its opening costs more than eight. The
retained price accounts only for openings of non-ASCII groups,
so the neutral header is available in full for this argument.

At that prefix, the first non-ASCII label of the suffix must
still exist. An ASCII word has equal length on both sides and
cannot itself end a positive interval. Its rotation to the back
is already included for free in the inverse distance for the
current queue and that suffix label. Thus the inverse distance,
adjusted for a shared opening, must leave at least 24 points.
The forward reconstruction checks **every** possible next label
and raises an error if this can occur. It does so before choosing
the next non-ASCII word. Checking only the paths that complete
without rotations would not suffice. The test does not require
a successful completion with the low byte in place.

The narrow check through 608 and the two wider checks through
653 and 659 both ways pass, as does the separate residue-one
check at 640. Extra ASCII at the aligned ends is accounted for
in the individual proofs.
