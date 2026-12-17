# Sharp local ceilings through forty singleton words

In the [paired QR Model 2 comparison](README.md), consider a
positive interval scanned forward through a shared Hanzi dot,
the rest of its shared Hanzi run S, then a direct exit on one
declared single-byte assignment C. Keep the text, raw bytes
and correction level fixed. Assume alignment at the exit. As in
[the earlier ceilings](NATIVE_ROOM.md), allow the incoming queue
before the dot to vary freely.

A C word is eligible if the base spelling can be encoded as
strict Kanji or ordinary Hanzi. With **at most 40 non-ASCII C
words**, at most **17** can be eligible. If the queue on entering
C contains only high bytes, the maximum is **12**. Both maxima
are attained locally. No claim is made about realizing each
incoming queue from alignment in a complete symbol or about
historical priority.

| Maximum non-ASCII C words | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34 | 35 | 36 | 37 | 38 | 39 | 40 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Any entry, free ASCII rotations | 9 | 9 | 9 | 10 | 11 | 12 | 12 | 13 | 14 | 14 | 14 | 15 | 15 | 16 | 17 |
| High entry | 7 | 7 | 7 | 8 | 8 | 9 | 9 | 10 | 10 | 10 | 11 | 11 | 11 | 12 | 12 |

For example, a high entry with 12 eligible words requires at least
39 non-ASCII C bytes, or 312 data bits on C alone. The mixed maximum
at 40 uses seven additional ASCII rotations on C in our witness.

## Reconstructing both bounds

The [two-mark argument](PAIR_L.md) leaves ECI assignments 7, 21,
22 and 23. Apply the [synchronized passes](ROUND_PRICE.md) to
the intact and split mark languages. For the mixed bound include
every literal low byte and its identity rotation for free. For
the high bound all active bytes stay high, so no ASCII rotation
can be the first. The terminal costs one word and earns no
eligibility. Every full reverse pass includes at least one high
letter since every strict spelling of a non-ASCII scalar has a
high byte. At most 39 full passes precede the partial pass.

A matrix entry records a word count, eligible count and witness at
fixed endpoints. Composition adds both counts. A non-ASCII rewrite
costs one word and earns one exactly for a strict pair of charge
zero. At the same endpoints a smaller or equal word count and
larger or equal score allow every continuation. Discarding a
dominated entry is therefore safe. The two copies of the automaton
and single jump enforce the partial pass split. For untouched U
and rewritten W in the read order U W, restore the initial C queue
as W U. Read the rewritten letters' outputs in forward order from
the partial pass, then full passes in decreasing depth, then the
terminal. The [compiled recurrence](native40.cpp) saves these
derivations and the [checker](native40.py) compares all maxima
through 25 with the earlier independent table.

Every increase in either maximum is witnessed on assignment 22
with the mark intact. Write the entry to C as P A1 A4 R. Start
before the dot with B7 R P. Consuming B7 for the dot leaves
R P A1 A4. Rotate R unchanged through S using the verified
ordinary pairs or ASCII rotations. Then use the [forward word
matcher](round_witness.py) on the resulting entry and C body,
checking the strict spelling of each scalar, positive intermediate
queues, exact final alignment and the claimed eligible count.
The [replay](out/replay-native40.txt) lists the entry and C bytes
for each new threshold.

## Applying the ceilings

Use the [strict-prefix parser](QUEUE_WORDS.md) with its existing
label and count conditions. For remaining C count at most m, both
tables give at most m−9 eligible words through m = 40. Thus at
least nine C words are ineligible. If the current phase cannot
supply eligible singleton contractions before S, the [native room
inequality](NATIVE_ROOM.md) also bounds current lead plus one if
the dot is still needed, less remaining d, by the table entry at m.
An intervening native mode, or unchanged or changed halfwidth
kana on 20, cannot contract by more than its own d.

For the full 104-bit layout with no excess Byte bytes, apply
the parser with up to 36 remaining Byte words. At 52 bits before
the dot, allow a singleton assignment, Kanji, or halfwidth Byte
on 20. The only further openings are S and the final assignment.
At 80 bits on S only that last assignment remains. An exit on
20 needs at least 20 d. With fewer, require a final C. If no
ASCII can rotate, the existing direct tests at three or four d
apply unchanged through 36 words, including the [join
minimum](NOJOIN38.md) before the dot.

At 52 bits with halfwidth Byte all emitted bytes have been high.
If a low byte could enter through Kanji, use the [ASCII location
test](ASCII104.md) when applicable. Under that test the first
rotation is possible only on C because H or an initial S, then
Kanji and S are all native. In this case stop the prefix parser
successfully at the switch to C. Skip the tests that require no
rotations and use the mixed bound when low bytes can reach C.
Otherwise skip the parser whenever a rotation may intervene.

After setup run `PYTHONPATH=.deps:. python3 -B native40.py`.
Use QR_NATIVE40 with QR_QUEUE_WORDS and QR_ASCII104 for the
extended search. On L664 row 374 the forward search fell from
17,916,319 to 9,642,684 visits, with no surviving contact.
