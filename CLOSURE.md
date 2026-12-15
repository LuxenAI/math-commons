# Sharp bounds for a shifted interval with singleton Byte data

Use the declared incompatible case of [the QR comparison](README.md).
Take a base spelling and an expanded spelling of the same text and
payload. Use the positive interval containing the exceptional middle
dot from [the onset proof](ONSET.md), keeping its orientation.
A positive interval starts and ends at alignment or a crossing,
with the expanded bytes ahead at every interior scalar cut. Require
the following conditions on the interval.

* All non-ASCII words in expanded Byte mode have length one, so t = 0.
* The total d is at most one. Each base word x contributes its length
  minus one, with a further unit deducted for a two-byte word eligible
  for strict Kanji or Hanzi.

At narrow count widths **at least 128 bits of declarations and segment
headers** are required on the retained non-ASCII labels. Even allowing
the interval to be part of a longer segment, its data and retained
headers cost **at least 274 bits**. For an expanded plan of minimum
price for its full input the **total is at least 287 bits**. All three
bounds are attained, with different examples allowed for different
claims. The statements concern the specified grammars. They do not
apply to all Model 2 symbols. Historical priority is unverified.

## Five possible bytes before a change of mode

The [catalogue](NARROW_L.md) allows no reverse start when t = 0.
A forward start must be an ordinary or shared Hanzi cell. The
expanded word has length two and the base word has length one,
so this starts at alignment. To close, a base word must be longer
than its expanded word. Since d ≤ 1 the base length cannot exceed
two. Closure must be at alignment and must use a two-byte base word
ending in its one-byte expanded spelling. The catalogue checks that
these terminals spend one d and use a declared single-byte page C.
Every earlier step therefore spends zero d.

Write q for the nonempty unmatched expanded bytes and r for the
next queue. Each transition consumes x and emits y with q+y = x+r.
After the first Hanzi cell the only residuals are A6, AE and B1.
While only Hanzi cells are used, q stays in the alphabet

    A1  A6  AE  B1  C0

An identity x = y preserves the multiset of bytes, including when
it overlaps itself. Among all zero-d nonidentity Hanzi rules with
the first byte of x in that alphabet there are just four distinct
byte substitutions.

| Base x | Expanded y |
|---|---|
| A1 | A1 A6 |
| A1 | A1 AE |
| A1 | A1 B1 |
| B1 | A1 C0 |

All output bytes stay in the set. None of these rules or identities
can supply the exceptional dot. ASCII cannot be the first departure
since it would have to match a high byte. The enumeration in
`hanzi_closure.py` checks both Hanzi tables against the base spellings.

## The header bound

There must be a departure before entering the shared Hanzi segment S
that contains the dot. The first segment costs 28 bits. Leaving the
Hanzi pages costs at least 24, since neither 29 nor 30 offers a
non-ASCII singleton. Returning to S costs 28. After S, switching
directly to a single final C would contradict the [pair lemma](PAIR_L.md).
Even a very long C exit needs at least two d. The replay checks
this directly with zero charge for word count.
There must therefore be at least two assignment changes after the
marked segment. Each costs at least 24, since the final C has only
Byte mode. This proves

    28 + 24 + 28 + 24 + 24 = 128.

For the numerical searches, a candidate below 287 bits has fewer than
36 non-ASCII Byte words. In the version 10 application there are
fewer than 128. To remove any length assumption for the header claim,
the checker runs the same [two-mark recurrence](pair_l.py) with step cost
equal to d alone. This check is part of the replay.

The 24-scalar example in `hanzi_closure.py` has four Hanzi cells and
20 singleton Byte scalars. The assignments are 29, 4, 30, 6 and 22.
Every interior cut is positive. The expanded price is
128 + 4 × 13 + 20 × 8 = **340**, with exactly 128 header bits.
The base needs 584 bits at the same width. At H the grid goes from
version 8 to 5. The checker verifies all four correction levels.

## Why another 13 bits can be necessary

Charge 28 header bits and 13 data bits for the first retained ordinary or shared
Hanzi cell. If the next non-ASCII word does not continue that same label,
an optimal full plan must have paid at least 13 additional bits.
When an earlier cell in that segment lies outside the interval,
it costs 13. A separate earlier data segment with its header costs
at least 18. If neither exists, the Hanzi segment consists of one
initial cell. Every possible starter has an identical strict Byte
spelling under 29. Its 12-bit declaration and 12-bit Byte header
with 16 data bits cost 40, saving one bit over 41. The replacement
preserves all bytes and cannot increase the next opening cost. It contradicts
optimality. Thus a minimum-price plan pays the extra 13 or continues
the starting segment with a second cell. Reserving 13 at the start
is safe in both cases. A second such cell cannot be the dot by the
five-byte argument and cannot shrink the queue with d = 0.
Optimality here is over the full expanded grammar, with no restriction
on t when considering alternative encodings.

## Checking the complete price

Run `python3 singleton_price.py`. The search charges actual headers
for the non-ASCII labels. It relaxes ASCII to a rotation for three
bits, a lower bound even in Numeric mode. Erasing intermediate labels
can only reduce header cost. No step before the terminal spends d.
The dot uses x = B7, y = A1 A4 and adds one byte to the queue.
Each other step reduces the queue length by at most one.

State consists of q, the current assignment and mode, the stage
below, and whether only the initial cell has been read. Reaching the
same state at lower cost covers all its continuations. In the first
three stages reserve 13 data bits for the dot. In every stage
reserve eight times the larger of the last column and the queue
length plus one if the dot is still ahead. Each word other than
the dot costs at least eight bits unless it is an ASCII rotation,
which can neither reduce the lag nor supply a required declaration.

| Stage | Headers still required | Other non-ASCII words required |
|---|---:|---:|
| Only Hanzi so far | 100 | 3 |
| After departure, outside S, before dot | 76 | 2 |
| In S before dot, after departure | 48 | 2 |
| In S after dot | 48 | 2 |
| One assignment change after dot | 24 | 1 |
| At least two changes after dot | 0 | 1 |

For an independent check near the end, build a backward table
of possible completions costing up to 88 bits, excluding the
opening of their first label. Seed all terminals. For a nonempty
queue r after a rule x,y, a predecessor exists if x+r ends in y.
Remove that suffix to recover the preceding queue. Charge the
prepended data and the switch to the following label. An ASCII
rotation inverts by moving the last low byte to the front. This
relaxation ignores the stage, so it covers every real ending.
The table has 8,851 entries for 4,051 distinct queues. Its absence
test is used only when the remaining budget is at most 88.

Every step has positive data cost. The bounds on total price suffice
to make the search finite, with no chosen cutoff on queue length or
number of visits. The two replays reach 26,322 and 68,866 states.
The relaxed minima are 274 and 287 including the initial-cell
adjustment in the second run.

## Equality on a physical symbol

For the 287-bit witness the text is `我‘źĽĄˇ·Ą€„€ціГø` and the
payload in hex is `ced2a1aebca5a1b7a1a4a5808488f6b3c3b8`.
The first Hanzi cell is aligned. The remaining 14 scalars form
one positive interval. There are three Hanzi cells in total,
12 Byte words, two Hanzi headers with declarations and four Byte
headers with declarations. The arithmetic is

    3 × 13 + 12 × 8 + 2 × 28 + 4 × 24 = 287.

The separate [projection](PROJECTION.md) gives the same price.
At H the base uses 357 bits at version 5. The expanded symbol
uses version 4 with one bit free. Both pinned readers verify the
text and level, and the C++ reader also checks the payload bytes.
Deleting the aligned first cell gives another input. Keeping the
remaining Hanzi cell in its original mode now costs 274 bits, and
the replay verifies that symbol as well. Repricing the lone starter
as Byte gives 273 and explains why the clipped plan cannot witness
optimality with t = 0.
