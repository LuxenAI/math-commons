# The third price and eight exact capacity limits

Use the [two QR Model 2 grammars](README.md). Fix the Unicode
text, full raw byte string and correction level within every
comparison. Require a strict spelling. Choose an expanded spelling
that minimizes bits over **all** spellings of its input and uses
a Hanzi cell unavailable in the strict grammar. It has t ≥ 1 extra
bytes, counting length minus one for each Byte-mode scalar.

Let P be the [periodic minimum](PERIOD.md), Y this expanded price
and X the minimum strict price at the same count widths. Measure
all prices before termination and padding.

**In the first sixteen prices starting at P, only P, P + 8 and
P + 11 are possible.** The first two are always attained when
they fit. The third is attained for t ≥ 2 at versions 1–9, and
t ≥ 4 at the two wider counts, whenever the price fits.

At Y = P + 11 the following are sharp lower bounds on X − Y.

| t | Versions 1–9 | Versions 10–26 | Versions 27–40 |
|---|---:|---:|---:|
| 1 | impossible | impossible | impossible |
| 2 or 3 | 23 | impossible | impossible |
| 4 | 23 | 156 | 156 |
| 7, 10, 13, … | 23 | 188 | 188 |
| Remaining t ≥ 5 | 23 | 5 | 3 |

## Joint limits

Now also require both prices to fit the indicated version and
level. These are the **largest possible t**. All eight are attained.

| Version | L | M | Q | H |
|---|---:|---:|---:|---:|
| 26 | 1,007 | 776 | 545 | 426 |
| 40 | 2,196 | 1,730 | 1,229 | 936 |

For example, at 40-L, P(2197) = 23,634. Only 14 bits remain.
At P or P + 8 at least 102 more bits would be needed for X.
At P + 11, since 2197 has residue 1, at least 188 more bits
would be needed. This excludes t = 2,197 without assuming the
expanded spelling attains the absolute lower bound.

At 26-H there are exactly 16 spare bits at t = 427. The extra
one-residue test below rules out a tie in the last slot. In each
other case the three prices suffice. The verifier checks each
larger t until P exceeds capacity, after which P increases strictly.

| Level | Version 26 X / Y | Version 40 X / Y |
|---|---:|---:|
| L | 10,960 / 10,955 | 23,640 / 23,637 |
| M | 8,496 / 8,491 | 18,672 / 18,669 |
| Q | 6,032 / 6,027 | 13,328 / 13,325 |
| H | 4,760 / 4,755 | 10,200 / 10,197 |

Five strict symbols fill capacity exactly. All sixteen symbols
first fit the indicated versions. See the [40-M strict](out/period-joint/40-M-base.png)
and [expanded](out/period-joint/40-M-expanded.png) example.

## Reconstructing more than the cheapest path

Retain the [positive interval](PERIOD.md) between the two optima.
Let i be its residue and j the total residue of t modulo three.
Use the score F = 3Y − 32t and row T of periodic bounds. The
omitted Byte words cost R = [0,16,8][(j−i) mod 3] plus a
nonnegative multiple of 24. Also T[i]+R−T[j] is 0 or 24.

For the moment allow free ASCII rotations inside the interval.
The inverse check includes these. To list actual contacts without
them, use the [suffix test](PERIOD_GAP.md) with every score
increment up to 45 in steps of three. A real rotation would cost
at least eight bits in Byte, so its retained interval costs at
most T[i]+21. The [first-rotation test](PERIOD_EARLY.md#the-first-ascii-rotation)
also checks paths that would require a rotation to complete. No
low byte can occur with that allowance. Thus the enumeration without rotations suffices.
A new Numeric or Alphanumeric segment requires at least 18 bits.

| Widths | Score ceiling | Calls | Aligned at +11 | Crossings at +11 |
|---|---:|---:|---:|---:|
| 1–9 | 575 | 6,672 | 43 | 80 |
| 10–26 | 653 | 3,513 | 31 | 32 |
| 27–40 | 659 | 3,513 | 31 | 32 |

No reverse entry occurs. The [implicit split](PERIOD.md) through
659 has no marked join. The implicit UTF-8 searches reach 24
and 35 states. The Latin-1 queue counts are 960 and 428, the
Shift JIS counts 2,704 and 4,978.

The retained prices have increments 0, 3, 8 or 11 bits. All
start on UTF-8 and all end on Byte. A new declaration together
with its new data header costs at least 24 bits. An extra initial
unmarked Byte segment already costs 20 with its first byte. A
native exterior would need an additional data header as neither
end is native. Splitting an identical declared Byte run cannot
help an optimum. All count fields suffice within capacity.
Thus exterior material just extends the end runs. The only
crossings end on single-byte page 13 with the strict side ahead.
They cannot realign.

Consequently the only possible additions above a retained price
in this range, after adjusting for residue, are 0 or 8 bits.
The [gap theorem](PERIOD_GAP.md) excludes +3 for a full optimum.
The [second price proof](PERIOD_TIER.md) treats +8. This leaves
only +11 to analyze.

## Strict costs at +11

For each aligned contact the checker converts each expanded word
to its scalar and verifies the same strict raw string. The
whole-segment check finds a single strict factorization, beginning
with D8 on 24 and ending with a UTF-8 word on 26. Thus an exterior
non-ASCII UTF-8 prefix adds one opening to X beyond its data cost.
Here the two ends of the chosen interval are aligned. This forces
all prefix words to match by maximal UTF-8 length, as in the
[equality proof](PERIOD_FIT.md).

On a +11 contact no singleton can remain. All final pages except
29 have only singleton words. The two page-29 endings have
retained t = 3. Even one two-byte suffix on 29 incurs 24 excess
points at residue 1. Further such words cannot decrease that
excess, by the residue inequality. Thus only a prefix is possible.

At the narrow widths the core differences for the 43 contacts
belong to {−25, −1, 23, 47, 116, 140}. Adding a nonempty prefix
adds 24. Negative differences contradict optimality. The least
remaining possibility is 23. Both contacts at t = 1 have
difference −1 and no prefix, so neither is optimal.

The narrow +3 aligned core can also become +11. Its difference
is −25. A non-ASCII prefix adds 24 and at most one high singleton
suffix on 22 adds another 24. An ASCII singleton can join an
existing Byte segment. The only nonnegative result is again 23.

At the wider widths use the following complete list. Each entry
shows the core difference before prefixing.

| Core t | Count | Middle | Wide |
|---|---:|---:|---:|
| 3 | 1 | −27 | −29 |
| 4 | 15 | 156 | 156 |
| 5 | 15 | 188 | 188 |

In the last two rows the strict optimum uses Kanji for 8491.
The Kanji and Hanzi headers both grow by two bits at the wide
counts, preserving the difference. A nonempty prefix costs 32
extra in X. The t = 3 core requires
one to be optimal. It can reach residues 0 and 2 without residue
penalty. The first such lengths are 6 and 5. The t = 4 core can
reach every residue. The t = 5 core can reach only residue 2.
These give the wider rows in the first table.

## The last slot at 26-H

At residue 1 the ceiling for P + 16 is T[1]+48 = 640.
Only a retained interval of residue 1 can itself have increment
48. The other two residues already pay a 24-point penalty.
Reconstruction restricted to residue 1 takes 1,562 calls and
finds seven such paths. The strict differences are 72 once,
104 three times and 136 three times. The only possible prefix
adds zero or 32 to these differences.

An earlier retained price can contribute at +16 only from the
0 or +8 cases, by the multiples of 24. All their endpoints are
26 and 15. Up to two additional singletons cannot reduce the
positive strict difference. Any high suffix must pay at least
its data price. At most two ASCII characters are cheaper to
retain as Byte than to isolate under either neutral header at
middle widths. An extra data header alone costs at least 20
in Byte, and a native exterior cannot fit. The same first-rotation check passes with the
48-point allowance at residue 1. Hence X > Y at the last slot, excluding t = 427.

## Constructions and version changes

For all middle and wide maxima use `ط·ЁぇГСџ` with payload
D8B7A1A4A7A7A4A7B3D19F, the [narrow exception](PERIOD_GAP.md).
Write t−3 = 3q+r. Prefix q copies of 😀 and one ☃ if r = 2,
all in UTF-8. At wider counts the strict price of this core is
216. Its expanded price including the incompatible cell is 243
or 245. The extra 32-bit strict opening reverses their order.

For t ≥ 4 congruent to 1 modulo three, use `ط·‘Є‘РяР’В¤`
and D8B7A1A4E28098D08491D0FFD092C2A4 with (t−4)/3 copies
of 😀 before it. At narrow widths the variant with another dot
and one leading 😀 has t = 8. The [437-bit base](out/period-joint/large_gap-8-H-base.png)
needs 6-H. Its [273-bit optimum](out/period-joint/large_gap-8-H-expanded.png)
needs 4-H, removing 592 of 1,681 modules.

To attain the narrow minimum difference, prefix `ط·”Ī‘Ρџ` and
D8B7A1A4A1CEA1D19F by the same forced prefix as the [single-dot
example](PERIOD.md) at t ≥ 2. At t = 7 the [280-bit base](out/period-joint/narrow-7-L-base.png)
needs 3-L and the [257-bit optimum](out/period-joint/narrow-7-L-expanded.png)
needs 2-L. The independent [projection](PROJECTION.md) matches
both smaller examples. The constructions have forced prefixes.
After fixing those words the two possible factorizations reduce
to a finite whole-segment check.

Run `python3 period_joint.py` after [setup](README.md).
See the [replay](out/replay-period-joint.txt). Historical priority
is unverified.
