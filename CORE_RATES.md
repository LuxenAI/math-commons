# Exact symbol sizes for the shortest cores reaching lead two

Take the [declared clean BMP word model](CORE.md) and a standalone
core in which an isolated ECI 20 block `81 61` occurs with C++ one
completed scalar ahead of JS. Require the lead to reach two somewhere.
The [shortest possible length](CORE_ORDER.md) is 64 Unicode scalars.

**At that length the smallest versions are 10-L, 11-M, 14-Q and 16-H.**
One [127-byte input](out/core-rates/band1.txt) attains all four minima.
Within each level the proof permits every text and raw string in the
specified class. Across the four displayed images only the correction
level and version change. These are bounds on this encoding behavior.
No such constraint applies to general 64-character texts.

| Correction | Previous capacity | Attained bits | Capacity | Smallest symbol |
|---|---:|---:|---:|---|
| L | 1,856 | 1,994 | 2,192 | [10-L](out/core-rates/best-L.png) |
| M | 1,728 | 1,994 | 2,032 | [11-M](out/core-rates/best-M.png) |
| Q | 1,952 | 1,994 | 2,088 | [14-Q](out/core-rates/best-Q.png) |
| H | 1,784 | 1,994 | 2,024 | [16-H](out/core-rates/best-H.png) |

The [classification of all 940,145 fixed pairs](CORE_FAMILY.md) extends
the price check to arbitrary segment boundaries and implicit encodings
for those inputs. It also gives a direct encoder and verifies exactly
when changing the mode at the two isolated blocks saves a version.

Across this class the [exact byte-length table](CORE_LENGTHS.md)
covers 122 through 132 bytes. Run `python3 -B core_lengths.py`
after the three checks below to regenerate it.

## Checking the lower bound

The [64-scalar proof](CORE_ORDER.md) forces equality in the sum
1 + 7 + 1 + 52 + 3. In particular the approach to the event is
the unique shortest one, and the bridge after the event has exactly
52 steps. The lead must reach two in the bridge.

First run the same ordered search with a flag for reaching **three**.
Split the bridge into 26 steps on each side. There are 8,114,835
forward and 3,522,103 reverse states. No meeting has the flag set on
either side. This justifies restricting the subsequent enumeration
to queues of length at most two, with no assumption on maximum lead
in the original theorem.

Now record distances in both directions with a flag for reaching
two. Join equal states if either flag is set. Recover every path
that decreases the corresponding distance by one at each backward
step. Any shorter path to a given state with the same flag would
also shorten the full bridge, contrary to the length proof.
After removing duplicates, **1,287 ordered state sequences** remain.
This count precedes the choice of word spellings.

For each transition, enumerate every spelling that realizes it.
For a rotation, add every aligned native cell and Byte copy,
including canonical UTF-8. The checker confirms that none of these
options uses a character eligible for Numeric or Alphanumeric mode.
Keep the cheapest price ending at each effective assignment and mode.
Charge 12 bits for each new assignment including the first, the mode
and count header on every mode or assignment change, and the actual
data cost. Extra declarations and segment breaks can be omitted for
a lower bound. For the isolated event the Kanji price is lower than
the Byte price at every width. Both neighbors of the event in the
attaining plans use other assignments.

| Count widths | Minimum unpadded bits | Attaining segments |
|---|---:|---|
| Versions 1–9 | 1,883 | [128-byte plan](out/core-rates/band0-segments.txt) |
| Versions 10–26 | 1,994 | [127-byte plan](out/core-rates/band1-segments.txt) |
| Versions 27–40 | 2,072 | [127-byte plan](out/core-rates/band2-segments.txt) |

**Version 9-L misses by 27 bits.** Use the 1,883-bit lower bound
for that comparison. Its plan cannot be rendered in the narrow band.
The [same segments at 10-L](out/core-rates/band0.png) take 1,999 bits.
Choosing a new plan for the middle widths saves another five bits.
That comparison ranges over different instances in the class.

The [checker](core_rates.py) compares each winning plan to the serialized
stream, decodes each JS segment, renders the plans in fitting versions
and checks the resulting images with both readers. Historical priority
has not been established. Earlier [implementation comparisons](PRIOR.md)
cover mode selection and ECI switching in other optimizers.

## Reproduce

After the [standard setup](CORE_ORDER.md#replay), run

```sh
python3 -B core_order.py
python3 -B core_gap.py
python3 -B core_rates.py
```

The last two checks each hold several million states. Run them in
sequence. See the [rate replay](out/replay-core-rates.txt) and
[length replay](out/replay-core-gap.txt).
