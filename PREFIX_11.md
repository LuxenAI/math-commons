# Eleven characters already force 554 bits at version 10-M

Fix the following 11 Unicode scalars and 22 payload bytes from the
[554-bit input](554_M.md). Under the [two Model 2 grammars](README.md),
allow any completion of both strings whose optimized base first fits
version 10-M. The minimum expanded price is **554 unpadded bits**.
The [earlier certificate](v10_554.py) fixed five more characters.
No claim is made for other prefixes or for historical priority.

~~~text
ط·”ぁ惜”惜”±惜§
d8b7a1a4a1b1a4a1cfa7a1b1cfa7a1b1a1c0cfa7a1ec
~~~

After [setup](README.md), replay the exclusion and the attaining input.

~~~sh
PYTHONPATH=.deps:. python3 -B prefix_11.py
PYTHONPATH=.deps:. python3 -B v10_554.py
~~~

The second command checks the two readers, both grids and the same
44 scalars, 63 payload bytes and level M. The base takes 1,459 bits
at narrow widths and 1,727 at middle widths. The expanded plan fits
5-M. The required base inequalities are X ≥ 1,457 and Z ≤ 1,728.

The [nine-character extension](PREFIX_9.md) proves the same price
with another two characters and four bytes left free.

## The cut

Assume an expanded plan of at most 553 bits. Match all possible
spellings against the known bytes, including partial matches.
None can straddle the 22-byte boundary. Both grammars have a unique
path through 16 bytes. It starts with Byte on 24 and ends with Byte
on 28. Its [cut floors](cuts.py) are 344 narrow and 401 middle.
The narrow base attains 344. The only other expanded path consumes
all 22 bytes and has these minimum prices by active label.

| Active label | Narrow bits |
|---|---:|
| Declared Hanzi on 29 | 226 |
| Declared Byte on 29 | 241 |
| Implicit Hanzi with UTF-8 Byte | 174 |

For each non-ASCII scalar budget 24 bits to open a declared Byte
run in the base. Add eight bits per remaining base byte. ASCII can
join adjacent Byte runs. Use a valid base spelling and preserve any
UTF-8 continuation required for U+FEFF, as in the
[Byte copy argument](PREFIX_28.md#the-prescribed-part). All counts
fit because each remaining expanded byte costs at least three bits.
Each expanded body bit can cover at most four units of this budget.
The aligned 16-byte path fails since 344 + 4(553 − 344) < 1,457.

The remaining paths lead by six bytes, A1 C0 CF A7 A1 EC. The first
base suffix word cannot be ASCII or U+FEFF. Let k count non-ASCII
scalars after the cut, a count ASCII, and k+u count expanded bytes
on the non-ASCII words. The suffix must satisfy

    32k + 8(u+a) ≥ 1,457 − 344 − 8×6 = 1,065.

Without a non-ASCII singleton the budget grows by at most 40/13
per body bit. This rules out the declared path without such a word
and excludes three extra openings on the implicit path. With at most
two openings the [implicit inverse closure](PREFIX_26.md#no-declarations)
reaches only 20 states of length at most three. It cannot reach six.

## Combining both widths

On a declared path a non-ASCII singleton requires changing assignment
and opening Byte, leaving at most 303 bits. Count r changes of assignment
among the base non-ASCII words starting at page 28, ignoring ASCII.
Write j = k − r. Let H and K count base words eligible for Hanzi and
Kanji. Put D = ceil(10a/3). For the assignments in the middle plan,

    Z ≥ 401 + 8(6+k+u) + 32r + min(8a,15+D) − 5H − 9K.

Each change costs 12 bits plus a 20-bit Byte opening before granting
[native savings](NEAR_MISS.md#two-prices-constrain-one-assignment-sequence).
ASCII either uses only Byte or pays at least one neutral opening.

Every Kanji word has only assignment 20. Copy these assignments at
narrow widths, using Byte throughout except on isolated Kanji.
A word with a different assignment on both sides and no neighboring
ASCII can use its own Kanji segment for three fewer bits. At the end
there is no right neighbor to check. At most 2j words touch an
equal-assignment edge and at most 2a touch ASCII. Thus with

    S = 32k + 8(u+a) − 1,065,

we need 24j ≤ S and K ≤ 2j + 2a + floor((S−24j)/3).
This copy keeps any needed ASCII with its UTF-8 run and never splits
an existing UTF-8 run at U+FEFF. If no such character occurs, one
may instead take r to be the fewest possible changes for the base
spelling. That only weakens the middle lower bound.

Also H+K ≤ 6+u−1. Otherwise every base word uses at most two bytes
and every pair is native eligible. To erase a positive lead it would
have to reach zero by a final pair ending with the expanded singleton.
The mapping inventory contains no such native pair.

Count assignment changes on expanded non-ASCII words from 29. At
least two changes need at least 48 bits, counting their declarations
and separate openings. This leaves

    8k + 5u + min(8a,12+D) ≤ 279.

A native pair costs 13 and longer words in Byte cost eight per byte.
The finite integer test in [prefix_11.py](prefix_11.py) finds no tuple
satisfying all these inequalities. Extra declarations confined to
ASCII need not be counted.

## One change

If the new page is 20, let h count further native cells, w Byte
pairs and s high singletons. Allow 13h + 16w + 8s + min(8a,12+3a)
up to 303. Among the s singletons at most floor((6+h+w)/2) can
change because each change removes two bytes of lead. The rest can
be joined on 20, interrupted by changed words and Byte pairs.
When at least 24 bits remain after the non-ASCII bodies, allow all
h native words as extra interruptions. Otherwise a native run cannot
separate two groups of singletons because returning to Byte needs a
second extra opening. ASCII can be included in adjacent Byte runs.
Charging 24 fewer bits per guaranteed join as in
[the Shift JIS test](PREFIX_26.md#shift-jis) reduces all 290 candidate
budgets to at most 1,008.

Otherwise the final page C is one of the 19 declared single-byte
tables. Before it, allow h more ordinary Hanzi and g Byte pairs
on 29 in any order. A Byte pair requires at least 12 extra bits even
if it extends the Byte prefix, which already costs 15 extra.
Write n = h+g and

    L = 303 − 13h − 16g − 12[g>0].

Keep every path with L ≥ 8 and 40n+4L ≥ 1,065. For base word x
and expanded word y update the pending bytes by q+y = x+q'.
All 45,888 prefixes retain at least six high bytes. Neither these
steps nor the start of C can admit ASCII. On C the lead never
increases and a negative lead could not recover. Until first alignment
a high byte remains at the front, so ASCII still cannot enter.
After alignment the single-byte words agree, including any ASCII.

Use the two-width inequalities with k=n+m and u=n for m high C words,
allowing 8m + min(8a,12+D) ≤ L. No U+FEFF occurs on these pages.
The greedy minimum number of assignment changes on the n words forces
at least that prefix's number of joins in j. Count their actual H and K.
Among C words at most len(q)−1 pairs can be native, by the same
alignment argument. This leaves 1,112 distinct queues.

The [ordered tests](PREFIX_24.md) first bound the number of steps by
tracking adjacent bytes. Then they test the entire queue, charging
each C step 9(len(x)−1) less its native saving. These nonnegative
charges telescope to 9 len(q) minus the total C saving. They allow
any order of assignments in the base.

| C page | Ordered tests | Can reach alignment |
|---:|---:|---:|
| 4 | 26 | 0 |
| 7 | 965 | 0 |
| 21 | 34 | 0 |
| 22 | 1,112 | 64 |

Only eight rows meet the required savings. To finish, let w ≤ m be
the number of high C words through first alignment. Copy the first
n+w non-ASCII words individually in Byte. Now copy the rest of the
expanded plan directly. It costs at most L−8w plus 24 bits to declare
C and reopen a split Byte run. Any later high words are still on C.
An ASCII-only Byte segment can use C regardless of its original page.
Numeric and Alphanumeric retain their own headers and packing, and
an ASCII-only tail needs no special assignment. This includes arbitrary
placements of ASCII after alignment, and permits the prefix copy to
end in any assignment. Therefore

    1,065 ≤ 40n + 32w + L − 8w + 24 ≤ 40n + L + 24m + 24.

| n | m | ASCII count | Rows | Upper bound |
|---:|---:|---:|---:|---:|
| 0 | 30 | 14 or 15 | 2 | 1,047 |
| 1 | 29 | 13 | 4 | 1,050 |
| 2 | 28 | 12 | 2 | 1,053 |

Every bound falls short. The 554-bit example is therefore optimal
with just these 11 scalars and 22 bytes prescribed.
