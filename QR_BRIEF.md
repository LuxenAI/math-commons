# How small can the QR grid get?

[Explore the tradeoffs](out/native-frontier.html) · [Proof of the grid and bit minima](NATIVE_RECORDS.md) · [Download 659 examples](out/native-frontier.zip)

We proved the smallest reachable grid and its minimum bit count
for **all 160 starting versions and correction levels** in a
two-reader model. Exactly 102 allow a smaller grid. The best
area saving is **54.26%**, from 39-L to 25-L. That changes the
side length from 173 modules to 117 before the quiet zone.

For 39-L → 25-L, a 504-character example achieves the minimum of
10,124 bits. A 503-character input needs only one extra bit.
The shortest input at a three-character reader lead takes 498
characters and 10,196 bits. These are different inputs. Each
example preserves the text, raw C++ bytes and correction level
when it changes encoding.

Two searches checked all 743 character limits between the shortest
and minimum-bit examples. They agree on 659 distinct choices. These
length comparisons allow the C++ reader to get three completed
characters ahead of JavaScript. The grid and bit minima above hold
even with unlimited lead.
A [new bound](NATIVE_DEFICIT.md) puts the shortest input reaching 26-L
from 40-L between 507 and 512 characters.
A separate [counting proof](NATIVE_FRONTIER_COUNTS.md) settles 269
of the 743 prices and six shortest lengths with unlimited lead.

The proof covers one Model 2 symbol, explicit character-set
declarations and 13,977 eligible native cells. It does not establish
a minimum for arbitrary QR content. Both Java controls change the
middle dot. See [examples without it](out/native-lengths.html).
Historical priority is unverified.
