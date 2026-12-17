# When a native QR mode costs more than Byte

In the [79-scalar family](CORE_BYTE_JOIN.md) and the
[154-byte family](CORE_SPINE_BYTES.md), take each admitted raw
spelling separately. For the comparison plan, use Kanji or Hanzi
wherever the corresponding table entry permits the same bytes
in a native mode. Optimize all remaining choices. Compare this
policy with the least-cost plan for the same text and bytes.

| Inputs | Total pairs | Pairs saving a version at some level | Additional pairs over earlier comparisons |
|---|---:|---:|---:|
| 79 scalars | 18,558,309 | 8,493,012 | 367,626 |
| 154 bytes | 12,459,339 | 2,243,862 | 531,441 |

The earlier comparisons fixed three Kanji sites and one Kanji
site respectively. Testing every eligible site adds **899,067**
distinct pairs where the difference changes a version. A pair
that saves at both L and Q counts once. The original optimizer
already allows Byte joins. These numbers quantify the cost of a
native-mode preference within the tables.

| Input | Native preference | Optimal | Savings |
|---|---|---|---:|
| [155 bytes](out/core-native/11-L-55.txt) | [12-L](out/core-native/11-L-55-native.png) | [11-L](out/core-native/11-L-55-best.png) | 55 bits |
| [157 bytes](out/core-native/13-M-44.txt) | [14-M](out/core-native/13-M-44-native.png) | [13-M](out/core-native/13-M-44-best.png) | 44 bits |
| [156 bytes](out/core-native/16-Q-55.txt) | [17-Q](out/core-native/16-Q-55-native.png) | [16-Q](out/core-native/16-Q-55-best.png) | 55 bits |
| [154 bytes](out/core-native/18-Q-22.txt) | [19-Q](out/core-native/18-Q-22-native.png) | [18-Q](out/core-native/18-Q-22-best.png) | 22 bits |

## Counting and cross-check

Use the whole-block coverage proofs for the two families linked above.
Each variable word has fixed neighbors. Charge the transitions into
and out of that word, plus its data. Fixed-to-fixed transitions
contribute once. A change at another variable position cannot affect
those charges. For every distinct raw option at a variable position
compute the least price with and without the native preference. Every
positive difference comes from eliminating a Kanji header by adding
two bytes to an adjacent Byte segment. The payload increases by three
bits, giving net savings of 9, 11 or 13 bits by band.

The five possible positions in the first family are 16, 33, 45, 47
and 57 counted from zero. In the second they are 40 and 42. Combine
the local distributions by addition of costs and multiplication of
multiplicities, then sum over texts. The two optimal price histograms
match the [previous](out/core-byte-join/prices.csv)
[enumerations](out/core-euro/prices.csv). For the four displayed
inputs the reverse parser checks every mask of selected positions
in every band, giving 3 × (32 + 16 + 32 + 4) = 252 equalities.

From the [pinned setup](CORE_ORDER.md#replay) run

    export PYTHONPATH=.deps:.
    python3 -B core_byte_join.py
    python3 -B core_euro.py
    python3 -B core_native.py

The [checker](core_native.py) produces the [first table](out/core-native/fish.csv),
[second table](out/core-native/euro.csv) and [log](out/replay-core-native.txt).
