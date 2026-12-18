# A six-version ceiling with no reader lead limit

For the **13,976 strict native cells**, no declared QR Model 2 plan
can beat the aligned version by more than **six versions**, however
far apart the readers get. The [earlier example](out/native-peak/L-drop.txt)
attains five. Whether six can be reached remains open. The
[stronger run proof](NATIVE_RUN_GRID.md) narrows the search to
19 six-version pairs.

Use the [strict native contract](NATIVE_LIFT.md). Each cell specifies
a character and its two raw bytes. Every Kanji admits page 20 and
every Hanzi admits page 29. This excludes the middle dot. Require a
declaration in both plans and compare the same text, exact C++ bytes
and correction level. The aligned plan finishes every scalar at its
own cell boundary in both pinned readers. The competing plan must
agree at the end. This result concerns single symbols and unpadded
prices. It does not impose a limit on intermediate queue length.

## Two costs paid by every shift

Take one departure from a common boundary through the next common
boundary. Use n for the number of cells, r for the number of native
mode runs, e for the number of assignment runs and j for assignment
changes internal to a mode run. The [checker](native_unbounded.py)
proves both

    D = 91(n − r) + 258e + 301j ≥ 9,600
    T =    (n − r) +    e +    j ≥ 48.

The [local transition theorem](CORE_NATIVE_SHIFT.md) forces the
opening Hanzi ” on assignment 15 and the final Hanzi 亥 on 26.
An intervening aligned stretch uses 20, 29 or 30, so it cannot
share either boundary assignment. Adjacent shifts also cannot
share one. Thus these charges are available separately for each
shift. Independently aligned pieces can always be concatenated,
which gives an upper bound on the actual aligned optimum.

For the two costs above take weights (a,b,c) equal to (91,258,301)
or (1,1,1). The opening contributes b. At a boundary pay a for
unchanged mode, b for changed assignment and c if both conditions
hold. All charges are nonnegative.

## Exhaustion by cost

Start immediately after the opener with ± queued. Store the exact
UTF-8 prefix, the entire tuple of completed characters awaiting JS,
and the last page and native mode. Use all the [native rules](native_limit.py)
with middle dots excluded from both inputs and outputs. An ordinary
rule consumes the head and appends zero, one or two characters.
Special matching rules require an empty queue. A reverse step strips
the exact output suffix, restores the head if present and matches
the UTF-8 prefix in reverse. On the reverse side store the first
page and mode of the suffix. Price just its internal boundaries.
Starting at the empty terminal, the first reverse step costs zero.

For a prefix limit L and suffix limit R, propagate minimum costs
strictly below the corresponding limit using a heap. Re-expand every
retained state to check closure, including all zero-cost moves.
The proof uses the finite closed tables produced by the run. No
a priori bound on cost-free path length, queue size or number of
search states is needed. Record the queue and prefix after every
forward edge that reaches or crosses L from a retained minimum.

| Cost | L | R | Prefix states | Suffix states | Crossing keys | Largest retained leads |
|---|---:|---:|---:|---:|---:|---:|
| D | 4,500 | 5,100 | 236,234 | 635,736 | 327,995 | 12 and 15 |
| T | 22 | 26 | 387,340 | 438,770 | 519,957 | 10 and 11 |

In both runs no retained prefix reaches the terminal, and the crossing
keys have empty intersection with all retained suffix keys, even
after dropping page and mode. To see why that suffices, follow a
putative shift costing less than L + R. At each step substitute
the minimum retained prefix of the identical state. This preserves
the price of the next boundary. If it never crosses L, the terminal
is retained. At a crossing the original prefix has paid at least L.
All remaining internal suffix charges sum to less than R, so the
reverse search must reach the same key. Either outcome contradicts
the check.

## Turning the costs into bits

Use X for the aligned optimum and Y for the actual competing price.
Let A be 41 at middle widths or 43 at wide widths for X. Let B be
29 or 31 respectively for Y. Each shift starts and ends with Hanzi,
so its excess of Hanzi runs over Kanji runs is one. The
[run identity](NATIVE_LIFT.md) with at least 14 header bits per split
gives

    A Y − B X ≥ (A − B)(13(n − r) + 2) + A(12e + 14j).
    7(A Y − B X) ≥ (A − B)(D + 14) ≥ (A − B) × 9,614.

Indeed 84A ≥ 258(A − B) and 98A ≥ 301(A − B). Intervening aligned
stretches contribute nonnegative weight by the same run identity.
A version reduction needs at least one shift, so the second bound
applies to the entire input. In particular, against wide aligned
pricing a reduction using middle widths needs at least

    ceil((29 X + 19,228) / 43) bits.

At equal widths the gain is at most 12(r − e) minus extra headers.
Every internal page change adds at least 12 header bits, including
at narrow widths. For the latter, a singleton Hanzi on 29 may save
one bit in Byte mode. The aligned side takes the same rebate for an
unsplit singleton. In a longer Hanzi run with j' ≥ 1 splits at most
j' of the resulting pieces can receive the rebate since adjacent
pages differ. Each extra Hanzi header costs 16 bits before rebates.
Thus **X − Y ≤ 12(n − 48)** for a shift at every width. For a
whole input with s shifts the corresponding bound is 12(n − 48s).

## Capacity check

For every proposed version change v to u, X exceeds the capacity of
v − 1 at its widths, or at middle widths if v − 1 is narrow.
Y is at most the capacity of u priced at its own widths.
If u is narrow, use middle widths and allow three extra bits per
segment, with at most floor(capacity / 25) segments. The [width
argument](NATIVE_WINDOWS.md) accounts for the singleton rebate.
Testing all 3,120 pairs gives these upper bounds on grid area saved,
excluding quiet zones.

| Level | Ceiling | Pair at the ceiling |
|---|---:|---:|
| L | 32.83% | 29 → 23 |
| M | 31.97% | 30 → 24 |
| Q | 30.36% | 32 → 26 |
| H | 30.36% | 32 → 26 |

No surviving pair drops seven versions. The table lists necessary
conditions. Attainability and historical priority remain open.
Run the [pinned setup](CORE_ORDER.md#replay), then use

    PYTHONPATH=.deps:. python3 -B native_unbounded.py

The [replay](out/replay-native-unbounded.txt) records the cut counts
and exact area fractions.
