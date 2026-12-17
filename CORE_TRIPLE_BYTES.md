# A sharp 151-byte floor at peak lead three

Use the [declared clean BMP model](CORE.md) and one core between
successive simultaneous alignments. The largest completed C++ lead
over JS is exactly three. Require an isolated ECI 20 block `81 61`
at lead one. Each JS word supplies one Unicode scalar. Raw length
counts the bytes returned by zxing-cpp, excluding QR metadata.

**Every such core uses at least 151 bytes. Every equality case has
exactly 78 scalars.** Neither assertion needs an upper limit on bits,
symbol size or text length. The [complete census](CORE_TRIPLE_151.md)
gives 162 distinct attaining pairs and a pair that saves a version
at both L and Q. These are statements about a particular interaction
between two decoders, with no implication for ordinary text-only QR.

## Byte charges

Use the [ordered state and inverse transitions](CORE_TRIPLE_LENGTH.md).
Keep the complete pending queue, any unfinished C++ scalar with its
assignment, and a flag for visiting queue length three. Enforce a cap
of three. As before, the opening and the closing three words are fixed
up to the choice of closing endpoint. Neither can realize the peak.

At a complete boundary a copy rotates the queue. Charge its shortest
raw spelling over the native and Byte choices and canonical UTF-8.
Every packed ASCII scalar already has a one-byte copy. For a noncopy
charge one byte for removing ASCII or U+FF61 through U+FF9F and two
otherwise. An empty queue step costs two. The [earlier audit](CORE_BYTES.md)
checks these charges against the decoder tables. In reverse always
charge from the restored predecessor. A rotation leaving its entire
state unchanged can be omitted from a shortest walk because its cost
is positive and it cannot introduce a new peak. Ignoring assignment
and mode costs can only improve the lower bound search.

## Finite check

Run a two-sided shortest path calculation in integer byte buckets.
All charges lie in 1 through 3. To cover cost at most D it suffices
to choose forward and reverse limits F and R with F + R = D + 2.
Take the first cut with at most R bytes remaining. If it is not the
start, the preceding point still has at least R + 1 left and the
crossing step consumes at most three. The prefix thus costs at most
D − R + 2. At any earlier point with h forward bytes left, at most h
currently queued letters can be removed. The remaining ordered suffix
must occur as a prefix of some reverse queue. The pruning test checks
this necessary condition. Meetings require compatible states and at
least one peak flag.

| Part required to visit three | F | R | Forward states stored | Reverse states stored | Conclusion |
|---|---:|---:|---:|---:|---|
| Approach from ± to ∥ | 39 | 34 | 324,227 | 17,745 | At least 72 bytes |
| Bridge from ‖ to 豈 or 姣 | 66 | 63 | 10,365,133 | 5,573,935 | 127 bytes, at most 66 steps at equality |

For each state retain the **largest** step count attaining the smallest
byte cost. Each contributing predecessor has smaller cost and is
settled first. A shortest walk must have shortest halves for their
respective flags. Add the counts on ties at each meeting, taking the
largest sum. The last forward layer is joined on arrival.

If the approach reaches three, the [unrestricted suffix bound](CORE_BYTES.md)
gives at least 2 + 72 + 2 + 76 = 152 bytes. Otherwise the bridge
reaches three and the [minimum approach](CORE_ORDER.md) gives at
least 2 + 14 + 2 + 127 + 6 = 151. Equality forces that unique
14-byte approach of seven steps. The step count is then at most
1 + 7 + 1 + 66 + 3 = 78. The [scalar lower bound](CORE_TRIPLE_LENGTH.md)
gives the reverse inequality.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) with a C++17 compiler.
The [checker](core_triple_bytes.py) compiles the [search](core_triple_bytes.cpp).
The two largest tables together allocate 640 MiB, with additional
space for buckets, transitions and decoder data. The [log](out/replay-core-triple-bytes.txt)
lists the state counts. The last command checks attainment.

```sh
export PYTHONPATH=.deps:.
python3 -B core_bytes.py
python3 -B core_order.py
python3 -B core_triple_length.py
python3 -B core_triple_bytes.py
python3 -B core_triple_151.py
```
