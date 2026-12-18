# Sharp QR bounds through version 2-L

## Statement

Use the two reversible grammars, Unicode restrictions and exact byte
contract in README.md. Require a base spelling. Write X and Y for the
optimal base and expanded prices at the version 1–9 widths. For any
integer t in the table, if Y ≤ t, then both

    X ≤ A(t)
    Y ≥ X − D(t).

| Ceiling t | Largest base price A(t) | Largest saving D(t) | Expanded price attaining both |
|---|---:|---:|---:|
| 225–229 | 392 | 170 | 222 |
| 230–237 | 424 | 194 | 230 |
| 238–245 | 480 | 242 | 238 |
| 246–253 | 512 | 266 | 246 |
| 254–261 | 544 | 290 | 254 |
| 262–269 | 576 | 314 | 262 |
| 270–272 | 584 | 314 | 270 |

In particular, **a base input above 584 bits cannot fit version 2-L in
the expanded grammar**, even after completely changing the assignment of
raw bytes to individual characters. The bound is sharp. The example at
270 bits has the following synthetic text and 22-byte payload.

```python
text = 'ط·”Ī§Ю§о§ю§ўББССџяя'
raw = bytes.fromhex('d8b7a1a4a1b1cea7dea7eea7fea7a2c1c1d1d19fffff')
```

The [earlier result](BOUND224.md) settles all integer ceilings from 18
through 224 for the saving. This extends that result to 255 ceilings.
The absolute price A and the saving D are different quantities. Adding
the final byte from 262 to 270 bits raises both X and Y by eight and
leaves their difference unchanged.

## Reduction and finite search

The [implicit exclusion](ONSET.md) holds through 352 bits.
The alternating-group proof in V1.md covers every spelling without an
incompatible Hanzi cell. For each t the script verifies that its upper
bounds on the saving and the base price are within D(t) and A(t).
Thus it suffices to consider explicit plans with a dot under ECI 30.

Apply the [positive-interval argument](BOUND224.md) to that dot, including
the 80-bit reverse tail check. Charge all payload bytes globally as
8 times the expanded word length. Charge the 24-bit base declaration
and Byte header per run found by greedy mask intersection. Pay one
run per omitted non-ASCII scalar. For accumulated expanded price p
and base allocation u, the monotone test f = 4p − u still suffices.
For every new ceiling the script checks

    4t − A(t) ≤ 524,    3t − D(t) ≤ 524.

A counterexample to either inequality must retain f ≤ 523. At the same
price, queue, mask, endpoints and labels, keeping the smallest f covers
every possible continuation and maximizes the allocated gain.

The compiled checker in `sweep.cpp` receives all non-ASCII unit pairs
from the same Python catalogue. It traverses states by increasing price.
The only zero-cost steps are the relaxed ASCII rotations, closed on
insertion. UTF-8 identities outside the catalogue are allowed by periodic
extension. The compiled check relaxes the UTF-8 continuation test and
keeps only its lead-byte condition. This adds possibilities. Every
non-ASCII UTF-8 word has base mask 26 alone, checked on the catalogue.
The main search uses two further necessary tests.

* Before a dot, reserve its data and any missing declaration and header.
  A later non-G group requires at least 24 header bits forward, or 12
  backward when an implicit prefix can occur. Their contributions to
  f are at least 96 and 48.
* If no unit under the current assignment can leave positive lag by
  alignment or crossing, reaching the end requires changing assignment.
  The same 24 or 12 header bits are necessary in addition to the
  minimum data bits to empty the queue. The set of possible terminal
  assignments is computed from all unit pairs.

The program first reproduces all ten summaries of the Python 224-bit
checker. At 272 bits it visits 1,210,465 forward states and 2,743,716
reverse states. The 22 surviving terminal summaries are forward and have
aligned endpoints and Byte modes at both ends. These are upper allocations,
not necessarily attainable plans. The independent check in
`frontier_l.py` treats only one family and supplies all seven witnesses.

## Completing a retained interval

There are at most 90 bits beyond a retained price. The finite knapsack
in `larger.extras` includes every additional non-ASCII Byte word with
its payload price and at most one base opening. ASCII Byte characters
are charged eight bits on both sides. A complete neutral segment is
charged its full price and allotted eight bits per character. Other
native segments cannot continue either exterior Byte mode, so each
pays at least 12+13n bits for n cells and gets at most 40n in the
base cover. Omitted headers and declarations can only increase Y.
The state distinguishes additions made solely of non-ASCII singletons
from all other additions.

Only nine cases could violate either inequality with this coarse cover.
They have retained (price, gain) of (238,242), (246,266) or (254,290),
respectively followed by four, three or two extra non-ASCII singletons
with at most two bits left. No new header or declaration can fit.
There is no ASCII or native cell among the extras. Since all omitted
non-ASCII units are exterior to the interval, they can only continue
the first or last Byte segment. The possible forward starting Byte
assignments are 26, 28 and 29. None admits a non-ASCII singleton.
All the extra scalars are therefore in the final segment. At the aligned
exit this suffix can be copied on its own declared page in one run,
at 24+8n bits. Applying this charge resolves every remaining case.

## Verification

After the README setup, run the earlier proof checks plus

```sh
python3 frontier_l.py
python3 larger.py
```

The second command requires g++ with C++20 support. It compiles locally,
checks the arithmetic above and writes paired PNGs under `out/272`.
For every witness it checks both readers, both minimum prices against
independent interval bounds, and the expanded price against the broader
fixed-input projection. No priority claim follows from these checks.
