# Exactly 881 bits, one bit too many for 8-Q

Take the paired QR Model 2 grammars and reader contract in [README.md](README.md).
Fix the same Unicode text, concatenated payload bytes and correction
level in each comparison. Consider full expanded spellings with an
explicit, forward interval of the following kind.

* The expanded bytes lead at the exceptional middle dot on shared
  Hanzi S. The [interval convention](ONSET.md) includes a possible
  initial crossing. Stay on S until switching to a single declared
  single-byte page C. Reach alignment on C. ASCII rotations are allowed.
* On that C portion only, at most two excess base bytes are outside
  the native modes. Precisely, d counts base bytes beyond one per
  scalar less one for each eligible two-byte base word. Use the
  [eligibility test](PRESSURE.md). The prefix has no such limit.

The minimum over this class of complete expanded spellings is **881
unpadded data bits at narrow widths, 901 at middle and 905 at wide**.
The result constrains one encoding route. A text that also has other
routes could have a cheaper optimum. The example below is separately
optimal for its fixed text and bytes in every width band.

| Level | Preceding capacity | Minimum version | Expanded bits | Optimal base version | Optimal base bits |
|---|---:|---:|---:|---:|---:|
| L | 864 | 6 | 881 | 11 | 2,313 |
| M | 864 | 7 | 881 | 12 | 2,313 |
| Q | **880** | **9** | **881** | 15 | 2,313 |
| H | 800 | 10 | 901 | 18 | 2,313 |

## Only two byte queues survive

By [the synchronized pass proof](ROUND_PRICE.md), the C segment
has at least 87 non-ASCII words. Only ECI 22 can spend as little
as two d, even with free S predecessors. At 105 such words the
data alone cost 840 bits. Counting the dot and the two declared
openings costs at least 13 + 28 + 24 more. Thus it suffices to
consider at most 104 words for all three bounds.

There are only two possible unmatched byte strings on entering C
through that limit.

    A4 A1 A1 A1 B1
    A4 A1 AE A1 B1

To verify this claim, exclude both words from the split-dot
automaton by tracking their common pattern through five bytes.
Also test the intact-dot automaton. The replay checks the language
difference on all words by exhausting 15 reachable triples. A
triple consists of the two automata's current sets of states and
the exact matched prefix, or an indication that both target words
are impossible. The modified automaton accepts precisely the
old language minus the two listed words. Neither pass calculation
finds an entry through 104 words. The two matching queues each
have a forward witness at 87.

## Charge everything before the dot

Each queue begins with A4 and ends with two complete S words.
The first is U+3000 or U+2018. The second is U+201D. Its base
word must end in the A1 of the dot and only the one-byte A1 works.
No ASCII rotation after the dot could have disappeared, since
the A4 blocks it. Hence the queue just before the dot consists
exactly of a base word for the dot followed by a base word for
the first of the two following cells. The catalogue gives **30**
possible incoming strings in total.

Reserve the S header and declaration, the three Hanzi cells, the
C header and declaration, and 87 C bytes. Work backward from those
30 strings. If q is the current queue, the preceding queue p must
satisfy p+y=x+q for a base word x and expanded word y of the same
scalar. Test all y ending the right side, including those spanning
the join. The starting word can be aligned or cross from a deficit
of one byte to a lead of one. The latter requires a three-byte
expanded word whose middle byte is the singleton x. Charge nothing
for the earlier deficit.

Start with S already open. On a preceding word charge its data,
its header on a label change and 12 bits on a page change. This
counts one header per run and one declaration per declared group
including the two reserved ones. An unmarked Latin-1 prefix cannot
begin a positive interval. ASCII rotations are free in this
relaxation. Deleting their labels and merging equal adjacent
labels can only lower the charge. Outside the reversible catalogue
a word can only be a UTF-8 identity. It must be present as a whole
suffix of the queue, because a nonempty proper overlap would
repeat a lead byte among the continuation bytes.

Keep the cheapest cost for each queue, following assignment and
following mode. Earlier data must still cost at least 12 times the
queue length. A native cell costs 13 and gains at most one byte.
A Byte word gaining two bytes costs at least 24 bits and one gaining
one byte costs at least 16. This bounds the search even with free
rotations. The following exclusions and the example meet exactly.

| Versions | Prefix minimum | S with three cells | C with 87 words | Total |
|---|---:|---:|---:|---:|
| 1–9 | 94 | 67 | 720 | **881** |
| 10–26 | 104 | 69 | 728 | **901** |
| 27–40 | 106 | 71 | 728 | **905** |

## Attainment and checks

The first seven characters are `”±ˇĄ·‘”`. Use ordinary Hanzi on
29 for the first two, Byte on 4 for the next two and shared Hanzi
on 30 for the last three. At narrow widths these cost 54, 40 and
67 bits. The first seven base words are A1, B1, A1, C0, B7, A1,
A1. This leaves the second queue above. The 87-byte tail is specified
exactly in `direct_witness.py`. The whole input has 94 Unicode scalars
and 99 bytes. Both the original and optimized plans pass both readers
at all four levels. The C++ reader also checks all 99 bytes.

The prescribed base factorization attains the d constraint. The
optimized base plan in the table minimizes the base cost independently.
The expanded price also matches the independent [decoder projection](PROJECTION.md).
The 937-bit result in [ROUND_PRICE.md](ROUND_PRICE.md) uses a different
input. The two symbols demonstrate separate cases.

Run these checks after the [environment setup](README.md).

```sh
python3 round_price.py
python3 round_witness.py
python3 direct_price.py
python3 direct_witness.py
```

Images are in `out/direct`. The replay prints all payload bytes.
The bound is an original derivation for this comparison. The
[prior implementation survey](PRIOR.md) does not establish historical
priority.
