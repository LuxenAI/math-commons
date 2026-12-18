# A price of 423 before a final ordinary Hanzi run

Consider a forward [positive interval](NARROW_L.md) around the shared
Hanzi middle dot with identical Unicode, raw bytes and correction level
in the [two Model 2 grammars](README.md). Use narrow widths. Let C be
a declared single-byte page, S shared Hanzi, H ordinary Hanzi, and F
UTF-8 Byte. Count strict excess d as bytes beyond one per non-ASCII
scalar, discounting a native-eligible pair by one. Write m for the
number of non-ASCII C words.

**When the marked S leads directly to C then H, with H closing
the interval, 128d + m ≥ 423.** It suffices to count d from the
marked dot through the end. The constant is a lower bound from
a relaxation. Attainment in a full symbol is open.

## Proof

Mark the two bytes of A1 A4. At C entry the pair is intact or A4 is
first and its circular predecessor is A1, AE, B1 or C1. Reaching C1
costs at least two d in S by the [pair argument](PAIR_L.md). For
the final H the only possible incoming queues are E4 and D1, charged
at least two and three d respectively by the [terminal proof](END_H.md).

Apply the two-mark shortest-path inequalities with an edge cost of
128d + 1 for every C word, including low strict bytes. Use terminal
prices 256 and 384 for E4 and D1. ASCII rotations can be ignored
because the two marked descendants are high and preserve their
circular order. The [checker](late_f.py) tests the inequalities
on every rule and prices all five marked starts, including the
S charge. The remaining eleven pages have no path.

| C assignment | 5 | 6 | 7 | 15 | 18 | 21 | 22 | 23 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Least relaxed cost | 649 | 524 | 916 | 518 | 1031 | 777 | 423 | 1032 |

## A full 104-bit consequence

If all 104 opening bits are retained, the interval starts on F,
and 128d plus the total number of non-ASCII Byte words is below
423, **only F H S C and F S H C are possible**. Here d is the
total. It is at most three. For a base requiring version 10-M, the
[forward theorem](FORWARD_M.md) forces at least 554 expanded bits
in either order.

To prove the restriction let B and K mean Shift JIS Byte and
Kanji, and T Big5. The [opening enumeration](short_labels.py)
leaves the two orders stated above and seven others.

* F H S B fails by the [single-assignment bound](SHIFT_EXIT.md).
* F S C H fails by 423.
* F S B H, F S K H, F S F H and F S T H must enter H with a
  one-byte queue after charging at least two d. Invert the intervening
  run. Only one d remains. Every non-ASCII rule on these labels with
  a longer strict spelling has three strict bytes and costs two d.
  Four-byte UTF-8 identities preserve length. Thus the lead cannot
  grow past one byte, too short for either marked start.
* F S H B must finish with the strict word EF BD BD. A crossing
  leaves EF on inversion and the previous length test applies.
  Exact alignment leaves EF BD. Inverting B without growing the
  lead gives EF BD and BD EF at length two. Inverting H as well,
  even ignoring the price of all one- and two-byte strict words,
  adds only 82 E5, 8B D2 and A4 E7. None is a marked start.
  All these leads are high and so no ASCII rotation adds a case.

The surviving orders have only high non-ASCII expanded words.
No first ASCII scalar can consume such a lead. Every opening is
present, so the omitted high words are in the endpoint runs, and
ASCII can occur only at the aligned ends. The whole-input forward
theorem permits them.

For the reverse scan the same argument on ASCII extends the
[one-d exclusion](SHORT_LABELS.md) to nonzero ASCII allowances.
Through one d only F H S C and F S H C survive the opening and
terminal tests. The former requires at least five d after F in
this price range. The latter is C G S U in physical order, with a
[555-bit lower bound at M](SWAP_M.md) permitting ASCII at both ends.

## Verification

Run `python3 late_f.py` for the [proof checks](out/replay-late-f.txt)
and the two-reader positive control at the 554-bit boundary.
For the search run `python3 expanded_prices.py --case M 548 --tight
--rows 582 590`. The [ordered replay](out/replay-M548-582-590.txt)
tests both orientations. With the new test, row 582 requires 5,525
forward visits. The comparison run without the new test used
74,340,579. See the [before and after counts](out/replay-M548-forward-controls.txt).
The nine rows take 9,329 forward visits in total after the change. Priority remains unverified.
