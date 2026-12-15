# The shortest isolated Hanzi cut

Under the [isolated-header assumptions](ISOLATED16.md), the minimum
narrow Model 2 price is **324 bits**. If the number t of extra bytes
in expanded Byte mode is at its least possible value, two, the
minimum is **348 bits**. The prices include all declarations, segment
headers and data, before padding.

The comparison fixes Unicode, raw bytes and correction level for
each input. The theorem concerns a declared minimum with no ASCII
and a positive interval around an exceptional dot. Cropping the
interval must remove exactly 16 header bits. This does not apply
to every QR carrying Hanzi, nor does it imply that a cropped QR
decodes to the original message.

For the other count widths see [CUT_WIDTHS.md](CUT_WIDTHS.md).

## Two examples

Let W be six U+3000 characters and P six A1 A1 byte pairs.

| Expanded bits | Text, with W inserted at the indicated end | Hex payload, with P inserted at the indicated end |
|---:|---|---|
| 324 | `ط·”Ċ§Хд亥Ё` then W | `d8b7a1a4a1b1c5a7d5e4baa5a7a7` then P |
| 348 | W then `Ё‘źĽĄˇ·”¤§¤Гø` | P then `a7a7a1aebca5a1b7a1a4a1b1a4a7a4c3b8` |

| Extra bytes | Base → expanded bits | L | M | Q | H |
|---:|---:|---|---|---|---|
| 3 | 398 → 324 | 3 → 3 | 4 → 3 | 5 → 4 | 6 → 5 |
| 2 | 446 → 348 | 4 → 3 | 4 → 3 | 5 → 4 | 6 → 5 |

At M both save 248 modules of grid area, or 22.77%, from 33×33
to 29×29 before the quiet zone. Each row compares only the two
encodings of that input.

## Lower bounds

By [the local argument](ISOLATED16.md) the omitted price is at least

    16 + 6 × 13 + 16 = 110 bits.

At the cut a retained two-byte Byte word on assignment 29 abuts
the omitted exterior. The declaration remains charged. Enumerate
all positive intervals through 238 bits with such an endpoint.
Either direction may make the expanded side longer. In that
direction the endpoint may come first or last.

| Direction | Endpoint | Extra constraint | States visited | Minimum through 238 |
|---|---|---|---:|---:|
| Forward | First | None | 428,398 | 238 |
| Forward | Last | None | 252,345 | 214 |
| Reverse | First | None | 0 | None |
| Reverse | Last | None | 358,513 | None |
| Forward | Last | t = 2 | 7,046 | None |

For the last row one extra byte is omitted and the other is in
the terminal word. This forbids every earlier multibyte Byte word.
Taking the minimum over directions gives 214+110 in general and
238+110 at t = 2. The two examples meet both bounds. Attainment
does not rely on converting an arbitrary interval into a QR.

## Exhaustion

Use [the positive interval construction](ONSET.md), reversing both
word order and bytes for the opposite orientation. At a scalar, x is
the base word and y the expanded word. At entry y can start with
a shorter x, or a three-byte y can cross from lag −1 to +1 with x
its middle byte. Keep the nonempty residual q. On the next step
match q+y = x+r. If x starts with all of q+y, accept the endpoint
as a possible closure or crossing. Otherwise keep the nonempty r
when the match is exact up to x. Require the dot and the specified
endpoint. Permit the Latin-1 prefix as an unmarked terminal block
in reverse order. It cannot be followed by a declaration in this
direction.

Each state stores q, page, mode and whether the dot has appeared.
A lower price dominates because every future match and cost depends
only on these fields. Each edge costs at least eight bits. Repeated
labels add only data. Changes add the narrow mode header and, for a
new declared assignment, 12 bits. A label reversal preserves the
sum of these charges. Missing UTF-8 identities are covered by
periodic rotation as in [the original search](ONSET.md).

At least eight bits are needed per two pending bytes. Before the dot
reserve 13 bits for it and 28 to enter its label if needed. The
dot leaves at least two more words by the catalogue test in
`onset.catalog`. They cost at least 40 bits forward or 28 in
reverse, allowing the unmarked end. With the final Byte word on
29 they cost at least 48, including the declaration and Byte header.
At any nonterminal state in that case also require room for the
final 16 data bits and any unavoidable opening from the current
label. These estimates overlap, so use their maximum.

## Reverse check for a last endpoint

A last Byte word on 29 has length two against a base word of at
most three bytes. Only alignment can close. Start a second search
with x ending in y, lead x without that suffix and cost 16. Invert
each preceding step by writing x+r = q+y. Add the preceding body
and charge the opening and declaration of the current first label
as needed. Leave the new first opening free. No unmarked word can
precede this particular endpoint in the chosen search direction.
For an unlisted UTF-8 identity of length k, y must be the last k
bytes of a repetition of r. All such rotations are allowed.

Compute through 104 bits, ignoring the dot requirement. Keep the
least cost per lead and first label during traversal, then minimize
over labels. Once the main prefix has cost at least 134, any suffix
through the ceiling must occur here. A missing lead or excessive
cost eliminates the prefix. The inverse check sees 74,823 different
leads forward and 15,167 in reverse. There is no lead length cutoff.

## Replay

Run `python3 cut_price.py` after [setup](README.md). The script
rebuilds the catalogue and compiles [the checker](cut_price.cpp).
In [the log](out/replay-cut-price.txt), 239 denotes no match through
238. The script verifies each strict word factorization is unique
and exhausts its possible labelings. The separate packing bound gives
398 and 434, so the label check matters for the second example.
[Projection](PROJECTION.md) checks both expanded minima. Both
readers test all 16 renderings. The derivation is specific to this
grammar and historical priority remains unverified.
