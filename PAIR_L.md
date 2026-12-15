# A lower bound from two adjacent bytes

The comparison fixes both the text and the concatenation of all
payload bytes. Consider the shifted interval of [NARROW_L.md](NARROW_L.md).
Use its orientation and variables. Suppose that after the required
middle dot the expanded spelling stays in shared Hanzi S until it
switches to one final single-byte assignment C. Count only this part
after the dot, with d as in [PRESSURE.md](PRESSURE.md) and m the number
of non-ASCII words on C. The interval has to end aligned. A negative
lag in the single-byte suffix could never recover.

**In forward order 128d + m ≥ 292. In reverse order 128d + m ≥ 648.**

In a 640-bit candidate m ≤ 80. The inequalities force d ≥ 2 forward
and d ≥ 5 in reverse. In forward order d = 2 requires at least 36
non-ASCII C words. These statements concern the indicated mode
pattern. No assertion of equality on a real symbol is needed.

## Which bytes must survive?

Write q for the unmatched expanded bytes. A step uses x on the base
side and y on the expanded side, satisfying q+y = x+r with new queue
r. The dot leaves all of A1 A4 at the back of the forward queue.
The catalogue checks that x cannot consume the first byte of the
dot's own y. No S word x contains A1 A4 and none starts with A4.
Thus either this pair is still together upon entering C, or the
first byte was just consumed by an S word ending in A1. In that
event A4 is now first and the last byte of the newly appended word
is its circular predecessor. Possible predecessors are A1, AE, B1
and C1. Reaching C1 costs at least two units of d on that last S step.

In reverse order the intact pair A4 A1 survives. The only reversed
S word x containing A4 is A4 BC EF. It cannot consume this A4.
Reverse the words only after assigning the cost for their original
byte order.

## Following two marks

Keep a mark on each of these bytes. Record the ordered adjacent
pair and one flag that says whether the pair wraps from last to
first. On C every y has one byte. On an interior step x therefore
fits entirely inside q. Remove x at the front and append y. Charge
128 times the step's d plus one. Any step not touching a mark may
be ignored. ASCII can rotate other bytes for free. The marks and
their descendants always have values at least 128.

* For a pair within the queue, consuming just its first mark requires
  x to end at that mark. Replace it by y at the back. The pair now wraps.
* For a wrapped pair, consuming just its second mark requires x to start
  there. Replace it by y, which now follows the first mark without a wrap.
* A step consuming both marks replaces them with one mark on y. The
  pair occurs inside x or, for a wrap, at the last and first bytes of x.
* A single mark consumed anywhere in x passes to y.

At alignment x = q+y. A one-byte q may contain a single mark and
a two-byte q may contain both in either orientation. Seed their costs
at the actual terminal charge. Solve first for the distance of a single
mark to alignment, then use that distance when seeding two-mark mergers.
All arc costs are positive. Reverse shortest paths give lower bounds
because every real continuation induces a path of no greater cost.
In particular, omitted unmarked steps cannot change the recorded
orientation.

## Computer check

Run `python3 pair_l.py`. It rebuilds the tables, checks completeness
against the reversible mappings and verifies every terminal and local
inequality independently of the shortest path calculation. Here are
the smallest relaxed costs including the final S step when applicable.
A dash means the search found no path. Fifteen other single-byte
pages have no path in either direction.

| ECI of C | Forward | Reverse |
|---|---:|---:|
| 7 | 527 | 779 |
| 21 | 908 | 1,042 |
| 22 | **292** | **648** |
| 23 | 1,163 | 1,163 |

At a total of 76 header bits, three declarations and data headers
exhaust the budget. The only possible modes are an initial multibyte
Byte segment, S and C, in the chosen direction. The single-byte page
is necessary by the bound on halfwidth runs checked in `pair_l.py`.
For r = t+u+a and n expanded Byte bytes, the two width tests require

    32n + 40h − 24r ≥ 1864
    8n + 31h + 15(r−d) ≥ 852.

For each h insert first the greatest possible n and then the greatest r.
This gives h ≥ 10 and t+u+a ≤ 11 forward. In reverse it gives h ≥ 12
and t+u+a ≤ 10. These restrictions use the exact payload requirement
throughout. Historical priority is unverified.
