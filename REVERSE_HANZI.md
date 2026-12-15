# A version 10 obstruction for a reverse residual contained in Hanzi

Use the [paired QR Model 2 grammars](README.md). The base and expanded
plans have identical text, complete raw payload and correction level.
For base version 10 the following lower bounds apply to **one specific
order of expanded assignments**.

| Correction level | Expanded bits excluded through | Lower bound in bits |
|---|---:|---:|
| L | 686 | 687 |
| M | 553 | 554 |
| Q | 462 | 463 |

These are lower bounds for the class below. They do not establish that a
symbol in this class attains any of the three prices.

## Scope

The text contains no ASCII. The entire expanded plan consists of four
nonempty segments in physical order.

1. C is Byte on one declared single-byte page.
2. S is shared Hanzi on ECI 30 and includes a marked U+00B7.
3. G is ordinary Hanzi on ECI 29.
4. The last segment is Byte on ECI 26, UTF-8.

Choose a middle-width optimal base spelling. At a cut after any scalar
write the lead as the number of base bytes so far minus the number of
expanded bytes so far. Require a positive lead immediately after the
marked dot, and a lead at the end of C no larger than the total byte
length of S and G. No sign condition is needed at cuts inside G or the
UTF-8 segment. The result assumes such a base optimum exists. It does
not cover a residual extending into UTF-8, a leading unmarked Latin-1
segment or other orders of assignments.

## What the single-byte page must produce

Read the common raw payload from right to left. A positive base lead
in physical order becomes a queue of unmatched expanded bytes in scan
order. If a scalar has reversed base word x and reversed expanded word y,
the queue changes from q to r by q+y=x+r.

At the marked dot, y is A4 A1. The [reverse marker check](ONE_ASSIGNMENT.md)
shows that x has at most two bytes and cannot end in A4. Since q is
nonempty, neither marked byte is consumed. The only reversed S base
word containing A4 is A4 BC EF, which cannot consume A4 with A1 next.
Thus the mark survives every remaining reversed S step. Every word
appended behind it is a complete reversed shared Hanzi cell.

At entry to C the queue, reversed back into physical order, is the
portion of the raw payload between the two C cuts. By the lead bound
that portion is a prefix of S followed by G. Therefore the queue in
scan order must have the following form.

* Before the mark, allow one optional lead byte and any number of
  complete reversed Hanzi pairs. The optional byte arises when the
  prefix ends inside a cell. Relax the complete pairs to all leads
  A1–A4 or B0–FA and trails A1–FE.
* The mark is A4 A1.
* After it, allow zero or more complete reversed shared Hanzi cells.

In [reverse_hanzi.py](reverse_hanzi.py) states 0, 6 and 7 recognize the
first part. State 1 is between the marked bytes, state 2 accepts and
states 3–5 remember which shared lead must come next.

C produces one expanded byte per scalar, so in reverse the queue can
only shrink or stay the same length. The two spellings must align by
the physical start. If they align earlier, ignore the aligned remainder
of C. The costs already paid bound the required length and excess from
below. We use the [adjacent-pair filter](PAIR_L.md) and then the
[synchronized pass algorithm](ROUND_PRICE.md) with this eight-state
language. The latter counts each non-ASCII C word once. Its extra free
rotations of low bytes cannot help, since a low descendant would remain
in the reconstructed queue, where the language permits only high bytes.

## Combining the prices

Let m count C words, n count cells in S and G together, b count UTF-8
bytes and s count UTF-8 scalars. Then n ≥ 2 and 2s ≤ b ≤ 4s. The four
declarations and segment headers cost 104 narrow bits. Thus

    Y = 104 + 8(m+b) + 13n
    N = m + 2n + b             total bytes
    T = m + n + s              total scalars
    L = N − T                  total base excess

Take x one bit above version 9 capacity and z equal to version 10
capacity at the same level. Base version 10 requires narrow base price
at least x and middle base price at most z. At the tested prices N is
below 256, so changing count widths does not overflow any segment.

A base spelling with no declarations gives a narrow copy costing at
most 8N+12T+L. Indeed each implicit Byte or Kanji segment costs at
most its Byte data and a 12-bit opening. Each implicit Hanzi segment
adds at most one bit beyond this estimate, and each of its cells
uses one excess byte. The copy keeps the original segment boundaries
and implicit guesses. Its price bound is

    20m + 29n + 9b + 11s ≤ (5/2)(Y−104) < x.

Thus the chosen middle optimum declares an assignment. For a narrow
copy convert native segments to Byte under their own assignments,
keeping existing Byte boundaries. Each segment then requires at most
one 12-bit declaration and a 12-bit header. This gives x ≤ G₀=8N+24T.

Count a base word's excess as its byte length minus one. Subtract one
more when that word is eligible for either strict native mode. Let d
be the sum. It is nonnegative on every word and the number of eligible
words is L−d. There are no neutral segments, so the
[rounded repricing bound](REPRICE.md) gives

    15d ≤ 8N + 15L − 4x + 3z − 4((G₀ − x) mod 3).

Replacing the run count by T inside the remainder is exact, since its
coefficient is 24. Enumerating the integer counts in the display for Y
gives at most 28 C words for Q, 38 for M and 48 for L.

## Replay

Run `PYTHONPATH=.deps:. python3 -B reverse_hanzi.py` from this directory.
The script regenerates the transition catalogue with `larger.tables`
and checks the reversible spellings before the finite searches.

Only pages 7, 21, 22 and 23 survive the marked-pair filter. Through
50 C words, the pass calculation excludes pages 7 and 22 and requires
at least 45 words on 21 and 39 on 23. This eliminates Q and M. For L
the remaining count profiles imply d ≤ 2 on page 21 and d ≤ 6 on
page 23. C alone must respect those ceilings. Repeating the pass
calculation with each ceiling leaves neither page feasible.
