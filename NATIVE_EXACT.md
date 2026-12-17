# Exact declared prices for all 13,989 shared native cells

The [encoder](native_pair.py) now covers every nonempty sequence of
the shared Kanji and Hanzi cells. Each cell specifies a Unicode scalar
and two raw bytes. Use the [same two-reader contract](HANZI.md).
A declared plan uses at least one ECI. The automatic price and the
declared price are computed separately. The default output chooses the
cheaper feasible route. With `--declared` it uses only the second.

The [linear formulas](NATIVE_PAIR.md) suffice unless the text contains
”± with a later 亥. The [Hanzi proof](HANZI.md) also handles pure Hanzi.
A [further test](NATIVE_FAST.md) skips the full search when no
possible shift can tie an aligned plan in any width band.
In the remaining cases a [dynamic program](native_exact.py) allows
every possible C++ lead. The new algorithm returns the exact minimum or
reports that the branch cannot encode the given text and bytes.
The earlier [paired search](paired.py) also finds the same wide prices
on the six cycle controls. The results here certify the optimum outside
that search's spelling tables. They do not establish historical priority.

The [current implementation](NATIVE_SPEED.md) computes all three
widths in one pass. It matched the older single-width solver on
1,014 full plans, including every segment choice.

## Why the state suffices

The [reverse proof](CORE_NATIVE_ALIGN.md) fixes every declared JS
character boundary at its original two-byte position. No undecorated
prefix is possible. Every change of assignment must fall at such a
boundary. Every packed character is outside the native alphabet.

The [mode check](native_exact_check.py) sends all 13,989 cells through
the pinned JS parser. No cell can switch to the other native mode with
its text and bytes fixed. JS Byte on 20 works on exactly the 6,872
Kanji cells. Byte on 29 works on exactly the 7,117 Hanzi cells. Byte
on 26 and 28 works on none. Other labels are single-byte or rejected
in Byte mode. The reverse proof also excludes four-byte spellings,
multi-character units and BOM deletion. Byte on 20 can be replaced
by Kanji throughout that segment, saving three payload bits per cell
with no larger header. Retain the other Byte alternative on 29.

The [C++ transition proof](CORE_NATIVE_SHIFT.md) shows that only page
26 can leave a partial scalar. The other pages convert cells independently
along any successful path. A negative completed lead cannot return to
zero. Thus after i JS cells the state needs only

* j, the number of complete C++ scalars in the target prefix, with j ≥ i,
* the residual UTF-8 prefix, empty unless a page-26 scalar is unfinished,
* the last ECI and QR mode.

Start at zero with no segment. For each cell try every effective page
when the prefix is empty. Otherwise continue 26. Compare the emitted
C++ text to the target at j and any pending bytes to the next scalar's
UTF-8 spelling. Update j and try each permitted mode. Charge 12 bits
for each ECI change including the first, the header for each change of
page or mode, then 13 native or 16 Byte bits per cell. The aliases have
equivalent short representatives. Continuation under an unchanged page
and mode is always as cheap as splitting. No valid fit can reach the
first overflowing count in its width band.

Every path retained ends at exact common bytes. At the final layer
require j equal to the text length with no pending prefix. Merging
identical states at minimum price loses no cheaper continuation, since
the remaining target, assignment and mode are identical. Conversely
each accepting path directly constructs valid segments. Backtracking
supplies the plan. At most a constant number of pages, modes and
UTF-8 prefixes are possible per j, so the full search takes at most
quadratic time and space. For the aligned comparison require j = i and
an empty prefix at every cut.

## One euro forces a lead of three

In the [222-character input](out/native-exact/input.txt), € is the
fourteenth scalar. Its `A2 E3` has no aligned declared spelling. A
[finite graph exhaustion](CORE_NATIVE_SHIFT.md) rules out every
lead of at most two, at all lengths. The [supplied plan](core_native_mark.txt)
attains three. On page 28 this pair yields Ｕ in C++, while JS emits
€ from its native mode. Earlier bytes already supplied the euro in C++.
The minimum possible peak lead is therefore **exactly three**.

| Plan | 1–9 bits | 10–26 bits | 27–40 bits | L | M | Q | H |
|---|---:|---:|---:|---:|---:|---:|---:|
| Declared | 7,663 | 8,044 | 8,422 | 22 | 26 | 32 | 36 |
| Automatic | 4,498 | 4,728 | 4,958 | 17 | 19 | 23 | 26 |

These are bit prices at the indicated widths. A price exceeding capacity
excludes that band. A second check tries every [whole C++ declaration
block and JS segment](parallel_full.py) at all viable offsets. It agrees
with all three declared prices. The [replay](out/replay-native-exact.txt)
verifies both branches at every correction level. Both Java readers
change the text around € in this example. See the [reader controls](out/replay-hanzi-readers.txt)
and the [declared savings with eight-reader agreement](NATIVE_CYCLE.md).

## Replay

Use the [pinned dependencies](CORE_ORDER.md#replay) and C++17. The
first source-based run also needs the pinned C++ decoder source archive.

    export PYTHONPATH=.deps:.
    python3 -B core_native_shift.py
    python3 -B native_exact_check.py
    python3 -B native_pair.py out/native-exact/input.txt result.png --level L --declared
