# Lower bounds for single-byte data, shared Hanzi, ordinary Hanzi and UTF-8

Use the [paired QR Model 2 grammars](README.md). Fix identical text,
complete raw payload and correction level in both spellings. If the base
requires version 10, the following bounds apply to this order of expanded
assignments **with no assumption about which spelling gets ahead**.

| Correction level | Expanded bits excluded through | Lower bound in bits | Minimum possible version from the bound |
|---|---:|---:|---:|
| L | 686 | 687 | 5 |
| M | 559 | 560 | 5 |
| Q | 482 | 483 | 5 |
| H | 374 | 375 | 6 |

In particular, level H cannot fit the 368-bit capacity of version 5 in
this order. At Q, placing ordinary Hanzi first permits the
[460-bit example](HANZI_SWAP.md). These are bounds on classes of inputs.
No attainment or priority claim is made for the four lower bounds.

## Scope

The text has no ASCII. The entire expanded plan has four nonempty
segments in physical order.

1. C is Byte on one declared single-byte page.
2. S is shared Hanzi on ECI 30 and contains a marked U+00B7.
3. G is ordinary Hanzi on ECI 29.
4. U is Byte on ECI 26, UTF-8.

Throughout, x and z denote one bit above version 9 capacity and the
version 10 capacity at this correction level, respectively. The narrow
base optimum is at least x and the middle base optimum at most z. Choose
any middle-optimal base spelling. The proof covers arbitrary alignments,
including an initially aligned part of C and a residual extending beyond
both Hanzi segments into U.

## Locating the mark

At any scalar cut, the **lead** is the number of base bytes so far minus
the number of expanded bytes so far. It is positive immediately after
the marked dot. To see this, first rule out zero. The dot ends with A4
in S and no base spelling of it ends with A4.

If the lead were negative, it would have to return to zero by the end
of G. Each base word is at most as long as the corresponding UTF-8
word, so U cannot increase the lead. Each Hanzi cell changes it by
at most one. The [Hanzi exit check](hanzi_exit.py) enumerates every way
to reach the first zero from a negative lead in Hanzi. The only final
step uses base E4 BA A5 against BA A5, with E4 pending. Every preceding
nonempty pending string back to the mark would have to be E4 or D1.
Immediately after the dot, however, the pending expanded string ends
in A4. This proves positivity.

Now read the common payload from right to left. A positive base lead
becomes a queue of unmatched expanded bytes in scan order. For reversed
base and expanded words a and b the queue changes from q to r by
q+b=a+r. At the dot, b is A4 A1. By the
[reverse marker check](ONE_ASSIGNMENT.md), a has at most two bytes
and cannot end in A4, so neither marked byte is consumed. The only
reversed S base word containing A4 is A4 BC EF, which cannot consume
A4 followed by A1. Hence the mark survives every remaining reversed S
step. All words appended behind it are complete reversed shared cells.

At entry to C, reversing the queue back into physical order gives a
prefix of the expanded payload after C. Let its length be e. Every C
expanded word has one byte, so the reverse queue can only shrink or
stay the same length. It must empty by the physical start. After the
first alignment, the remaining C words are singletons in both spellings.
Ignoring them can only reduce the nonnegative charges below.

## The two queue languages

Write n for the total number of Hanzi cells in S and G.

* **Contained, e ≤ 2n.** Before A4 A1 in scan order, allow an optional
  lead byte and then any number of complete reversed Hanzi pairs. The
  optional byte occurs if the physical prefix ends inside a cell.
* **Overflow, e > 2n.** Before A4 A1, require a nonempty reversed
  prefix of U followed by at least one complete reversed Hanzi pair.
  All of G is present, so at least one such pair is necessary.

After the mark both languages require zero or more complete reversed
shared cells. Relax ordinary Hanzi pairs to all leads A1–A4 or B0–FA
and trails A1–FE. In [reverse_hanzi.py](reverse_hanzi.py), states 6
and 7 read the pairs, state 1 is inside the mark, state 2 accepts and
states 3–5 remember a required shared lead. The overflow recognizer
uses states 8–11 for the reversed UTF-8 prefix. It can begin with a
partial word, including just a lead. It relaxes subsequent words to
one to three continuations followed by a lead whose width accommodates
them, allowing shortened words and unused byte combinations. All
payload bytes are high, so any base word with a low byte is impossible.

## Combining the prices

Let m count C words, b count UTF-8 bytes and s count UTF-8 scalars.
Then n ≥ 2 and 2s ≤ b ≤ 4s. The four declarations and segment headers
cost 104 narrow bits. Thus

    Y = 104 + 8(m+b) + 13n
    N = m + 2n + b             total bytes
    T = m + n + s              total scalars
    L = N − T                  total base excess

The tested payloads have fewer than 256 bytes, so changing count widths
cannot overflow any segment. A base spelling with no declarations
gives a narrow copy costing at most 8N+12T+L. Each implicit Byte or
Kanji segment costs at most its Byte data and a 12-bit opening. Each
implicit Hanzi segment adds at most one bit beyond that estimate, and
each cell uses one excess byte. Keeping the original boundaries and
implicit guesses gives

    20m + 29n + 9b + 11s ≤ (5/2)(Y−104) < x.

Thus the chosen optimum declares an assignment. Convert native segments
to Byte under their own assignments, keeping existing Byte boundaries.
Each segment then requires at most one 12-bit declaration and a 12-bit
narrow header. This gives x ≤ G₀=8N+24T.

Count a base word's excess as its length minus one. Subtract one more
when it is eligible for either strict native mode. Let d be the sum.
Each charge is nonnegative and the number of eligible words is L−d.
There are no neutral segments, so [rounded repricing](REPRICE.md) gives

    15d ≤ 8N + 15L − 4x + 3z − 4((G₀ − x) mod 3).

Using T instead of the run count in the remainder is exact because
its coefficient is 24. The script enumerates the resulting integer
profiles. At most 48 C words are possible at any tested price.

## Reverse passes and two additive costs

The [adjacent-pair filter](PAIR_L.md) leaves only pages 7, 21, 22
and 23. Apply the [synchronized passes](ROUND_PRICE.md) to each
language. Each complete pass replaces every old byte, in order, by
a reversed base word. A partial pass rewrites a suffix and rotates
the replacements to the front. Starting from the terminal rule, this
generates all entry queues. Each scalar corresponds to one rule,
including the terminal. With at most 50 scalars, at most 49 complete
passes are needed.

For the contained language, the original checker through 50 words
eliminates pages 7 and 22 and requires at least 45 words on 21 and 39
on 23. The width inequalities leave only L with d ≤ 2 on page 21
or d ≤ 6 on page 23, and M with d = 0 on page 23. The pass calculation
rejects both pages even at the larger respective ceilings.

For overflow, let d_C count d on C alone and let K count its base words
eligible for either native mode. Since each expanded C word is one byte,
e = K+d_C. Use two additive costs

    W₁ = m + 2d_C
    W₂ = m + 15d_C − K.

Both are nonnegative on each rule. The second charges zero on a native
word. The weighted checker stores the least cost at each pair of
automaton states. Initially an untouched byte moves in the left copy
of the automaton and may jump from acceptance to the right start.
A rewritten byte traverses its whole replacement on the right. At the
next depth, concatenate the previous matrices for the letters of a
replacement, minimizing over intermediate states and adding the rule
cost once. Reading the terminal's initial byte from i on the left to
i on the right implements the rotation. Costs over the ceiling can be
discarded, and equal consecutive layers are a fixed point. The depth
bound uses the word count even when a rule costs zero.

The minimum W₁ through 52 is 52 on page 7, 36 on page 22 and unattainable
on pages 21 and 23. Page 22 requires m ≥ 20 and W₂ ≥ 116. These numbers
refer to the relaxed languages.

For page 22 an additional byte constraint matters. At the first physical
departure in C the only possible base word is D0 A0 against D0, leaving
A0. A physical step replaces the front byte by a base word appended at
the back. The two replacements for A0 are A0 and C2 A0, both retaining
A0. No expanded Hanzi byte can be A0. Since A0 is a UTF-8 continuation,
the residual must therefore contain at least two bytes of U. Hence
e ≥ 2n+2 on this page.

Finally U has at least max(0,b−3s) four-byte words. Each such scalar
is available only as its UTF-8 identity in the base, consuming three
units of both excess and d outside C. Put R = 3 max(0,b−3s). Then
e ≤ L−R and d_C ≤ d−R. For overflow require L−R > 2n and bound W₁
by m+2(d−R). For page 22 also require L−R ≥ 2n+2, m ≥ 20 and that
the upper bound for W₁ reaches 36. Use K ≥ max(0,2n+2−(d−R)) to
upper-bound W₂. The maxima are as follows.

| Level | Maximum m over all profiles | Overflow W₁ ceiling | Page 22 W₂ ceiling |
|---|---:|---:|---:|
| L | 48 | 51 | 113 |
| M | 40 | 41 | 96 |
| Q | 32 | 39 | No surviving profile |
| H | 28 | 40 | No surviving profile |

The W₁ ceilings exclude every page except 22. The remaining profiles
all fail the W₂ test.

## Replay

Run `PYTHONPATH=.deps:. python3 -B reverse_hanzi.py` from this directory.
The script checks the Hanzi closure, regenerates the transition catalogue
with `larger.tables`, checks the reversible spellings, and asserts the
finite search results and width ceilings.
