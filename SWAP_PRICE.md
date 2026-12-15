# A sharp 460-bit price for one order of four declared QR segments

Use the two [Model 2 grammars](README.md). Hold Unicode, all raw
bytes and correction level Q fixed in each comparison. Require that
the optimized base first fit version 10. Consider expanded spellings
with these four nonempty declared segments in order.

1. **C** is Byte on any one supported declared single-byte assignment.
2. **G** is ordinary Hanzi under 29.
3. **S** is shared Hanzi under 30 and contains a middle dot U+00B7.
4. **U** is Byte under 26, UTF-8.

C and U may contain ASCII. Any number of ASCII-only Byte, Numeric
or Alphanumeric segments may precede C or follow U. Each of C, G, S
and U occupies one uninterrupted segment. The argument below also
rules out ASCII-only groups between the four segments.

**The least unpadded price of such a spelling is 460 bits.** The
[example](HANZI_SWAP.md) reaches it with 15 C words, 11 G cells, one
S cell and five UTF-8 scalars. No bound on the size of a byte lead
is assumed. Other orders or additional non-ASCII segments are outside
this theorem. The lower bound over *all* 10-Q inputs remains lower.

At [level M](SWAP_M.md), this same order costs at least 555 bits.
At [level L](SWAP_L.md) it costs at least 669.

## 1. A limit on the UTF-8 tail

The alignment argument in section 2 ensures that C and U both
contain non-ASCII scalars. Count only the non-ASCII words in m
(C bytes), n (combined Hanzi cells), b and s (U bytes and scalars),
N (all bytes) and T (all scalars). First consider text without
ASCII. To improve the example requires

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

### With ASCII

Let q = 459−104−8(m+b)−13n be the remaining bit allowance. The
four assignments require at least four declarations even if C was
declared earlier. Hence q covers the data of ASCII words inside
C and U and the data and headers of any extra end segments.
Each ASCII scalar costs at least 10/3 bits, and including any ASCII
costs at least eight. The checker verifies N+⌊3q/10⌋ < 256.

A narrow all-Byte core cover can pay once per non-ASCII scalar,
attach ASCII inside C or U to neighboring runs and reattach extra
end segments at their given data and header costs. All supported
base assignments encode ASCII identically. Leading ASCII-only Byte
groups are admissible under implicit Latin-1 before the first
declaration, and trailing groups may use the last declared page.
Preserve the preceding Byte word of any UTF-8 U+FEFF, which cannot
open a Byte segment. The core cannot begin on U+FEFF since C is
a single-byte page.

Thus q ≥ 8 and g+q ≥ x. These conditions leave 2,336 count
profiles, all with **m ≥ 2 and b ≤ 26**. We can also exclude
every fully implicit base plan. Put E=N−T. Two possible narrow
copies of such a plan give

    X ≤ 8N + 12T + E + 20⌊3q/10⌋
    X ≤ 8N + 24 min(T,2E+1) + q.

The first keeps the segments and guesses, paying at most 20 per
ASCII scalar even in a neutral segment. For the second, use the
common implicit Byte assignment explicitly on each stretch between
native cells. Each native cell needs one excess byte and can use
its own assigned Byte spelling. At most E such cells separate at
most E+1 stretches. Attach ASCII as in the all-Byte cover. The
maximum of the smaller bound over these profiles is **1,037**,
below x.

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
as a nonempty expanded lead that can do so. An ASCII insertion
could only rotate a low byte and cannot supply a predecessor of
either high byte. Consequently a departure from zero in G or S
cannot finish.

The marked dot cannot be aligned on both sides. No Hanzi word
can close a positive lead. That would require its one-byte base
word to be the suffix of its expanded pair, and the catalogue
contains no such entry. Thus the base must have taken the lead in C
and kept it throughout G and S. At the ends there may be an aligned prefix
of C and an aligned suffix of U. Elsewhere the lead is positive.

Every ASCII scalar contributes the same single low byte to both
spellings. Read backwards from the first departure in U. It leaves
only high bytes pending. All non-ASCII expanded words of these four
groups consist of high bytes, and each base word is consumed from
the pending bytes plus the newly added expanded word. Until
alignment a first ASCII scalar would have to consume a high byte.
Consequently ASCII in C belongs to its aligned prefix and ASCII in
U to its aligned suffix. There is no ASCII between these ends.
Both C and U contain at least one non-ASCII scalar.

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
First suppose there are no deleted ends. Then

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

## 4. Aligned ends without ASCII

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

## 5. Aligned ends with arbitrary ASCII

Use the same active portion and A,B,d,f as in section 3. Let l
count only the omitted non-ASCII bytes at the two ends, and g count
the ends with at least one omitted non-ASCII word. Each such piece
is one Byte run in a narrow copy. It cannot share its page with the
neighboring active word, for the same reason as in section 4.

### A narrow copy

Write J for all active greedy joins and D for the total savings
of the completed active copy, including the 24J bits. With active
counts m,n,b,s, set

    q = 459 − 104 − 8(m+l+b) − 13n
    W = q + 12 [b > 2s].

Here [·] denotes one if true, zero otherwise. Then

    X ≤ A − D + 8l + 24g + W.

For any aligned end with non-ASCII words, use the original C or U
assignment for the entire piece, including its ASCII. Copy extra
ASCII-only end segments as in section 1. When the aligned U end
contains only ASCII, attach those bytes to the last active Byte
run or pay one extra 12-bit Byte header on its page. If b=2s,
every active U word has two UTF-8 bytes and the final one has
a one-byte base spelling. Its block is already Byte.

When the aligned C end contains only ASCII, the first active block
can always use Byte in this copy. There are at least two active C
words by section 1. The only possible first native-eligible base
words are A1 AE, A1 B1 and A1 A6 on C pages 9, 15 and 21,
respectively. They all force assignment 29. The next C base word
would have to begin with the remaining byte. No two-byte word on
the same assignment can do that on the respective C page. A pure
first native block is therefore a singleton Hanzi, for which the
narrow copy already chooses Byte. ASCII requires no extra header
there.

### A width difference that does not require trimming guesses

Let R be the active greedy run count, and Fₖ, F₁, F₂ the numbers of
pure active Kanji blocks, singleton Hanzi blocks and longer Hanzi
blocks, respectively. The [width-difference argument](NATIVE_PRICES.md)
extends to this setting as follows.

    Z − X ≥ 8(R+g) − 6Fₖ − 5F₁ − 6F₂.

Reprice the entire declared middle optimum without deleting any
ASCII or changing guessed Byte boundaries. Convert singleton Hanzi
to Byte under the current assignment 29. A Byte segment contributes
eight bits to the difference, a converted Hanzi singleton three and
each other segment two. Declarations cancel.

Read the assignment sequence on the non-ASCII words alone. Its
constant runs number at least R+g since neither omitted high piece
can share a run with the adjacent active word. Every run with a
Byte word contributes at least eight, even if it contains several
segments. A run containing only native words must be a complete
pure forced block. Every eligible active spelling forces 20 or 29
and any adjacent non-native word on that page would require Byte.
Thus each exceptional run loses at most the indicated discount.
Any neutral or ASCII-only segment omitted from this count can only
increase the difference.

### The completion test

Let F be the total middle credit using 32 per join, three per
eligible cell and the pure block bonuses of six for Kanji and two
for Hanzi. Then B−A = 8 times the number of active scalars and
F−D ≥ 8J + 6Fₖ + 5F₁ + 6F₂. The extra contribution is three per
eligible cell of a mixed block. In particular,

    Z − X ≥ B − F − A + D + 8g.

As in section 3, for any completion with j more active joins, k
future cells in pure Kanji blocks yet to start, and r an upper
bound on future eligible cells,

    D ≥ d + 24j + 3k           F ≤ f + 32j + 5r + 4k.

Give the search l additional C words and l−g additional joins.
Use m+l in A and B to obtain A′ and B′. Write j′=j+l−g,
a=A′−x−d and L=a+W. The narrow copy and the difference test give

    24j′ + 3k ≤ L
    f ≥ B′ − z − 5r − a − 8j′ − k.

Reject L < 0. Otherwise 8j′+k is at most both ⌊L/3⌋ and
8⌊L/24⌋+r. This yields the new completion threshold in
`Budget::need`. It needs no branch for a possible initial implicit
discount and no assumption that trimmed guesses remain valid.

## 6. Replaying the search

The [Python verifier](swap_price.py) rebuilds the reversible catalogue,
checks the alignment rules and exports [adjacent-pair distances](PAIR_L.md)
for each C assignment in reverse. Price each edge once by word count
and once by non-native excess. At C bound the remaining word count
below by the largest single or adjacent-pair count, including the
wraparound pair. Subtract the largest excess bound from r.

The [C++ search](swap_price.cpp) processes U first. A structural
UTF-8 identity absent from the catalogue has no proper self-overlap.
Allow any possible such rotation. Every active expanded byte is
high, so the active base cannot use a low byte either. The only possible high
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
Without ASCII the 459 search visits 166,952 C states with zero
terminal contacts.
The 451 search visits 19,344 C states, again with zero contacts.
With ASCII the 459 search visits **310,481 C states with zero
terminal contacts**. Each search visits 55 nonempty UTF-8 count
layers. The projection separately checks that the fixed input
meets 460.

For a positive control with ASCII, append a lowercase z to the
winner's U segment. Its prices are X=1,070, Z=1,238 and Y=468.
The checker uses those thresholds to recover the active witness.
Here A=1,160, B=1,416, D=98 and F=186, so the width difference
bound gives 168 bits exactly. The two readers verify its version 11-Q base and 5-Q expanded
symbols. A second control adds `123` and `456` to the two ends
of the original winner. Both readers verify a 508-bit 6-Q spelling
with two extra Numeric segments, matching the projection bound.
The base costs 1,110 narrow and 1,280 middle. These controls lie
outside the version 10 hypothesis.

Priority over prior work is unverified.
