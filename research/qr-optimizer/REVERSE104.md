# Two possible orders below the four-segment threshold

Work under the [paired QR Model 2 comparison](README.md). Use a
reverse [positive interval](NARROW_L.md) with 104 narrow opening
bits, every opening retained (flag 1), no ASCII and d < 20. Here d
counts strict bytes beyond one per non-ASCII scalar, with a credit
of one per strict native-eligible pair. Consider prices below 673,
555 or 460 for an input requiring version 10 at L, M or Q respectively.

**Only F H S C and F S C H can remain in scan order.** F is
UTF-8 Byte, H ordinary Hanzi, S shared Hanzi containing a middle
dot and C Byte on a single declared one-byte page. The physical
order is the reverse. This restriction applies to these four-group
searches. It does not give the minimum for the entire version.

## The 82 terminal

The [label enumeration](short_labels.py) leaves eleven orders.
Use B for Shift JIS Byte, K for Kanji and T for Big5 Byte.
Orders F S B H, F S K H, F S T H and F S F H end on H.
The strict spelling at this end starts in physical order with
E7 BC 82 against E7 BC. A crossing needs two bytes of difference
and is impossible. No second H can consume the unmatched 82.
This terminal charges two d.

Read the following group in physical order. If q is the pending
strict lead, x the strict word and y the expanded word, the
next lead r satisfies

    q x = y r,     |r| > 0.

Suspending the calculation when the group ends, every possible
q must be considered as an entry to S. The [marked pair
lemma](PAIR_L.md) requires the contiguous bytes A1 A4 there.
Neither F nor T has a first word beginning with 82. This includes
unlisted UTF-8 identities. On K the entire set of possible leads
is 82, 8285, A2ED, A3E5, A6 and EFBD85. None has the pair.

On B, charge two only for a strict three-byte word. Ignore all
other charges, even allowing free ASCII rotations. Begin at 82
with price two, enumerate every transition to nonempty r, and
keep each lead at its lowest charge below 20. This gives a
finite test since growth on this page requires a three-byte
strict word. The [checker](reverse104.py) tests every outgoing
edge again and verifies the distance inequalities, taking 20 for
every missing state. By induction any actual path below 20 is
included. **No lead among the 19,238 states contains A1 A4.**

| Relaxed d | 2 | 4 | 6 | 8 | 10 | 12 | 14 | 16 | 18 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Leads | 2 | 8 | 14 | 33 | 71 | 199 | 669 | 2952 | 15290 |

In particular F S B H requires at least 20 d, independently of
the C G S U price theorem. No sharpness is claimed for that bound.

## The AF terminal

For F S H B and F S H K, the only possible aligned terminal in
physical order starts with E9 AC AF against E9 AC. A crossing at
this boundary would require an earlier departure with the expanded
bytes leading. All omitted words are on the same initial page by
the full-header assumption. The catalogue rules out that departure
on both B and K.

Starting at AF and taking any number of further K words retains
only AF. On B the leads are AF and EF BD AF. Passing through
ordinary Hanzi H can add only AF EF BD and AF E9 94 9D. Again
no lead contains the required pair.

## Applying the remaining orders

F H S B and F H S K fail by the [last-group closure](LAST_GROUP.md).
F S H C has physical order C G S U in the notation of
[the four-segment proof](SWAP_PRICE.md). The full-opening and
no-ASCII conditions place all outside words in the endpoint
segments. Apply the whole-input price bounds, including
[the M](SWAP_M.md) and [L](SWAP_L.md) results.

F H S C requires at least five d after F by the [pair price](PAIR_L.md).
Indeed 128d + m ≥ 648 there and even the entire price allows fewer
than 136 C words. F S C H needs one final H and, starting at C,
at least six d and 26 C words, or 54 C words at exactly six d,
by the [82 price](REVERSE82.md). These tests depend only on the
current label, opening cost and remaining allowances. Increasing
a remaining allowance can only relax them.

## Replay and controls

Run `python3 reverse104.py` for the [catalogue and distances](out/replay-reverse104.txt).
The Q example at the excluded interval's upper boundary still
encodes 1,230 strict bits in version 10 and 460 expanded bits
in version 5. Both pinned readers check it. The C G S U exclusion
is disabled at that price.

With `QR_REVERSE104` the six patterns in
`python3 expanded_prices.py --case L 660 --tight --rows 192 197`
all close. Their reverse searches visited 1,875,544, 38,490, 2,067,
76, 28 and 0 states in this run. See the
[ordered log](out/replay-L660-192-197.txt). Visit counts can vary
with cache ordering. The result is a restricted lower bound and
a finite search improvement with priority unverified.
