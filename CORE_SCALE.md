# Exact length prices at peak lead two

For the [standalone marked core](CORE_PEAK.md) whose completed lead
reaches two and never exceeds it, the cheapest price eventually grows
by **4 bits and 12 bits on alternating steps** at versions 10–40.
The same formula gives the maximum length at every QR capacity.

The model requires clean BMP text, one scalar per JS word, declared
assignments and a whole ECI 20 block `81 61` when C++ is one scalar ahead
of JS. JS reads ∥ and C++ reads ‖. The minimum at each length ranges
over all admissible text and raw bytes in this class. The formula does
not apply to arbitrary QR text or unrestricted peak lead.

## A one-version saving on the same input

Take [these 66 scalars and 131 bytes](out/core-scale/66-kanji.txt).
Changing the isolated word to Kanji preserves both strings and level H.
Both readers verify both images.

| Mode of the isolated word | Unpadded bits | Smallest symbol | Grid |
|---|---:|---|---:|
| Byte | 2,029 | [17-H](out/core-scale/66-byte.png) | 85 × 85 |
| Kanji | 2,020 | [16-H](out/core-scale/66-kanji.png) | 81 × 81 |

The 16-H capacity is 2,024 bits. The new grid has **9.19% less area**
before quiet zones. This is a comparison with the marked block's mode
specified. The 66-scalar lower bound below already allows either mode.
In any plan requiring Byte there, changing that one whole block to
Kanji saves 3, 9 or 7 bits by width band. This preserves the lead, raw
bytes and both outputs. Hence the floor with a required Byte occurrence
is higher by at least that amount. The two displayed plans meet their
respective floors. The checker tests capacities using each version's
own widths.

## Formula

Write n = 64 + r. The [length bound](CORE_ORDER.md) requires r ≥ 0.
The minimum price is **B + 8r + f(r)**, with the following values.

| Versions | B | r = 0 | r = 1 | r = 2 | r = 3 | Even r ≥ 4 | Odd r ≥ 5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1–9 | 1,883 | 0 | 8 | 10 | 12 | 12 | 12 |
| 10–26 | 1,994 | 0 | 8 | 10 | 18 | 16 | 20 |
| 27–40 | 2,072 | 0 | 8 | 10 | 18 | 16 | 20 |

The lower bound holds at all lengths. The construction attains it
whenever r fits in a single Byte count, through 255 at narrow widths
and 65,535 at the other widths. This covers every possibly fitting
symbol. Even the base price exceeds 9-L capacity. Prices beyond a
band's capacity describe unpadded streams only.

| Scalars | Versions 1–9 | Versions 10–26 | Versions 27–40 |
|---:|---:|---:|---:|
| 64 | 1,883 | 1,994 | 2,072 |
| 65 | 1,899 | 2,010 | 2,088 |
| 66 | 1,909 | 2,020 | 2,098 |
| 67 | 1,919 | 2,036 | 2,114 |
| 68 | 1,927 | 2,042 | 2,120 |
| 69 | 1,935 | 2,054 | 2,132 |

Each column is strictly increasing, so the same price applies if at
least n scalars are required. The [capacity table](out/core-scale/capacity.csv)
checks all 160 version and correction-level combinations. The checker
serializes a maximum-length witness in all 113 feasible cases.

| Version 40 | Maximum scalars | Bits | Capacity | Next length needs |
|---|---:|---:|---:|---:|
| [L](out/core-scale/40-L.png) | 2,758 | 23,640 | 23,648 | 23,652 |
| [M](out/core-scale/40-M.png) | 2,136 | 18,664 | 18,672 | 18,676 |
| [Q](out/core-scale/40-Q.png) | 1,468 | 13,320 | 13,328 | 13,332 |
| [H](out/core-scale/40-H.png) | 1,078 | 10,200 | 10,208 | 10,212 |

All four verified endpoints leave eight bits. One more scalar requires
twelve additional bits.

## Constructions

Start with the [64-word witnesses](CORE_PEAK.md). Positions below are
zero-based in that original list. Each inserted word or complete cycle
restores the ordered queue and leaves the required event intact.

* For r = 1, copy 襍 as `E8 B5` in the preceding Shift JIS Byte run
  before position 55. This adds 16 bits.
* For r = 2, insert 模′ as `96 CD 81 8C` before position 43. Both
  are aligned cells extending an existing Kanji segment on 20. They
  rotate the pending pair once each, at 13 bits apiece.
* For r = 3 at middle and wide widths, combine the two insertions.
* For even r ≥ 4 at middle and wide widths, replace the aligned ÷
  Byte word at position 20 by ÷ followed by r/2 copies of §÷ on
  Latin-1 page 3. Each added pair rotates the two waiting characters
  back to their old order. The Byte header remains, and two additional
  declarations cost 24 bits. Replacing a two-byte ÷ with one byte
  saves eight. The net increase is 8r + 16.
* For odd r ≥ 5 and for all r ≥ 3 at narrow widths, insert r copies
  of ± after the initial ”. Each is `B1` in one new Byte segment on
  the existing page 15. Both readers copy the pending ±, leaving it
  pending again. The added cost is one Byte header plus 8r.

## Why the search can subtract eight bits per scalar

Use the [ordered word graph](CORE_BITS.md), including the self-loops
restored in [core_peak.py](core_peak.py). Call the Numeric and
Alphanumeric alphabet A. In a viable peak-two core, **every packed
segment contains only one scalar**. This matters because long digit
runs could otherwise cost much less than eight bits per scalar.

Consider the first nonempty queue consisting entirely of characters
from A. The initial queue is ±. Taking away a character in A cannot
create the first such queue from a queue containing another character.
An aligned copy only rotates the queue. If a character outside A is
consumed with no previous unfinished prefix, the table checks that
the only change giving no output outside A emits nothing and leaves
an unfinished UTF-8 prefix. A remaining packed character cannot continue
that prefix. With a previous prefix, a shifted Shift JIS pair never
produces a character in A. A nonzero UTF-16BE high byte or a continued
UTF-8 scalar also produces a non-ASCII character. The [byte audit](CORE_BYTES.md)
excludes zero bytes in the changing words.

An empty queue with an unfinished prefix is a separate case. After
matching the current JS scalar, the only nonempty outputs consisting
entirely of A are singletons at a complete boundary. The checker
enumerates eleven such word and prefix combinations. A singleton of
this kind is dead. No native word is available. Apart from copying,
the only change packs it on 25 and leaves the queue empty with a
nonzero high byte. Each possible continuation matching the next JS
letter again leaves an empty queue with a nonzero high byte. It can
never complete the core.

Consequently a queued packed letter must be followed by a nonpacked
letter already in the queue. The empty-queue matches cannot supply a
packed letter either. For a singleton packed segment use the smaller
Alphanumeric header and relax the payload to three bits. Subtract
eight bits per scalar and transfer six bits from that header to the
payload. The adjusted packed payload is one bit. All adjusted prices
are nonnegative. Native cells now cost five payload bits, and a Byte
word of k octets costs 8(k − 1).

## Certified lower bound

Use the adjusted price D = bits − 8n throughout. Split at the isolated
block, which requires independent declaration and header charges on
both sides. The two suffix columns below distinguish paths that never
reach two in the suffix from those that do.

| Widths | Approach A₀ | Event | Suffix without peak | Suffix with peak S |
|---|---:|---:|---:|---:|
| 1–9 | 124 | 29 | 972 | 1,218 |
| 10–26 | 130 | 31 | 1,064 | 1,321 |
| 27–40 | 136 | 33 | 1,124 | 1,391 |

Let H be the original Byte header, 12 or 20 bits. Search the approach
through adjusted price 429. No arrival with an earlier peak occurs in
that range. Adding 430 to the cheaper suffix column already exceeds
A₀ + S + H. Thus only the suffix needs to reach two in a candidate
below the largest claimed surcharge. Every relevant approach below
A₀ + H has eight words. The [ordered opening bound](CORE_ORDER.md)
rules out fewer, and longer visits are tested by the length rule below.

The suffix search starts at ‖ and works back from the two forced
terminal triples. Every adjusted suffix price below S + H has a cut
within the indicated budgets. As in [the bit proof](CORE_BITS.md),
the increase for a crossing step plus the rebate for joining the two
halves is at most its isolated price W. The budgets sum to S + H + W − 2.

| Widths | Forward | Reverse | W |
|---|---:|---:|---:|
| 1–9 | 615 | 653 | 40 |
| 10–26 | 665 | 722 | 48 |
| 27–40 | 695 | 762 | 48 |

The [checker](core_scale.py) keeps the pending page and bytes, ordered
queue, adjacent label and peak flag. At each state keep visits in
increasing adjusted price. For each parity separately, a new visit
must improve the largest scalar count. A count of 60 or more is
represented by 60 for even counts and 61 for odd counts. This preserves
parity and all comparisons with the six thresholds 55 through 60, even
after appending further steps or joining two halves. At a complete
boundary where every waiting character has a one-byte copy in the
current Byte mode on the same page, the count can immediately saturate
at its own parity. Two copy steps restore either a singleton or a pair
for zero adjusted price. Each price bucket runs to closure to include
all other zero-cost steps.

Discard a visit costing at least H more than the cheapest visit at
the identical state. For a different adjacent label, allow another
12 bits plus the lost adjusted header before discarding. First consider
only the minima for each peak flag, without a length condition. These
tests cannot lose a cheapest path because the replacement would be
strictly cheaper. This establishes both suffix columns. Now consider
the flagged suffix below S + H. A replacement saving H or more would
contradict the just-established minimum S regardless of length. All
other discarded visits have an equal or cheaper substitute at least
as long, of the same parity. This is why the count rule also proves
lower bounds for each length threshold.

The approach has eight words and the event one. For suffix lengths
55, 56, 57, 58, 59 and 60, respectively, test all joins having at
least that length and the same parity. Take the smallest excess over
S, capped at H. The replay yields exactly the six f values in the
formula. The final two tests cover every larger length of their parity.
Finally A₀ plus the event plus S equals B − 8 × 64, giving the claimed
price after restoring eight bits per scalar.

## Replay

From the project root in the [pinned setup](CORE_ORDER.md#replay), run

```sh
PYTHONPATH=.deps:. python3 -B core_scale.py
```

The [recorded run](out/replay-core-scale.txt) includes the three searches,
the capacity sweep and 18 PNG checks. It uses the existing Python graph
and reader dependencies. The narrow-width examples are priced at
version 9 and rendered at 11-L for decoder verification. Historical
priority is unverified.
