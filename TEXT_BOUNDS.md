# Exact minimum QR prices from character counts

The [text optimizer](TEXT_QR.md) now counts six kinds of character
once before searching. It can reject an entire version band if
even the cheapest possible string with those counts cannot fit.
The test takes constant time after counting.

The counts distinguish decimal ASCII digits, other QR Alphanumeric
characters, remaining ASCII and characters taking two, three or
four UTF-8 bytes. For example, with ten ASCII characters and
narrow headers the least prices are 48 bits for ten digits,
68 for ten uppercase letters and 92 for ten lowercase letters.
Only the first two groups fit 1-H. All three have identical
lengths in both characters and bytes.

A second example shows why the decoder matters. Consider one
three-byte character and several lowercase ASCII letters at Q.

| Counts | Example attaining the minimum | Least bits | Smallest version |
|---|---|---:|---:|
| One plus nine | ｶaaaaaaaaa | 92 | 1 |
| One plus ten | 漢aaaaaaaaaa | 108 | 2 |

In the second row the payload with one halfwidth KA would cost
100 bits on paper. Its unmarked Byte guess fails. The full Kanji
as a two-byte Shift JIS word gives the least possible price.
These are minima over texts with the given counts. A particular
text or order can require more bits.

Use the [same reversible word tables](README.md) and [pinned
guesses](guess.py) as the lab. The default result allows even
declared plans with differing reader boundaries, since its lower
bound uses only JavaScript word prices. The declared setting here
is the aligned grammar of `text_qr.first(..., declared=True)`.
No claim about other word tables, universal reader support or
priority is implied. Compare unpadded costs at fixed count widths
and apply the capacity test separately.

## Four counts first

Write (a,b,c,t) for the numbers of scalars of UTF-8 widths one
through four. Put h = b+c. Write B, K and D for the current
Byte, Kanji and Numeric headers. Let

    P(a) = D + ceil(10a/3) for a positive, P(0) = 0
    R(a) = min(8a, P(a)).

For ASCII alone the minimum is P(a), attained by digits.
When a Byte run is already paid for, the additional minimum is
R(a). Every ASCII word in a paid Byte run costs eight bits.
All packed portions together cost at least their single Numeric
price at the same length. Moving each remaining ASCII character
to a paid Numeric run costs at most four bits. Hence in a minimum
all can go to the same run.

### No four-byte scalars, h positive

Take the least applicable row. This is [bounds](text_bounds.py).

| Route | Bits | Condition |
|---|---|---|
| Kanji | K + 13h + P(a) | Always |
| Latin-1 | B + 8h + R(a) | c = 0 |
| Shift JIS | B + 8h + 8b + R(a) | Default |
| Single-byte ECI | B + 12 + 8h + R(a) | Always |

With native words only, every high character needs 13 bits plus
at least one native header. If a high character uses Byte, charge
at least B + 8h + R(a). A declaration or mixing in a native
segment adds at least 12. A single common implicit encoding that
can handle c positive is Shift JIS or UTF-8. Each of the b
characters then costs at least two bytes. All terms are attained
or dominated by an attainable term.

Use § and 漢 for two- and three-byte scalars in Kanji, ÿ in
Latin-1, § and ｶ in Shift JIS, or Greek Α and € on assignment 9.
For Shift JIS, § begins with 81. Two adjacent halfwidth characters
or a run of three trigger the guess. A single B6 with only a
few ASCII digits passes the ten-percent test. Whenever R(a) uses
the Byte body, the ASCII tail is short enough for this test.

### At least one four-byte scalar

Every such character forces a UTF-8 Byte word in the stated
tables. Charge B + 32t + R(a), then take the smallest applicable
extra cost below.

| Route | Extra cost | Condition |
|---|---|---|
| All UTF-8 | 16b + 24c, plus 12 if declared | Always |
| Kanji and implicit UTF-8 | K + 13h | Default |
| Latin-1 then UTF-8 | B + 12 + 8h | c = 0 |
| Two declared Byte encodings | B + 24 + 8h | Always |

With all high words in UTF-8 Byte the first row is exact. If
no other Byte encoding is used and a native header is paid, each
of the h words costs at least 13.
In the declared setting a native identity cannot be on 26.
Two declarations are necessary. For h ≥ 2 the native header and
five extra bits per word pay at least B. At h = 1 the all-UTF-8
route is cheaper. With another Byte encoding, two Byte headers
are necessary. The sole way to save the second declaration is a
Latin-1 prefix. When c is positive, at least one three-byte
character must then pay 16 more bits in UTF-8 or use a native
header. This covers 12. Use 😀 as the four-byte character and
the earlier high characters for the other rows.

### The opposite extreme

Without an initial byte order mark, the maximum of the minimum
prices over each four-count class is exactly B + 8(a+2b+3c+4t).
Add 12 in the declared setting if there are non-ASCII characters.
One UTF-8 segment gives the upper bound. Using U+0061, U+0710,
U+0915 and U+1F600 for the four widths forces it. The first
character cannot be packed and the latter three have only UTF-8
spellings. The [extreme check](verify_text_max.py) exercises every
nonempty subset of these widths in each setting and band.

## Adding ASCII eligibility

Let x, y, z count digits, other Alphanumeric characters and all
remaining ASCII. The [six-count formula](text_classes.py) tests
four assignments of these counts. If Numeric is used, give it
all digits. Otherwise the digits join the pool of Alphanumeric
characters. Put the entire pool in Alphanumeric or in Byte.
The z characters must be Byte. Opening another data segment of an
already used packed mode cannot lower its price. Transferring a
digit to a paid Numeric run costs at most four and releases at
least five from Alphanumeric or eight from Byte. Likewise a paid
Alphanumeric run can absorb an eligible Byte word for at most
six. These changes can be used as a relaxation because the
attaining strings may be arranged in any order.

Pay the resulting packed costs plus eight per ASCII Byte word.
Add the high-word costs from the preceding tables with a = 0.
If the high-word plan has no Byte segment and ASCII needs one,
add B. Empty high data cost zero. The constructions place all
ASCII Byte words together at the end of the last Byte run, or
in their own run when needed, followed by the packed segments.

**One exception affects the Shift JIS price.** If b = t = 0
and c = 1, and at least ten ASCII characters remain in Byte,
add eight to the Shift JIS row. A one-byte word for this
three-byte scalar must be in A1–DF. The entire stream then has
one halfwidth token, no double-byte token and at most one marked
byte among eleven or more bytes. Neither local splits nor
reordering can change the failed aggregate test. Using 漢 on
8A BF in Byte attains the increased bound. If the extra ASCII
characters can instead go into a packed run, the four choices
already include that alternative. This exception never weakens
the earlier argument for moving more characters into packed
runs, since fewer ASCII Byte words can only remove the penalty.

## Only the scalar count N and UTF-8 length U are known

The [joint function](text_bounds.py) needs at most three calls
to the four-count formula. Set d = U − N. For 0 ≤ d ≤ 2N
put k = ceil(d/2) and take the cheapest of

    (N−k, d mod 2, floor(d/2), 0)
    (N−d, d, 0, 0)                   when d ≤ N
    (0, 2N−d, d−N, 0)               when d ≥ N.

Indeed with A non-ASCII characters, F(A) = B + 8A + R(N−A)
is nondecreasing and increases by at most eight per step.
Supplementary characters add at least 24t beyond F(A) when
Byte is used, and A ≥ k − ceil(t/2). If t is positive that
already covers F(k)+12. For t zero and A ≥ k, the no-Byte
price K + 13A + P(N−A) increases up to A = N−1. Include its
last endpoint separately. The Latin-1 route needs A = d.
For the other Byte routes the least possible number b is d
mod 2, attained at A = k. These observations include both
settings. For d = 0 the only possible counts are all ASCII.

If U > 3N put q = U−3N and g = N−q. Use (0,0,g,q). For
any other counts t = q+2a+b and g = 3a+2b+c. Thus

    32t + 13(b+c) = 32q + 13g + 25a + 19b
    32t +  8(b+c) = 32q +  8g + 40a + 24b.

The first inequality implied by these identities covers the
native route. The second pays even for a missing declaration in
the Latin-1 case. The all-UTF-8 term is unchanged when R(a) = 8a.
Otherwise a ≥ 4, and the surplus of 40a alone pays for an
additional Byte header and both declarations. This proves the
last case without a length cutoff.

## Checks

After [setup](README.md) run

```sh
export PYTHONPATH=.deps:.
python3 -B verify_text_bounds.py --readers
python3 -B verify_text_max.py
python3 -B verify_text_classes.py --readers
python3 -B guess_boundary.py
```

The independent dynamic program permits every word type in its
alphabet, both packed phases for Alphanumeric and all three for
Numeric. It grants additional freedom to declared encodings by
combining non-UTF-8 assignments, while keeping native identities
off assignment 26 in the aligned declared setting. The six-count
check keeps the aggregate exception and tests all 63 possible
halfwidth bytes at all 11 positions in the first failing length.
A [separate test](guess_boundary.py) compares 7,560 guesses with
ZXing JavaScript and checks [448 positive and negative images](out/replay-guess-boundary.txt).
Splitting a Byte segment can recover the text in JavaScript alone.
In all 32 such tests the C++ reader still disagreed.

* [Four counts](out/replay-text-bounds.txt) matched 43,884 cases
  through 18 scalars. The joint formula matched another 37,824
  through 64 scalars. Both readers passed 226 minimum examples.
* [Maximum prices](out/replay-text-max.txt) passed 90 image checks.
* [Six counts](out/replay-text-classes.txt) matched 111,378 cases
  through 12 scalars. They gave a stronger lower bound in 71,405
  of those cases. Both readers passed 161 chosen examples.
