# The first different uncopyable word needs 79 scalars

Use the [declared clean BMP core model](CORE.md). The lead counts completed
C++ scalars ahead of JS and is at most two. A JS word is uncopyable if
its scalar and bytes have no positive aligned offer in
`optimize.offers(c,True)`. Require at least one uncopyable pair other than
`(∥, 81 61)`. Allow that parallel sign as an additional pair.

**The minimum is 79 scalars.** At equality exactly one word is
uncopyable. It is the 32nd JS word, 魲 as `EE E3` on ECI 20 in Byte
mode. At its start C++ has completed the two scalars 魲ﾎ ahead of JS
and holds the unfinished byte `E0`. C++ finishes 瑁 with `E0 EE` and
retains `E3`. JS consumes 魲, so the new queue is ﾎ瑁.

At this shortest length, the separate minima are **153 raw bytes**
and **2,331, 2,487 and 2,586 unpadded standalone bits** at the three
QR width bands. These minima range over all inputs in the stated
class at length 79. The [byte proof](CORE_SPINE_BYTES.md) extends the 153-byte bound
to all lengths. Higher leads remain open.

| Verified input | Bytes | V1–9 bits | V10–26 bits | V27–40 bits |
|---|---:|---:|---:|---:|
| [Middle-width minimizer](out/core-spine-two/middle.txt) | 153 | 2,331 | 2,487 | 2,587 |
| [Wide minimizer](out/core-spine-two/wide.txt) | 153 | 2,334 | 2,488 | 2,586 |

The first row realizes the minimum versions at this length,
[11-L](out/core-spine-two/middle-11-L.png),
[13-M](out/core-spine-two/middle-13-M.png),
[16-Q](out/core-spine-two/middle-16-Q.png) and
[18-H](out/core-spine-two/middle-18-H.png).
The [27-L image](out/core-spine-two/wide-27-L.png) exercises the
second row at wide counts. Both readers return the prescribed text
and correction level. The C++ reader also returns the exact bytes.

## Exhausting the length ties

Use the [ordered queue](CORE_ORDER.md), the unfinished C++ prefix and
its assignment, and the inactive-scalar invariant of [CORE.md](CORE.md).
The forced opening leaves ±. The three closing words start at a clean
singleton 豈 or 姣. All four endpoint words have aligned offers.
At a complete boundary an aligned copy rotates the queue by one.
A singleton rotation leaves the state unchanged and cannot mark a
path, so removing it preserves reachability. Keep all other steps,
including possible marks with an unfinished prefix.

For each directed step mark it if any available label is an uncopyable
pair different from `(∥, 81 61)`. The transition determines the output
suffix after deleting the surviving queue entries. Test this suffix,
the new prefix and its assignment against the forward labels, even in
the reverse search. Considering all parallel labels together can only
add candidates. Record whether a mark has occurred in each partial path.

Any core of length at most 79 has at most 75 steps between the endpoints.
Split these into at most 37 forward and 38 reverse steps. Breadth-first
search reaches 488,180 and 421,709 states respectively, including the
flag. Join equal queues and unfinished prefixes with a mark on either
side. Both meetings require all 75 steps and have the mark in the
forward part, with no unfinished prefix at the cut.

| Queue | Shortest prefixes | Shortest suffixes |
|---|---:|---:|
| 轸瘢 | 93 | 10 |
| 轸鍾 | 31 | 30 |

Trace all edges decreasing the corresponding flagged distance by one.
Every shortest solution uses such edges, since any shorter half with
the same flag would give an earlier meeting. The 1,860 queue paths all
end at 豈 before the forced closing sequence. Restore every compatible
label on each step, including clean rotations from the
[aligned word tables](CORE_BITS.md). The 75 interior layers have 242
labeled edges in total. Every choice at the 32nd word has the stated
label and transition. All other labels have aligned offers.

No surviving label uses a packed ASCII mode. Minimize over the layers
keeping the last assignment and mode, starting with no declaration.
Charge either byte length or the actual Byte, Kanji or Hanzi payload,
the destination header on each change of assignment or mode and
12 bits on each change of assignment. Extra splits cannot reduce
this price. The recovered witnesses attain the lower bounds.

The [full census](CORE_BYTE_JOIN.md) checks all 18,558,309 fixed pairs against competing segmentations and prices three independent joins.

## Replay

With the [pinned dependencies](CORE.md), run from the QR lab root.

    PYTHONPATH=.deps:. python3 -B core_spine_two.py

The [checker](core_spine_two.py) rebuilds all tables, both searches
and the two minimizing inputs. The [replay log](out/replay-core-spine-two.txt)
records the prices. The [middle](out/core-spine-two/middle-words.txt)
and [wide](out/core-spine-two/wide-words.txt) word lists give
the JS scalar, assignment, mode and raw hex on each row.
