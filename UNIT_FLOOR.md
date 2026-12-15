# The smallest incompatible Hanzi spelling with one byte per Byte word

Fix Unicode, raw payload bytes and correction level within each
[Model 2 comparison](README.md). Require a strict base spelling.
An expanded spelling is incompatible if at least one Hanzi cell
is unavailable in the strict Hanzi table at those same bytes.
Let t count the bytes beyond one per Byte-mode scalar. Native
Hanzi and Kanji cells do not contribute to t. All segment orders,
ASCII scalars and supported assignments are allowed.

The entries are **exact minima over inputs** at fixed character
count widths. Prices include declarations, headers and data before
padding. A minimum for its own input competes with *all* expanded
spellings for that input, including ones with a different t.

| Requirement on the incompatible expanded spelling | Versions 1–9 | 10–26 | 27–40 |
|---|---:|---:|---:|
| Any t, minimum for its input | 182 | 208 | 210 |
| t = 0, possibly suboptimal | 239 | 267 | 271 |
| t = 0, minimum for its input | **252** | **267** | **271** |

The first row extends the [182-bit result](ONSET.md). The last
row removes both the [one-unit excess cap](CLOSURE.md) and any
[Kanji endpoint requirement](KANJI_SINGLE.md). At narrow widths,
requiring the t = 0 spelling to be optimal raises the lower bound
by exactly one Hanzi cell.

## Two controls and equality

The two t = 0 examples differ by one leading U+3000 ideographic
space. Their base and expanded prices are independently checked.
Within each row both encodings preserve the same text and bytes.

| Text | Payload in hex | Narrow base | Narrow minimum | Best with t = 0 |
|---|---|---:|---:|---:|
| `‘źĽĄˇ·”¤§¤Гø` | `a1aebca5a1b7a1a4a1b1a4a7a4c3b8` | 312 | 238 | 239 |
| U+3000 then the same text | `a1a1` then the same payload | 352 | 252 | 252 |

In either t = 0 plan put the first one or two cells in Hanzi
on 29. Use Byte on 4 for `źĽĄˇ`, shared Hanzi on 30 for `·”`,
Byte on 22 for `¤§¤Г` and Byte on 15 for `ø`. The fixed body
of the shorter plan is 3 × 13 + 9 × 8 = 111 bits. Its five
declarations and five headers cost 128, 156 or 160. At narrow
widths the unpadded 239-bit solution can save one bit by
sending the first A1 AE pair in Byte on 29. This creates one
extra Byte byte. With the extra ideographic space the first
two cells together are cheaper in Hanzi. At L this 252-bit
example drops from version 3 to 2. At Q it drops from 4 to 3,
and at H from 5 to 4.

The unrestricted example is `ط·”¤§¤Гø` at
`d8b7a1a4a1b1a4a7a4c3b8`. Use UTF-8 for ط and keep the
last three segments above. This gives t = 1 and prices
182, 208 and 210.

## Exhaustion

Repricing any of the three widths at narrow counts can only
decrease the unpadded price. All counts fit in narrow fields at
these prices. The [implicit search](ONSET.md#implicit-plans)
excludes any incompatible undeclared plan through 271 bits, as
[checked separately](out/replay-implicit271.txt). A declared
incompatibility must use the exceptional ECI 30 middle dot.

Take the [positive interval](ONSET.md#declared-plans) around
that dot. Keep both endpoint steps, and reverse words and
bytes when needed to orient the lead. Let x and y be the
base and expanded words for each scalar. From a nonempty
queue q match q+y = x+r. If x instead starts with all of
q+y, allow closure or crossing, even if the omitted exterior
would fail. Charge openings only for the retained non-ASCII
runs. Each was already present in the full plan. Removing
intervening ASCII can only merge runs or remove charges.

For t = 0 all y have length at most two. A positive start
must align on entry. Exactly five rules work, all forward.
The old word A1 expands to A1 A6, A1 AE or A1 B1 on 29, or
to A1 AE or A1 B1 on 30, always in Hanzi mode. The lead
after that first step is a high byte. The very next scalar
cannot be ASCII because its equal low byte would fail to match.

At narrow widths require a further 13 bits when the second
retained scalar uses a different label and the full spelling
is optimal. Indeed, a preceding omitted Hanzi cell in the same
segment costs 13. An entire omitted segment costs at least 13
including data. Otherwise the first complete segment consists
of that single Hanzi cell. All five starts can be written in
Byte on 29 at a saving of one bit. Changing the first ECI to
29 cannot increase the following opening, since 30 only supports
Hanzi here. This contradicts optimality. The extra 13 is charged
only once. No analogous adjustment is used at the wider widths.

The states are the queue, page, mode, whether the dot was seen
and whether the first-step adjustment is still pending. An
earlier cheaper arrival dominates. A state needs at least
eight bits per two pending bytes. Before reaching the dot,
reserve 13 bits plus its declaration and opening if required.
After the dot at least two non-ASCII words remain and at least
one assignment change. The catalogue checks the full dot pair
survives that step and no single subsequent rule can close it.
Allow just two eight-bit bodies, a Byte header and a declaration,
waiving the declaration in reverse. Two native words under a
cheaper header still cost more. Use the maximum of these bounds.

The Python traversal reconstructs 51,636 distinct forward rules
for t = 0. All strict words start high. Whenever the queue begins
low, the only possible next word is the corresponding ASCII
identity. Move the entire low prefix to the back at zero cost.
A queue containing only low bytes can never close. This removes
forced rotations without discarding an affordable completion.
The C++ traversal allows the individual free rotations and
tests both directions. With unrestricted Byte lengths it also
permits entry crossings, the Latin-1 end and unlisted UTF-8
identities by [periodic extension](ONSET.md).

| Test | Python states | C++ forward | C++ reverse |
|---|---:|---:|---:|
| t = 0 through 239, no adjustment | 100,849 | 99,523 | 0 |
| t = 0 through 252, adjusted | 333,654 | 313,878 | 0 |
| t = 0 through 267, middle | 134,582 | 132,757 | 0 |
| t = 0 through 271, wide | 130,778 | 129,403 | 0 |
| Any t through 182 | — | 15,518 | 50,526 |
| Any t through 208 | — | 23,475 | 88,359 |
| Any t through 210 | — | 22,747 | 88,050 |

The Python search keeps testing paths tied with the target.
The C++ search tightens the ceiling upon finding a match.
These are separate traversals of the same scalar mappings.

## Replay

After [setup](README.md), run `python3 implicit_v2.py --wide`
for the stronger implicit exclusion, then `python3 unit_floor.py`.
The [log](out/replay-unit-floor.txt) includes the searches,
independent whole-segment checks for the t = 0 examples,
the decoder projection and 34 rendered controls. The printed
reverse price one above the ceiling means no contact. Both
readers check Unicode and level. The binary reader also checks
raw bytes. Historical priority remains unverified.
