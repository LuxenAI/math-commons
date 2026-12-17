# Two verifiable QR images for every starting version and level

The selector now includes the [unrestricted bounds](NATIVE_RECORDS.md).
An orange underline marks an unsettled minimum version. The images and
the two earlier minimum columns in the CSV use the lead-four model.

[Select a pair](out/native-prices.html) · [Download the 160 inputs, 320 PNGs and 320 segment lists](out/native-examples.zip) · [Read the price table](out/native-prices.csv)

Each row answers a specific question. Among eligible inputs whose
optimal aligned encoding needs the starting version, how small can a
competing encoding get at the same correction level? The [first
108 proofs](NATIVE_MIDDLE_FOUR.md) and [last 52 proofs](NATIVE_CUT_FOUR.md)
allow C++ to get up to four completed characters ahead of JavaScript.

The examples use one Model 2 symbol, explicit character-set
declarations and cells from the [aligned native alphabet](NATIVE_EXACT.md).
Both plans preserve the same Unicode text and raw C++ bytes. The price
is the unpadded length. The aligned price is for the particular input
shown. The minimum competing price ranges over **all** inputs meeting
that starting condition.

* **102** pairs save at least one version. Each displayed optimum
  reaches a lead of three. All 102 inputs include a middle dot.
* **58** pairs have identical PNGs. There are 262 distinct images.
* At **19-H** an 84-cell example saves two bits. The 2,506-bit
  aligned plan overflows 18-H by two. The competing plan fills
  18-H exactly at 2,504 bits, removing 728 modules.
* At **26-L** a 258-cell example saves 4,462 bits, going from
  121 × 121 to 89 × 89 modules. Areas exclude the quiet zone.

The [generator](native_examples.py) reconstructs every input by
backtracking the two price proofs. It recomputes all three width
prices with the fixed-input solver, checks the reader lead and
renders both plans. The archive includes a UTF-8 text file per pair.
Its second line is the prescribed bytes in hexadecimal. Each segment
list gives the ECI assignment, mode number and hexadecimal segment
bytes in order. For example, H-19.txt accompanies H-19-aligned.png
and H-19-best.png with the corresponding .segments files.

## Replay

With the [pinned setup](CORE_ORDER.md#replay), the first command
regenerates the PNGs from the segment lists and decodes the images
with both readers. The second builds the interactive page. The
third checks the controls, downloads and prices against their sources.

    PYTHONPATH=.deps:. python3 -B native_examples.py --replay
    PYTHONPATH=.deps:. python3 -B native_atlas.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_four_prices

For a full reconstruction with C++17, run the following command
after obtaining the two price tables.

    PYTHONPATH=.deps:. python3 -B native_examples.py

The [replay](out/replay-native-examples.txt) verifies 320 images
with zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0. A total of
144 inputs contain ·. Both [Java controls](out/replay-hanzi-readers.txt)
change it to ・ on the four area examples. The remaining images
have no general interoperability guarantee.
