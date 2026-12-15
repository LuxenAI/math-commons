# Five ASCII rotations and the complete price of a direct exit

In the [paired QR Model 2 grammars](README.md), take the
[forward direct family](DIRECT_PRICE.md). At a marked middle dot
in shared Hanzi S there is a positive expanded lead. Continue
with any number of S cells and then one declared single-byte
assignment C up to alignment. Allow ASCII anywhere. On C alone,
allow at most three units of excess d. Charge the base word length
minus one, less one more for each native-eligible two-byte word.
All earlier labels and excesses are unrestricted.

Count [greedy joins](NOJOIN38.md) on the base masks from the dot
through closure, including the dot and skipping ASCII. A join is
a successful extension of a run of words that can all use the same
Byte assignment. This count is invariant under reversal.

| Join cap | Versions 1–9 | Versions 10–26 | Versions 27–40 | Non-ASCII C words in examples |
|---|---:|---:|---:|---:|
| 0 | **433** | 475 | 477 | 11 |
| 1 | **425** | 467 | 469 | 10 |
| 2 | 398 | 434 | 440 | 16 |
| 3 or 4 | 390 | 426 | 432 | 15 |
| 5 | 390 | 410 | 414 | 23 |
| 6 | 369 | 389 | 393 | 23 |
| 7 or more | 361 | 381 | 385 | 22 |

These are exact unpadded prices of **complete expanded encodings**
in this family. At zero or one join, the examples save 104 narrow
bits against the [no-ASCII minima](DIRECT16.md) with the additional
limit on S excess. At five joins the best wide price drops by
18 bits while the narrow price stays flat. The unrestricted
result of the earlier [three-unit proof](THIRD_PRICE.md) agrees
with the final row here.

## The lower bound

Use the queue equality q+y=x+r for base word x, expanded word y and
successive leads q,r. The first departure costs at least a declared
native opening with one data word. At narrow widths this is at
least 37 bits. A departure in S leaves AE or B1 and must leave S
before reaching the dot. The marked S therefore needs a separate
opening. Add the dot data and a declared Byte opening for C.
The resulting reservations are 102, 114 and 118 bits by band.

For each join cap subtract the reservation from the proposed
price in each band and take the largest remainder. In order of
caps 0 through 7 these rooms are

    361   353   322   314   314   296   275   267.

At most 45 non-ASCII C words fit. By the [synchronized pass
bound](ROUND_PRICE.md), C must use ECI 22 and spend exactly three
d. The [crossing check](LAST_GROUP.md) also excludes a strict
crossing as an alternative to alignment here.

Every low byte rotated after the dot must eventually be removed
by a non-ASCII base word. The verifier checks that every byte
of every such word on S and on 22 is at least 64. Numeric mode
is impossible there. For a rotations use the lower charge

    f(a) = min(8a, 13 + ceil(11a/2)).

If any Alphanumeric segment is present, it pays its own header
and each letter costs at least 5.5 bits on average. The other
letters cost eight. Otherwise every rotation is a Byte letter.
Combine this with 8m for m non-ASCII C words and 13s for s shared
cells strictly after the dot.

Start from every terminal rule. Undo C steps in order of increasing
word count, including every available [inverse ASCII rotation](ROTATED38.md)
before each step. Removing a full turn preserves the queue and
can only decrease cost. Use the two-mark distance inequality from
[NOJOIN38.md](NOJOIN38.md). For each queue, running mask intersection,
d and rotation count keep an arrival only when it improves the join
count, saturating at seven. A later arrival at the same key with
no fewer joins cannot improve any continuation. Additional joins
never increase the room.

At d equal to three, also reverse every possible S step, with no
restriction on x beyond the grammar. Undo rotations before these
steps too. A4 from the dot must still be present, and either A1
survives immediately before it or A4 leads at least one further
pair. So the next reverse shared step has a complete two-byte y to
remove. At every dot record the prior queue t and continue trying
earlier dots within the bit room. The traversal reaches 331,596
distinct C keys and 528 prior queues.

Let B(t,k) be the least recovered charge 8m+13s+f(a) for queue t
and cap k. Let P(k) denote the claimed complete price in the
current band. Charge F through the opening of S, but before the
marked cell. The remaining dot and C opening cost J, either 37 or
45 bits. Define the nonnegative target penalties

    D(t) = min over k of B(t,k) + J + L − P(k).

It suffices to prove F+D(t) ≥ L. The [two-sided opening search](DIRECT16.md)
does so with version-specific headers. In the opening only, drop
ASCII labels and price each rotation at three bits for a digit,
five for another Alphanumeric character and eight otherwise.
Giving these rotations away would admit a spurious 267-bit prefix
score at narrow widths. The path rotates byte 7D twice, costing
at least sixteen bits.

| Band | J | L | Forward split | Forward states | Reverse states | Minimum F+D |
|---|---:|---:|---:|---:|---:|---:|
| 1–9 | 37 | 268 | 158 | 4,569,742 | 143,032 | 268 |
| 10–26 | 45 | 302 | 161 | 2,562,910 | 1,172,858 | 302 |
| 27–40 | 45 | 304 | 163 | 2,560,436 | 1,097,523 | 304 |

### A necessary suffix test at the split

Write T for the forward split. When a path first exceeds T, its
crossing word is the bridge. Consider any reverse state z between
the bridge and the target. With forward queue U immediately before
the bridge, concatenate the base and expanded words through z as
X,Y. Then U+Y=X+z. If any of U survives in z, it is a **proper
suffix** of U, since X is nonempty.

For a reverse state with price c and next retained label p, the
unpaid cost beyond the bridge is at most L−T−c. This includes the
transition into p. If a declaration plus the header of p cannot
fit, every intervening non-ASCII label starting with the bridge
must share its page. Switching into another mode of the same page
first still requires paying the final header. Thus we can read z
backward under a single page, using its one-byte or two-byte words
or UTF-8 structure. At each step, try the word as the free bridge.
The remaining prefix of z must be empty or a recorded proper
suffix of some U. Otherwise pay that step's minimum data cost and
continue. A partial first word, an ambiguous Shift JIS singleton
or a possible low trail in Big5 or Shift JIS is accepted liberally.
This is a necessary test only. Hash collisions in the membership
tables can admit extra work. The final meeting always compares full
queue strings and charges the missing transition.

## Attaining the prices

* Caps 0 and 1 use Byte on 29 with A1 B1 A7 A2 A1 EC A1 AF, 15
  with A7 C0 DD A7 C0 C6 A7, 28 with B7 7D, then 3 with A7.
  The lead is B7 7D A7. Append the dot and the corresponding
  [five-rotation ending](ROTATED38.md). Narrow prices are
  240 + 41 + 24 + 128 or 120. At Q both take the grid from
  49×49 to 37×37. The strict prices are 765 and 709 bits.
* Caps 2 through 4 use the [short opening](DIRECT16.md) at narrow
  widths. At the other widths start with Byte on 26 with CE 9E E6
  A8 8A C5 A1, ordinary Hanzi on 29 with BF B4 A1 BF, Byte on 6
  with EF B7, then Kanji on 20 with 8B A7. Both openings reach
  B7 8B A7. The second costs six more bits at narrow widths
  and saves three at either higher width.
* For cap 5 use ordinary Hanzi A1 B1 A1 C0 and Byte on 4 with
  A1 A1 B7. Put A1 AE before the dot in S, giving lead B7 A1 AE.
  Follow the dot with A1 AE A1 B1 and the same 23 C words used
  for cap 6. The base can now use A1 AE for the first cell after
  the dot, saving a join. At H this 32-character, 38-byte input
  goes from 1,089 bits in version 11 to 390 in version 6.
* Caps 6 and 7 use the original [23- and 22-word endings](DIRECT16.md).

Run `python3 ascii_direct.py` after the earlier checks in
[README.md](README.md). The replay checks all optimum prices
against the fixed-input reader projection for the expanded grammar
and packing bounds for the base. It renders the winning spellings
at 5-L, 10-L and 27-L and checks both readers. The log is in
`out/replay-ascii-direct.txt` and the 61 images are in
`out/ascii-direct/`. Inputs can differ between table entries.
Each strict versus expanded comparison fixes the entire Unicode
text, bytes and error correction. Historical priority is unverified.
