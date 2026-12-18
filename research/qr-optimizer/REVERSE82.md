# A 463-bit lower bound from a single forced terminal byte

Use a [retained positive interval](NARROW_L.md) around the shared
middle dot. Read it **backwards**. Its four retained labels, in
scan order, are F (UTF-8 Byte), S (shared Hanzi including the dot),
C (Byte on a single declared one-byte page) and H (ordinary Hanzi).
Thus the order on the symbol is **H C S F**. The two grammar
spellings have identical text, payload and correction level.
Allow an alignment or strict crossing at either boundary.
The 104 opening bits of these labels are charged at narrow widths.

* **At least 463 unpadded bits** are needed in these labels.
* C and H together cost at least six units of d. This counts base
  bytes beyond one per word, less one for a native-eligible pair.
* At six units C alone has at least 54 words, raising the bit bound
  to **626**. At unrestricted d it still needs at least 26.

No assumption on the base version is needed. The bounds concern
these retained labels, with no claim of sharpness or priority.

## One possible H

Let x and y be reversed base and expanded words. Write q for the
nonempty expanded queue before a step. A positive continuation
satisfies q+y = x+r. The initial lead in F is high. All four labels
emit high bytes on non-ASCII words. No first ASCII rotation or
low base byte can enter this lead.

H emits two bytes. Its base words have at most three, so its terminal
cannot cross strictly. In physical order the only terminal is

    base E7 BC 82    expanded E7 BC

This costs two d and leaves the required incoming queue **82** in
scan order. No earlier H could append that byte last. Thus H has
exactly one cell in the interval. Any alignment elsewhere outside
the interval can be ignored.

The [reversed dot](PAIR_L.md) leaves A4 A1 as consecutive bytes
through entry to C. Use the two-mark inequalities with just the
single-letter target 82, charging each rule its d. A C step before H
must leave a positive queue, so its x is entirely consumed from the
old queue. The only remaining possibilities follow.

| C assignment | Minimum C d by pairs | Minimum C words, contained | Minimum C words, overflow |
|---|---:|---:|---:|
| 21 | 6 | 28 | 28 |
| 22 | 4 | 26 | 26 |
| 23 | 7 | 28 | 28 |
| 22 at C d ≤ 4 | 4 | 54 | 54 |

The last two columns are minima in a relaxation. They use the
[ordered pass recurrence](ROUND_PRICE.md), replacing the ordinary
terminal by a single 82 with the H charge. Deduct this H word from
the returned count. The queue on entering C is a suffix of F S in
scan order. Either it begins within S, possibly in a partial cell,
or it extends into a reversed prefix of UTF-8 followed by whole S
cells. The [two languages](PREFIX76.md) allow both and require the
intact mark followed by complete shared cells. The first language
even allows any Hanzi pairs before the mark.

## Charging F and S together with C

Suppose 462 bits suffice. The F and S data budget is at most

    462 − 104 − 13 − 8·26 = 137.

Generate all aligned or crossing F starters. The start must increase
the lead, so an identity cannot start. Take F steps then S steps.
Save the first price at each queue and phase, with distinct phases
before entering S, before the dot in S and after the dot. Future
moves depend only on these values. Order by increasing data cost,
ignoring assignment and base price restrictions.

Include even uncatalogued UTF-8 identities. Their bytes must lie
entirely within q for a match. Otherwise a proper overlap between
a prefix and suffix of one UTF-8 word would be needed. Only one
of those strings contains its unique lead byte. Rotate each full
matching word and charge eight bits per byte. The ordinary catalogue
includes every non-identity alternative.

With b data bits remaining, at most 3⌊b/13⌋ base bytes can be
consumed. All words consume at most three for at least 13 bits,
except the four-byte identities costing 32. If that many queue
bytes are already known, they must include B7 until the dot is
reached. The catalogue checks that every high base spelling of the
dot contains B7.

This tests 554,304 states. The 6,595 distinct marked queues cost
at least 77 bits. In particular at six d the price is at least
104 + 13 + 77 + 8·54 = 626. In the unrestricted test retain the
least F and S cost for each marked queue. Use the table, then test
every adjacent pair including the wrap for the number of C words
available. Apply the [ordered height calculation](681_L.md#computing-the-five-minima)
to each survivor. Target 82 and deduct the one H step. An extra
height is allowed for free unary identities even when unavailable.

| C page | Queues tested in order | Completions at 462 or below |
|---|---:|---:|
| 21 | 16 | 0 |
| 22 | 6,445 | 0 |
| 23 | 0 | 0 |

Thus 463 bits are necessary. The two tests are complementary.
The column minima alone allow 104 + 13 + 77 + 8·26 = 402 bits.
Retaining the order of each reachable queue raises that by 61 bits.

## Replay

Run `python3 reverse82.py` after the [setup](README.md). It regenerates
the catalogue, checks the terminal, computes both tables and visits
the F and S states. The search can use `-DQR_REVERSE82=Y` with the tested price Y at a
transition from S at 52 header bits to C at 76 with an exact
104-bit total. This transition forces F S C H by the [label
enumeration](SHORT_LABELS.md). All costs here are necessary even
if more labels lie outside the interval.
