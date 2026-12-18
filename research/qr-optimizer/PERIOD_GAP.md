# Seven unattainable prices above the periodic minimum

Fix the [two Model 2 grammars](README.md) and the count widths.
Each input specifies Unicode text and the exact concatenated bytes.
Require a strict spelling. Consider an expanded spelling that

* uses at least one Hanzi cell incompatible with the strict grammar,
* minimizes bits for its input among **all** expanded spellings, and
* has t ≥ 1 extra bytes in Byte mode, summed as length minus one
  per Byte-mode scalar.

Write P for the [periodic minimum](PERIOD.md) at that t and width.
**Its price Y equals P or is at least P + 8.** Both values occur for
every t where they fit. In particular the next price is separated
by a whole byte, even though native cells cost 13 bits and several
header prices are possible. Optimality is essential.

## Excluding the intervening prices

Let T be the row of lower bounds on F = 3Y − 32t, in residue order
0, 1, 2, from the periodic proof. Suppose Y ≤ P + 7. For a declared
spelling retain the positive interval around a marked dot in the
orientation of that proof. Let i be its residue and j the total
residue. The omitted Byte bodies contribute at least
R = [0,16,8][(j−i) mod 3]. Then

    T[i] + R − T[j] is either 0 or 24.

Thus it is zero, leaving at most 21 points. A further declaration
or data header costs at least 36 points. A native cell costs 39.
A singleton Byte body, including a rotated ASCII byte, adds 24
without helping with residue. Numeric or Alphanumeric data need
an extra header. Therefore all omitted material consists of Byte
words of length 2 to 4 extending existing segments. Their total
score equals R, since each such score is congruent to 16 times its
residue modulo 24. In particular the retained path has **no ASCII
rotations**, and its own score must be T[i] + 3d for 0 ≤ d ≤ 7.

Run the inverse search from [the periodic proof](PERIOD.md) through
the largest T plus 21. The reverse orientation never reaches entry.
For the forward orientation reconstruct all paths using the suffix
test from [the equality proof](PERIOD_FIT.md), allowing an inverse
distance **at most** the remaining allowance after adjusting the
opening. Test exact remaining score at the exit. This includes
paths whose suffix alone is suboptimal. A distance is used only to
prune, so reaching a state along a cheaper prefix does not suppress
a more expensive solution. The call limit raises an error if reached.

| Widths | Ceiling | Calls | Boundary crossings | Aligned paths |
|---|---:|---:|---:|---:|
| 1–9 | 551 | 1,801 | 32 | 3 |
| 10–26 | 629 | 936 | 0 | 2 |
| 27–40 | 635 | 936 | 0 | 2 |

For implicit spellings repeat the periodic check through 635.
The UTF-8 searches still visit 24 and 35 states. The split limits
are 341 and 342 including the duplicated header allowance of 48.
Latin-1 has 835 and 420 queues, Shift JIS has 1,671 and 3,120.
Neither yields a marked join.

The 32 crossings all end with strict E0B898 opposite B8 on page 13.
The strict stream leads by one byte. Page 13 has only singleton
words, so it cannot recover alignment, and changing page is too
expensive. Two aligned paths at each width give exactly the
[equality cases](PERIOD_FIT.md).

## A third aligned path and a one-bit version change

The remaining narrow path costs **209 bits**, t = 3, P = 206.
It encodes `ط·ЁぇГСџ` with bytes D8B7A1A4A7A7A4A7B3D19F.

| Expanded segment | Bytes | Strict replacement | Bytes |
|---|---|---|---|
| Byte 26 | D8B7 | Byte 24 | D8B7 |
| Hanzi 30 | A1A4 | Byte 7 | A1 |
| Byte 29 | A7A7A4A7 | Byte 29 | A4A7A7A4A7B3 |
| Byte 7 | B3 | Byte 26 | D19F |
| Byte 22 | D19F | | |

The columns are separate segment lists. The strict replacement
costs **184 bits**. The only possible exterior extends the initial
UTF-8 segment, since page 22 has only singleton words. Copy the
prefix verbatim as a separate UTF-8 run before the replacement.
It already has a legal start and uses no more than the original
count. Even with its extra 24-bit opening the replacement costs at
most 208 plus the prefix data. This excludes optimality.

With two copies of 😀 before that text the [candidate](out/period-gap/2-L-candidate.png)
takes 273 bits at 3-L. The [minimum](out/period-gap/2-L-minimum.png)
takes exactly 272 at 2-L. This removes 216 of 841 modules, **25.7%**.
The strict and expanded optimizers agree on the smaller price.
The replay checks eleven such version changes with both readers,
keeping level fixed in each pair. At 9-M the candidate misses by
one bit at narrow widths, then uses 1,491 bits at 10-M. The
[broader projection](PROJECTION.md) independently matches the
smaller prices for all eleven inputs.

## Attaining the next price

Append lowercase ASCII `a` and byte 61 to the single-dot example
of [the periodic construction](PERIOD.md). The last segment on
page 15 absorbs the byte for eight bits. This scalar only uses
Byte mode and only the word 61. Deleting it leaves a factorization
of the original input, which has no implicit alternative even
before the guess checks. The last byte therefore costs at least
eight bits. The forced UTF-8 prefix is unchanged, so the argument
works at every length allowed by capacity.

## When both spellings must fit

In these seven cases the largest t from the periodic bound would
force equality since fewer than eight bits remain. The strict
[price at equality](PERIOD_FIT.md) then exceeds capacity.

| Version and level | Excluded t | Capacity | P | Least strict at P | Next price |
|---|---:|---:|---:|---:|---:|
| 9-M | 120 | 1,456 | 1,454 | 1,528 | 1,462 |
| 26-L | 1,009 | 10,960 | 10,960 | 11,064 | 10,968 |
| 26-M | 778 | 8,496 | 8,496 | 8,600 | 8,504 |
| 26-Q | 547 | 6,032 | 6,032 | 6,136 | 6,040 |
| 26-H | 428 | 4,768 | 4,768 | 4,872 | 4,776 |
| 40-M | 1,731 | 18,672 | 18,666 | 18,768 | 18,674 |
| 40-Q | 1,230 | 13,328 | 13,322 | 13,424 | 13,330 |

These are exclusions. Attainability at the preceding t is a separate
question. Run `python3 period_gap.py` after [setup](README.md).
See the [replay](out/replay-period-gap.txt). Historical priority
has not been established.
