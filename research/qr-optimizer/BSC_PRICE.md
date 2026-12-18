# When Byte on 29 saves a version

Use the [paired Model 2 contract](README.md). Require a base spelling
of the same Unicode text and complete payload bytes. Consider expanded
spellings with the following declared groups, in order.

1. A nonempty group on 29 with any sequence of Byte and ordinary Hanzi
   segments.
2. One shared Hanzi segment S on 30 containing U+00B7.
3. One Byte segment C on any of the 19 declared single-byte pages.

Allow ASCII inside Byte and extra ASCII-only Byte, Numeric and
Alphanumeric segments before, between or after the groups. There is
no restriction on the base version. The minima below concern this
order and the indicated mode choices on 29. Each entry is a sharp
price in unpadded data bits.

| Modes on 29 | Narrow | Middle | Wide |
|---|---:|---:|---:|
| Ordinary Hanzi alone | 649 | 661 | 665 |
| Byte alone | **374** | **392** | **394** |
| Both, any number of switches | **387** | **407** | **411** |
| Any choice | **374** | **392** | **394** |

The [649-bit theorem](GSC_PRICE.md) handles the first row. Allowing
Byte adds 339 pair values to the 7,104 available on 29. Among them
is A7 A2 for Б. The other rows follow below. Historical priority
remains unverified.

## Two inputs attain both prices

Run `PYTHONPATH=.deps:. python3 -B bsc_price.py` after setup.
[The checker](bsc_price.py) writes six PNGs in `out/bsc/`. It also
traces every narrow equality case. There are two text and payload
pairs. In the text below, changing the first € to ¤ gives the second
input. Its corresponding C byte changes from 88 to A4. Every
comparison holds text, payload and level Q fixed within one input.

~~~text
”Б坎臻ХéХ¨Η·¨ІА€ЎРР€ЎРЈЎУ±БСџ
~~~

| Group | Payload in hex for the first input | Narrow price |
|---|---|---:|
| Byte on 29 | A1B1 A7A2 BFB2 D5E9 A7B7 A8A6 A7B7 A1A7 A6A7 | 168 |
| Shared Hanzi | A1A4 A1A7 | 54 |
| Byte on 22 | B2C0 88A1 D0D0 88A1 D0A3 A1D3 B1C1 D19F | 152 |

Both readers verify the text and level. The C++ reader also checks all
38 bytes. The optimized base takes **856 bits at 8-Q**, a 49×49 grid.
The 374-bit spelling fits **4-Q**, a 33×33 grid. Moving just the first
pair into a separate ordinary Hanzi segment saves three body bits but
adds 16 header bits. The resulting 387 bits exceed 4-Q capacity by
three and fit **5-Q**, a 37×37 grid.

The 649 and 374 numbers are minima over families of inputs. The
fixed-input price comparison here is 856 versus 374 or 387.
[Disjoint cuts](cuts.py) also prove the base prices of 856 narrow,
1,035 middle and 1,037 wide. Neither input requires base version 10
at any correction level.

## A positive interval

Use the [lead argument](GSC_PRICE.md#why-the-dot-requires-a-positive-lead).
Write x for a base word and y for an expanded word. On 29, every
non-ASCII y still consists of two high bytes. The checker traverses
all 7,443 pairs and verifies no base singleton matches the final byte.
A negative lead could never recover. Starting from the last alignment
before the first dot, every positive lead q obeys q+y = x+r with
next lead r. ASCII cannot enter until alignment. The pending A4
again forces that alignment onto C. A positive starter on S alone
leaves AE or B1, and neither permits a second S step.

Retain f non-ASCII pairs of 29, s cells on S and t words on C through
first alignment. Count 76 for declarations and first headers as if
29 started in Byte, then 13s+8t and the price for the retained 29
pairs. Dropping exterior words and merging like segments can only
reduce this charge. If only Hanzi remains on 29 the 649 proof applies.
If only Byte remains but a Hanzi segment outside the interval was
required, that segment costs at least another 16+13 bits. Thus once
the Byte-only bound is proved such a mixed spelling costs at least 403.

## Through ten pairs

Start at any of A6, AE or B1. The first pair is eligible in either
mode. For each lead retain four minimum prices for the prefix on 29
after deducting its first Byte opening. Call them B and H for pure
modes, and M and N for mixed prefixes ending in Byte and Hanzi.
Initially they are 16, 17, infinity and infinity. For every legal
pair and every matching x the new entries are

    B' = B+16
    H' = H+13
    M' = 16 + min(M,H+12,N+12)
    N' = 13 + min(N,B+16,M+16).

Omit H' and N' on pairs outside ordinary Hanzi. All future choices
use only the lead and mode history recorded here. At each length,
enter S from B or from min(M,N). Charge 13 per S cell, allowing
all positive paths that encounter the dot. Keep the least charge
to enter C for each lead and each of these two cases.

The tenth layer contains 48,449 leads. Through ten, both cases
give 133 distinct leads at C. The [ordered height test](681_L.md#computing-the-five-minima)
with unit charges and the [adjacent pair inequalities](PAIR_L.md)
leave the following possibilities through 387 bits, all on 22.
The test permits extra identities and gives lower bounds.

| Mode class on 29 | Lead at C | C words | Bits |
|---|---|---:|---:|
| Byte | A6 A7 A1 A4 A1 A7 | 16 | 374 |
| Byte | A1 A7 A6 A7 A1 A4 | 18 | 377 |
| Byte | A6 A1 EC A1 A4 A1 A7 | 21 | 382 |
| Mixed | A6 A7 A1 A4 A1 A7 | 16 | 387 |

## Eleven or more pairs

A mixed prefix costs at least 13f+19 beyond the reserved opening,
from one 16-bit header and at least one pair paying three extra
bits. A pure Byte prefix costs 16f, at least as much for f ≥ 11.
At 387 bits this leaves t ≤ 17.

Use the [inverse enumeration](GSC_PRICE.md#reverse-search-from-33-cells-onward)
of all ordered C entries through 17 words. Work back through s ≥ 1
S cells including a dot, then at least one pair of 29, stopping
at the ten-pair boundary. Require each lead to be a suffix of whole
permitted pairs. Allow either mode for every undone pair on 29
and charge only 13. Bound the step counts by

    76 + 19 + 13f + 13s + 8t ≤ 387.

This generates 64 possible boundary leads on 7 and 31,239 on 22.
Only one meets the ten-pair frontier, A7 B2 A1 A7 A7 B7 on 22.
Its least actual price at ten pairs is 160 beyond the reserved
opening. It still requires three more pairs, one S cell and 13
C words. The sum is at least 76+160+4·13+13·8 = 392.

## Checking equality and the other widths

At either narrow minimum there is no slack for an omitted exterior
word. The sole lead from the table requires 16 C words. The lower
bounds on prefix charges give f+s ≤ 12 for any equality case.
Reverse all exact 29 and S choices up to this length. Check every
assignment of the two modes directly. Only the nine pairs and two
S cells given above survive, with the first pair in Hanzi for
the mixed case. On C, follow only actual words to exact alignment
in 16 steps. The two tails above are the entire resulting set.

Going from narrow to middle adds at least eight bits each to the
two Byte headers and two bits per mandatory Hanzi header. The
wide band adds four per mandatory Hanzi header over narrow.
The two exhibited spellings attain these increments exactly.
