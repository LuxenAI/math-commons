# Minimum of 681 bits with 24 characters fixed

Take the first 24 Unicode scalars and the first 48 payload bytes of the
[681-bit example](681_L.md). Under the [two Model 2 grammars](README.md),
allow every completion of both strings, including every segmentation,
subject to the optimized base first fitting version 10-L. The expanded
price is at least **681 bits**, with equality attained. The general
minimum across other prefixes remains open.

```text
ط·‘ぁ恕∷ˇ∷’∷＊∷＊”耍×”芄‘痢旌№‘薄
d8b7a1a4a1aea4a1cba1a1cba1a6a1cba1afa1cba3aaa1cba3aaa1b1cba3a1c1a1b1dcb9a1aec1a1ecbaa1eda1aeb1a1
```

Run `python3 prefix_24.py` and `python3 v10_681.py` after setup.
The former tests the lower bound, including a control one bit above
the exclusion. The latter verifies optimality on the attaining input
and decodes both symbols.

## The first 24 words

Assume an expanded price of at most 680. Apply the [prefix and
assignment checks](PREFIX_26.md) at the earlier cut. No possible
word straddles the 48th byte. Both grammars have just one path
consuming 40 bytes, starting in assignment 24 and costing at least
846 narrow bits. The only other expanded path consumes 48. Its
minimum by last mode is 395 bits for declared Hanzi on 29, 410
for Byte on 29 and 343 for implicit Hanzi with UTF-8 Byte.

The expanded spelling leads by `EC BA A1 ED A1 AE B1 A1`. If M more
expanded bytes encode k more non-ASCII characters plus any ASCII,
the [base Byte copy](PREFIX_28.md#the-prescribed-part) requires

    8M + 24k ≥ 1,857 − 846 − 64 = 947.

On the implicit path three openings would leave at most 301 bits
at 40/13 units each. With at most two openings the [inverse
closure](PREFIX_26.md#no-declarations) contains only 20 states
and cannot reach an eight-byte lead. On a declared path 285 bits
at 40/13 are also insufficient. A high singleton thus requires a
new Byte opening and declaration, leaving at most 261 bits.
Another change would leave 237, at most 948 units at four per bit.
The charge is a multiple of eight, so at most 944 is possible.

For Shift JIS apply the [join count](PREFIX_26.md#shift-jis) with
c = floor((8+h+w)/2). Across 60 profiles the corrected maximum
is 808. For the 19 other single-byte pages, called C, allow h more
ordinary Hanzi and g more Byte pairs on 29 before switching. Leave

    L = 261 − 13h − 16g − 12[g>0].

Even a Byte pair extending the earlier Byte segment costs at least
the extra 12 since the Byte endpoint is 15 bits dearer. The margin
4×261−947 = 97 permits at most eight pairs and at most two in Byte.
Allow those Byte pairs anywhere. Enumerating matches in order gives
1,673 paths, each with at least eight pending high bytes. No ASCII
is possible before alignment. After switching to C, the lead can
only shrink or stay unchanged. Once aligned, each further word must
coincide in both spellings.

Test all adjacent pairs including the wrap, then run [ordered
passes](ROUND_PRICE.md) through floor(L/8) C words. Of **2,783**
ordered tests, 24 can reach alignment in time, all on assignment 22.

| Page | 4 | 7 | 21 | 22 | 23 | 24 |
|---|---:|---:|---:|---:|---:|---:|
| Ordered tests | 15 | 870 | 207 | 1,661 | 8 | 22 |

## The savings must happen in time

At each contact let q be the pending queue of length l at entry
to C. The extra pairs determine the extra text by decoding under
29. Verify its base prefix using the consumed raw bytes. Let X be
the cost of a narrow plan, B the price after converting its last
segment to Byte under the required final assignment and Z the
[cut lower bound](cuts.py) at middle widths. Take the largest B
over possible last assignments. The replay checks that any choice
of assignment concerns only a one-word Byte segment.

Let m count high C words and a count ASCII. In the middle base
optimum count r changes of assignment on the high words, starting
at the prefix assignment and skipping ASCII. Let H and K count
Hanzi and Kanji eligible base words among those m. With
D = ceil(10a/3), three necessary inequalities are

    8m + min(8a, 14+D) ≤ L
    8(l+m+a) + min(X+24m, B+24r) ≥ 1,857
    Z + 8(l+m) + 32r + min(8a, 15+D) − 5H − 9K ≤ 2,192.

ASCII costs at least the displayed minima by either using only
Byte or paying at least one neutral opening. Even a narrow
Alphanumeric opening plus its data costs at least 14+D for
a positive number of characters. The second line copies each
high word separately or follows the middle assignment sequence
in Byte. ASCII can join after the alignment word. The third line
charges every change and grants the [native savings](NEAR_MISS.md#two-prices-constrain-one-assignment-sequence)
on every eligible high word.

First maximize 5H+9K jointly by [circular parsing](PREFIX_28.md#the-26-byte-case),
ignoring order of processing and the number of steps. Require m
at least the minimum alignment count. Only three rows remain.

| q in hex | m | a | r | Narrow upper bound | Required saving |
|---|---:|---:|---:|---:|---:|
| EDA1AEB1A1ECBAA1AE | 27 | 1 | 27 | 1,862 | 27 |
| EDA1AEB1A1ECBAA1AE | 28 | 0 | 27 | 1,862 | 27 |
| AEB1A1ECBAA1AEEDA1 | 26 | 0 | 26 | 1,862 | 22 |

For a base word x and its one-byte expanded partner charge

    9(length(x) − 1) − 5[Hanzi eligible] − 9[Kanji eligible].

Each charge is nonnegative. The length differences telescope to l
at alignment. Later identities have zero charge. Thus the exact
ordered passes need only accept q with total charge at most
9l minus the required saving and at most m steps. All three tests
fail. This combines the width constraints with a finite limit on
the number of words available to earn the savings.

The actual example reaches a different ten-byte queue with 183
bits left under the assumption. Raising that allowance by one
admits 23 C words and the actual 681-bit spelling.
