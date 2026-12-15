# Retained labels through 96 bits

Use the retained non-ASCII labels and exact retained opening price
R from NARROW_L.md and ADDITIONAL.md. This is applied separately to
the full and each omitted-header branch. An upper limit t can be used
where only t = 0 is tested. The only loss of native cells used below
is the supplied lower limit on their retained count.

Call the exceptional shared mode S and ordinary Hanzi H. Let G be
Byte on 29, K and B Kanji and Byte on 20, F and T Byte on 26 and
28, C any declared single-byte assignment, and U the unmarked
Latin-1 ending permitted only in reverse. Group equal adjacent
labels and permit a new assignment whenever the catalogue permits.
The transition to U does not require a declaration.

The checker finds possible first and last labels directly, allowing
proper crossings as well as alignment. A start in S leaves AE or B1,
both high. Neither allows a further S step. The S group containing
the dot must consequently have both a predecessor and a successor.
Treat ASCII as free rotations. A reverse U terminal leaves 83, and
neither another U, S nor a word on 29 can have left it since the last
emitted byte in scan order would have to be 83. Omitted UTF-8
identities cannot be starts or terminals.

Undo a terminal assignment on 29, allowing H and G interchangeably.
For residual r, a predecessor q satisfies q+y=x+r in scan order.
The full nonempty closure is {E4,D1} forward and {82} in reverse.
None admits an ASCII rotation or contains the A4 that must remain
after S by PAIR_L.md. Thus no tail entirely on 29 follows the dot.

Enumerating through 96 leaves no case at 84 or 96, and none in
reverse at 80 or 92. With the forward d < 20 bound in shift_exit.py,
no tail entirely on page 20 can follow the dot either. Therefore
forward 88 is impossible. Forward 92 can use only G H S C or
H G S C, requiring t > 0 because every G word has two bytes.

At reverse 88 the remaining layouts begin F S. The mixed B K or
K B ending fails by the reverse closure of LAST_GROUP.md. An
assignment before U has the physical lead 83 and has already spent
one d on the terminal. Apply q+x=y+r in physical order on each
multibyte assignment, admitting any mode and free ASCII rotations.
With at most 14 more d the closure on 20 visits 16,706 queues.
Pages 26, 28 and 29 cannot move beyond 83. UTF-8 identities omitted
from the catalogue cannot start with 83. No queue contains A1 A4.
Thus through d = 15 the only reverse layout is F S C U. By
TERMINAL_PRICE.md reserve three d beyond S. Apply the known-prefix
check to the guaranteed number of retained native cells, all in S.
At d ≤ 4 at most one spare d remains before the dot.

## Full and retained cases

For a full 88-bit pattern with no ASCII, use the
[halfwidth count](TERMINAL_PRICE.md). Without a declared single-byte
page there can be at most 2t + 2 floor(d/2) + 2u + 2 Byte words.
The count remains valid for larger d because each changed halfwidth
word spends exactly two. If this is exceeded, flag 5 retains every
native cell in S. The layouts above force the reverse F S C U
case. The [terminal relaxation](TERMINAL_PRICE.md) permits only
7, 21, 22 and 23 for C at any cost and requires at least three d.
All branches for omitted headers are formed before this test. A
retained 88-bit case with other origins uses only its minimum
retained native count in the prefix check.

## Version 10 results

Use the [same fixed-payload objective](VERSIONS.md) and
[arithmetic](EXPANDED_PRICES.md) with the [additional exterior
and omission cases](H350.md). The replay checks each pattern in
both directions and also checks two Byte prefixes.

| Excluded price | Slack | Profiles | Header patterns | GB tests | Resulting interval |
|---|---:|---:|---:|---:|---:|
| 648 at L | 1,142 | 3,329 | 238 | 73 | 649–687 |
| 436 at Q | 1,262 | 5,568 | 724 | 26 | 437–463 |

At L the original unpruned 92-bit forward case with 28 possible
cells, 24 Byte words and no excess Byte bytes took 305,238,819
visits. The L exclusion also uses the [integer phase prices](PHASE_PRICES.md).
At Q the retained 88-bit pattern with two to four native cells,
26 Byte words, eleven excess Byte bytes, no joins and three d
was excluded in reverse in 10,840,948 visits. In forward order
the label check now excludes this case immediately.

Run `python3 short_labels.py`, `python3 expanded_prices.py` and
`python3 area.py` after the earlier checks in [README.md](README.md).
