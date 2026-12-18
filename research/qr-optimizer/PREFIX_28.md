# A sharp bound with 28 characters fixed

Fix only the first **28 characters and 56 raw bytes** of the
[684-bit input](684_L.md). Under the two [Model 2 grammars](README.md)
every completion whose base needs version 10-L costs at least **684
expanded bits**. The same input proves equality. This leaves the
29th character, both segmentations and all later bytes free.

Run `python3 prefix_28.py` and `python3 v10_684.py`. The first script
checks the bound. The second verifies the attaining input including
the reader outputs. These are local optimality results. Other prefixes
may still improve the global value.

## The prescribed part

Enumerate every possible factorization of the first 28 scalars,
allowing the last word to extend beyond the known raw bytes.
None crosses the cut. The first base word forces assignment 24.
There is one base path of words, consuming 47 bytes. The minimum
prefix costs are 971 and 1,114 bits at narrow and middle widths,
by [disjoint cuts](cuts.py). The narrow plan ends in two Hanzi
cells under 29. Changing that last segment to Byte costs two more
bits. At either width the last assignment is necessarily 29.

The expanded path using 47 bytes also costs at least 971. The only
other word path consumes 56 bytes. With declarations its narrow
price by last label is 447 for Hanzi on 29, 462 for Byte on 29
and 475 for shared Hanzi on 30. With no declaration the only
possible Byte guess is UTF-8, and the price is at least 395. Both
56-byte possibilities leave the same pending bytes

    C1 A1 AE A1 C0 D4 B1 A1 A1.

Suppose the expanded price is at most 683. Let M count its remaining
bytes and k its remaining non-ASCII scalars. Use the [Byte
copy](684_L.md#a-bound-for-every-extension) of the base suffix. The first scalar
cannot be ASCII or U+FEFF because its base word begins with C1.
Subsequent ASCII can attach to an adjacent Byte run, preserving
any UTF-8 continuation needed for U+FEFF. All counts fit since
even a Numeric byte costs at least three bits. The copied base
suffix must encode M+9 bytes. For the base to miss version 9,

    1,857 ≤ X ≤ 971 + 72 + 8M + 24k.

Thus 8M+24k must reach **814**. The contribution per expanded data
bit is at most 40/13 except on non-ASCII singletons, where it is 4.

## A short inverse test for implicit paths

In UTF-8 Byte, the expanded length dominates every base length.
ASCII cannot shorten the lead. In Kanji and implicit Hanzi the
lead falls by at most one per word. Thus it must first hit zero
in a native mode. Exhausting the 23,282 Kanji word pairs finds
no alignment x = q+y with q nonempty. Across 22,366 implicit
Hanzi pairs the only possible q is E4. Undo positive steps by
removing y from the end of x+r for each known successor r.
The complete inverse set on Hanzi including free ASCII rotations
is **E4 and D1**. Neither equals the nine-byte queue above.

So a change away from Hanzi followed by a change back is necessary.
Two further headers leave at most 683−395−24 = 264 body bits,
and 264×40/13 is below 814. This same inverse test independently
excludes the [29-character implicit case](684_L.md#implicit-path).

## Declared paths

Without a non-ASCII singleton the contribution is at most
(683−447)×40/13, below 814. A singleton requires another assignment
and a Byte header, costing at least 24. There is no room for a
further opening since 4×(683−447−24−12) < 814. For the same reason
the prefix must end in ordinary Hanzi at 447 or more.

Let h be the number of extra Hanzi cells and b the bytes in the
new Byte segment. Subtract a from b to obtain its non-ASCII
scalar count. The two inequalities

    13h + 8b ≤ 212
    40h + 32b − 24a ≥ 814

leave (h,b,a) = (2,23,0) or (0,26,0).

In the first case the initial Hanzi extension has exactly two
choices. 薄 with base C1 A1 consumes the [29-character prefix](684_L.md)
already proved impossible below 684. 痢 uses C1 A1 on 29 and joins
the existing run. Switching the last prefix segment to Byte for
two bits and saving 24 then gives X ≤ 973+72+80+736−24 = 1,837.

## The 26-byte case

Each remaining expanded word is one high byte. Page 20 has only
odd-length base alternatives for those words, so it cannot absorb
the odd nine-byte lead. For each of the 19 other pages apply
[circular parsing](NEAR_MISS.md#a-circular-reduction) to the nine
bytes. Score each reduction 5 for an eligible ordinary Hanzi base
word, 9 for an eligible Kanji word and zero otherwise. These are
the respective maximum savings against declaring a fresh middle
Byte run for a single word. The aligned final step and every
subsequent identity have score zero. The only page allowing a
reduction is 22, with **total score at most 25**. Maximizing both
contributions together matters because their separate maxima of
five Hanzi and one Kanji would allow a saving of 34.

In any feasible base factorization, consecutive suffix words cannot
share an assignment. The first cannot share 29 with the prefix
either. Either join would give X ≤ 973+72+32×26−24 = 1,853.
Thus every suffix scalar must start a new declared segment in a
middle optimum. These words consume 26+9 bytes. Even granting
the entire native saving, the required price is at least

    Z ≥ 1,114 + 8×35 + 32×26 − 25 = 2,201.

That exceeds the 2,192 bits of version 10-L by nine.
