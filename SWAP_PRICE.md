# A sharp 460-bit price for one order of four QR segments

Use the two [Model 2 grammars](README.md). Hold Unicode, all raw
bytes and correction level Q fixed in each comparison. Require that
the optimized base first fit version 10. Consider expanded spellings
without ASCII consisting of these four nonempty segments in order.

1. **C** is Byte on any one supported declared single-byte assignment.
2. **G** is ordinary Hanzi under 29.
3. **S** is shared Hanzi under 30 and contains a middle dot U+00B7.
4. **U** is Byte under 26, UTF-8.

**The least unpadded price of such a spelling is 460 bits.** The
[example](HANZI_SWAP.md) reaches it with 15 C words, 11 G cells, one
S cell and five UTF-8 scalars. No bound on the size of a byte lead
is assumed. Other orders and other numbers of segments are outside
this theorem. The lower bound over *all* 10-Q inputs remains lower.

## 1. A limit on the UTF-8 tail

Write m for the number of C bytes, n for the combined Hanzi count,
and b and s for the byte and scalar counts of U. The complete
spelling has N bytes and T scalars. To improve the example requires

    Y = 104 + 8m + 13n + 8b ≤ 459
    N = m + 2n + b,    T = m + n + s,    2s ≤ b ≤ 4s.

Write x = 1,057 and z = 1,232. The optimal narrow base price X
must reach x and the optimal middle price Z must be at most z.
Choose an optimal middle base factorization. With no declaration its
narrow copy would cost at most 8N + 12T + (N−T) < x. A Hanzi
segment needs at most one extra bit per eligible word above the
ordinary Byte estimate. The verifier checks this inequality and
N < 256 before any pruning.

Thus the chosen factorization declares an assignment. Counting at
most one Byte opening and declaration per scalar gives g = 8N+24T ≥ x.
Using at most N−T eligible words in the [rounded width bound](REPRICE.md)
gives

    8N + 15(N−T) − 4((g−x) mod 3) ≥ 4x − 3z.

The remainder is independent of the actual run count. The arithmetic
leaves 1,266 count profiles and forces b ≤ 26.

## 2. Alignment can occur only on the outside

At a cut define the lead as bytes used by the base minus bytes
used by the expanded spelling. It starts and ends at zero. On C
it is nondecreasing. On U it is nonincreasing. Each Hanzi step
changes it by at most one. Thus it cannot skip zero on either
Hanzi segment.

Consider a Hanzi step leaving zero. The sole positive start has
base E7 BC 82 and expanded E7 BC. The next expanded word cannot
begin with 82. Negative starts leave the expanded spelling ahead
by A6, AE or B1. It must return to alignment by the end of S.
The [Hanzi inverse closure](hanzi_exit.py) allows only E4 or D1
as a nonempty expanded lead that can do so. Consequently a
departure from zero in G or S cannot finish.

The marked dot cannot be aligned on both sides. No Hanzi word
can close a positive lead. That would require its one-byte base
word to be the suffix of its expanded pair, and the catalogue
contains no such entry. Thus the base must have taken the lead in C and kept
it throughout G and S. At the ends there may be an aligned prefix
of C and an aligned suffix of U. Elsewhere the lead is positive.

## 3. Keeping the two base prices coupled

For now delete those aligned ends. Use m, n, b, s for the remaining
counts. Read every word and the common payload from right to left.
The positive lead is now a queue of unmatched expanded bytes q.
With base word v and expanded word w the update is q+w=v+r,
where r is the next queue. Only the first and last queues are empty.

For this part the costs of opening a fresh declared Byte segment
on every scalar at the two widths are

    A = 40n + 32m + 8b + 24s
    B = 48n + 40m + 8b + 32s.

The [forced-block proof](NATIVE_PRICES.md) supplies the following
accounting. Greedily maintain the intersection of assignment masks
in the current Byte run. Each nonempty intersection at a new word
saves 24 and 32 bits respectively. This works in reverse since a
reversal preserves the minimum number of runs. Eligibility for 20
or 29 forces that assignment. A feasible U+FEFF has a preceding
UTF-8 word, so a greedy cut cannot expose a new leading BOM.

For each finished pure native block of length k additionally save
3k bits for Kanji or max(0,3k−4) for ordinary Hanzi at narrow
widths. Leave mixed blocks as Byte. This constructs a base cost
upper bound. The middle saving on a pure block is at most 3k+6
or 3k+2 respectively. A mixed block must pay a Byte header, so its
saving beyond the run discount is at most three per native cell.

The state retains q, the mask, the narrow saving d so far, the
length of the open pure block or a mixed flag and the current
segment phase. For the same state and layer, keep the greatest
middle saving credit f. The first eligible cell of a pure block
earns nine or five, then three per continuation. The implementation
can overcredit mixed blocks. This only relaxes the middle test.
The closed narrow saving is exact for the indicated copy.

### A completion inequality

Let r now denote an upper bound on the number of future eligible
cells. With i Hanzi cells read and U finished, the remaining excess
is exactly |q|+n−i. Before U finishes, also add the remaining UTF-8
byte count minus its remaining scalar count. Each eligible cell
requires one excess byte.

For a possible completion let j count further greedy joins and k
count future cells in pure Kanji blocks that have **not started**.
Necessarily

    24j + 3k ≤ A − x − d
    B − z − f ≤ 32j + 5r + 4k,    0 ≤ k ≤ r.

These inequalities compare with the actual middle optimum. Future
cells in an already open pure block need only three credits each,
since its initial bonus is already included. A block which eventually
becomes mixed needs at most three per eligible cell, even when it
began with a pure piece. Future pure Hanzi cells need at most five.
This accounts for every case without having to predict the eventual
status of the open block.

Maximize the right side by taking the largest affordable j, then
the largest affordable k. Removing a join frees enough narrow credit
for at most eight extra Kanji cells, worth at most 32 middle bits.
Enumerate all remaining counts and keep the least required f.
Every state failing this test is impossible.

## 4. How aligned ends are included

Let p be the deleted C prefix length and a the deleted U suffix
length in bytes. Put l=p+a and let g be the number of nonempty
deleted pieces. Each is a single Byte run. Its adjacent active
word cannot share its assignment. The first differing C base word
is multibyte and the last differing U base word is shorter than
UTF-8. Any saving from an initial implicit Latin-1 run is either
zero or 12 bits at both widths. A separate implicit segment
which increases the run count cannot save bits. Let I be one if
the discount applies and zero otherwise, with I=1 requiring p>0.

The deleted ends therefore add 8l+24g−12I to the narrow copy and
at least 8l+32g−12I to the middle price. The expanded spelling
pays 8l with no new opening. The active C and U are both nonempty.
The verifier allows **l−I fictitious additional C words** and
**l−g additional joins** in the completion inequalities. Substitution
in the costs above leaves these targets.

| I | Expanded ceiling | Required narrow price | Middle ceiling |
|---|---:|---:|---:|
| 0 | 459 | 1,057 | 1,232 |
| 1 | 451 | 1,037 | 1,204 |

The fictitious words and joins are used solely in the arithmetic
relaxation. They add no required eligible cells. Neither traversal
may reach even a raw terminal contact, since checking a terminal
at its actual m alone could miss a solution using the extra words.

## 5. Replaying the search

The [Python verifier](swap_price.py) rebuilds the reversible catalogue,
checks the alignment rules and exports [adjacent-pair distances](PAIR_L.md)
for each C assignment in reverse. Price each edge once by word count
and once by non-native excess. At C bound the remaining word count
below by the largest single or adjacent-pair count, including the
wraparound pair. Subtract the largest excess bound from r.

The [C++ search](swap_price.cpp) processes U first. A structural
UTF-8 identity absent from the catalogue has no proper self-overlap.
Allow any possible such rotation. All expanded bytes are high, so
the base cannot use a low byte either. The only possible high
initial byte of a reversed base dot is B7. For each known queue
prefix compute how few further U words could expose a dot.
Allow arbitrary reversed U base words, followed by shared base
words, stopping at B7 in the shared phase or at the end of known
bytes. Allow a final partial word. This is a relaxation since it
ignores every appended byte. Use that count to discard impossible
UTF-8 lengths. Continue with S until at least one dot, G for at
least one cell and then each possible C assignment until alignment.
Keep strict leads through all interior cuts of the active portion.

Run `python3 hanzi_swap.py` and `python3 swap_price.py` after the
earlier checks. The positive control at 460 with b ≤ 10 retains the
witness counts s=5, n=12, page 15 and m=15. This checks the direction
and pricing of the test. The control gives no uniqueness claim.
The 459 search visits 166,952 C states with zero terminal contacts.
The 451 search visits 19,344 C states, again with zero contacts.
Each visits 55 nonempty UTF-8 count layers. The projection separately
checks that the fixed input meets 460. Priority over prior work is
unverified.
