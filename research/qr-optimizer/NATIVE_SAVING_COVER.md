# Every cheap QR shift stays inside 715 queues at any reader lead

[Recorded run](native_saving_cover.txt) · [Driver](native_saving_cover.py) · [Consequences for savings](NATIVE_MAX_SAVING.md) · [Arithmetic](NATIVE_SAVING_BOUNDS.md)

A shift whose score D = 5Y − 2X is below **7,533** never leaves the
[715 residuals](native_max_saving_states.txt), however far one reader
gets ahead. Here X is the wide aligned price and Y the middle competing
price of the isolated shift, as in the [history test](NATIVE_COVER.md).
The earlier unrestricted cutoff was 7,482 on 629 residuals. The 715
residuals were [extracted](native_saving_states.py) only at a completed
lead of at most three.

This closes the six intervals left in the [saving tables](NATIVE_MAX_SAVING.md).

| Start | Question | Before | Now |
|---|---|---:|---:|
| 25-L | Largest saving, any destination | 4,446–4,452 | 4,446 |
| 38-H | Largest saving, any destination | 3,840–3,852 | 3,840 |
| 40-H | Largest saving, any destination | 4,476–4,484 | 4,476 |
| 25-L | Largest saving on the smallest grid | 4,446–4,452 | 4,446 |
| 37-H | Largest saving on the smallest grid | 3,460–3,472 | 3,460 |
| 38-H | Largest saving on the smallest grid | 3,836–3,852 | 3,836 |

All 160 maximum savings and all 102 minimum-grid savings are now exact
in the [declared two-reader model](NATIVE_EXACT.md). At 38-H the two
objectives differ by exactly four bits. The count is 50 starts where
they agree and 52 with a tradeoff. None is undecided.

## What the run checks

The [driver](native_saving_cover.py) uses the flag-priced moving cut
of [native_flag.py](NATIVE_FLAG.md) with the same weight file, integer
checks and engine. Only the candidate set and cutoff change. The
search has no lead limit and keeps every transition that leaves the
set. Each label carries one bit recording whether its history ever
left the set.

| Quantity | Value |
|---|---:|
| Strict cutoff, scaled by 888 | 6,689,304 |
| Split | 2,837,160 and 3,852,144 |
| Forward labels | 270,613,789 |
| Reverse labels | 285,560,316 |
| Largest completed leads seen | 12 and 12 |
| Distinct long crossing fingerprints | 314,842,587 |
| Short comparisons | 601 |
| Short joins below the cutoff | 101 |
| Least joined score | 6,449,544 = 888 × 7,263 |

No reverse residual matches a long fingerprint. All 101 joins below
the cutoff have unmarked histories on both sides. By the [history
argument](NATIVE_COVER.md) every shift with D below 7,533 visits only
the 715 residuals. The least score agrees with the known floor 7,263.
The observed leads are not search limits.

## Why the intervals close

Each remaining interval had an exhibited saving and a ceiling from
shifts that might leave the graph. The [arithmetic](NATIVE_SAVING_BOUNDS.md)
shows that a plan beating the exhibited saving has whole-plan D at
most 7,512 at 25-L and below 7,533 at 38-H and 40-H. On the smallest
grid the limits are 7,513 at 37-H and 7,528 at 38-H. D is
superadditive over shifts and aligned pieces, and each part is
nonnegative. So every shift of such a plan has D below 7,533 and lies
in the 715-residual graph. The [exact graph search](native_max_saving.py)
already maximizes over all plans in that graph, with any number of
shifts. Its optimum is the exhibited saving.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and C++17. The run took
31 minutes on an 18 GB laptop that was paging. Its maximum resident
size was 8.9 GB.

    PYTHONPATH=.deps:. python3 -B native_flag.py 7482 638
    PYTHONPATH=.deps:. python3 -B native_saving_cover.py --log native_saving_cover.txt
    PYTHONPATH=.deps:. python3 -B native_saving_bounds.py
    PYTHONPATH=.deps:. python3 -B native_max_saving_audit.py --expanded
    PYTHONPATH=.deps:. python3 -B native_max_saving.py
    PYTHONPATH=.deps:. python3 -B native_grid_saving.py
    PYTHONPATH=.deps:. python3 -B native_saving_atlas.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_saving_atlas

The first command is the earlier 7,482 run. It reproduced here with
261,915,536 forward labels, 304,767,786 fingerprints, 438 short
comparisons, 60 covered joins and 591 residuals, as [recorded](NATIVE_FLAG.md).
The saving drivers read the cutoff from the [recorded run](native_saving_cover.txt).
They do not repeat the search.

The engine gained one option, `COMPACT_CUT`. It sorts and removes
duplicate crossing fingerprints whenever the buffer fills. The final
sorted set is the same. At cutoff 4,799 and split 435 the new driver
and `native_flag.py` both report 329,834 fingerprints and no join.

## No effect on the length and price frontier

The [frontier relaxation](NATIVE_FRONTIER_COUNTS.md) also uses the D
cutoff. Replacing 7,482 by 7,533 there changes nothing. It still
proves 64 of 102 lengths and 652 of 743 prices, with the same 4,543
bits of total price gap. Those bounds are limited by the B cutoff of
[2,074](NATIVE_GAIN.md), which needs its own larger search.

## Limits of this result

* It relies on the earlier proofs in this lab. These are the history
  argument, the T floor of 1,106,280 on every shift and the price
  formulas behind the arithmetic. The algebra of the arithmetic
  bounds was rechecked by hand for this note. The price formulas
  were not re-derived.
* The search uses 64-bit fingerprints for long crossings. A collision
  can only cause a false failure.
* One run on one machine. No review by a different owner. No Lean.
* The model is the lab's two pinned readers with explicit ECI. It
  makes no claim about other readers or typical inputs.
