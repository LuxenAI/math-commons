# How much can one encoding guess change a QR?

For a fixed Unicode string and level, compare the smallest aligned
symbol using inferred Shift JIS with the best aligned symbol when
that option is disabled. Keep all other choices, including implicit
UTF-8, Latin-1, native modes and explicit assignments. **The saving
is at most nine versions, achieved at all four levels.** The same
bound applies to how far the old aligned proof, ignoring guess
tests, could underestimate the actual version.

This is a new proof for the [existing encoder](TEXT_QR.md). The
previous encoder could already search the repaired routes.
The examples below compare different allowed routes on identical
texts. They are synthetic, and the two verified symbols can have
different underlying bytes. All statements use clean text without
U+FEFF or U+FFFD, the lab spelling tables, the two pinned readers
and fitting Model 2 versions. The version bounds here concern the
aligned grammar. The [certificate](TEXT_PROOF.md) separately
accounts for differing word boundaries in the default model.

## Three extra data bits can save nine versions

Take x/2 repetitions of ﾂ｡, seven 漢 characters and y copies of ⅰ
(U+2170). The low-price Shift JIS spelling uses C2 A1 for each
pair. That looks like valid UTF-8 to the readers. Moving the
first 漢 from Kanji to the preceding Byte segment adds **three
bits** because 16 replaces 13. The new bytes at the end of the
segment, 8A BF, disqualify UTF-8. The raw concatenation of this
repair equals the failed attempt. Both readers now agree.

| Level | x | y | Failed bits | Verified control | Verified repair | Version |
|---|---:|---:|---:|---:|---:|---|
| L | 432 | 626 | 11,741 | [18,651](out/shift-repair/L-control.png) | [11,744](out/shift-repair/L.png) | 36 → 27 |
| M | 372 | 539 | 10,130 | [16,082](out/shift-repair/M-control.png) | [10,133](out/shift-repair/M.png) | 38 → 29 |
| Q | 254 | 368 | 6,963 | [11,027](out/shift-repair/Q-control.png) | [6,966](out/shift-repair/Q.png) | 37 → 28 |
| H | 182 | 262 | 5,009 | [7,915](out/shift-repair/H-control.png) | [5,012](out/shift-repair/H.png) | 36 → 27 |

At L the repaired symbol fills every data bit. The control uses
ECI 20 and 26. The grid drops from 161 × 161 to 125 × 125.
The [checker](shift_repair.py) prices the UTF-8 option, all declared
plans with an optional Latin-1 prefix and the impossibility of a
pure Latin-1 route. It verifies the control and repair at each
level and replays the [minimum-size receipt](out/shift-repair/L.json).

## Why nine is sharp

Let R be the price of a relaxed aligned plan. It may ignore
guesses. We construct a plan of cost F without inferred Shift JIS.
At equal header widths, or going from middle to wide widths,

    37 F ≤ 59 R + 4.

For an implicit Shift JIS or Latin-1 plan take the better of two
conversions. U changes Byte segments to unmarked UTF-8 and keeps
all other modes. D declares the original Byte encoding, uses
assignment 20 for Kanji, and writes each Hanzi segment as UTF-8
Byte under 26. Packed segments need no switch. D may keep the
current assignment when it is suitable. Both plans preserve text.

Charge D a full 12 bits at every non-packed segment initially.
On each segment evaluate the slack 59 R − 11 U − 26 D. For a Byte
segment the UTF-8 expansion costs at most 24 bits per Shift JIS
source byte or 16 per Latin-1 byte. A Hanzi cell expands to at
most 24 bits. With these charges every additional unit has
nonnegative slack. Substitution of the [headers](optimize.py)
at the shortest length gives nonnegative slack except for a narrow
Shift JIS Byte segment, with deficit 48. The [arithmetic check](shift_repair.py)
covers every width transition used here.

In that exception all Byte and Kanji segments share assignment 20.
If h Hanzi segments occur, at most h+1 declarations of 20 are
needed, even with packed data between them. Each Hanzi contributes
at least 144 slack, covering 48(h+1) when h ≥ 1. With no Hanzi just
declare 20 once. This costs R+12, sufficient for R ≥ 20. At R=20
the extra 4 in the inequality is necessary, as shown by one ｶ
with implicit Shift JIS available versus explicit assignment 20.
Since 37 min(U,D) ≤ 11 U + 26 D, the inequality follows.

An already explicit plan can declare a guessed Latin-1 prefix for
at most 12 extra bits. When needed, its prefix contains a Byte
segment costing at least 20 bits, or 28 at middle widths. An
implicit UTF-8 plan needs no repair. The two-bit header increases
from middle to wide on non-Byte modes are covered by 22/37 of
their old costs. For a narrow to wider change use the simpler
bound F ≤ 3 R by converting implicit Byte segments to UTF-8 or
declaring a Latin-1 prefix. This covers both payload and headers.

For each level and v ≤ 30, capacity at v+9 covers these conversions
from capacity at v. For v > 30 two fitting versions cannot differ
by ten. As usual an overflow of the character count could not
fit the largest version with that width. These are bounds on
grammar prices. Every displayed PNG also passed an actual replay.

## A second limit when unmarked UTF-8 is disabled

Under `--declared` only Latin-1 can be inferred for Byte data.
For texts requiring Byte data, compare with the cheapest route
containing a declaration. The largest possible version difference is
**12 at L, Q and H, and 11 at M**.

Use Ã· followed by k copies of ⅰ. The bytes C3 B7 for the first two
characters would be read as ÷. Moving the middle dot into Hanzi mode
costs five more bits and leaves C3 by itself as Latin-1. The
character ⅰ has an unmarked Hanzi spelling. With a declaration it
requires UTF-8 in this grammar.

| Level | k | Best explicit | Repaired | Version |
|---|---:|---:|---:|---|
| L | 937 | [22,552](out/declared-repair/L-control.png) | [12,242](out/declared-repair/L.png) | 40 → 28 |
| M | 775 | [18,664](out/declared-repair/M-control.png) | [10,136](out/declared-repair/M.png) | 40 → 29 |
| Q | 531 | [12,808](out/declared-repair/Q-control.png) | [6,964](out/declared-repair/Q.png) | 40 → 28 |
| H | 381 | [9,208](out/declared-repair/H-control.png) | [5,014](out/declared-repair/H.png) | 39 → 27 |

For the upper bound apply conversion D. At middle or wide source
widths each segment reprices to at most 24/13 of its old cost,
even at wide destination widths. A Hanzi run of length n re-encodes
for at most 32+24n versus at least 18+13n. A narrow source needs
a factor of at most two. The [capacity check](declared_gap.py)
proves the four bounds. The same reasoning applies to the earlier
aligned proof's version error. Using ¡ followed by k+1 copies
of ⅰ instead, the implicit guess cannot be repaired and the higher
version is necessary. These are [separate examples](out/replay-declared-gap.txt).

## Verifying the lower bounds

The [reference solver](check_guess_proof.py) enumerates whole
segments and stores actual bytes. It matched all 16,722 prices on
2,787 short texts, two policies and three width bands. Checking
only the local guesses underprices À00000000À at 81 instead of
86 bits. Checking only the concatenation underprices £00000000ÿ
at 81 instead of 92.

For every version and level let m be its ordinary Byte limit.
Take m−3 lowercase a characters followed by ¡¡¡. The Latin-1
guess fails on the final three bytes A1 A1 A1. Neither character
has a packed or native mode, so splitting does not change the
aggregate. Explicit Latin-1 adds 12 bits and UTF-8 adds 24. The
lower bound rises from four below capacity to eight above. The
[all-capacities test](guess_capacities.py) checks both policies
and verifies 156 next-version PNGs. Version 40 has no successor.

For default text, the [enumeration](nine_versions.py) with no 漢
between the two runs counts 9,044 cases of a nine-version error
among 1,778,225 fitting length and level triples. These are
changes in proof strength. The comparison tables above are
separately verified reductions in real symbols. No claim of
historical priority is made.

After [setup](README.md) run

```sh
export PYTHONPATH=.deps:.
python3 -B check_text_proof.py
python3 -B check_guess_proof.py
python3 -B guess_capacities.py --readers
python3 -B nine_versions.py out/nine
python3 -B shift_repair.py
python3 -B declared_gap.py out/declared-gap
python3 -B declared_repair.py out/declared-repair
```
