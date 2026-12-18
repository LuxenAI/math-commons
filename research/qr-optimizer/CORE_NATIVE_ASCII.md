# Adding printable ASCII to the native alignment result

The [mixed native boundary proof](CORE_NATIVE_ALIGN.md) also holds
after interleaving arbitrary printable ASCII in the automatic stream.
Allow Byte segments made entirely of ASCII, Numeric and Alphanumeric
alongside the automatic Kanji and Hanzi cells. Keep the same declared
competitors and reader requirements.

In an explicit stream the C++ reader would read any undeclared
prefix as Latin-1. For an initial string of ASCII the interpreted
characters are forced one byte at a time. If a first native cell
also lay in the prefix, its high byte alone would have to spell that
native character, excluded by the native table. Thus the undeclared
prefix can consist only of ASCII. JS guesses always preserve that
prefix. No target scalar is U+FEFF, so the BOM argument still holds.

Digits are now possible. A GB18030 four-byte spelling on JS page 29
would have the form high, digit, high, digit, with high in 81–FE
hexadecimal. C++ interprets the whole declaration with GB2312.
A digit cannot be a trail byte. Thus even if the first high byte is
a trail, the third byte must start a C++ character. No high byte
here works alone or with a digit trail, as the checker verifies.
This excludes all four-byte spellings on 29.

Every printable ASCII character has only its own one-byte spelling
in the enlarged JS table, including packed data. There are now 34,963
declared pairs. Use the same reverse relation y p = r x with x of
length one or two. The only new case has x = y a single ASCII byte.
If p ends in that byte it can rotate to the front. The closure
contains 19 residuals including empty, with 29 transitions apart
from unchanged words at empty. There is still no return to empty.

Run the [extended checker](core_native_ascii.py) with the pinned
dependencies. The [replay](out/replay-core-native-ascii.txt) lists
all nonempty residuals.

    PYTHONPATH=.deps:. python3 -B core_native_ascii.py
