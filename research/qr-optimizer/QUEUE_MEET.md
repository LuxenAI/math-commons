# A sharp cost for differing character boundaries

A successful [declared paired plan](paired.py) in which the two
readers end **any** corresponding Unicode scalar at different byte
offsets needs at least **1,094 unpadded bits**. The sharp minima at the three
widths are **1,094, 1,168 and 1,218 bits** respectively. The smallest Model 2 versions admitting
such a plan are **7-L, 8-M, 10-Q and 12-H**.

This is an extremum for a specified mechanism. It does not require
that using the mechanism improve the price on that particular input.
The [33-character construction](boundary_example.py) has 63 bytes.
The C++ reader returns ”± from A1 B1 under assignment 15 while
the JavaScript reader returns ” from a single Hanzi cell. At the
end E6 AF 94 E4 BA A5 supplies 比亥 in C++ and 豈比亥 in JS.
Both readers return the same complete text at the same correction
level and C++ returns every prescribed byte.

| Level | Smallest divergent example | Bits | Capacity | Same input aligned | Aligned bits |
|---|---|---:|---:|---|---:|
| L | [7](out/boundary/divergent-L.png) | 1,094 | 1,248 | [5](out/boundary/aligned-L.png) | 764 |
| M | [8](out/boundary/divergent-M.png) | 1,094 | 1,232 | [6](out/boundary/aligned-M.png) | 764 |
| Q | [10](out/boundary/divergent-Q.png) | 1,168 | 1,232 | [8](out/boundary/aligned-Q.png) | 764 |
| H | [12](out/boundary/divergent-H.png) | 1,168 | 1,264 | [9](out/boundary/aligned-H.png) | 764 |

A second bound compares a divergent plan of price Y with the minimum
price X under the **original base grammar** at any specified width.
Take s = 4 if X uses versions 1–9 widths and 5 otherwise. Then

    sY − X ≥ 2,028.

This transfers the [minimum prices over all starting versions](PAIRED_BITS.md).
The constant 2,028 is a lower bound without an optimality claim.

## Domain and state

Use the [pinned reader and paired grammar assumptions](OFFSET_COST.md).
All five ordinary data modes are available. Allow arbitrary changes of
lead and all native JS options, including Hanzi with no aligned declared
copy. A declaration must land at a complete word boundary in both
readers. The theorem does not cover arbitrary additional QR extensions,
camera reliability or other decoders.

Take an interval between successive simultaneous text and raw
alignments with at least one differing scalar end inside it. Clip
the stream to these JS words. Charge the first declaration and
segment header to their original occurrences, even if the first
word was in the middle of a segment. No other interval is charged.
The [endpoint proof](BLOCK_FLOOR.md) and [conserved count](QUEUE_FLOOR.md)
give the following facts.

* At each JS word end C++ has completed at least as many scalars.
  Let q be the queue of completed characters in excess of JS,
  and p the raw prefix of the next, unfinished C++ character.
  The pair cannot be empty inside the interval.
* The first word is ” on 15 in Hanzi, giving q = ± and empty p.
  At the other end the last three words are 豈比亥 or 姣比亥
  on 26. They start with q = 豈 or 姣 respectively and empty p.
* A queued character with neither a native nor a packed spelling
  is inactive. The queue contains exactly one inactive character
  when p is nonempty on 20, and none otherwise. No supplementary
  C++ outputs are possible except identical UTF-8 Byte copies.

If the queue is nonempty its head supplies the next JS character.
For a JS word x that completes C++ text t and leaves prefix r,
remove the head and append t. If the queue was empty, t must
instead start with the JS character, which is removed from t.
The prefix must then have been nonempty on 25 or 26. Enumerate
all possible native or packed words against the proper prefixes
of their own C++ spellings. No valid Byte word can continue that
prefix. All positions are measured in Unicode scalars.

## Two ways of charging the same path

Count a header when the mode or assignment changes and a declaration
on a change of assignment. Count both on the first word. Merge
consecutive equal modes on the same assignment, relaxing count overflow.
Use these lower charges per JS word, even on longer Byte spellings.

| Charge | ECI | Kanji header / word | Hanzi header / word | Byte header / word | Packed header / word |
|---|---:|---:|---:|---:|---:|
| Narrow bits | 12 | 12 / 13 | 16 / 13 | 12 / 8 | 13 / 3 |
| Middle bits | 12 | 14 / 13 | 18 / 13 | 20 / 8 | 15 / 3 |
| Wide bits | 12 | 16 / 13 | 20 / 13 | 20 / 8 | 17 / 3 |
| sY − X | 48 | 48 / 12 | 64 / 12 | 48 / 0 | 39 / 9 |

The first three lines follow directly from the mode prices. For the last
line apply the [aggregate bound](AGGREGATE.md) to the entire symbol
before keeping only this interval. A native cell pays at least
13s − (8s + 8), a Byte byte at least zero. Each packed segment
pays s times its header less the copied base header, plus s−1
times its body. Each packed letter contributes at least three body
bits. The checker tests all nine width combinations. Every charge
discarded outside this interval is nonnegative.

## Forward and reverse searches

The [forward search](queue_cost.py) uses the state (assignment, mode,
p, q). It enumerates native words and all shifted possibilities
on 20, 25 and 26. A Byte or packed word that simply reproduces its
character at an aligned C++ boundary rotates q. Relax these copies
to a common mode with the lesser header and body charges and let
them keep the current assignment. All necessary changes between
the other words are still charged at most once. When a copy joins
a shifted 20 Byte segment only one opening is needed. A copy that
leaves a singleton unchanged may be omitted. A noncopy packed word can occur only on 25,
where a zero byte would be needed to copy any ASCII scalar.
Consequently an adjacent packed copy really does require a separate
opening. A shifted 20 Byte word cannot directly follow an aligned
copy because that copy leaves no pending prefix. Native matches can
still rotate the queue at their within-segment cost.

The [reverse search](queue_meet.py) starts with the entire terminal
triple including its openings. It charges the header of each segment
and the declaration of each block at their rightmost words. At an
empty prefix allow all rotations at zero cost, so aligned identity
words may be deleted. Deletion cannot increase the required headers
or changes. With an unfinished prefix no free rotation is allowed.

For a positive incoming lead, remove the emitted suffix t from the
current queue and prepend the previous JS character. Each step
emits at most two C++ scalars. The incoming raw prefix r, JS bytes
x and outgoing prefix p obey

    r + x = C++ encoding of t + p.

* For aligned direct transitions tabulate all native words through
  the pinned C++ converter. On 20, entering a shift emits a high
  singleton and leaves a lead. Continuing it finishes a pair and
  leaves another lead. Only consuming the inactive singleton can
  close the shift. Enumerate all valid Shift JIS pairs, including
  mappings with more than one spelling.
* On 25 and 26 the encoding of t is unique. Split the right hand
  side of the equation at every possible boundary leaving a
  one- or two-byte JS word. A nonempty r must be a proper prefix
  of the first emitted scalar. If no scalar ends, r must be empty
  because packed 25 uses one byte and native 26 uses two with at
  most three bytes per scalar. Include every compatible JS label.
* Reverse the separate zero-lead table directly. For a nonempty
  p the adjacent assignment is forced.

The [independent transition audit](queue_audit.py) verifies both
lookups on 1,189,724 changes. These include 32,909 from aligned
positions, 135,084 from shifted 20, 562,998 from shifted 25 and
458,733 from shifted 26. It checks the zero-lead transitions
separately. See [the audit output](out/replay-queue-audit.txt).

All moves cost nonnegative integers. The searches retain the
least cost per state. A cost cutoff is the only search horizon.
No cutoff is imposed on queue length, word count or changes of lead.

## Why the two cutoffs suffice

Let F and B be the forward and reverse budgets. Let M be the
largest charge for one isolated word with both openings.
If the total nominal cost is at most F + B + 1 − M, take the
first internal word whose inclusion would exceed F, stopping
before the final triple. Cut immediately **before** that word.
The preceding prefix fits F. After that word at least F + 1 is
spent. Starting a fresh suffix there with the crossing word included
therefore costs at most M + total − (F + 1) ≤ B. If there is no
crossing word, cut just before the triple, which fits B by itself.
The initial word fits F in either case.

Thus the two sets must share at least one (p,q) after forgetting
the adjacent labels and allowing cyclic rotations of q only when
p is empty. The [replay](out/replay-queue-meet.txt) gives disjoint sets.

| Quantity | F | B | M | Forward keys | Reverse keys | Lower bound |
|---|---:|---:|---:|---:|---:|---:|
| Narrow price | 509 | 624 | 41 | 325,320 | 1,503,568 | 1,094 |
| Middle price | 541 | 668 | 43 | 330,334 | 2,768,416 | 1,168 |
| Wide price | 565 | 696 | 45 | 298,533 | 2,939,329 | 1,218 |
| sY − X | 960 | 1,190 | 124 | 4,270 | 34,361 | 2,028 |

This also proves the version statement. Versions 6-L, 7-M and
9-Q have capacities 1,088, 992 and 1,056 bits. For versions 10
and above the middle floor exceeds 11-H's 1,120. Even just adding
the two extra bits on each of at least [15 segments](QUEUE_FLOOR.md)
to the narrow bound would give 1,124 and exclude this version.
The [physical replay](out/replay-boundary.txt) attains all four
version bounds.

```sh
export PYTHONPATH="$PWD/.deps:."
python3 -B queue_floor.py
python3 -B queue_audit.py
python3 -B queue_meet.py
python3 -B boundary_example.py
python3 -B paired_bits.py
```

The derivation is specific to this experiment. The [prior-work
review](PRIOR.md) does not establish historical priority.
