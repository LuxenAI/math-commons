# Two independent QR research tasks

These are proposed assignments. Neither depends on repository access.
Use a private conversation for each. A candidate result needs an independent
replay before it can count as progress.

## Construction task for Opus 5.5

Develop a faster search for an extremal QR Model 2 example. Use level L.
Within each comparison both encodings must yield identical Unicode on
zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0 under Node 24.22.3.
The C++ output bytes must equal the prescribed byte string. Admit
standard ECI, Byte, native Kanji, subset-1 Hanzi, Numeric and Alphanumeric
segments. Use well-formed data, no structured append or FNC1.

One useful abstraction is a finite table of triples (character, old word,
new word). Each word has a list of available (assignment, mode) pairs.
The concatenations of old and new words must agree. At wide count widths
charge 12 bits per ECI change including the first, a mode and count
header for each segment, and actual payload bits. Adjacent words may
share a segment. For a fixed character and word sequence the encoder
minimizes over its own choices.

Find a dynamic program for producing a specified residual byte string
from a short initial queue. A rule consumes a prefix of the queue and
appends the other spelling. First consider one consumed byte and one
to three appended bytes. Then allow consuming two. Seek low new price
while keeping the old minimum high. A global target is an old optimum
of 22,497 to 23,648 bits and a new price at most 12,248. The rest of
the instance may be represented by fixed boundary costs.

Give executable Python or C++ for the search, an explicit small table
where pruning by a single best cost loses, and a brute-force check on
that table. Explain which dominance rules are exact when the two
encoders can choose their assignments independently. No files,
credentials, external communication or further delegation are needed.

## Lower-bound task for Fable

Study a correctness question about two finite decoders for a QR payload.
Between ECI declarations one reader decodes the entire byte block.
The other reader decodes segments individually, producing one Unicode
scalar per word. Both must end with equal Unicode text. At word boundaries
track the first reader's unfinished prefix and a FIFO queue of completed
scalars ahead of the second reader. Assume the lead cannot become
negative. Each step consumes at most one queued scalar and appends at
most two. A copy with no unfinished prefix rotates the queue by one,
which can be relaxed to free rotation. Other steps cost one or two
bytes. The target is an isolated two-byte event that replaces a
one-scalar queue by a different singleton, with eventual realignment.

Develop a sound bidirectional shortest-path certificate that works when
the queue length has no a priori bound. Include a proof for weighted
cuts when a single step can jump across the cut. Aim to strengthen the
pruning rule that after h steps at least n − h of the n initial queue
entries must survive as a submultiset. Try an order-sensitive analogue
allowing free rotations and interrupted prefixes. Include a runnable
small-instance test against exhaustive enumeration. State exactly what
extra assumptions are necessary. No repository access or delegation
is needed.

## Integration checks

A search priority is a heuristic until both exact encoders have been
run. Reconstruct the common text and bytes, exclude all smaller count
widths, verify the old class minimum and price the new candidate in
both directions. Render actual level L matrices and decode them.
For lower bounds, test every proposed pruning condition against small
exhaustive instances before using it in the larger certificate.
