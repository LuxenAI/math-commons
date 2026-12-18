# A sharp 94-byte bound with unrestricted lead

Use the declared clean BMP word model of [CORE.md](CORE.md). In one
excursion between simultaneous alignments, require the isolated
`81 61` block on assignment 20, read as ∥ by JS and ‖ by C++, with
exactly one completed scalar of lead just before it. **At least 94 raw
bytes are necessary even if the lead elsewhere is unbounded.** The
49-scalar witness in [core_floor.py](core_floor.py) attains this bound.
The separate [bit proof](CORE_BITS.md) removes the lead limit for
this isolated block and covers all three version bands.

Run the [byte checker](core_bytes.py) from the project root in the same
pinned environment. The earlier checker verifies the witness.

```sh
PYTHONPATH=.deps:. python3 -B core_bytes.py
```

Use the queue, prefix and inactive-character invariant of CORE.md.
Grant arbitrary cyclic rotations at a complete C++ boundary for free.
This absorbs aligned copies, including three-byte UTF-8 copies.
An unfinished UTF-8 prefix cannot be continued by a fresh canonical
UTF-8 word. Remaining changes cost one or two bytes.

For a nonempty queue, charge one byte for removing an ASCII or halfwidth
U+FF61–U+FF9F scalar and two for any other scalar. The checker audits
this rule against the aligned noncopy table and the tables of possible
words inside partially decoded blocks. With an empty queue, a move
matching the current scalar against an unfinished prefix costs two
bytes. The hypothetical one-byte packed matches on assignment 25 would
require a prior zero byte. No retained word contains zero, and these
matches would also end at simultaneous alignment. In reverse, read the
removed character from the reconstructed predecessor before rotating.

Search in increasing byte cost, settling each exact state once. From
the initial ± it costs at least 14 bytes to reach the singleton ∥. From
the two singleton queues that precede the terminal three native cells,
charge six bytes for those cells and search backwards through 43 bytes.
This gives 471,772 states. Search forward from the singleton ‖ through
33 bytes and compare each candidate, including the final layer, to
that exact reverse set.

To prune, let W be the sum of the charges of all characters currently
queued and h the remaining forward budget. At least W − h of that
weight must survive in any queue reached within budget. If this number
is positive, at least ⌈(W − h)/2⌉ current characters with multiplicity
must appear together in some reverse queue. Check individual characters
exactly and store all larger sorted submultisets of the reverse queues
in a 16 MiB bit array indexed by a fixed hash. Collisions can only keep
extra candidates. This filter leaves 313,295 expanded forward states.

The two sets are disjoint. Any suffix costing at most 75 bytes would
give a meeting. If its cost exceeds 43, stop at the first position
where at most 43 bytes remain. The previous position still had at
least 44 remaining, and the crossing step costs at most two. Thus the
prefix to the cut costs at most 75 − 44 + 2 = 33. Shorter suffixes
already meet at the initial queue. The suffix therefore costs at least
76 bytes. Adding the first two-byte word, the 14-byte approach and
the two-byte marked block gives **2 + 14 + 2 + 76 = 94**.
