# A second shared dot costs at least 684 bits at version 10-L

Use the [paired QR Model 2 rules](README.md) with identical Unicode
text, complete raw bytes and correction level L within each comparison.
The optimized base first fits version 10. In the expanded spelling
use these nonempty declared segments in order.

| Segment | Mode | Assignment | Contents |
|---|---|---|---|
| U | Byte | 26 | Any UTF-8 |
| S | Hanzi | 30 | Starts with · and contains at least one more · |
| G | Hanzi | 29 | Any ordinary cells |
| C | Byte | One supported single-byte page | Any string on that page |

U and C may include ASCII. ASCII-only Byte, Numeric and Alphanumeric
segments may precede U or follow C.

**Every such expanded spelling costs at least 684 unpadded bits.**
This is a lower bound. No matching 684-bit example is claimed.
Combining it with the [single-dot proof](FORWARD_L_ANY.md) gives
a sharp minimum of **681 bits** when S may contain any number of
dots provided it starts with one. Every equality case must contain
exactly one dot in S. The result does not restrict the number of
dots elsewhere or cover S starting with a different character.
Historical priority is unverified.

Run `PYTHONPATH=.deps:. python3 -B forward_l_many.py`. The
[driver](forward_l_many.py) regenerates the transition tables,
extracts the indicated price and traversal sections from the
[single-dot code](forward_l_any.cpp) and builds the
[repeated-dot verifier](forward_l_many.cpp) in a temporary directory.
See the [recorded replay](out/replay-forward-l-many.txt). The
681-bit reader and price control is the equality example for the
combined family.

## Two marks force a shared prefix in the pending bytes

At a positive lead, write q for the pending expanded bytes.
One step uses a base word x and expanded word y with q y = x r,
leaving next queue r. Use the [alignment
proof](FORWARD_L_ANY.md#alignment-and-counts). U cannot decrease
the lead. The first dot cannot start at zero. ASCII is impossible
from first departure through alignment. An unlisted UTF-8 identity
cannot first appear at positive lead, since it would require a
proper self-overlap or an earlier complete occurrence.

Each S dot has y = A1 A4 and x equal to B7 or C2 B7. The Big5
alternative A1 50 cannot match. The [shared catalogue](pair_l.py)
verifies that no S base word contains A1 A4, and none starts with
A4. Once A1 is consumed the next queue starts with A4, so no more
S steps can follow. A dot cannot itself consume that A1.

Consequently, **every S base word through the final dot is consumed
entirely from the bytes already pending before S**. In particular,
to test for two dots locally, remove a possible first B7 or C2 B7
from the front of q. The remainder must start with zero or more
shared base words followed by a shared base dot. This is also
sufficient locally. Stop at that dot, making no assertion about
a subsequent closure of the queue.

## Three sharp local thresholds

Count U from its first strict departure, ignoring its earlier
aligned prefix. No price bound is needed for these local claims.

| Required event | Sharp minimum |
|---|---:|
| Another dot later in S | 17 active UTF-8 bytes |
| Another dot immediately after the first | 21 active UTF-8 bytes |
| Lead just after the first dot when another occurs later | 9 bytes |

For the lead, close the positive U queues through length eight.
A first-dot lead of at most eight at length eight requires x =
C2 B7. A length-eight queue without C2 B7 can be discarded.
To stay at eight, all intervening U steps must preserve length.
A new C2 B7 occurrence must be a whole UTF-8 word. It cannot
straddle the end of the current UTF-8 emission because that end
is a continuation byte. The only two-byte high base word for that
emission is C2 B7 itself, which would require an existing occurrence.

| Lead in U | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Queues | 9 | 34 | 262 | 2,004 | 17,259 | 189,795 | 1,859,691 | 157,811 |

None reaches the second dot with lead at most eight just after
the first. All closures use the exact U transitions. Retaining
extra length-eight queues with C2 B7 away from the front is necessary.

For the two byte-count minima, enumerate queues at each active
UTF-8 byte count through 21. Use the [B7 offset
test](FORWARD_L_ANY.md#locating-the-byte-consumed-by-s) with
one change. A known suffix after the B7 must allow a prefix of a
sequence of S base words reaching another dot. Stop successfully
at the next dot. While more U bytes could still follow, also accept
an incomplete prefix ending before that dot. For a decision at
the current cut, require the full second dot in the known suffix.

More explicitly, for a cut after v UTF-8 bytes with pending length q,
total active length b and lead Q just after the first dot, its base
B7 lies at zero-based offset

    P = q + b−v + 1−Q

in the pending bytes followed by future UTF-8 bytes. As Q ≥ q,
we need P ≤ 21−v+1. If no eligible B7 is in the queue, the
single-dot suffix recurrence minimizes the offset in possible
future emissions, allowing a final base word to overhang.
The new S-prefix test filters each potential occurrence within its
own emission. An incomplete prefix is allowed there too. These
tests only discard positions that cannot be used by the first dot.

No arrival through 16 bytes allows a second dot. At larger sizes
the exact number of retained queues meeting each condition is

| Active bytes | 17 | 18 | 19 | 20 | 21 |
|---|---:|---:|---:|---:|---:|
| Second dot | 10 | 2 | 10 | 2 | 16 |
| Immediately adjacent | 0 | 0 | 0 | 0 | 6 |

These examples attain all three local bounds, with spaces marking
scalar boundaries. In both, the lead just after the first dot is
nine. They witness local reachability only.

| Segment | Base words | Expanded words |
|---|---|---|
| U, 17 bytes | D8 B7 C2 B7 D8 A2 C2B7 D8 | D8B7 C2B7 D8A2 C2B7 D8B7 E28099 C2B7 CEA8 |
| S, ·’· | B7 E28099 C2B7 | A1A4 A1AF A1A4 |
| U, 21 bytes | E9AC AF C5B8 E9 A1 ABD1 89C2 A1E5 | E9ACAF C5B8 E9A1AB D189 C2A1 E5B7B7 E58FAF E288AA |
| S, ·· | B7 B7 | A1A4 A1A4 |

## Price exclusion

Move any S cells after its last dot to the front of G. Each of the
113 non-dot shared cells has identical bytes on page 29, which
preserves both headers, total price, raw bytes and text. Now G
starts with A4 from the first dot still pending. By the
[inverse closure](hanzi_exit.py), G cannot close this queue.
Alignment must occur on a high C word and all later C words are
identities.

Use the [two-price bounds](FORWARD_L_ANY.md#longer-leads-and-the-two-prices)
at Y = 683, writing g for the **combined** number of Hanzi cells
after the first dot, including subsequent S cells. This gives g ≥ 2
and the same opening cost of 104. First count all non-ASCII bytes.
With b ≥ 17 the implicit upper bound is at most 1,451, below 1,857.
Thus the chosen middle base plan declares.

Use active U counts b,s, and let m count active C words plus
omitted high bytes at both ends. With x = 1,857 and z = 2,192 set

    N = b + 2(g+1) + m             T = s+g+1+m
    a = 683 − 104 − 8(b+m) − 13(g+1)
    W = (a + 12 [b>2s]) [a≥8].

Require a ≥ 0, 2s ≤ b ≤ 3s and

    8N+24T+W ≥ x             8N+15(N−T−1)+W ≥ 4x−3z.

There are 876 profiles with b ≤ 32, s ≤ 16, g ≤ 17 and m ≤ 44.
The maximum narrow discount budget 8N+24T+W−x is 126.

Use the same completion arithmetic and the new S-prefix test.
The post-first-dot lead is at least nine. After i of the g
remaining Hanzi cells, put r = g−i. For current lead q and C
entry length e, at most r−|q−e| remaining Hanzi cells can
have native-eligible base spellings. At i = 0 also cap this by
r−1, since the required second dot cannot be native in the base.
There are no page-20 singleton base words in S, G or C.

There are at most g−1 Hanzi cells after the **last** dot.
Hence e ≥ 2g suffices to retain an adjacent unwrapped A1 A4
at C entry. Apply the [two-mark bound](PAIR_L.md) there, giving
at most e−3 future native-eligible C words. Use e−1 everywhere
else, reserving the terminal. No matrix ceilings are needed.

At the first dot enumerate the further S base words using the
untouched prefix before A1 A4. Stop at every possible extra dot
and also continue from it. Start the G traversal at each such
possible last dot, requiring at least one G word. Retain maximum
middle credit at equivalent states. The usual suffix, two-mark
and byte-potential checks apply through C entry.

The checker visits 2,911,427 U states and obtains 580,877 first-dot
arrivals. Of these 93,853 survive the local and price tests.
A further 22,421 S steps pass, including 22,304 possible additional
dots. After 8,250 G states no C start passes the price checks.
This proves the exclusion through 683.
