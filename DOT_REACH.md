# How far the base must reach past the middle dot

Consider a version 10 base under the [paired Model 2 grammars](README.md).
Use the [C G S U order](SWAP_PRICE.md), without ASCII. This result
connects the position of the marked middle dot to the minimum number
of starting bits required by the base. At M, **any such expanded
spelling through 554 bits must use at most 24 UTF-8 bytes**. The
previous arithmetic alone permits 26.

Write m for the number of single-byte C words, n for the combined
number of ordinary and shared Hanzi, and b and s for the number
of bytes and scalars in the final UTF-8 segment U. Include aligned
ends. The total byte and word counts are N=m+2n+b and T=m+n+s.
Let x be one bit above the version 9 capacity at the chosen level,
and z the version 10 capacity. Use the following quantities.

    g = 8N + 24T,    E = N − T,    a = g − x
    k = floor(a/3)
    d = floor((z − 8N − 32T + 5E + 4k)/5).

Assume the middle base optimum has a declaration and 0 ≤ a < 24.
If d < 5, every marked dot with r later S words requires

    b − s ≤ n − 1 + floor((n−r)/2)
            + floor((r+s+1−[b=2s])/2) + k + d − 2r.

Here 0 ≤ r ≤ n−2, since G is nonempty. A negative d is already
impossible. This inequality is a derived restriction for these
grammars. Historical priority is unverified.

## Why the dot must move

Fix a middle optimum. No two neighboring base words can have a
common Byte assignment. Otherwise copying this pair as one run,
using one fresh declared Byte run for each other scalar, costs
at most g−24 at narrow widths. The [copy argument](SWAP_PRICE.md#3-keeping-the-two-base-prices-coupled)
covers native words, count limits and UTF-8 continuation. Even a
single implicit Latin-1 start is excluded if a < 12.

Count H and K base words eligible for ordinary Hanzi and Kanji.
Such words force the respective assignment. At narrow widths
use Kanji on every eligible Kanji word to save three bits each.
Write I=1 if the first word is an implicit Latin-1 word, and
I=0 otherwise. Such a first word saves 12 at both widths. It
cannot be a native pair. Thus K+4I ≤ k. At middle widths
adjacent assignments differ and every native word saves at
most five or nine bits. This gives

    Z ≥ 8N + 32T − 5H − 9K − 12I
      ≥ 8N + 32T − 5(H+K) − 4k.

Consequently D = E−H−K, the base byte excess after allowing for
native pairs, is at most d. The base spends at least five D on
C alone if the reversed queue at entry to C still contains the
ordered pair A4 A1. To see this, track both bytes with the
[two-mark distances](PAIR_L.md), using all reversible high-byte
words on each C page and cost length(x)−1−[eligible] for base
word x. Of 19 pages, only 7, 21, 22 and 23 have finite distances.
Their minima in this relaxation are 6, 8, 5 and 9, respectively.
The [alignment proof](SWAP_PRICE.md#2-alignment-can-occur-only-on-the-outside)
guarantees a positive lead at the G boundary.

If d < 5, the base words corresponding to G, S and U must consume
at least one of the dot bytes. They occupy a suffix of the common
raw sequence, so they must consume at least b+2r+1 bytes.

## How many bytes can those words cover?

The suffix contains n+s words. It can use at most k Kanji pairs
and d further excess bytes. For ordinary Hanzi eligibility,
neighboring words would share assignment 29, so at most every
other position qualifies. The dot itself cannot qualify. There
are n−1−r words before it in this suffix and r+s after it.

When b=2s the physical last word is a UTF-8 pair. An eligible
base Hanzi pair there would have to be identical to that UTF-8
pair. The verifier checks all 7,104 strict Hanzi entries and finds
no such match. Remove that final position in this case. The base
suffix length is therefore at most

    n+s + floor((n−r)/2) + floor((r+s+1−[b=2s])/2) + k+d.

Comparing this with b+2r+1 gives the claimed inequality.

## Measured effect

Run `python3 dot_reach.py`. It recomputes the pair distances and
enumerates counts using 104+13n+8(m+b) up to each ceiling, g≥x and
the [rounded width bound](REPRICE.md). It checks the implicit-copy
inequality for every count before applying the bound.

| Level and ceiling | Arithmetic profiles | Excluded by reach | Largest b before | Largest b after |
|---|---:|---:|---:|---:|
| L 681 | 1,803 | 8 | 32 | 32 |
| M 554 | 776 | 14 | 26 | 24 |
| Q 460 | 1,361 | 14 | 26 | 26 |

At M only (m,n,b,s) = (27,2,26,13) and (28,2,25,12) have b > 24.
Both have N=57, T=42, g=1,464 and E=15. With x=1,457 and z=1,728,
we get k=d=2. The single G and single S force r=0. Each candidate
needs b−s=13 but allows at most 12. This calculation requires no
choice of a particular UTF-8 text or C page.
