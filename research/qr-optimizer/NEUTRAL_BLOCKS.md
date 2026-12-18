# A sharp price for adjacent Numeric and Alphanumeric segments

Across the QR Model 2 change from narrow to middle count widths,
each switch between adjacent Numeric and Alphanumeric segments
adds **eight bits** to a lower bound on the middle price. One
rounding case gives back **one bit in total**. The bound is attained
on real version 10-H symbols with one switch and with two. This is a
derivation for the [fixed-text and fixed-byte contract](README.md).
Historical priority is unverified.

## Statement

Fix the text and all bytes. Let X and Z be the optimal base bit
counts using version 1–9 and 10–26 widths, before padding. As in
[the rounded inequality](REPRICE.md), relax segment count limits,
and choose a middle optimum containing at least one ECI declaration.
Use its base word factorization throughout.

* N counts raw bytes. R is the minimum number of Byte runs after
  deleting ASCII, with common assignments as in [WIDTHS.md](WIDTHS.md).
  U counts eligible native words.
* A neutral segment is Numeric or Alphanumeric. A block is a maximal
  consecutive sequence of neutral segments. J counts adjacent pairs
  within these blocks. A block of k segments contributes k−1.
* A counts **one-segment blocks** of exactly five Alphanumeric
  characters. Take any integer x ≤ X. Put G = 8N+24R and let
  r = (G−x) mod 3 lie in {0,1,2}.

Then

    3Z ≥ 4x − 8N − 15U + 4r − 3A + 24J − 3[J>0 and r=2].

The right side is divisible by three. In particular the old formula
with J set to zero is valid even if the best base segmentation is
unknown, with A replaced conservatively by floor(ASCII count / 5).
The switch count refers to the **base middle optimum**, not to a
proposed expanded encoding. This does not say that changing how an
encoder splits a given input will save eight bits.

## What a switch forces

Let f be the narrow header and data price of a neutral block minus
eight times its character count. At middle widths this difference
is f+2k. Consecutive identical neutral modes could merge, so the
modes in an optimum alternate. A Numeric segment of n digits next
to Alphanumeric must have n ≥ 8. Otherwise folding all its digits
into the neighbor costs at most ceil(11n/2), strictly less than
16+ceil(10n/3) for n from 1 to 7. Between two Alphanumeric segments
the same operation also saves the second 15-bit header. Now n ≥ 15,
since ceil(11n/2) < 31+ceil(10n/3) through n = 14. Neither operation
changes the byte string, assignment or guessing rules.

For a mixed block, write t = −f. Each end Numeric segment contributes
at least 23 to t and each interior Numeric segment at least 56.
Each Alphanumeric segment contributes at least −11. These are the
values at lengths 8, 15 and 1 respectively. Longer lengths increase
each contribution. In the following table p ≥ 1.

| k | End modes | Minimum t from these constraints | Minimum t − (18k−24) |
|---|---|---:|---:|
| 2p | Different | 45p−33 | 9p−9 |
| 2p+1 | Alphanumeric | 45p−11 | 9p−5 |
| 2p+1 | Numeric | 45p−10 | 9p−4 |

Thus t = 18k−24+d where d is zero or at least three. Only a
two-segment block at the minimum can give zero. Extending either
of its shortest segments increases t by at least three.

## Rounding all the blocks together

Use W = G+8R−Z and L = G−x. Follow the [opening and conversion
argument](REPRICE.md#counting-openings-and-converting-modes).
Keep every mixed block intact in the narrow copy. For a singleton
block use the previous choice of keeping or absorbing it. Positive
singleton blocks without an adjacent explicit segment still have
their own following undeclared Byte segment. The previous cancellation
therefore continues to apply. Bound the kept singletons by their
individual ceilings, retaining the sum of all mixed terms inside
the one remaining floor.

With K the sum of k over mixed blocks and T the sum of their t,
the two inequalities in that argument now give

    W ≤ 5U + 4 floor((L−T)/3) + T − 2K + A.

Indeed, keeping the blocks subtracts T from the allowance for
narrow Kanji savings and adds T−2K to the middle savings.
Let D be the sum of the d in the table. Then T = 24J−6K+D.
Subtract 4 floor(L/3) from the three terms involving the mixed
blocks. The difference is

    −8J + D + 4 floor((r−D)/3).

At D = 0 the last two terms vanish. Otherwise D ≥ 3. Adding three
to D decreases their sum by one. At D = 3, 4 and 5 the sum is at
most zero for r = 0, 1 and at most one for r = 2. This proves the
single rounding adjustment, regardless of how many blocks occur.
Substitute G = 8N+24R and W = G+8R−Z to obtain the claim.

## Attainment at the physical boundary

Use the pair `駅ط` with payload `89 77 D8` in hex. Its words require
alternating pages 20 and 24. Prefix it with one or three letters,
then eight zeros. For the second switch append one final `駅`
and `00000000A`. ASCII always has its ordinary bytes.

| Prefix | Copies of the pair | Final suffix | N | J | r at X | X | Z |
|---|---:|---|---:|---:|---:|---:|---:|
| A00000000 | 11 | None | 42 | 1 | 0 | 819 | 933 |
| ABC00000000 | 11 | None | 44 | 1 | 2 | 830 | 944 |
| A00000000 | 10 | 駅00000000A | 50 | 2 | 0 | 847 | 957 |
| ABC00000000 | 10 | 駅00000000A | 52 | 2 | 2 | 858 | 968 |

All four rows attain equality at x = X. In the rows with r = 0,
x = X−1 gives equality at r = 1 too. In the last row the predicted
increase is 15 bits. An unconditional increase of 16 would
incorrectly require 969. H capacities are 800 and 976 bits at
versions 9 and 10. Both readers checked the resulting 57×57
symbols. ZXing C++ also verified every byte.

## Application without knowing the switches

For the [arithmetic profiles](ENDPOINTS.md), the earlier replay
sometimes uses a weaker estimate when the ASCII count exceeds four.
In each such profile require 8N+12(h+b+a)+U < x before invoking
the new bound. This excludes an entirely implicit middle plan
by the [narrow copy](REPRICE.md#application-at-version-10).
Use J = 0 and A ≤ floor(a/5). No search for actual switches is
needed. At the following candidate ceilings this eliminates further
profiles **before** the queue search.

| Level | Ceiling | Profiles | Additional exclusions |
|---|---:|---:|---:|
| Q | 443 | 23,067 | 840 |
| Q | 444 | 27,322 | 1,112 |
| M | 544 | 21,795 | 974 |
| M | 545 | 25,362 | 1,225 |
| L | 656 | 17,910 | 1,819 |
| L | 657 | 21,132 | 2,331 |

Run `python3 neutral_blocks.py` after [setup](README.md). This
checks the arithmetic, exact plan prices and four rendered symbols,
plus a single three-segment block and the five-letter exception.
The log is `out/replay-mixed-width.txt` and images are in
`out/mixed-width`. The profile counts alone do not prove any of
these ceilings impossible.
